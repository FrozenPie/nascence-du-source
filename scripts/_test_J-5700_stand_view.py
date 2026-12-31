"""Hermetic test for core/stand_view.py (J-5700): temp paths only, no model calls."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import commitment_ledger, concerns, flow_switch, homeostasis, stand_view   # noqa: E402

tmp = Path(tempfile.mkdtemp())
stand_view.SHADOW_LOG = tmp / "shadow.jsonl"
flow_switch._SWITCH_F = tmp / "switches.json"
commitment_ledger._SECOND_LOOK_LOG = tmp / "second_look.jsonl"
homeostasis._DATA = tmp
concerns._ACTIVE_COMMITMENTS = tmp / "commitment_active.json"
(tmp / "second_look.jsonl").write_text(json.dumps({"stand_id": "i", "kind": "insight"}) + "\n", encoding="utf-8")


def s(i, t, lb=True, **kw):
    return {"id": i, "statement": "stand " + i, "load_bearing": lb, "held_since": t, **kw}


stands = [s("old", 1), s("a", 2), s("b", 3), s("c", 4), s("i", 5), s("n", 6, lb=False)]
(tmp / "commitment_active.json").write_text(json.dumps(stands), encoding="utf-8")

assert [stand_view.tier(c) for c in stands] == ["held"] * 4 + ["candidate"] * 2
tenured = s("t", 1, kind="value", reaffirmed=1, drop_denied=2)
assert stand_view.tier(tenured) == "held" and stand_view.tier(tenured, deed_linked=True) == "standing"
assert [c["id"] for c in stand_view.select(stands, k=3)] == ["c", "b", "a"]

# switches off: today's answers
assert homeostasis._read_commitment() == 1.0
assert concerns._first_held_stand()["id"] == "old"
rows = [json.loads(x) for x in stand_view.SHADOW_LOG.read_text(encoding="utf-8").splitlines()]
assert [r["consumer"] for r in rows] == ["integrity", "idle_anchor"]
assert rows[0]["old"] == 1.0 and rows[0]["new"] < 1.0 and rows[0]["thresholds"]["N"] == 1
assert rows[1]["old_id"] == "old" and rows[1]["new_id"] == "c" and rows[1]["live"] is False
homeostasis._read_commitment()
assert len(stand_view.SHADOW_LOG.read_text(encoding="utf-8").splitlines()) == 2   # unchanged answer, no new row

# J-6346: graded readings, recorded beside the live value
assert rows[0]["graded"] == {"share_reaffirmed": 0.0, "reaffirms_per_held": 0.0, "share_older_7d": 1.0}
assert stand_view.graded_readings([s("r", 1, reaffirmed=2), s("q", 2)], now=3)["reaffirms_per_held"] == 1.0
assert stand_view.graded_readings([])["share_reaffirmed"] is None

# switches on
flow_switch._SWITCH_F.write_text(json.dumps({"stand_view_integrity": True, "stand_view_anchor": True}), encoding="utf-8")
flow_switch._reset_cache()
assert homeostasis._read_commitment() == rows[0]["new"] or abs(homeostasis._read_commitment() - rows[0]["new"]) < 1e-3
first, second = concerns._first_held_stand()["id"], concerns._first_held_stand()["id"]
assert first != second and {first, second} <= {"c", "b", "a"}
assert stand_view.anchor_pick("x", [], {"id": "keep"}) == {"id": "keep"}
for n in ("stand_view_integrity", "stand_view_anchor"):
    assert n in flow_switch.SWITCHES
print("OK")
