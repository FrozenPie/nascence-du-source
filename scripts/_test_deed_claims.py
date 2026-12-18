"""D-1574: claims_from_deeds. Hermetic: temp data dir and temp switch file."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import deed_claims, flow_switch, identity_projection as ip, self_claims  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="deed_claims_"))
flow_switch._SWITCH_F = tmp / "flow_switches.json"
self_claims._DATA = tmp
self_claims.SHADOW_LOG = tmp / "shadow.jsonl"
ip._ESTATE_F = tmp / "identity_estate.json"


def w(name, rows):
    (tmp / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def switch(value):
    flow_switch._SWITCH_F.write_text(json.dumps({deed_claims.SWITCH: value}), encoding="utf-8")
    flow_switch._reset_cache()


(tmp / "capability_beliefs.json").write_text(json.dumps({"science": {"confidence": 0.97}}), encoding="utf-8")
w("math_drill_log.jsonl", [{"ts": i, "correct": True} for i in range(12)])
w("music_drill_log.jsonl", [{"ts": i, "correct": i % 2 == 0} for i in range(12)])      # 50%: no claim
w("practical_log.jsonl", [{"ts": i, "attempted": True, "ok": False} for i in range(12)])
old = "science - measured 38% over 12 external tests (I believe 97%)"
ip._ESTATE_F.write_text(json.dumps({"nodes": [{"id": "comp_science", "type": "competence", "text": old},
                                              {"id": "a", "type": "love", "text": "rain"}]}), encoding="utf-8")

switch(False)
assert self_claims._capabilities() == ["I am capable at science"]
assert [n["text"] for n in ip._projectable()] == [old, "rain"]

switch(True)
want = ["I am not capable at fieldcraft", "I am capable at mathematics"]
assert self_claims._capabilities() == want, self_claims._capabilities()
texts = [n["text"] for n in ip._projectable()]
assert texts == ["rain"] + want, texts
assert not any(c.isdigit() for t in texts for c in t)

for f in tmp.glob("*_log.jsonl"):
    f.unlink()
assert self_claims._capabilities() == []
assert [n["text"] for n in ip._projectable()] == ["rain"]

switch(False)
assert [n["text"] for n in ip._projectable()] == [old, "rain"]
print("OK")
