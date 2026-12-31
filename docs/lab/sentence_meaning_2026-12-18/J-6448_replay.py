"""J-6448: before/after replay of the sentence reader. Old = the frozen json given as argv[1] (a copy of the reader at
HEAD), read without the PONDER verb rule; new = s2_reader.build() with today's PROTO. Scores both on the held halves (gold labels) and on the J-6332 hand
labels (s3_labels_J-6332.txt; sentences replayed without their context, both readers alike). `freeze` as argv[2] also
writes the new frozen json. nascence_parse venv; CPU only; no world, no store.
    python J-6448_replay.py <old_frozen.json> [freeze]"""
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s2_reader as b  # noqa: E402
ss = b.ss


def s3():
    sec, out = 0, []
    for line in open(HERE / "s3_labels_J-6332.txt", encoding="utf-8"):
        if line.startswith("## "):
            sec += 1
            continue
        m = re.match(r"([yn]) (\d+) \[([a-z_+]+)(?: [\d.]+)?\] (.+)", line.rstrip("\n"))
        if m:
            out.append((sec, m.group(1) == "y", int(m.group(2)), m.group(3).split("+"), m.group(4)))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    old = ss.ReaderC(frozen=sys.argv[1])
    ponder, read_old = ss.PONDER, old.read

    def old_read(items):                           # the old reader had no PONDER rule
        ss.PONDER = set()
        try:
            return read_old(items)
        finally:
            ss.PONDER = ponder
    old.read = old_read
    new, _, _, n = b.build()
    print(f"old t {old.t:.3f} m {old.m:.3f} ex {len(old.txt)} | new t {new.t:.3f} m {new.m:.3f} ex {len(new.txt)} dev {n}")
    if len(sys.argv) > 2 and sys.argv[2] == "freeze":
        cfg = json.loads(ss.FROZEN.read_text(encoding="utf-8"))
        cfg.update({"reader": "C2", "threshold": new.t, "margin": new.m, "from":
                    "docs/lab/sentence_meaning_2026-12-18/s2_reader.py",
                    "exemplars": [[a, p] for a, p in zip(new.acts, new.txt)]})
        ss.FROZEN.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("frozen written:", ss.FROZEN)
    new.owner = [None] * len(new.owner)
    for src, rows in zip(("S1", "S2"), b.data("held")):
        items = [(r[3], r[4]) for r in rows]
        po, pn = old.read(items), new.read(items)
        for k, p in (("old", po), ("new", pn)):
            c = collections.Counter(b.outcome(r[5], x["act"]) for r, x in zip(rows, p))
            print(src, "held", k, {x: c[x] for x in ("right", "wrong", "missed", "false", "quiet")})
        for r, o, w in zip(rows, po, pn):
            if o["act"] != w["act"]:
                print("  CHANGED", src, r[1], "gold", r[5], "old", o["act"], "new", w["act"], "|", r[3])
    lab = s3()
    for sec in (1, 2, 3, 4):
        rows = [x for x in lab if x[0] == sec]
        if sec == 3:                               # whole thoughts: any sentence's act
            po, pn = [], []
            for x in rows:
                sents = ss.split(x[4])
                items = [(s, sents[max(0, i - 2):i]) for i, s in enumerate(sents)]
                po.append(sorted({a for p in old.read(items) for a in p["act"]}))
                pn.append(sorted({a for p in new.read(items) for a in p["act"]}))
        else:
            items = [(x[4], []) for x in rows]
            po, pn = [p["act"] for p in old.read(items)], [p["act"] for p in new.read(items)]
        for k, p in (("old", po), ("new", pn)):
            acted_y = sum(1 for x, a in zip(rows, p) if a and x[1])
            acted_n = sum(1 for x, a in zip(rows, p) if a and not x[1])
            hv_y = sum(1 for x, a in zip(rows, p) if "harvest" in a and x[1])
            hv_n = sum(1 for x, a in zip(rows, p) if "harvest" in a and not x[1])
            print(f"s3 section {sec} {k}: n {len(rows)} acts on y-rows {acted_y} on n-rows {acted_n} | harvest y {hv_y} n {hv_n}")
        for x, o, w in zip(rows, po, pn):
            if o != w:
                print("  CHANGED s3", sec, x[2], "y" if x[1] else "n", x[3], "old", o, "new", w, "|", x[4])
    hv = [x for x in lab if x[0] == 2 and "harvest" in x[3]]
    for x, (s, doc, cl) in zip(hv, new.clauses([(x[4], []) for x in hv])):
        for c in cl:
            new.score(c)
        print("  HARVEST-ROW", "y" if x[1] else "n", x[2], [(c["phrase"], c["mod"], c["best"], round(c["sim"], 2),
                                                           round(c["none"], 2)) for c in cl])


main()
