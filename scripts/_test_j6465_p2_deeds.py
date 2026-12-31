"""J-6465 (D-1620): P2 shadow never picks Du's own deed records; P1's rule is unchanged. Pure, no I/O."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
from core import investigation_deepening_shadow as ids
assert str(Path(core.__file__).resolve()).startswith(str(Path(__file__).resolve().parent.parent)), core.__file__
c = lambda i, o, rel, layer="episodic": {"fragment_id": i, "origin": o, "relevance": rel, "layer": layer, "content": i}
deed, dream = c("d", "action", 0.9), c("m", "dream", 0.4)
row = {"ts": 1, "candidates": [deed, dream], "cue_tail": [c("t", "action", 0.95)]}
out = ids.p2_row_from_shadow_row(row)
assert out["frontier_edge"]["fragment_id"] == "m" and out["source_fragment_ids"] == ["m"], out
only = ids.p2_row_from_shadow_row({"ts": 1, "candidates": [deed, c("i", "inner_thought", 0.8)]})
assert only["frontier_edge"] is None and only["would_inject_text"] == "" and only["source_fragment_ids"] == [], only
assert ids._pick_frontier([row])["fragment_id"] == "d"   # P1 (frontier_line) rule untouched
print("J-6465 OK")
