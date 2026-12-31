"""J-6084 / D-1493: assessment events beside items, record only. Temp stores only; no model."""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import assessment_events as ae, flow_switch, teacher_challenge as tc  # noqa: E402
from core.memory import store  # noqa: E402

assert pathlib.Path(ae.__file__).resolve().is_relative_to(ROOT), ae.__file__
tmp = pathlib.Path(tempfile.mkdtemp(prefix="J6084_"))
flow_switch._SWITCH_F = tmp / "flow_switches.json"
ae._F = tmp / "assessment_events.jsonl"

assert ae.record("fragment:a", "retraction", "against", "correction", "x") is False and not ae._F.exists()
assert ae.fold() == {}

flow_switch._SWITCH_F.write_text('{"assessment_events": true}', encoding="utf-8")
flow_switch._cache["ts"] = 0.0
assert ae.record("no-kind", "percept", "for", "world") is False
assert ae.record("fragment:a", "hunch", "for", "world") is False

# one originating source counts once, however often and under whatever model size
for name in ("model:qwen2.5:14b", "model:qwen3:8b", "model:C:/m/Qwen-7b.gguf"):
    assert ae.record("fragment:a", "independent_source", "for", name, "same thing again")
assert ae.fold()["fragment:a"] == "one source bears it out"
ae.record("fragment:a", "independent_source", "for", "model:gemma4:26b")
assert ae.fold()["fragment:a"] == "more than one independent source bears it out"
ae.record("fragment:a", "percept", "against", "world", "the tide was out")
assert ae.fold()["fragment:a"].endswith("one source goes against it; it is unresolved")
# a source that changes its mind counts by its latest word
ae.record("fragment:b", "consequence", "for", "world", now=1.0)
ae.record("fragment:b", "consequence", "against", "world", now=2.0)
assert ae.fold(["fragment:b"]) == {"fragment:b": "one source goes against it"}
assert not any(ch.isdigit() for w in ae.fold().values() for ch in w), "words only"

# emitter 1: a retraction of a memory
store.DB_PATH = tmp / "t.db"
long_reason = "he told me this was wrong, " * 12
with store._connect() as c:
    c.execute("CREATE TABLE memory_fragments (fragment_id TEXT PRIMARY KEY, content TEXT, importance REAL, "
              "relevance REAL, layer TEXT, timestamp REAL)")
    c.execute("INSERT INTO memory_fragments VALUES ('f1','the harbour bell rings at noon',0.5,0.5,'episodic',"
              "strftime('%s','now'))")
assert store.retract_fragment("the harbour bell rings at noon", long_reason) == "f1"
row = [r for r in ae._F.read_text(encoding="utf-8").splitlines() if '"fragment:f1"' in r]
assert len(row) == 1 and long_reason in row[0], "reason whole"
assert ae.fold(["fragment:f1"])["fragment:f1"] == "one source goes against it; it was retracted once"

# emitter 2: a challenge answered
tc._QUEUE = tmp / "queue.jsonl"
tc.profile.guard_path = lambda p: p
tc._append({"event": "challenge", "id": "c1", "ts": 1.0, "piece_id": "p", "subject": "s", "words": "w",
            "remark": "r", "mark": "m"}, pathlib.Path(tc._QUEUE))
tc.answer("c1", "travis", tc.VERDICTS[0], "you are right about the second line")
assert ae.fold(["challenge:c1"]) == {"challenge:c1": "a challenge about it was answered"}
print("J-6084 assessment events: ALL PASS")
