"""Mechanical novelty screen (J-4880, follow-up to J-4879 / F-5556). Counts only, no LLM.

For a date window it asks, lexically, how much of Du's self-gists and essays is traceable to
the text he could have drawn it from:
  * self-gists (origin='gist', kind='self'; no derived_from) vs the fragments in the
    --gist-window-min minutes before each gist (max --max-src nearest, non-gist);
  * essays (data/Study/ESSAY_*.md) vs the full text of the book named in the "on:" header plus
    the study notes (TAB_*.md) on that same book;
  * motif word shares (silence / anchor|ground / mottainai) per window;
  * essay contamination: terms in the essay that are absent from its own book+notes but present
    in another book (the F-5549 pattern).
Measures: c2 = share of the item's word bigrams found in the source; cs = share of its 5-letter
word stems found in the source. Classes TRACED / PARTIAL / UNTRACED use
thresholds set at the top of this file (a screen to rank for hand reading, not a verdict). It cannot see a paraphrase: reworded text with shared vocabulary scores
TRACED, and a genuinely new idea phrased in source vocabulary scores TRACED too.

Read-only: the DB is opened mode=ro (point --db at a copy for safety). Nothing is written to
data/; --out is the only file written.
"""
import argparse
import datetime as dt
import json
from collections import Counter
import re
import sqlite3
import sys
import time
from pathlib import Path

WORD = re.compile(r"[a-z][a-z'\-]*")
SENT = re.compile(r"(?<=[.!?])\s+")
MOTIFS = {
    "silence": re.compile(r"silen", re.I),
    "anchor_ground": re.compile(r"anchor|ground", re.I),
    "mottainai": re.compile(r"mottainai", re.I),
}
# gist thresholds were set from the tail of the observed distribution, where the four hand-flagged
# items fell (see the J-4880 finding): this is a screen to rank for hand reading, not a verdict.
G_CS_HI, G_C2_HI, G_CS_LO, G_C2_LO = 0.60, 0.25, 0.45, 0.10
E_CS_HI, E_CS_LO = 0.80, 0.65   # essay level, vs book + notes
SENT_CS_HI, SENT_CS_LO = 0.90, 0.75
MIN_OCC = 4
MAX_BOOKS = 15  # contamination terms must be specific: in at most this many other books


def words(text):
    return WORD.findall(text.lower())


def stems(ws):
    return {w[:5] for w in ws if len(w) >= 5}


def grams(ws, n=2):
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


class Source:
    def __init__(self, text):
        self.ws = words(text)
        self.stems = stems(self.ws)
        self.grams = grams(self.ws)
        self.vocab = set(self.ws)


def score(text, src):
    ws = words(text)
    st = stems(ws)
    g = grams(ws)
    cs = len(st & src.stems) / len(st) if st else 1.0
    c2 = len(g & src.grams) / len(g) if g else 1.0
    return c2, cs


def classify(c2, cs, kind="gist"):
    """kind: gist | essay | sent."""
    if kind == "gist":
        hi, lo = (cs >= G_CS_HI or c2 >= G_C2_HI), (cs < G_CS_LO and c2 < G_C2_LO)
    elif kind == "essay":
        hi, lo = cs >= E_CS_HI, cs < E_CS_LO
    else:
        hi, lo = cs >= SENT_CS_HI, cs < SENT_CS_LO
    return "TRACED" if hi else ("UNTRACED" if lo else "PARTIAL")


def motif_counts(texts):
    n = len(texts)
    out = {"n": n}
    for k, rx in MOTIFS.items():
        out[k] = sum(1 for t in texts if rx.search(t))
    return out


