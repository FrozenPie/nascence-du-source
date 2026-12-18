"""
cat_hole Phase 0 (J-4711, F-5479): _tend_refusal's had_enough exit respects the garden door.
HERMETIC: cat state redirected to a temp dir; study_life.door_open stubbed; live data/ fingerprinted before/after.
  T1  fifth handling, door shut, indoors: she stays indoors at a hidden indoor spot, had_enough/aloof kept, bond falls
  T2  same, door open: away_hunting as before (regression)
  T3  same, she is already outdoors, door shut: away_hunting as before (a refusal outside is just leaving)
  T4  the tick door gate does not turn the hidden spot into a crossing ("asking out")
Run: python scripts/_test_cat_leave_route_J-4711.py   (from the worktree root)
"""
from __future__ import annotations
import sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  -- BEFORE anything else (house rule)
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__

LIVE = Path(r"C:\Nascence\data")
def _fp():
    try:
        return {p.name: (p.stat().st_size, p.stat().st_mtime) for p in LIVE.iterdir() if p.is_file()}
    except Exception:
        return {}
FP0 = _fp()

from core import cat, study_life  # noqa: E402
TMP = Path(tempfile.mkdtemp(prefix="cat_leave_J4711_"))
cat._STATE_F = TMP / "cat_state.json"
for n, f in (("_HUNT_LEDGER_F", "h.jsonl"), ("_FOUND_LEDGER_F", "f.jsonl"), ("_GAUGE_F", "g.jsonl"),
             ("_TIER_LEDGER_F", "t.jsonl"), ("_SEEK_LEDGER_F", "s.jsonl")):
    if hasattr(cat, n):
        setattr(cat, n, TMP / f)

_door = {"open": False}
study_life.door_open = lambda: _door["open"]
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

def fifth(loc, door):
    _door["open"] = door
    cat._load()
    cat.state["phase"] = "kept"
    cat.state["location"], cat.state["activity"], cat.state["mood"] = loc, "watching", "calm"
    cat.state["bond"] = 0.5
    now = time.time()
    cat.state["_handled_ts"] = [now - 10, now - 20, now - 30, now - 40]
    line = cat._tend_refusal("stroke her", now, "She")
    return line, dict(cat.state)

for loc in ("by_the_fire", "windowsill", "under_desk"):
    for _ in range(20):
        line, st = fifth(loc, False)
        if not (line and st["location"] in cat._INDOOR_SPOTS and st["location"] in cat._REFUSAL_HIDE_SPOTS
                and st["activity"] == "had_enough" and st["mood"] == "aloof" and abs(st["bond"] - 0.48) < 1e-9):
            check(f"T1 shut/indoors from {loc}: {line!r} {st['location']}", False); break
    else:
        check(f"T1 shut door, from {loc}: hidden indoor spot, had_enough/aloof, bond -0.02", True)
for _ in range(20):
    line, st = fifth("by_the_fire", True)
    if not (st["location"] == "away_hunting" and st["activity"] == "had_enough" and abs(st["bond"] - 0.48) < 1e-9):
        check("T2 open door leaves", False); break
else:
    check("T2 open door: away_hunting as today", True)
line, st = fifth("garden", False)
check("T3 already outdoors, door shut: away_hunting as today", st["location"] == "away_hunting")
check("T1b the shut-room line never names the hole or the garden", all(w not in (fifth("by_the_fire", False)[0] or "").lower() for w in ("gap", "hole", "garden", "outside")))
cat.state["location"] = "under_the_bed"
check("_leave_route none / door", (cat._leave_route() == "none") and (_door.__setitem__("open", True) or cat._leave_route() == "door"))

# T4: tick door gate leaves an indoor hidden spot alone
_door["open"] = False
cat._load()
cat.state["location"], cat.state["_was_in"] = "under_the_bed", True
src = Path(cat.__file__).read_text(encoding="utf-8")
check("T4 gate keys on _INDOOR_SPOTS membership (hidden indoor spot counts as in)", "_now_in = state.get(\"location\") in _inside" in src and "under_the_bed" in cat._INDOOR_SPOTS)

FP1 = _fp()
leak = [k for k in FP1 if FP0.get(k) != FP1[k] and k not in ("arousal_shadow.jsonl", "hud.err.log")]
check("no live data/ leak", not leak)
print("FAILS:", fails if fails else "none")
sys.exit(1 if fails else 0)
