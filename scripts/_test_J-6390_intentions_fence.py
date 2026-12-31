"""J-6390: a process that is not live Du cannot write the live intentions state or log. Prints FAILS=n."""
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                    # noqa: E402,F401  (core BEFORE lab_env)
from core import intentions as I, profile                      # noqa: E402

assert not profile.LIVE
fp = lambda: [(p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None for p in (I._F, I._LOG)]
before, FAILS = fp(), 0


def check(name, ok):
    global FAILS
    print(("  ok   " if ok else "  FAIL ") + name)
    FAILS += (not ok)


I._save({"open": [], "done": [], "dropped": [], "lapsed": []})
I._log({"event": "staged", "key": "x|y"})
I.stage("lamp", "lamp", "I will light the lamp", "busy:fire")
check("live state and log untouched", fp() == before)

tmp = Path(tempfile.mkdtemp(prefix="x_J-6390_"))
I._F, I._LOG = tmp / "i.json", tmp / "i.jsonl"
I._save(I._load())
I._log({"event": "staged"})
check("redirected paths are written", I._F.exists() and I._LOG.exists())
print(f"FAILS={FAILS}")
sys.exit(1 if FAILS else 0)
