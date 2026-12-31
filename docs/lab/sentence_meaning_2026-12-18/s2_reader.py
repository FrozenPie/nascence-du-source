"""Builds reader C2's exemplars and cut-offs from the DEV halves only (S1 dev + S2 dev); the parse rules live in
scripts/sentence_shadow.py. `dev` prints dev errors, `freeze` writes the frozen json, `check` compares it with the
held-out predictions scored once (s2_pred_*_held.jsonl, old reader = C1 at commit 850f5b35). nascence_parse venv."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import sentence_shadow as ss  # noqa: E402
from common import load as load_s1  # noqa: E402

# Hand-written example phrases, in the shape the parser hands over (verb + particle + object). Named as core/actions.py
# names the hands. Written from the dev halves and the hands' own verbs.
PROTO = {
    "look": ["watch the bird", "watch the cat", "look at the sea", "look at the purse", "observe the cat closely",
             "watch the herbs", "watch the soil", "watch the steam", "see the bird", "see the garden", "look at the dew",
             "kneel by the herbs", "kneel by the sodden bed", "watch the tide"],
    "move": ["walk down to the shore", "go back to the study", "leave the room and go outside", "walk to the gate",
             "walk to the woodpile", "move to the woodpile", "climb up to the wood", "go down to the rock-pools",
             "step from the shingle onto the wood", "walk up the path to the cottage", "step into the garden"],
    "book": ["open the book", "take a book down from the shelf", "close the book", "read the book on the desk",
             "turn to the open page"],
    "door": ["push the door open", "close the window"],
    "fire": ["light the fire", "put a log on the fire", "feed the fire", "tend the fire", "check the fire",
             "light the grate", "strike the flint"],
    "lamp": ["light the lamp", "fill the lamp with oil"],
    "tea": ["put the kettle on", "pour a cup of tea"],
    "note": ["write it down in my journal", "leave a note", "write in the journal", "set this down in my journal",
             "write a sentence", "write down the bird's song"],
    "letter": ["write a letter", "read that letter"],
    "lookup": ["look up the word", "search the library for an answer", "ask the librarian"],
    "trap": ["check the trap bait", "set the trap", "build a trap"],
    "tool": ["pick up the tin", "fetch the tool", "pick up the trowel"],
    "candles": ["reach for the match tin", "fetch the candles"],
    "collect": ["check the crate", "open the box at the gate"],
    # J-6448: "tend the herbs" was here and made every tending or standing among the herbs a cut (8 of 25 live acts).
    "harvest": ["cut the herbs", "cut the rosemary", "trim the rosemary", "harvest the rosemary", "cut a sprig",
                "cut the rosemary tip", "gather the rosemary", "pick the herbs", "snip the thyme", "harvest the herbs"],
    "water": ["water the plants", "water the raised bed", "water the bed"],
    "water_fill": ["fetch water from the well", "fetch water", "fill the bucket", "refill the barrel"],
    "weed": ["pull the weeds", "pull a seedling", "pull away the seedlings", "prune the dead wood"],
    "sow": ["plant the seeds", "plant now", "sow a seed"],
    "cat": ["stroke the cat"], "sketch": ["sketch the bird"],
    "gather": ["gather driftwood", "gather kindling", "find twigs and bark", "bundle salt-wood",
               "pick up a piece of driftwood"],
    "beachcomb": ["walk the tideline", "search the wrack"],
    "clean": ["sweep the floor"],
    "none": ["feel a weight", "feel the pull", "consider the question", "wonder what it means", "hold the tension",
             "remember the dream", "weigh the idea in my mind", "listen to the wind", "sit here quietly",
             "I am at peace", "stand at the shore", "stand at the threshold", "hold the driftwood", "breathe the air",
             "read about snails", "weigh the herbs against the sea", "trace the logic", "trust the soil",
             "yield to the current", "stop fighting the tide", "find the answer", "see the answer",
             # J-6448: being with the herbs is not cutting them
             "tend the herbs", "tend the rosemary", "tend these herbs", "stand among the herbs",
             "stand among the rosemary"],          # "I consider the rosemary's cut": verb rule PONDER, sentence_shadow.py
}

# ---------------------------------------------------------------- data
def data(half):
    """(source, id, thought, sentence, context, gold acts, doubtful)"""
    s1 = [("S1", r["id"], r["ts"], r["text"], r["context"][-2:], r["gold"]["act"], r["gold"]["doubt"])
          for r in load_s1() if r["split"] == half]
    split = json.loads((HERE / "s2_split.json").read_text(encoding="utf-8"))
    lab = {}
    for line in open(HERE / f"s2_labels_{half}.txt", encoding="utf-8"):
        if line[:1].isdigit():
            p = line.split()
            lab[int(p[0])] = ([] if p[2] == "-" or "n" in p[4:] else p[2].split("|"), "?" in p[4:])
    s2 = []
    for line in open(HERE / "s2_candidates.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if split[str(r["id"])] == half:
            s2.append(("S2", r["id"], r["ts"], r["sentence"], r["context"][-2:], *lab[r["id"]]))
    return s1, s2


def outcome(gold, got):
    if gold:
        return "missed" if not got else "right" if set(got) & set(gold) else "wrong"
    return "false" if got else "quiet"


def build():
    """C2 with dev exemplars, cut-offs tuned on dev with each thought's own phrases left out."""
    s1, s2 = data("dev")
    rows = s1 + s2
    proto = [(a, p, -1) for a, ps in PROTO.items() for p in ps]
    rd = ss.ReaderC(exemplars=proto)
    parsed = rd.clauses([(r[3], r[4]) for r in rows])
    extra = []
    for r, (_, _, cl) in zip(rows, parsed):
        use = [c for c in cl if not c["neg"] and c["mod"] in ("doing", "means")]
        if not r[5]:
            extra += [("none", c["phrase"], r[2]) for c in use]
        elif len(r[5]) == 1 and len(use) == 1:
            extra.append((r[5][0], use[0]["phrase"], r[2]))
    known = {p for a, ps in PROTO.items() for p in ps}
    extra = [e for e in extra if e[1] not in known and (e[0] == "none" or " " in e[1])]   # a bare verb says too little
    rd = ss.ReaderC(exemplars=proto + extra)
    parsed = rd.clauses([(r[3], r[4]) for r in rows])
    for r, (_, _, cl) in zip(rows, parsed):
        for c in cl:
            rd.score(c, skip=r[2])
    best = None
    for t in np.arange(0.45, 0.96, 0.025):
        for m in np.arange(-0.15, 0.26, 0.025):
            rd.t, rd.m = float(t), float(m)
            n = {"right": 0, "wrong": 0, "missed": 0, "false": 0, "quiet": 0}
            for r, p in zip(rows, parsed):
                n[outcome(r[5], rd.decide(*p)["act"])] += 1
            key = (n["right"] - 1.5 * n["false"] - n["wrong"], -n["false"])   # a false act changes his world
            if best is None or key > best[0]:
                best = (key, float(t), float(m), n)
    _, rd.t, rd.m, n = best
    return rd, rows, parsed, n


