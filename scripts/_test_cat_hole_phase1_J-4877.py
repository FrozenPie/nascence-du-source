"""
cat_hole Phase 1 (J-4877, D-0991): the study-wall gap, SHADOW behind the hot flag `cat_hole_live` (default False).
HERMETIC: cat state, flags file and shadow log redirected to a temp dir; study_life.door_open stubbed; live data/
fingerprinted before/after.
  T1  flag file absent -> cat_hole_live() False; gap exists, never blockable (blocked_until 0)
  T2  _can_get_in("garden"), door shut: flag OFF False (+ would-have row); flag ON True; door open True; indoors True
  T3  gap_crossing (the tick door gate's call): OFF False and leaves state alone; ON True, lands her at a hidden spot
  T4  _leave_route / had_enough: OFF door shut -> stays indoors (Phase 0); ON door shut -> "gap", away_hunting
  T5  draught(): door shut 0.0 without the gap, GAP_DRAUGHT_BASE with it, windy adds GAP_DRAUGHT_WINDY; door open unchanged
  T6  cat_ears.prey_about("study") identical flag on / off
  T7  no renderer string names the gap (AST string constants of the prose/HUD modules)
  T8  shadow rows carry kind/ts/door_open/old/new; live_mouse note is a row only
  T9  no live data/ leak
Run: python scripts/_test_cat_hole_phase1_J-4877.py   (from the worktree root)
"""
from __future__ import annotations
import ast, json, re, sys, tempfile, time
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

from core import cat, cat_hole, cat_ears, study_life  # noqa: E402
TMP = Path(tempfile.mkdtemp(prefix="cat_hole_J4877_"))
cat._STATE_F = TMP / "cat_state.json"
for n, f in (("_HUNT_LEDGER_F", "h.jsonl"), ("_FOUND_LEDGER_F", "f.jsonl"), ("_GAUGE_F", "g.jsonl"),
             ("_TIER_LEDGER_F", "t.jsonl"), ("_SEEK_LEDGER_F", "s.jsonl")):
    if hasattr(cat, n):
        setattr(cat, n, TMP / f)
cat_hole._FLAGS = TMP / "life_flags.json"
cat_hole._LOG = TMP / "logs" / "cat_hole_shadow.jsonl"

_door = {"open": False}
study_life.door_open = lambda: _door["open"]
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

def flag(on: bool):
    cat_hole._FLAGS.write_text(json.dumps({"cat_hole_live": on}), encoding="utf-8")
    cat_hole._flag_cache["ts"] = 0.0
    cat_hole._last_row.clear()

def rows():
    try:
        return [json.loads(l) for l in cat_hole._LOG.read_text(encoding="utf-8").splitlines() if l.strip()]
    except Exception:
        return []

# T1
cat_hole._flag_cache["ts"] = 0.0
check("T1 flag absent -> off", cat_hole.cat_hole_live() is False)
g = cat_hole.gap_state()
check("T1 one gap, never blockable", g["exists"] is True and g["blocked_until"] == 0 and cat_hole.gap_usable())

# T2
_door["open"] = False
flag(False)
check("T2 off, door shut: _can_get_in garden False (regression)", cat._can_get_in("garden") is False)
r = rows()
check("T2 would-have row written", any(x["kind"] == "can_get_in" and x["old"] is False and x["new"] is True and x["door_open"] is False for x in r))
check("T2 indoors True either way", cat._can_get_in("by_the_fire") is True)
flag(True)
check("T2 on, door shut: garden True", cat._can_get_in("garden") is True)
_door["open"] = True
flag(False)
check("T2 door open True (off)", cat._can_get_in("garden") is True)
flag(True)
check("T2 door open True (on)", cat._can_get_in("garden") is True)

# T3
_door["open"] = False
st = {"location": "by_the_fire", "activity": "x"}
flag(False)
check("T3 off: gap_crossing False, state untouched", cat_hole.gap_crossing(st, time.time()) is False and st["location"] == "by_the_fire")
flag(True)
check("T3 on: gap_crossing True, hidden spot, no doorstep", cat_hole.gap_crossing(st, time.time()) is True
      and st["location"] in ("under_the_bed", "cupboard_top", "under_desk"))
st2 = {"location": "doorstep"}
check("T3 on: a doorstep arrival is not moved", cat_hole.gap_crossing(st2, time.time()) is True and st2["location"] == "doorstep")
src = Path(cat.__file__).read_text(encoding="utf-8")
check("T3 the tick gate calls the helper by one line", "_ch.gap_crossing(state, now)" in src and "door_sound" not in src.split("_ch.gap_crossing(state, now)")[1][:400])

# T4
def fifth(loc):
    cat._load()
    cat.state["phase"] = "kept"
    cat.state["location"], cat.state["activity"], cat.state["mood"] = loc, "watching", "calm"
    cat.state["bond"] = 0.5
    now = time.time()
    cat.state["_handled_ts"] = [now - 10, now - 20, now - 30, now - 40]
    line = cat._tend_refusal("stroke her", now, "She")
    return line, dict(cat.state)