def parse_date(s, end=False):
    d = dt.datetime.strptime(s, "%Y-%m-%d")
    if end:
        d += dt.timedelta(days=1)
    return time.mktime(d.timetuple())


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def screen_gists(con, t0, t1, win_min, max_src):
    lo = t0 - win_min * 60
    rows = con.execute(
        "SELECT fragment_id, content, timestamp, origin, kind FROM memory_fragments "
        "WHERE timestamp>=? AND timestamp<?", (lo, t1)).fetchall()
    rows.sort(key=lambda r: r[2])
    frags = [r for r in rows if not (r[3] == "gist")]
    gists = [r for r in rows if r[3] == "gist" and r[4] == "self" and t0 <= r[2] < t1]
    import bisect
    ts = [r[2] for r in frags]
    items = []
    for gid, content, t, _, _ in gists:
        i = bisect.bisect_left(ts, t)
        j = bisect.bisect_left(ts, t - win_min * 60)
        near = frags[j:i][-max_src:]
        if not near:
            items.append({"id": gid, "cls": "NOSRC", "c2": None, "cs": None})
            continue
        c2, cs = score(content, Source(" ".join(f[1] for f in near)))
        items.append({"id": gid, "cls": classify(c2, cs), "c2": round(c2, 3), "cs": round(cs, 3),
                      "n_src": len(near)})
    return items, [g[1] for g in gists]


def find_book(books_dir, title):
    nt = norm(title)
    best = None
    for p in books_dir.glob("*.txt"):
        nf = norm(p.stem)
        if len(nf) >= 6 and (nt.startswith(nf) or nf.startswith(nt)):
            if best is None or len(nf) > len(norm(best.stem)):
                best = p
    return best


HDR = re.compile(r"\*An essay by .*? · (\d{4}-\d{2}-\d{2}) [\d:]+ · on: (.*?)\*", re.S)
NOTE_HDR = re.compile(r"\*A study note by .*? on: (.*?) · subject", re.S)


def read(p):
    return Path(p).read_text(encoding="utf-8", errors="replace")


def note_index(study_dir):
    idx = {}
    for p in study_dir.glob("TAB_*.md"):
        m = NOTE_HDR.search(read(p)[:600])
        if m:
            idx.setdefault(norm(m.group(1)), []).append(p)
    return idx


def candidate_terms(essay):
    caps = set(re.findall(r"(?<![.!?\n]\s)(?<!^)\b([A-Z][a-z]{4,}(?:-[A-Z][a-z]+)?)\b", essay))
    low = {w for w in words(essay) if len(w) >= 7}
    return {c.lower() for c in caps} | low


def screen_essays(study_dir, books_dir, d0, d1, contam_min):
    notes = note_index(study_dir)
    items, texts, pending = [], [], []
    for p in sorted(study_dir.glob("ESSAY_*.md")):
        m = re.match(r"ESSAY_(\d{8})", p.name)
        if not m:
            continue
        d = dt.datetime.strptime(m.group(1), "%Y%m%d")
        if not (d0 <= d < d1):
            continue
        text = read(p)
        h = HDR.search(text[:800])
        title = h.group(2).strip() if h else ""
        body = text[h.end():] if h else text
        texts.append(body)
        bk = find_book(books_dir, title) if title else None
        it = {"file": p.name, "book": bk.name if bk else None}
        if not bk:
            it.update(cls="NOBOOK")
            items.append(it)
            continue
        nt = norm(title)
        note_files = []
        for k, v in notes.items():
            if k.startswith(nt[:30]) or nt.startswith(k[:30]):
                note_files += v
        src = Source(read(bk) + "\n" + "\n".join(read(n) for n in note_files))
        sents = [s for s in SENT.split(body.strip()) if len(words(s)) >= 6]
        cls = {"TRACED": 0, "PARTIAL": 0, "UNTRACED": 0}
        for s in sents:
            cls[classify(*score(s, src), kind="sent")] += 1
        c2, cs = score(body, src)
        absent = {t for t in candidate_terms(body) if t not in src.vocab and t[:5] not in src.stems}
        it.update(n_sent=len(sents), sent=cls, c2=round(c2, 3), cs=round(cs, 3),
                  n_notes=len(note_files), absent_terms=sorted(absent))
        items.append(it)
        if absent:
            pending.append(it)
    if pending:  # one pass over every book, only for the candidate terms
        want = set().union(*(set(i["absent_terms"]) for i in pending))
        where = {}
        for p in books_dir.glob("*.txt"):
            cnt = Counter(w for w in words(read(p)) if w in want)
            for t, c in cnt.items():
                where.setdefault(t, {})[p.name] = c
        for it in pending:
            foreign = {}
            for t in it["absent_terms"]:
                other = {b: c for b, c in where.get(t, {}).items() if b != it["book"]}
                # belongs to another book: used there >= MIN_OCC times and in few books overall
                if other and max(other.values()) >= MIN_OCC and len(other) <= MAX_BOOKS:
                    foreign[t] = sorted(other, key=other.get, reverse=True)[:2]
            it["contam_terms"] = sorted(foreign)
            it["contam_n"] = len(foreign)
            it["contam_flag"] = len(foreign) >= contam_min
    for it in items:
        it.setdefault("contam_n", 0)
        it.setdefault("contam_flag", False)
        it.pop("absent_terms", None)
    return items, texts


