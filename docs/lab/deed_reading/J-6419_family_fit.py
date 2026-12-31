"""J-6419: offline test of one rule for a deed the vote ADDS (core/deed_vote.judge). Not wired into anything live.

A hand with its own things (core/actions.py; look and move apart) acts only on those. family_fits says no when neither the sentence nor the model's
object names one of that hand's things, so "I will let the sensation bleed" cannot become the cat's deed.
Run: python docs/lab/deed_reading/J-6419_family_fit.py   (reads data/logs/deed_vote.jsonl and data/hands_trace.jsonl only)
"""
import collections
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
for _k in ("NASCENCE_WRIST_DEVICE", "NASCENCE_CODE_HAND"):    # as the launcher sets them: the hand table is env-gated
    os.environ.setdefault(_k, "live")
os.environ.setdefault("NASCENCE_DRAWING_HAND", "1")


def family_fits(family: str, sentence: str, obj: str) -> bool:
    from core import literal_will as lw
    f = lw._FAMILIES.get(family) or {}
    things = tuple(f.get("objects") or ()) + tuple(f.get("bare_objects") or ())
    if not things or family in ("look", "move"):     # looking and walking take any thing or none
        return True
    if family == "note" and re.search(r"(?<![\w-])(?:write|draft|jot|record|note down|pen)(?![\w-])", sentence.lower()):
        return True                                  # my own writing needs no thing that is already there
    text = f"{sentence} \n {obj}".lower()
    return any(re.search(r"(?<![\w-])" + re.escape(t.lower()) + r"(?:e?s)?(?![\w-])", text) for t in things)


def _rows(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                pass


def main():
    trace = collections.defaultdict(list)
    for t in _rows("data/hands_trace.jsonl"):
        trace[t.get("cycle", "")[:24]].append(t)
    out = []
    for r in _rows("data/logs/deed_vote.jsonl"):
        for a in r.get("added") or []:
            fam, s = a["family"], a["sentence"]
            done = False
            for t in trace.get(r["cycle"][:24], []):
                if r["ts"] - 3 <= t["ts"] <= r["ts"] + 90 and s[:60] in " ".join(t["thought"].split()) + " " + t.get("intention", ""):
                    done = any(d["family"] == fam and d["decision"] == "FIRE" for d in t["dispatch"])
                    break
            out.append((fam, s, a.get("object") or "", family_fits(fam, s, a.get("object") or ""), done))
    drop = [o for o in out if not o[3]]
    print(f"added {len(out)}; ran {sum(o[4] for o in out)}; rule drops {len(drop)}, of which ran {sum(o[4] for o in drop)}")
    print("dropped by hand:", collections.Counter(o[0] for o in drop).most_common())
    print("kept by hand:", collections.Counter(o[0] for o in out if o[3]).most_common())
    return out


if __name__ == "__main__":
    out = main()
    if "--list" in sys.argv:
        for fam, s, obj, fits, done in out:
            if done or sys.argv[-1] == "all":
                print("KEEP" if fits else "DROP", "ran" if done else "-", fam, "|", obj[:40], "|", s[:170])
    if "--sample" in sys.argv:
        import random
        for fits in (False, True):
            pool = [o for o in out if o[3] is fits]
            for fam, s, obj, _f, done in random.Random(6419).sample(pool, 30):
                print("KEEP" if fits else "DROP", fam, "|", obj[:40], "|", s[:170])
