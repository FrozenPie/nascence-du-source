"""J-6281: move_attempt row. Temp paths only; replays the 12-18 07:00 hour offline."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import core  # noqa  (before lab_env)
import json, sys, tempfile
from pathlib import Path
from core import move_attempt as ma

ok = True
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); ok &= bool(cond)

tmp = Path(tempfile.mkdtemp())
ma._LOG = tmp / "move_attempts.jsonl"
# flag off: nothing written
ma.begin("route_act", "x"); ma.on_decline("shore", {"dest": "shore", "started": 100}, "same-dest"); ma.finish("route_act", "x", "shore", "ok")
check("off writes nothing", not ma._LOG.exists())
import os
os.environ[ma.ENV] = "1"
check("enabled", ma.enabled())
ma.begin("route_act", "the dry patch")
ma.on_decline("shore", {"dest": "garden", "started": 1000.4}, "first-leg")
ma.finish("route_act", "the dry patch", "shore", "")   # already written: skipped
ma.on_decline("garden", {"dest": "garden", "started": 5}, "same-dest")   # no ctx: locomotion source
ma.finish("route_act", "toward the gap", "", None)
rows = [json.loads(l) for l in ma._LOG.read_text(encoding="utf-8").splitlines()]
check("3 rows", len(rows) == 3)
check("decline row carries intention+journey", rows[0]["intention"] == "the dry patch" and rows[0]["journey_id"] == "jny-1000" and rows[0]["why"] == "first-leg" and rows[0]["target"] == ma.UNRESOLVED)
check("locomotion-only row", rows[1]["source"] == "locomotion" and rows[1]["why"] == "same-dest")
check("no-destination row", rows[2]["why"] == "no-destination" and rows[2]["target"] == ma.UNRESOLVED and rows[2]["dest_used"] == "")
# fail-open
ma._LOG = tmp / "nodir" / "x" / ("a" * 5000)
ma.finish("route_act", "q", "garden", "ok"); check("fail-open", True)
# replay
hp = Path(__file__).resolve().parent.parent / "docs" / "hour_samples" / "du_hour_2026-12-18_0700-0800.txt"
if not hp.exists():
    hp = Path("C:/Nascence/docs/hour_samples/du_hour_2026-12-18_0700-0800.txt")
rr = ma.replay(hp.read_text(encoding="utf-8", errors="replace").splitlines())
check("replay has rows", len(rr) > 10)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if out:
    out.write_text("\n".join(json.dumps(r) for r in rr), encoding="utf-8")
from collections import Counter
print(Counter((r["source"], r["outcome"], r["why"]) for r in rr))
print("unresolved targets:", [(r["intention"], r["why"]) for r in rr if r["target"] == ma.UNRESOLVED and r["intention"]])
sys.exit(0 if ok else 1)
