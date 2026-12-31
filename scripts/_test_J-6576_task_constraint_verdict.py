"""J-6576: the log-only second verdict. No model, temp paths only.
Run: python scripts/_test_J-6576_task_constraint_verdict.py
"""
import inspect
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import task_constraints as tc, task_constraint_verdict as tv  # noqa: E402
sys.path.insert(0, str(ROOT / "scripts"))
import model_eval as me  # noqa: E402

fails = 0


def check(cond, msg):
    global fails
    print(("PASS " if cond else "FAIL ") + msg)
    fails += 0 if cond else 1


CASES = [("The answer is 64.", 64), ("64, after 2 steps.", 64), ("sixty-four is where I land", 64), ("I get 128.", 64),
         ("23 - 7 is sixteen, times 4 gives 1,064", 64), ("one breath, then the answer: seven", 7),
         ("nothing numeric here, one breath", 64), ("", 64), ("It comes to 19.0", 19)]
for text, want in CASES:
    check(tv.last_number(text, want) == me._final_number(text, want),
          f"same as model_eval for {text!r}: {tv.last_number(text, want)} / {me._final_number(text, want)}")

with tempfile.TemporaryDirectory(prefix="J-6576_") as tmp:
    tv._LOG = Path(tmp) / "verdict.jsonl"
    tv.ON = True
    c = tc.extract("compute (23 - 7) * 4")
    reply = "The sum is 64. Or rather, twice that: 128."
    met = tc.check(c, reply)[0]
    v = {"satisfied_first": met, "satisfied_final": met, "retried": False}
    before = (dict(c), dict(v))
    tv.attempt_strict_verdict("c1", c, v, reply, "compute (23 - 7) * 4")
    tv.attempt_strict_verdict("c2", tc.extract("write at least 300 words"), v, reply, "x")   # not arithmetic
    rows = [json.loads(x) for x in tv._LOG.read_text(encoding="utf-8").splitlines()]
    check(len(rows) == 1, f"one row, arithmetic only ({len(rows)})")
    r = rows[0]
    check(r["met_final"] is True and r["strict_ok"] is False and r["last_number"] == 128.0, f"met on a wrong number: {r}")
    check("reply" not in r and r["cycle_id"] == "c1" and r["expected"] == 64.0, "fields, no text kept")
    check((c, v) == before, "constraint and verdict untouched")
    tv.attempt_strict_verdict("c3", {"kind": "arithmetic"}, v, reply, "x")      # broken input never raises
    tv.ON = False
    tv.attempt_strict_verdict("c4", c, v, reply, "x")
    check(len(tv._LOG.read_text(encoding="utf-8").splitlines()) == 1, "kill switch and fail-open write nothing")

orch = (ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8")
check(orch.count("attempt_strict_verdict(") == 1, "called once from the orchestrator")
readers = [p.relative_to(ROOT).as_posix() for d in ("core", "nodes") for p in (ROOT / d).rglob("*.py")
           if "task_constraint_verdict_log" in p.read_text(encoding="utf-8", errors="ignore")]
check(readers == ["core/task_constraint_verdict.py"], f"firewalled: only the writer names the log ({readers})")

print(f"\n{'ALL PASS' if not fails else str(fails) + ' FAIL'}")
sys.exit(1 if fails else 0)
