"""Log-only shadow of the sentence reader (parser + embedder, "reader C") beside the hands' word lists.

Plan docs/staged/sentence_meaning.md, step S2 (J-6331). Nothing in Du imports this and it imports nothing of Du's: it
reads data/hands_trace.jsonl from a stored offset and appends one row per sentence to data/logs/sentence_shadow.jsonl.
It acts on nothing and nothing feeds back to him. Safe to run any time, with Du up or down.

Run with the parser venv (it has spaCy; Du's own Python does not). Models load from the local cache only, on CPU:
    C:/Users/USER/venvs/nascence_parse/Scripts/python.exe scripts/sentence_shadow.py                    # catch up
    ... scripts/sentence_shadow.py --since 2026-12-07     # first run only: where to begin (no state yet)
    ... scripts/sentence_shadow.py --summary              # read the shadow log, print numbers (any Python)

Writes: the log, and beside it <log>.state.json (offset) and <log>.lock (one run at a time).
The reader is C2 (J-6334): parse rules here, exemplars and cut-offs frozen in sentence_shadow_reader_c.json, both built
by docs/lab/sentence_meaning_2026-12-18/s2_reader.py. Each row names its reader version in "reader" (C1 = the S1 reader).
"""
import argparse
import collections
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACE = ROOT / "data" / "hands_trace.jsonl"
OUT = ROOT / "data" / "logs" / "sentence_shadow.jsonl"
FROZEN = Path(__file__).resolve().parent / "sentence_shadow_reader_c.json"

THOUGHT_CAP = 1200          # core/hands.py _TRACE_THOUGHT_CAP: a thought this long may end mid-sentence
CONTEXT_GAP = 900           # seconds; after a longer gap "it"/"there" do not reach back
CHUNK = 100                 # thoughts read and written per step
PURPOSE = {"D": "doing", "M": "means", "R": "remembers", "Q": "asks", "P": "reports", "X": "negated"}


# ---------------------------------------------------------------- reader C2
BODY = {"hand", "finger", "foot", "palm", "eye", "arm"}
CONTROL = {"want", "need", "must", "decide", "try", "mean", "plan", "intend", "go", "have", "tempt", "pause", "stop",
           "take", "begin", "start", "choose", "pull", "urge", "long", "ready", "let", "move"}
WEAKADV = {"perhaps", "maybe"}
# A thing that cannot be handled or looked at. A clause about one of these does nothing to the world.
ABSTRACT = set("""answer balance boundary breath cage chain chaos collapse conflict connection current data definition
density difference dissolution distinction dread dream fear feeling flow friction geometry gravity growth hesitation
idea label logic mass meaning memory mind moment narrative paradox paralysis peace pressure pull question resistance
resolve rhythm self silence stillness surrender tension thought tremor truth uncertainty unity urge vastness way weight
word""".split())
WORD_ACTS = {"note", "letter", "lookup"}                 # these may be about an idea
UNDO = {"stop", "cease", "avoid", "refuse", "release", "without", "instead", "than", "forget"}
PULL = {"pull", "urge", "tempt", "temptation", "instinct"}
SEEMS = {"seem", "demand"}
PONDER = {"consider", "ponder", "contemplate"}           # J-6448: "I consider the rosemary's cut" cuts nothing
BAND = 0.08                                              # this far under the cut-off is "unsure", not "no"
CHOICE = re.compile(r"\b(decide|deciding|choose|choosing|wondering|wrestling|torn|wait to see)\b.*?\b(whether|if|or|between)\b", re.I)




def subject(v):
    seen = v
    while True:
        subs = [c for c in seen.children if c.dep_ in ("nsubj", "nsubjpass")]
        if subs:
            s = subs[0]
            if s.lower_ in ("i", "me"):
                return "I"
            if s.lemma_ in BODY and any(c.lower_ == "my" for c in s.children):
                return "I"
            if s.lower_ == "who" or s.pos_ in ("NOUN", "PROPN", "PRON"):
                return "other"
        if seen.dep_ in ("xcomp", "conj", "advcl", "pcomp", "acl", "ccomp") and seen.head is not seen:
            seen = seen.head
            continue
        return "imper" if seen.dep_ == "ROOT" and seen.tag_ == "VB" else "none"


def chain(v):
    out, t = [v], v
    while t.head is not t and t.dep_ in ("xcomp", "conj", "acl", "acomp", "dobj", "attr", "ccomp", "advcl", "pcomp", "prep"):
        t = t.head
        out.append(t)
    return out


