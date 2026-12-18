"""J-5226: activity_sighting shadow helper. Temp-path ledger and flags only; the live data/ is never touched."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import activity_sighting as S

d = Path(tempfile.mkdtemp())
S._LEDGER, S._FLAGS_F = d / "shadow.jsonl", d / "flags.json"
S.profile.guard_path = lambda p: p            # the guard only blocks real data/ for a non-live process; we use a temp path
fails = []
from core import cat as C                      # J-5794: temp cat state, never the live one
C._STATE_F = d / "cat_state.json"; C.state = {}
C._STATE_F.write_text(json.dumps({"name": "Smoke-Root", "location": "doorstep", "activity": "watching"}))
def ok(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)

S.attempt_sighting_shadow("observe", "the cat on the wall", "f1", 100.0)
ok("flag absent -> nothing written", not S._LEDGER.exists())
S._FLAGS_F.write_text(json.dumps({"activity_sighting_shadow": True}))
S.attempt_sighting_shadow("observe", "the cat on the wall", "f1", 100.0)
S.attempt_sighting_shadow("move", "garden", "f2", 101.0)
rows = [json.loads(l) for l in S._LEDGER.read_text().splitlines()]
ok("flag on -> two rows", len(rows) == 2)
ok("cat observe marked cat_target", rows[0]["cat_target"] is True and rows[1]["cat_target"] is False)
ok("house cat beside the tom", rows[0].get("cat_name") == "Smoke-Root" and rows[0].get("cat_location") == "doorstep" and rows[0].get("cat_activity") == "watching")
ok("row keeps fid and ts", rows[0]["fragment_id"] == "f1" and rows[0]["ts"] == 100.0)
S._LEDGER = d / "nope" / "x" / "shadow.jsonl"; S.profile.guard_path = lambda p: (_ for _ in ()).throw(RuntimeError("guard"))
try:
    S.attempt_sighting_shadow("observe", "the cat", "f3", 1.0); ok("guard error swallowed", True)
except Exception:
    ok("guard error swallowed", False)
print("%d failed" % len(fails)); sys.exit(1 if fails else 0)