flag(False)
cat.state["location"] = "by_the_fire"
check("T4 off: _leave_route none (Phase 0)", cat._leave_route() == "none")
_, s = fifth("by_the_fire")
check("T4 off: had_enough shut stays indoors", s["location"] in cat._REFUSAL_HIDE_SPOTS and s["activity"] == "had_enough")
flag(True)
cat.state["location"] = "by_the_fire"
check("T4 on: _leave_route gap", cat._leave_route() == "gap")
line, s = fifth("by_the_fire")
check("T4 on: had_enough leaves via the gap (away_hunting), bond -0.02", s["location"] == "away_hunting" and s["activity"] == "had_enough" and abs(s["bond"] - 0.48) < 1e-9)
check("T4 on: line does not name the gap", not re.search(r"\b(gap|hole)\b", (line or "").lower()))
_door["open"] = True
cat.state["location"] = "by_the_fire"
check("T4 door open: door", cat._leave_route() == "door")
_door["open"] = False

# T5
from core import sensorium  # noqa: E402
_win = {"v": "calm"}
study_life._st = lambda: {"door_open": _door["open"], "window_open": False}
_saved_wind = sensorium.state.get("wind")
def dr(wind):
    sensorium.state["wind"] = wind
    return round(study_life.draught(), 6)
flag(False)
check("T5 off, shut: 0.0 calm and windy", dr("calm") == 0.0 and dr("breeze") == 0.0)
flag(True)
check("T5 on, shut calm: GAP_DRAUGHT_BASE", dr("calm") == round(study_life.GAP_DRAUGHT_BASE, 6) == 0.015)
check("T5 on, shut windy: BASE + WINDY", dr("breeze") == round(study_life.GAP_DRAUGHT_BASE + study_life.GAP_DRAUGHT_WINDY, 6) == 0.03)
_door["open"] = True
check("T5 door open unchanged (0.08 / 0.14)", dr("calm") == 0.08 and dr("breeze") == 0.14)
_door["open"] = False
sensorium.state["wind"] = _saved_wind
check("T5 draught rows logged", any(x["kind"] == "draught" for x in rows()))

# T6
t0 = 1_900_000_000.0
flag(False)
a = cat_ears.prey_about("study", t0)
flag(True)
b = cat_ears.prey_about("study", t0)
check(f"T6 prey_about('study') identical on/off ({a!r})", a == b)

# T7: no string constant in a renderer/prose/HUD module names the gap
bad = []
mods = ["core/cat_content.py", "core/cat_sounds.py", "core/cat_ears.py", "core/cat_tom.py", "core/cat.py", "hud/server.py",
        "core/study_life.py", "core/sensorium.py", "core/smell.py"]
rx = re.compile(r"\b(gap|hole)\b", re.I)
for m in mods:
    p = ROOT / m
    if not p.exists():
        continue
    tree = ast.parse(p.read_text(encoding="utf-8"))
    doc_ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
            doc_ids.add(id(n.body[0].value))
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc_ids and rx.search(n.value):
            bad.append((m, n.lineno, n.value[:60]))
print("T7 string constants naming gap/hole:", bad)
check("T7 no renderer/prose string names the gap", not [b for b in bad if "cat_hole" in b[2].lower()] and not any(
    re.search(r"under the cupboard|cupboard.{0,20}(gap|hole)|(gap|hole).{0,20}cupboard|hole in the wall|gap in the wall", b[2], re.I) for b in bad))
check("T7 cat_hole.py returns no prose (no module-level pool)", not [n for n in ast.walk(ast.parse((ROOT / "core/cat_hole.py").read_text(encoding="utf-8")))
                                                                      if isinstance(n, (ast.List, ast.Tuple)) and len(getattr(n, "elts", [])) > 4 and all(isinstance(e, ast.Constant) and isinstance(e.value, str) and " " in e.value for e in n.elts)])

# T8
flag(False)
cat_hole.note_live_mouse(False, time.time())
r = rows()
check("T8 live_mouse_shut_door row", any(x["kind"] == "live_mouse_shut_door" for x in r))
check("T8 every row has kind/ts/door_open", all("kind" in x and "ts" in x and x.get("door_open") is False for x in r))
check("T8 rows are only would-have (old/new) or note rows", all(("old" in x and "new" in x) or x["kind"] == "live_mouse_shut_door" for x in r))

# T9
FP1 = _fp()
leak = [k for k in FP1 if FP0.get(k) != FP1[k] and k not in ("arousal_shadow.jsonl", "hud.err.log")]
check("T9 no live data/ leak", not leak and not (LIVE / "logs" / "cat_hole_shadow.jsonl").exists())
print("FAILS:", fails if fails else "none")
sys.exit(1 if fails else 0)