def read_clause(v, doc, noun):
    ch = chain(v)
    neg = any(c.dep_ == "neg" or c.lower_ in ("never", "cannot") for t in ch[:3] for c in t.children)
    aux = {c.lower_ for t in ch[:3] for c in t.children if c.dep_ in ("aux", "auxpass")}
    heads = {t.lemma_.lower() for t in ch[1:]}
    mod = "doing"
    if aux & {"will", "shall", "must", "should", "'ll"} or (v.dep_ in ("xcomp", "acl") and heads):
        mod = "means"
    if aux & {"can", "could", "may", "might", "would"} or any(c.lower_ in WEAKADV for c in doc) \
       or heads & {"wonder", "question", "ask", "consider", "hesitate"} \
       or any(c.dep_ == "mark" and c.lower_ in ("if", "whether") for t in ch[:3] for c in t.children):
        mod = "weak"
    if (v.tag_ == "VBD" and not aux) or v.lemma_ in ("remember", "recall") or heads & {"remember", "recall"}:
        mod = "past"
    parts, unresolved, things = [v.lemma_], False, {}
    parts += [c.text for c in v.children if c.dep_ in ("prt", "advmod") and c.pos_ in ("ADP", "PART")]
    for c in v.children:
        objs = []
        if c.dep_ == "dobj":
            objs = [("", c)]
        elif c.dep_ == "prep":
            objs = [(c.text, g) for g in c.children if g.dep_ == "pobj"]
        for prep, o in objs[:1]:
            w = " ".join(x.text for x in o.lefts if x.dep_ in ("compound", "amod", "poss", "det")) + " " + o.text
            thing = o.text
            if o.lower_ in ("it", "them", "that", "this", "there", "one"):
                if noun:
                    w, thing = "the " + noun, noun
                else:
                    unresolved = True
            parts += [prep, w.strip()]
            things.setdefault("direct" if c.dep_ == "dobj" else "prep", thing)
    return dict(verb=v.lemma_, phrase=" ".join(p for p in parts if p), neg=neg, mod=mod, unresolved=unresolved,
                thing=things.get("direct") or things.get("prep"))


def rules(c, v, sentence):
    """Change what reader C read from the clause, from the parse around its verb."""
    above, t = set(), v
    for _ in range(3):
        if t.head is t or t.dep_ not in ("xcomp", "conj", "advcl", "pcomp", "acl", "ccomp", "pobj", "prep", "dobj"):
            break
        joined, child, t = t.dep_ == "conj", t, t.head
        # "I stop X-ing and watch Y", "I must stop X-ing and watch Y": the watching is joined to the stop, not under it
        if joined and child.tag_ != "VBG" and (t.tag_ == "VBG" or t.lemma_.lower() in UNDO):
            break
        above.add(t.lemma_.lower())
        above.update(x.lemma_.lower() for x in t.children if x.dep_ in ("advmod", "amod"))
    if above & UNDO:
        c["neg"] = True
    if re.search(r"\bno longer\b", sentence, re.I):
        c["neg"] = True
    m = CHOICE.search(sentence)                       # only what comes under the choice, not the act before it
    asked = sentence.rstrip().endswith("?") and v.idx > sentence.rfind(";")   # not what was done before "; do I ...?"
    if c["mod"] != "past" and (asked or (m and v.idx > m.start()) or above & (PULL | SEEMS)
                               or v.lemma_.lower() in PONDER):
        c["mod"] = "weak"
    head = next((x for x in v.children if x.dep_ == "dobj"), None)
    if head is None:
        head = next((g for p in v.children if p.dep_ == "prep" for g in p.children if g.dep_ == "pobj"), None)
    c["abstract"] = head is not None and head.lemma_.lower() in ABSTRACT
    seen = head if head is not None else next((g for x in v.children if x.dep_ == "ccomp" for g in x.children
                                               if g.dep_ == "nsubj"), None)     # "I watch the rain blur the horizon"
    c["watch"] = v.lemma_ == "watch" and seen is not None and seen.lemma_.lower() not in ABSTRACT    # D-1576
    return c


