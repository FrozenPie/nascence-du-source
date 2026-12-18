"""Runs the carrier tests (tests/test_carriers.py) the way run_phase0_tests.py runs the others. The suite file itself is not edited."""
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tests"))
import common  # noqa: E402

t = common.T()
try:
    __import__("test_carriers").run(t)
except Exception:
    t.ok("test_carriers.crashed", False, traceback.format_exc().strip().splitlines()[-1])
    traceback.print_exc()
common.cleanup()
failed = [r for r in t.results if not r[1]]
print("%d tests, %d passed, %d failed" % (len(t.results), len(t.results) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
