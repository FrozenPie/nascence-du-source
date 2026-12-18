"""J-6397 (D-1592): switch cuts_not_shown hides the objection and the objected note; off path unchanged. J-6396: v3 text in place."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import core
from core import closure as cl, follow_line as fl, flow_switch as fs
from pathlib import Path
import tempfile
fs._SWITCH_F = Path(tempfile.mkdtemp()) / "flow_switches.json"
ent = {"q": "Is the path wet?", "source": "wondered"}
cargo = {"grounds": [], "against": {"text": "[1] says it was dry.", "scope": ""}, "consequences": []}
judged = {"a": "no", "b": "no", "c": "yes"}
def run(v):
    os.environ["NASCENCE_FLOW_CUTS_NOT_SHOWN"] = v; fs._reset_cache()
    items = [n for n, _ in fl.render_items(ent, cargo, judged)]
    frag = {s: cl.would_be_fragment("line", "frontier", "x", "T", "j", panel_status=s) for s in ("objected", "undetermined")}
    return items, frag
items, frag = run("0")
assert "against" in items and frag["objected"]["content"] == cl.LINE_DOUBT_NOTES["objected"] + "T"
items, on = run("1")
assert "against" not in items and on["objected"]["content"] == "T"
assert on["objected"] | {"content": frag["objected"]["content"]} == frag["objected"]
assert on["undetermined"] == frag["undetermined"]
assert "cuts_not_shown" in fs.SWITCHES and "tells you something NEW" in fl._JUDGE_B_SYS
print("OK")