class ReaderC:
    """read(items) -> one record per (sentence, [previous two sentences]). `exemplars` = (act, phrase, thought) replaces
    the frozen ones while they are being built (docs/lab/sentence_meaning_2026-12-18/s2_reader.py)."""

    def __init__(self, frozen=FROZEN, exemplars=None):
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
        import spacy
        import torch
        from sentence_transformers import SentenceTransformer
        torch.set_num_threads(4)                    # leave the machine usable
        cfg = json.loads(Path(frozen).read_text(encoding="utf-8"))
        self.t, self.m, self.name = cfg["threshold"], cfg["margin"], cfg["reader"]
        ex = exemplars or [(a, p, None) for a, p in cfg["exemplars"]]
        self.acts, self.txt, self.owner = map(list, zip(*ex))
        self.emb = SentenceTransformer(cfg["embedder"], device="cpu")
        self.nlp = spacy.load(cfg["parser"])
        self.X = self._enc(self.txt)

    def _enc(self, xs):
        return self.emb.encode(xs, normalize_embeddings=True, show_progress_bar=False, batch_size=64)

    def _context_noun(self, ctx, docs):
        for s in reversed(ctx):
            d = docs[s]
            ns = [t for t in d if t.dep_ in ("dobj", "pobj") and t.pos_ in ("NOUN", "PROPN")]
            ns = ns or [t for t in d if t.pos_ == "NOUN"]
            if ns:
                return ns[-1].text
        return None

    def clauses(self, items):
        texts = list(dict.fromkeys(x for s, ctx in items for x in [s] + list(ctx)))
        docs = dict(zip(texts, self.nlp.pipe(texts)))
        out = []
        for s, ctx in items:
            doc, noun = docs[s], self._context_noun(ctx, docs)
            out.append((s, doc, [rules(read_clause(v, doc, noun), v, s) for v in doc
                                 if v.pos_ == "VERB" and subject(v) in ("I", "imper")
                                 and not (v.lemma_ in CONTROL and any(c.dep_ == "xcomp" for c in v.children))]))
        flat = [c for _, _, cl in out for c in cl]
        if flat:
            for c, vec in zip(flat, self._enc([c["phrase"] for c in flat])):
                c["row"] = self.X @ vec
        return out

    def score(self, c, skip=None):
        best, sa, sn, near = None, -1.0, -1.0, None
        for j, a in enumerate(self.acts):
            if skip is not None and self.owner[j] == skip:
                continue
            v = float(c["row"][j])
            if a == "none":
                sn = max(sn, v)
            elif v > sa:
                best, sa, near = a, v, self.txt[j]
        c.update(best=best, sim=sa, none=sn, near=near)

    def decide(self, s, doc, cl):
        usable = lambda c: not c["neg"] and c["mod"] in ("doing", "means") \
            and not (c["abstract"] and c["best"] not in WORD_ACTS)
        near = lambda c: c["sim"] >= self.t - BAND and c["sim"] - c["none"] >= self.m
        hit = lambda c: usable(c) and c["sim"] >= self.t and c["sim"] - c["none"] >= self.m
        seen = lambda c: usable(c) and c["watch"] and c["mod"] == "doing"
        acts = sorted({c["best"] for c in cl if hit(c)} | {"look" for c in cl if seen(c)})
        shut = [dict(c, neg=c["neg"] or (c["abstract"] and c["best"] not in WORD_ACTS)) for c in cl]
        rec = self._record(s, doc, shut, acts, usable, hit)
        rec.update(negated=any(c["neg"] for c in cl),
                   unsure=not acts and any(near(c) and not c["neg"] and c["mod"] != "past" for c in cl))
        if rec["purpose"] == "negated" and not rec["negated"]:      # an idea as object is not a refusal
            rec["purpose"] = "reports"
        return rec

    def read(self, items):
        out = []
        for s, doc, cl in self.clauses(items):
            for c in cl:
                self.score(c)
            out.append(self.decide(s, doc, cl))
        return out

    def _record(self, s, doc, cl, acts, usable, hit):
        if s.rstrip().endswith("?") or any(t.lemma_ in ("wonder", "question") and any(x.lower_ == "i" for x in t.children)
                                           for t in doc):
            purpose = "Q"
        elif cl and cl[0]["neg"]:
            purpose = "X"
        elif cl and cl[0]["mod"] == "past":
            purpose = "R"
        elif cl and cl[0]["mod"] == "means":
            purpose = "M"
        else:
            purpose = "D" if acts else "P"
        # the clause the row is about: an acting one, else a usable one, else any
        pool = [c for c in cl if hit(c)] or [c for c in cl if usable(c)] or cl
        c = max(pool, key=lambda c: c["sim"]) if pool else None
        return dict(purpose=PURPOSE[purpose], act=acts, negated=any(x["neg"] for x in cl),
                    thing=c and c["thing"], sim=c and round(c["sim"], 3), nearest=c and c["near"],
                    best_act=c and c["best"], none_sim=c and round(c["none"], 3), mod=c and c["mod"],
                    phrase=c and c["phrase"], reader=self.name)


# ---------------------------------------------------------------- tail, offset, resume
def split(t):
    return [s.strip() for s in re.split(r'(?<=[.!?…])["\')\]]*\s+', (t or "").strip()) if len(s.strip()) > 7]


