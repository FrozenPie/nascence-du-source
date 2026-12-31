"""J-4563 / D-0911 Q5 (a): wonders no longer raise the per-topic weight the Witness cup gate reads.

Hermetic: the state file and the would-ride log are pointed at a temp directory BEFORE any call, on the read
side too. Nothing under the repo's data/ is read or written. Exit 0 = pass.
Run: python scripts/_test_J4563_cup_weight_breaks_only.py
"""
import json
import math
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
from core import lane2_break_habituation as h  # noqa: E402

assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__

REAL_STATE, REAL_LOG = h._STATE, h._LOG
PASSED = []


def fresh():
    d = Path(tempfile.mkdtemp(prefix="j4563_"))
    h._STATE, h._LOG = d / "state.json", d / "would_ride.jsonl"
    return d


def log_rows():
    if not h._LOG.exists():
        return []
    return [json.loads(x) for x in h._LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def ok(name):
    PASSED.append(name)


T0 = 2_000_000_000.0

# 1. the ruled default
assert h.WONDER_RAISES_CUP_WEIGHT is False
ok("default_is_false")

# 2. flag off: three wonders on a topic, then a break 60 s later -> the break still rides
fresh()
for i in range(3):
    g = h.observe_wonder("tide", T0 + i)
    assert g is not None
r = h.observe_break("tide", "minutes", 0.1, now=T0 + 60)
assert r == {"would_ride": True, "discounted_before": 1.0}, r
row = log_rows()[-1]
assert row["w_topic_before"] == 0.0 and row["wonder_raises_cup_weight"] is False, row
assert row["w_shared_before"] > 0.7, row          # the shared weight did carry the three wonders
assert log_rows() and all(x["kind"] == "would_ride" for x in log_rows())   # wonders wrote no log row
ok("wonders_do_not_block_break_when_off")

# 3. flag on: the same sequence is refused, exactly as before this job
fresh()
h.WONDER_RAISES_CUP_WEIGHT = True
try:
    for i in range(3):
        h.observe_wonder("tide", T0 + i)
    r = h.observe_break("tide", "minutes", 0.1, now=T0 + 60)
    assert r["would_ride"] is False, r
    exp_b = 0.0
    last = T0
    for i in range(3):
        exp_b = min(h.CEILING, exp_b * math.exp(-((T0 + i) - last) / h.DECAY_TAU_S) + h.GROWTH_STEP)
        exp_b = round(exp_b, 5)
        last = T0 + i
    exp_b *= math.exp(-((T0 + 60) - last) / h.DECAY_TAU_S)
    assert abs(log_rows()[-1]["w_topic_before"] - round(exp_b, 4)) < 1e-9, (log_rows()[-1], exp_b)
    assert r["discounted_before"] == round(max(h.DISCOUNT_FLOOR, 1.0 - exp_b), 4)
finally:
    h.WONDER_RAISES_CUP_WEIGHT = False
ok("old_value_restores_old_verdict_and_weight")

# 4. Curiosity's own gate is unchanged: would_ask sequences are identical under both settings,
#    for a mixed run of breaks and wonders
SEQ = [("w", 0), ("b", 30), ("w", 60), ("w", 90), ("b", 4000), ("w", 4100), ("w", 30000), ("b", 30100), ("w", 30200)]


def run(flag):
    fresh()
    h.WONDER_RAISES_CUP_WEIGHT = flag
    out, shared = [], []
    try:
        for kind, dt in SEQ:
            if kind == "w":
                out.append(h.observe_wonder("gull", T0 + dt))
            else:
                h.observe_break("gull", "minutes", None, now=T0 + dt)
            shared.append(json.loads(h._STATE.read_text(encoding="utf-8"))["gull"]["b"])
    finally:
        h.WONDER_RAISES_CUP_WEIGHT = False
    return out, shared, [x["would_ride"] for x in log_rows()]


ask_off, shared_off, ride_off = run(False)
ask_on, shared_on, ride_on = run(True)
assert ask_off == ask_on and shared_off == shared_on, (ask_off, ask_on)
assert any(a["would_ask"] is False for a in ask_off)        # the sequence does exercise the wonder gate
assert ride_on == [True, False, True] and ride_off == [True, True, True], (ride_on, ride_off)
ok("curiosity_would_ask_identical_both_settings")

# 5. breaks alone still habituate the cup gate when off (the gate is not disabled)
fresh()
v = [h.observe_break("moon", "minutes", None, now=T0 + i * 10)["would_ride"] for i in range(5)]
assert v == [True, True, True, False, False], v
ok("breaks_only_gate_still_suppresses_repeats")

# 6. flag on with breaks only is the same as flag off with breaks only
fresh()
h.WONDER_RAISES_CUP_WEIGHT = True
try:
    v_on = [h.observe_break("moon", "minutes", None, now=T0 + i * 10)["would_ride"] for i in range(5)]
finally:
    h.WONDER_RAISES_CUP_WEIGHT = False
assert v_on == v
ok("breaks_only_same_under_both_settings")

# 7. a state entry written before this job (no b_break): the break reads the shared weight once (cautious),
#    and a wonder arriving first does not leak its own growth into the breaks-only weight
fresh()
h._STATE.write_text(json.dumps({"rain": {"b": 0.6, "last_update_ts": T0}}), encoding="utf-8")
r = h.observe_break("rain", "minutes", None, now=T0 + 1)
assert r["would_ride"] is False, r
fresh()
h._STATE.write_text(json.dumps({"rain": {"b": 0.3, "last_update_ts": T0}}), encoding="utf-8")
h.observe_wonder("rain", T0 + 1)
h.observe_wonder("rain", T0 + 2)
st = json.loads(h._STATE.read_text(encoding="utf-8"))["rain"]
assert abs(st["b_break"] - 0.3) < 1e-3 and st["b"] > 0.75, st
assert h.observe_break("rain", "minutes", None, now=T0 + 3)["would_ride"] is True
ok("legacy_state_entry_handled")

# 8. a wonder never moves the breaks-only weight or its clock
fresh()
h.observe_break("wind", "minutes", None, now=T0)
before = json.loads(h._STATE.read_text(encoding="utf-8"))["wind"]
h.observe_wonder("wind", T0 + 500)
after = json.loads(h._STATE.read_text(encoding="utf-8"))["wind"]
assert (after["b_break"], after["break_ts"]) == (before["b_break"], before["break_ts"]), (before, after)
assert after["b"] > before["b"] and after["last_update_ts"] == T0 + 500
ok("wonder_leaves_break_weight_and_clock_alone")

# 9. untopiced calls still do nothing; nothing here touched the repo's data paths
assert h.observe_break(None, None, None) is None and h.observe_wonder("") is None
assert h._STATE != REAL_STATE and h._LOG != REAL_LOG
ok("no_topic_no_op")

h._STATE, h._LOG = REAL_STATE, REAL_LOG
print("PASS %d/%d: %s" % (len(PASSED), 9, ", ".join(PASSED)))