def main(half):
    rd, rows, parsed, n = build()
    print(f"C2 threshold {rd.t:.3f} margin {rd.m:.3f} exemplars {len(rd.txt)} | dev (own thought left out): {n}")
    if half == "dev":
        for r, p in zip(rows, parsed):
            rec = rd.decide(*p)
            o = outcome(r[5], rec["act"])
            if o in ("false", "wrong", "missed"):
                cl = [(c["phrase"], c["mod"][0], int(c["neg"]), int(c["abstract"]), c["best"], round(c["sim"], 2))
                      for c in p[2]]
                print(o, r[0], r[1], r[5], rec["act"], r[3][:70], "|", cl[:3])
    if half == "freeze":
        cfg = json.loads(ss.FROZEN.read_text(encoding="utf-8"))
        cfg.update({"reader": "C2", "threshold": rd.t, "margin": rd.m, "from":
                    "docs/lab/sentence_meaning_2026-12-18/s2_reader.py",
                    "exemplars": [[a, p] for a, p in zip(rd.acts, rd.txt)]})
        ss.FROZEN.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if half == "check":                        # the frozen reader must repeat the scored held-out predictions
        frozen = ss.ReaderC()
        for src, rows in zip(("S1", "S2"), data("held")):
            was = [json.loads(x)["new"] for x in open(HERE / f"s2_pred_{src}_held.jsonl", encoding="utf-8")]
            now = [x["act"] for x in frozen.read([(r[3], r[4]) for r in rows])]
            print(src, "held:", len(now), "rows,", sum(a != b for a, b in zip(was, now)), "differ")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