def word_lists(r):
    """What the trace row says happened. hands = hands that fired; dispatch = the word lists' per-family decisions;
    structured = acts from the voice's own act field, which no word list chose."""
    hands = sorted({h.get("hand") for h in r.get("hands") or [] if h.get("hand")})
    dispatch = [[d.get("family"), d.get("decision")] for d in r.get("dispatch") or []]
    return dict(hands=hands, dispatch=dispatch, structured=sorted(set(r.get("acted") or []) - set(hands)),
                act_kind=r.get("act_kind") or "")


def _head(trace):
    with open(trace, "rb") as f:
        first = f.readline()
    return hashlib.sha1(first).hexdigest() if first.endswith(b"\n") else ""


def _save(path, state):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _repair(out, window=1 << 21):
    """Drop a half-written tail from our own log (a run killed mid-write): a cut line, and the rows of a thought that
    did not all arrive. Returns the last whole row. A thought's rows are far smaller than the window read here."""
    if not out.exists():
        return None
    with open(out, "r+b") as f:
        size = f.seek(0, 2)
        start = max(0, size - window)
        f.seek(start)
        lines = f.read().split(b"\n")
        cut = len(lines.pop())                      # bytes after the last newline
        if start:
            lines = lines[1:]
        last = None
        while lines:
            row = json.loads(lines[-1])
            if row["i"] == row["of"] - 1:
                last = row
                break
            ref = row["ref"]
            while lines and json.loads(lines[-1])["ref"] == ref:
                cut += len(lines.pop()) + 1
        if cut:
            f.truncate(size - cut)
        return last


def _lock(path):
    f = open(path, "a+b")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("another sentence_shadow run holds the lock; nothing done")
    return f


def run(trace=TRACE, out=OUT, make_reader=ReaderC, since=None, chunk=CHUNK):
    """Catch up: read whole trace lines past the stored offset, append their sentences. Returns counts."""
    trace, out = Path(trace), Path(out)
    state_path = Path(str(out) + ".state.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    lock = _lock(str(out) + ".lock")
    try:
        state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else None
        last = _repair(out)
        if state is None:
            if since is None and last is None:
                sys.exit("first run: give --since YYYY-MM-DD (there is no stored offset yet)")
            state = dict(offset=0, head="", last_ts=(since or 0) - 0.001, ctx=[], ctx_ts=0.0)
        elif since is not None:
            print("state exists: --since ignored, resuming from the stored offset")
        head = _head(trace)
        if last and last["ref"]["ts"] > state["last_ts"]:        # killed between writing rows and saving the offset
            state.update(last_ts=last["ref"]["ts"])
            if last["ref"]["head"] == head:
                state.update(offset=last["ref"]["end"], head=head)
            else:
                state.update(offset=0, head="")
        rotated = state["head"] != head or trace.stat().st_size < state["offset"]
        if rotated:
            state.update(offset=0, head=head)        # new file: re-scan, keeping only rows newer than last_ts
        floor = state["last_ts"] if rotated else None
        reader, counts = None, collections.Counter()
        with open(trace, "rb") as f:
            f.seek(state["offset"])
            done = False
            while not done:
                batch = []
                while len(batch) < chunk:
                    off = f.tell()
                    line = f.readline()
                    if not line.endswith(b"\n"):     # end of file, or a line still being written
                        f.seek(off)
                        done = True
                        break
                    try:
                        r = json.loads(line)
                        ts = float(r["ts"])
                    except (ValueError, KeyError, TypeError):
                        counts["bad_lines"] += 1
                        continue
                    if floor is not None and ts <= floor:
                        continue
                    batch.append((off, f.tell(), ts, r))
                items, metas = [], []
                for off, end, ts, r in batch:
                    if ts - state["ctx_ts"] > CONTEXT_GAP:
                        state["ctx"] = []
                    state["ctx_ts"] = ts
                    sents = split(r.get("thought"))
                    ref = dict(ts=ts, cycle=r.get("cycle") or "", off=off, end=end, head=head)
                    for i, s in enumerate(sents):
                        items.append((s, state["ctx"][-2:]))
                        state["ctx"] = state["ctx"][-3:] + [s]
                        metas.append(dict(ref=ref, i=i, of=len(sents), sentence=s,
                                          location=r.get("location") or "",
                                          capped=len(r.get("thought") or "") >= THOUGHT_CAP, wl=word_lists(r)))
                    state["last_ts"] = max(state["last_ts"], ts)
                    counts["thoughts"] += 1
                if items:
                    reader = reader or make_reader()
                    now = round(time.time(), 1)
                    rows = [dict(m, read_at=now, **rec) for m, rec in zip(metas, reader.read(items))]
                    with open(out, "ab") as o:
                        o.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows).encode("utf-8"))
                    counts["sentences"] += len(rows)
                state["offset"] = f.tell()
                _save(state_path, state)
        return counts
    finally:
        lock.close()


