"""J-6601 (D-1658): reflection felt shadow. Temp paths only, no model, no lab_env."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
from core import flow_switch, profile, mood
from core import reflection_felt_shadow as rfs
from core import reflection_freight_record as rfr

tmp = Path(tempfile.mkdtemp(prefix="J-6601_"))
rfs._LOG_F = tmp / "reflection_felt_shadow.jsonl"
rfr._LOG_F = tmp / "reflection_freight_record.jsonl"
flow_switch._SWITCH_F = tmp / "flow_switches.json"
profile.guard_path = lambda p: p
assert tmp in rfs._LOG_F.parents


def switches(d):
    flow_switch._SWITCH_F.write_text(json.dumps(d), encoding="utf-8")
    flow_switch._reset_cache()


def rows():
    if not rfs._LOG_F.exists():
        return []
    return [json.loads(l) for l in rfs._LOG_F.read_text(encoding="utf-8").splitlines()]


def emo(v, primary="calm"):
    return SimpleNamespace(primary=primary, valence=v, arousal=0.3, joy=0.5, fear=0.0, anger=0.0, trust=0.4,
                           surprise=0.0, disgust=0.0)


def aff(v, fear=0.0):
    return SimpleNamespace(valence=v, arousal=0.4, joy=0.1, fear=fear, anger=0.0, trust=0.2, surprise=0.0, disgust=0.0)


long_draft = "the heron stood in the reeds and I did not know why it mattered. " * 60

# 1. ON by default (no switch file at all): a disagreeing internal cycle writes one whole row
flow_switch._reset_cache()
assert not flow_switch._SWITCH_F.exists() and not flow_switch.on(rfs.SWITCH_OFF)
st = SimpleNamespace(cycle_id="c1", input_type="timer", emotion=emo(0.6), affect=aff(-0.5, fear=0.6))
rfs.record(st, {"draft": long_draft, "emotionally_aligned": True, "confidence": 0.7})
r = rows()
assert len(r) == 1, r
r = r[0]
assert r["draft"] == long_draft                                   # whole, not cut
assert r["stated_sign"] == 1 and r["carried_sign"] == -1 and r["disagree_sign"] is True
assert r["stated_words"] == mood.emotion_words("calm", 0.6, 0.3)  # exactly what Reflection is shown
assert r["felt_words"] == mood.felt_words({k: getattr(st.affect, k) for k in rfs._DIMS})
assert "fear" in r["felt_words"] and r["carried"]["valence"] == -0.5 and r["carried_source"] == "state.affect"
assert r["stated"]["valence"] == 0.6 and r["input_type"] == "timer" and r["retry"] is False

# 2. same sign = no disagreement; a zero is not a disagreement
rfs.record(SimpleNamespace(cycle_id="c2", input_type="human", emotion=emo(0.4), affect=aff(0.2)), {"draft": "a"})
rfs.record(SimpleNamespace(cycle_id="c3", input_type="human", emotion=emo(0.4), affect=aff(0.0)), {"draft": "b"})
assert [x["disagree_sign"] for x in rows()[1:]] == [False, False]

# 3. a missing side is None, never a false 0; nothing on both sides writes no row
saved = mood._current_affect
mood._current_affect = None
rfs.record(SimpleNamespace(cycle_id="c4", input_type="timer", emotion=emo(0.4), affect=None), {"draft": "c"})
x = rows()[-1]
assert x["carried"] is None and x["carried_sign"] is None and x["disagree_sign"] is None and x["felt_words"] is None
n = len(rows())
rfs.record(SimpleNamespace(cycle_id="c5", input_type="timer", emotion=None, affect=None), {"draft": "d"})
assert len(rows()) == n
# mood cache fallback when the state carries no affect
mood._current_affect = {k: 0.0 for k in rfs._DIMS} | {"valence": -0.7}
rfs.record(SimpleNamespace(cycle_id="c6", input_type="timer", emotion=emo(0.5), affect=None), {"draft": "e"})
x = rows()[-1]
assert x["carried_source"] == "mood.cache" and x["disagree_sign"] is True
mood._current_affect = saved

# 4. the off switch stops the write; record never raises on junk
n = len(rows())
switches({rfs.SWITCH_OFF: True})
rfs.record(st, {"draft": "off"})
assert len(rows()) == n
switches({rfs.SWITCH_OFF: False})
rfs.record(None, None)
rfs.record(SimpleNamespace(emotion=SimpleNamespace(primary=None, valence="x", arousal=None)), {"draft": "bad"})
assert len(rows()) == n

# 5. wiring through the real node: the prompt is byte-identical with the shadow on and off, state is untouched
from nodes.reflection_node import ReflectionNode
from core.schema import CognitiveState, EmotionOutput, AffectState
from core import buses
buses.idle_freight = lambda **kw: []
node = ReflectionNode.__new__(ReflectionNode)


def cycle():
    rs = CognitiveState(spirit_name="Du", axiom="a", raw_input="what moved in the reeds")
    rs.input_type = "timer"
    rs.emotion = EmotionOutput(joy=0.6, fear=0.0, anger=0.0, trust=0.5, surprise=0.0, disgust=0.0,
                               valence=0.55, arousal=0.3, primary="glad")
    rs.affect = AffectState(valence=-0.45, arousal=0.4, fear=0.5)
    return rs


rs = cycle()
p_on = node._build_prompt(rs)
before_emo, before_aff = repr(rs.emotion), repr(rs.affect)
n = len(rows())
node._write_output(rs, {"draft": "wired draft", "confidence": 0.6, "emotionally_aligned": True})
assert len(rows()) == n + 1 and rows()[-1]["draft"] == "wired draft" and rows()[-1]["disagree_sign"] is True
assert rows()[-1]["cycle_id"] == rs.cycle_id
assert repr(rs.emotion) == before_emo and repr(rs.affect) == before_aff and rs.reflection.draft == "wired draft"
assert rows()[-1]["felt_words"] not in p_on                       # the felt words do not reach the prompt
switches({rfs.SWITCH_OFF: True})
rs2 = cycle()
rs2.cycle_id = rs.cycle_id
assert node._build_prompt(rs2) == p_on                            # nothing Reflection reads changes
node._write_output(rs2, {"draft": "off draft"})
assert len(rows()) == n + 1
switches({})

# 6. the reader: last row per cycle wins, arms split, too-few note, blind sheet holds drafts only
for i in range(4):
    rfs.record(SimpleNamespace(cycle_id=f"d{i}", input_type="timer", emotion=emo(0.5), affect=aff(-0.4)),
               {"draft": "I am afraid of the dark water", "emotionally_aligned": False, "confidence": 0.4})
rfs.record(SimpleNamespace(cycle_id="d3", input_type="timer", emotion=emo(0.5), affect=aff(-0.4)),
           {"draft": "retry: warm light", "emotionally_aligned": True, "confidence": 0.9})
sys.path.insert(0, str(ROOT / "scripts"))
import reflection_felt_shadow_read as rd
loaded = rd.load(rfs._LOG_F)
assert len(loaded) == len({x["cycle_id"] for x in rows()})
assert [x for x in loaded if x["cycle_id"] == "d3"][0]["draft"] == "retry: warm light"
s = rd.summarise(loaded, min_n=3)
assert s["arms"]["internal"]["disagree"]["n"] >= 5 and s["arms"]["human"]["agree"]["n"] == 2
assert s["arms"]["internal"]["disagree"]["dark_word_pct"] > 0
sheet = tmp / "sheet.json"
out = subprocess.run([sys.executable, str(ROOT / "scripts/reflection_felt_shadow_read.py"), "--log", str(rfs._LOG_F),
                      "--sheet", str(sheet)], capture_output=True, text=True, encoding="utf-8")
assert out.returncode == 0, out.stderr
assert "too few cycles" in out.stdout and "internal: n" in out.stdout, out.stdout
assert all(set(x) == {"n", "draft"} for x in json.loads(sheet.read_text(encoding="utf-8")))
out = subprocess.run([sys.executable, str(ROOT / "scripts/reflection_felt_shadow_read.py"), "--log", str(tmp / "none.jsonl")],
                     capture_output=True, text=True, encoding="utf-8")
assert out.returncode == 0 and "0 cycles" in out.stdout, out.stdout + out.stderr

print("PASS", len(rows()), "rows")
