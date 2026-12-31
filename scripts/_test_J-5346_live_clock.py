"""J-5346 offline test: core/live_clock.py with temp-path store (no live data touched)."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402  core FIRST
from core import live_clock as lc, climate_engine as ce, schema  # noqa: E402
ok = True
def check(n, c):
    global ok; ok &= bool(c); print("PASS" if c else "FAIL", n)
p = Path(tempfile.mkdtemp()) / "lc.json"
now = 1_000_000.0
check("short gap ignored", lc.record_stop_on_load(now - 60, now, p) == 0.0 and lc.load_intervals(p) == [])
check("stop recorded", lc.record_stop_on_load(now - 10 * 3600, now, p) == 10 * 3600)
iv = lc.load_intervals(p)
check("one interval", iv == [(now - 36000, now)])
now2 = now + 3600
check("event before stop: age excludes stop", abs(lc.live_age(now - 12 * 3600, now2, iv) - 3 * 3600) < 1e-6)
check("event after stop: unchanged", abs(lc.live_age(now + 600, now2, iv) - 3000) < 1e-6)
check("no intervals = wall clock", ce._live_age(now - 5, now, []) == 5)
check("flag on by default", schema.DU_LIVE_CLOCK_ON is True)

# J-6144 (F-7141): a non-live process writes nothing under data/, and overlapping stops are subtracted once.
probe = lc._FILE.with_name("live_clock_j6144_probe.json")     # under data/, so the fence must refuse it
check("non-live process records nothing under data/",
      lc.record_stop_on_load(now - 3600, now, probe) == 0.0 and not probe.exists() and not probe.with_suffix(".tmp").exists())
over = Path(tempfile.mkdtemp()) / "lc.json"
over.write_text('{"down": [[100, 200], [100, 250], [100, 250], [240, 300], [400, 500]]}', encoding="utf-8")
check("overlaps merged on read", lc.load_intervals(over) == [(100.0, 300.0), (400.0, 500.0)])
check("age subtracts the union once", abs(lc.live_age(0.0, 600.0, lc.load_intervals(over)) - 300.0) < 1e-6)
lc.record_stop_on_load(450.0, 700.0, over)
check("overlaps merged on record", over.read_text(encoding="utf-8") == '{"down": [[100.0, 300.0], [400.0, 700.0]]}')
sys.exit(0 if ok else 1)
