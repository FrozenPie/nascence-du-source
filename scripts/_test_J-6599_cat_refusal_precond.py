"""
J-6599 (D-1654, travis): the cat's handling-budget refusal is her state refusing, so core.procedures.refusal_kind
tags it precond, and nothing but the tag moves.

1. Each cat fragment in core.procedures._PRECOND_SAID["cat"] is still a sentence core/cat.py says (read from the
   source with ast, so a reworded sentence fails here), is graded a refusal and is tagged precond.
2. The 100-character form the shadow log keeps (the 2 rows of 110 that were unknown) tags precond.
3. J-6609 (F-7853): the sleeping-cat sentence and the indoor "slips out from under your hand" variant are precond too.
   The second one stops a dock (it was skill); "slips" anywhere else, and any other skill word, still wins.
4. Tag only: under observe_hand, on temp-path stores, a row refused by the cat sentence equals a row refused by an
   unknown sentence in every field that decides a rung; only the evidence tag and the shadow kind differ.

No lab_env, no model, temp paths only. Run: python scripts/_test_J-6599_cat_refusal_precond.py
"""
import ast
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
import core.procedures as procedures  # noqa: E402

fails = 0


def check(cond, msg):
    global fails
    print(("PASS " if cond else "FAIL ") + msg)
    fails += 0 if cond else 1


# 1. the fragments are still said by core/cat.py, and each whole sentence is a precond refusal
said = []
for n in ast.walk(ast.parse((ROOT / "core" / "cat.py").read_text(encoding="utf-8"))):
    if isinstance(n, ast.JoinedStr):
        said.append("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values))
frags = procedures._PRECOND_SAID.get("cat", ())
check(len(frags) == 5, f"5 cat fragments in the live precond table (got {len(frags)})")
for frag in frags:
    whole = [x for x in said if frag in x]
    check(len(whole) == 1, f"said once in core/cat.py: {frag[:50]!r} (got {len(whole)})")
    for x in whole:
        ans = x.replace("{}", "The cat")
        check(procedures.is_refusal(ans) and procedures.refusal_kind(ans) == "precond",
              f"refusal, kind {procedures.refusal_kind(ans)} (want precond): {ans[:60]!r}")

# 2. the rows as the shadow log holds them (answer kept to 100 characters)
SHADOW_ROW = "the cat slides out from under your hand and is away, tail lashing; she will not be handled again for"
check(procedures.refusal_kind(SHADOW_ROW) == "precond", "the logged 100-character row re-tags precond")
CAT = "The cat slides out from under your hand and is away, tail lashing; she will not be handled again for a while yet."
check(procedures.refusal_kind(CAT) == "precond", "the whole sentence tags precond")

# 3. J-6609: the sleeping sentence and the "slips" variant
SLEEP = "The cat is deep asleep and does not stir; whatever you meant for her waits."
check(procedures.refusal_kind(SLEEP) == "precond", "the sleeping-cat sentence tags precond")
SLIPS = ("The cat has had enough of your hands for one stretch \u2014 one flat look, a flick of the tail, and she slips out "
         "from under your hand and out of sight.")
check(procedures.is_refusal(SLIPS) and procedures.refusal_kind(SLIPS) == "precond", "the 'slips out' variant is precond")
check(procedures.refusal_kind(SLIPS + " The knot slips.") == "skill", "another 'slips' beside her sentence still wins")
check(procedures.refusal_kind(SLEEP + " The scythe snaps.") == "skill", "another skill word beside her sentence still wins")
check(procedures.refusal_kind("The rope slips out from under your hand.") == "skill", "'slips' in any other sentence is still skill")
check(procedures.refusal_kind("The cat slides out from under your hand and the knot slips.") == "skill", "a skill word still wins")
check({k for k, _ in procedures.REFUSAL_KINDS} == {"already", "skill", "precond"}, "no new kind in the live table")

# 4. tag only, on temp-path stores
CLOCK = "You turn the key in the back of the clock until it will not turn, set the hands by the light as best"
with tempfile.TemporaryDirectory(prefix="J-6599_") as tmp:
    t = Path(tmp)
    procedures._F, procedures._LOG, procedures._REFUSAL_KIND_SHADOW_LOG = t / "procedures.json", t / "procedures_log.jsonl", t / "shadow.jsonl"
    d = {"procedures": {}, "archive": []}
    for fam in ("j6599a", "j6599b"):
        r = procedures._new("world:" + fam, "world", "I can " + fam, "the world answered my hand")
        r.update({"successes": 2, "days_ok": ["2026-10-01", "2026-10-02"], "last_reinforced": 0.0, "last_outcome": "ok"})
        procedures._climb(r, time.time())
        d["procedures"]["world:" + fam] = r
    procedures._F.write_text(json.dumps(d), encoding="utf-8")
    pa = procedures.observe_hand("j6599a", CLOCK, "garden")
    pb = procedures.observe_hand("j6599b", CAT, "garden")
    check(pa is not None and pb is not None, "observe_hand returned both rows")
    if pa and pb:
        KEEP = ("rung", "confidence", "dock_pending", "failures", "successes", "defeaters", "docks", "last_outcome",
                "days_ok", "places", "durability")
        diff = {k: (pa.get(k), pb.get(k)) for k in KEEP if pa.get(k) != pb.get(k)}
        check(not diff, f"the precond tag moves no rung field against an unknown refusal ({diff})")
        check(pb["rung"] == "persisted" and pb.get("dock_pending", 0) == 0 and pb["failures"] == 0 and not pb["defeaters"]
              and pb["last_outcome"] == "ok", f"the cat refusal docks nothing (rung={pb['rung']})")
        check(pa["evidence"][-1]["outcome"] == "refused_unknown" and pb["evidence"][-1]["outcome"] == "refused_precond",
              f"evidence tag {pa['evidence'][-1]['outcome']} / {pb['evidence'][-1]['outcome']}")
        rows = [json.loads(x) for x in procedures._REFUSAL_KIND_SHADOW_LOG.read_text(encoding="utf-8").splitlines() if x.strip()]
        check(len(rows) == 2 and rows[0]["kind"] == "unknown" and rows[1]["kind"] == "precond"
              and rows[1]["would_dock_skill_only"] is False and rows[1]["diverges"] is False, f"shadow kinds {[r['kind'] for r in rows]}")

print(f"\n{'ALL PASS' if not fails else str(fails) + ' FAIL'}")
sys.exit(1 if fails else 0)
