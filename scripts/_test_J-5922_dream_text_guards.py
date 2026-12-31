"""J-5922: dream echo guard and cut-pole guard. Temp switch file, no model calls, no live data."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch  # import core BEFORE lab_env
assert Path(flow_switch.__file__).resolve().is_relative_to(Path(__file__).resolve().parent.parent), flow_switch.__file__
from nodes.dream_episode import after_scene_guard as g, attempt_collision_scene as a, seed_part_tensions as t
tmp = Path(tempfile.mkdtemp()); flow_switch._SWITCH_F = tmp / "fs.json"

def sw(**kw):
    import json; flow_switch._SWITCH_F.write_text(json.dumps(kw)); flow_switch._reset_cache()

prose = "The tide pulls the door open and I walk through into a room full of slow water, and everything there is listening."
echo = prose + "\n\nNEW:\n  - the shore\n  - The white sea below"
sw()                                                 # off: byte-identical
assert a._clean_scene(echo) == " ".join(echo.split())
sw(dream_echo_guard=True)
assert a._clean_scene(echo) == prose
assert a._clean_scene(prose + " <|im_start|> junk") == prose
assert a._clean_scene(prose + " The dream so far: x") == prose
assert a._clean_scene(prose) == prose                # good prose untouched
assert a._clean_scene("short NEW: x") == ""          # too little prose: scene dropped by caller
assert g.cut_echo(None) is None
cut = "The white sea below is not just a symbol but the actual glare of sunlight hitting the water, grounding my focus on the c"
assert len(cut) == 120
whole = "I press my thumb into the smooth twine and the grain hides beneath a hard polish."
sw()
assert not g.pole_is_cut(cut)
sw(dream_pole_cut_guard=True)
assert g.pole_is_cut(cut) and not g.pole_is_cut(whole) and not g.pole_is_cut(cut[:-1] + ".") and not g.pole_is_cut(None)
assert g.pole_is_cut(cut[:-1] + " ")                 # cut then space: raw length 120
assert t._split_poles("fear of stillness", cut) == ["fear of stillness"]
assert t._split_poles("fear of stillness", whole) == ["fear of stillness", whole]
# tension with a cut label is skipped, counted
ranked = [{"label": cut, "member_event_ids": ["a"]}, {"label": "wanting rest vs wanting work", "member_event_ids": ["b"]}]
out, stats = t.seed_part_tensions(None, "", n=3, _ranked=ranked)
assert [x["label"] for x in out] == ["wanting rest vs wanting work"] and stats.get("cut") == 1, (out, stats)
sw()
out, stats = t.seed_part_tensions(None, "", n=3, _ranked=ranked)
assert len(out) == 2 and "cut" not in stats
print("OK")