def summarize(items):
    out = {}
    for it in items:
        out[it["cls"]] = out.get(it["cls"], 0) + 1
    return out


def run(db, study, books, start, end, win_min=25, max_src=40, contam_min=8):
    t0, t1 = parse_date(start), parse_date(end, True)
    d0, d1 = dt.datetime.fromtimestamp(t0), dt.datetime.fromtimestamp(t1)
    con = sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True)
    try:
        gists, gtexts = screen_gists(con, t0, t1, win_min, max_src)
    finally:
        con.close()
    essays, etexts = screen_essays(Path(study), Path(books), d0, d1, contam_min)
    for e in essays:
        if "sent" in e:
            e["cls"] = classify(e["c2"], e["cs"], kind="essay")
    return {
        "window": [start, end],
        "gists": {"n": len(gists), "classes": summarize(gists),
                  "flagged": [g["id"] for g in gists if g["cls"] in ("UNTRACED", "PARTIAL")][:40],
                  "motifs": motif_counts(gtexts)},
        "essays": {"n": len(essays), "classes": summarize(essays),
                   "contaminated": [e["file"] for e in essays if e["contam_flag"]],
                   "contam_n": sum(1 for e in essays if e["contam_flag"]),
                   "flagged": [e["file"] for e in essays if e["cls"] not in ("TRACED",)][:40],
                   "motifs": motif_counts(etexts)},
        "thresholds": {"gist": [G_CS_HI, G_C2_HI, G_CS_LO, G_C2_LO], "essay": [E_CS_HI, E_CS_LO],
                       "win_min": win_min, "max_src": max_src,
                       "contam_min": contam_min},
        "_items": {"gists": gists, "essays": essays},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--start", required=True, help="YYYY-MM-DD inclusive")
    ap.add_argument("--end", required=True, help="YYYY-MM-DD inclusive")
    ap.add_argument("--db", default="data/memory/nascence.db")
    ap.add_argument("--study", default="data/Study")
    ap.add_argument("--books", default="data/books")
    ap.add_argument("--gist-window-min", type=int, default=25)
    ap.add_argument("--max-src", type=int, default=40)
    ap.add_argument("--contam-min", type=int, default=8)
    ap.add_argument("--out", help="JSON summary path (never inside data/)")
    ap.add_argument("--items", action="store_true", help="include per-item rows in --out")
    a = ap.parse_args(argv)
    if a.out and "data" in Path(a.out).resolve().parts:
        sys.exit("refusing to write --out inside the data dir")
    r = run(a.db, a.study, a.books, a.start, a.end, a.gist_window_min, a.max_src, a.contam_min)
    items = r.pop("_items")
    if a.items:
        r["items"] = items
    g, e = r["gists"], r["essays"]
    print(f"window {a.start}..{a.end}")
    print(f"gists n={g['n']} classes={g['classes']} motifs={g['motifs']}")
    print(f"essays n={e['n']} classes={e['classes']} contaminated={e['contam_n']} motifs={e['motifs']}")
    if a.out:
        Path(a.out).write_text(json.dumps(r, indent=1), encoding="utf-8")
        print("wrote", a.out)
    return r


if __name__ == "__main__":
    main()
