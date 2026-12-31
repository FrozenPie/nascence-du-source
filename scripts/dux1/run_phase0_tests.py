"""Run every Phase 0 test. One PASS/FAIL line per test; exit code 1 if any fails.

  python scripts/dux1/run_phase0_tests.py

Reads the live sources read-only and the lab volumes in docs/lab/dux1_phase0/volumes; writes only to a temp
folder, which it removes. If the lab volumes do not exist yet it runs the build first.
"""
import os
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tests"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    import common
    if not os.path.exists(os.path.join(common.LAB, "manifest.json")):
        print("lab volumes missing: running build_phase0.py first", flush=True)
        if subprocess.call([sys.executable, os.path.join(HERE, "build_phase0.py")]) != 0:
            print("FAIL  build_phase0")
            return 1
    t = common.T()
    t0 = time.time()
    for name in ("test_roundtrip", "test_damage", "test_meaning_leak", "test_evolution_rebuild_undo",
                 "test_phase0b", "test_oldname", "test_fixes", "test_d1130", "test_carriers", "test_native_sightings", "test_batch2"):
        try:
            __import__(name).run(t)
        except Exception:
            t.ok(name + ".crashed", False, traceback.format_exc().strip().splitlines()[-1])
            traceback.print_exc()
    common.cleanup()
    failed = [r for r in t.results if not r[1]]
    print("%d tests, %d passed, %d failed, %.1f s" % (len(t.results), len(t.results) - len(failed), len(failed),
                                                      time.time() - t0))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
