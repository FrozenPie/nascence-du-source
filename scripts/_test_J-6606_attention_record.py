"""J-6606: the attention record beside each idle thought. Offline, temp files only, no model, no lab_env."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401
assert Path(core.__file__).resolve().parents[1] == ROOT, core.__file__
from core import flow_switch, profile  # noqa: E402
from core.schema import AttentionSchema, AttentionVector  # noqa: E402
from nodes.idle_thought import after_thought_attention_record as ar  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-6606_"))
ar._LOG_F = TMP / "attention_record.jsonl"
profile.guard_path = lambda p: p
FAILS = []
SW = {}
flow_switch.on = lambda name: bool(SW.get(name))


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ((" :: " + str(detail)) if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def rows():
    return [json.loads(l) for l in ar._LOG_F.read_text(encoding="utf-8").splitlines()] if ar._LOG_F.exists() else []


class State:
    cycle_id = "c-idle-1"
    input_type = "internal"
    attention_vector = None
    attention = None
    recent_focus = ["lamp"]


s = State()
check("no vector yet: a row with vector null", ar.after_thought_attention_record(s, 11, now=1000.0) and rows()[-1]["vector"] is None
      and rows()[-1]["vector_from"] == "none" and rows()[-1]["thought_id"] == 11, rows())

av = AttentionVector(cognitive_mode="reflective", w_identity=0.6, w_episodic=0.8, max_rebind=2)
before = dict(vars(av))
ar.note_vector(av, "c-human-7")
ar._last["ts"] = 900.0
check("note_vector does not change the vector", dict(vars(av)) == before)
ar.after_thought_attention_record(s, 12, now=1000.0)
r = rows()[-1]
check("state wiped by a later cycle: the kept vector, with its cycle and age",
      r["vector_from"] == "kept" and r["vector_cycle_id"] == "c-human-7" and r["vector_age_s"] == 100.0
      and r["vector"]["cognitive_mode"] == "reflective" and r["vector"]["w_episodic"] == 0.8 and r["cycle_id"] == "c-idle-1", r)
check("every field of the vector is kept", set(r["vector"]) == set(before), r["vector"])

s2 = State()
s2.cycle_id = "c-human-8"
s2.input_type = "human"
s2.attention_vector = AttentionVector(cognitive_mode="task", w_identity=0.05)
s2.attention = AttentionSchema(focus=["the kettle", "tea"], driver="the present exchange", bandwidth=0.7)
ar.after_thought_attention_record(s2, 13, now=1001.0)
r = rows()[-1]
check("the vector still on the state is read first", r["vector_from"] == "state" and r["vector"]["cognitive_mode"] == "task"
      and r["vector_cycle_id"] == "c-human-8", r)
check("the attention schema is kept whole", r["schema"]["focus"] == ["the kettle", "tea"] and r["schema"]["bandwidth"] == 0.7, r)
check("recent focus kept", rows()[-2]["recent_focus"] == ["lamp"])

n = len(rows())
SW["attention_record_off"] = True
check("off switch: no row", ar.after_thought_attention_record(s2, 14, now=1002.0) is False and len(rows()) == n)
SW.clear()
check("an error means no row and no raise", ar.after_thought_attention_record(object(), object(), now="x") is False and len(rows()) == n)
ar.note_vector(None, "c")
check("a missing vector does not wipe the kept one", ar._last.get("cycle_id") == "c-human-7")

mono = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
orch = (ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8")
check("one call line in the idle thought", mono.count("after_thought_attention_record import") == 1)
check("one note_vector call, at the vector's own computation", orch.count("note_vector") == 1
      and orch.index("def _compute_attention_vector") < orch.index("note_vector"))
check("no new line in core/flow_switch.py", "attention_record" not in (ROOT / "core" / "flow_switch.py").read_text(encoding="utf-8"))
print(f"{len(FAILS)} FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
