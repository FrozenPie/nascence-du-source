"""J-6384 (F-7495): a process that is not live Du cannot write the live companion log or state. Prints FAILS=n."""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                    # noqa: E402,F401  (core BEFORE lab_env)
from core import companion as C, profile                       # noqa: E402

assert not profile.LIVE
live = [C._STATE_F, C._LOG_F]
fp = lambda: [(p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None for p in live]
before, FAILS = fp(), 0


def check(name, ok):
    global FAILS
    print(("  ok   " if ok else "  FAIL ") + name)
    FAILS += (not ok)


C._state.clear()
C._state.update({"present": True, "since_ts": 1.0, "last_activity_ts": 1.0, "errand": None})
C._log({"event": "leave", "narration": "x"})
C._save()
C.is_present()            # the lapse path that wrote F-7495's rows
check("live log and state untouched", fp() == before)

import tempfile                                                # noqa: E402
tmp = Path(tempfile.mkdtemp(prefix="x_J-6384_"))
C._STATE_F, C._LOG_F = tmp / "s.json", tmp / "l.jsonl"
C._log({"event": "leave"})
C._save()
check("redirected paths are written", C._LOG_F.exists() and C._STATE_F.exists())
print(f"FAILS={FAILS}")
sys.exit(1 if FAILS else 0)