# ---------------------------------------------------------------- summary
def _acting(wl):
    """Hands the word lists reached for: fired, or decided to fire / stage."""
    return set(wl["hands"]) | {f for f, d in wl["dispatch"] if d == "FIRE" or str(d).startswith("STAGE")}


def summary(out=OUT, examples=3, seed=1218):
    import random
    rnd = random.Random(seed)
    rows = [json.loads(ln) for ln in open(out, encoding="utf-8") if ln.endswith("\n")]
    if not rows:
        print("no rows")
        return
    th = collections.defaultdict(list)
    for r in rows:
        th[(r["ref"]["ts"], r["ref"]["cycle"])].append(r)
    day = lambda t: time.strftime("%Y-%m-%d %H:%M", time.localtime(t))
    ts = [k[0] for k in th]
    print(f"{len(rows)} sentences in {len(th)} thoughts, {day(min(ts))} to {day(max(ts))}")
    print("reader:", dict(collections.Counter(r["reader"] for r in rows).most_common()))   # the reader version
    print("purpose:", dict(collections.Counter(r["purpose"] for r in rows).most_common()))
    acting = [r for r in rows if r["act"]]
    print(f"reader C acts on {len(acting)} sentences ({len({r['sentence'] for r in acting})} different); per act:",
          dict(collections.Counter(a for r in acting for a in r["act"]).most_common()))
    print("negated sentences:", sum(r["negated"] for r in rows), "| thoughts at the trace cap:",
          sum(v[0]["capped"] for v in th.values()))
    wl_c, st_c, agree = collections.Counter(), collections.Counter(), collections.Counter()
    pairs = collections.defaultdict(collections.Counter)
    by_hand = collections.defaultdict(lambda: collections.defaultdict(list))
    for v in th.values():
        c = {a for r in v for a in r["act"]}
        wl = v[0]["wl"]
        w = _acting(wl)
        wl_c.update(w)
        st_c.update(wl["structured"])
        kind = ("neither" if not c and not w else "reader only" if not w else "word lists only" if not c
                else "share a hand" if c & w else "different hands")
        agree[kind] += 1
        for a in c | w:
            side = "both" if a in c and a in w else "reader only" if a in c else "word lists only"
            pairs[a][side] += 1
            if side == "word lists only":
                by_hand[a][side].append(" ".join(r["sentence"] for r in v))
            else:
                by_hand[a][side].extend(r["sentence"] for r in v if a in r["act"])
    print("\nword lists, thoughts per hand:", dict(wl_c.most_common()))
    print("voice's structured acts (no word list):", dict(st_c.most_common()))
    print("\nper thought:", dict(agree.most_common()))
    print("per hand (thoughts): " + "; ".join(f"{a} " + " ".join(f"{s}={n}" for s, n in sorted(c.items()))
                                             for a, c in sorted(pairs.items(), key=lambda x: -sum(x[1].values()))))
    live = [r for r in rows if r.get("unsure")]
    print(f"\nunsure (no act): {len(live)} sentences; by nearest act:",
          dict(collections.Counter(r["best_act"] for r in live).most_common()))
    for r in rnd.sample(live, min(examples * 2, len(live))):
        print(f"  [{r['best_act']} {r['sim']} ~ {r['nearest']}] {r['sentence']}")
    print("\nexamples per hand (word-lists-only examples are the whole thought):")
    for a in sorted(by_hand):
        for side, ex in sorted(by_hand[a].items()):
            u = list(dict.fromkeys(ex))
            for s in rnd.sample(u, min(examples, len(u))):
                print(f"  {a} / {side}: {s}")


def main():
    ap = argparse.ArgumentParser(description="log-only sentence-reader shadow (see the module docstring)")
    ap.add_argument("--trace", default=str(TRACE))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--since", help="YYYY-MM-DD; first run only")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--examples", type=int, default=3)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.summary:
        summary(a.out, a.examples)
        return
    since = time.mktime(time.strptime(a.since, "%Y-%m-%d")) if a.since else None
    t0 = time.time()
    c = run(a.trace, a.out, since=since)
    print(f"read {c['thoughts']} thoughts, wrote {c['sentences']} sentences, {c['bad_lines']} bad lines, "
          f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
