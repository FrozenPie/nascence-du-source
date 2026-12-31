"""J-5606: record-only 'not done' ending. Temp paths only (read side too); no model calls."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import commitment_ledger as cl            # noqa: E402
from core import flow_switch, stand_not_done        # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-5606_"))
flow_switch._SWITCH_F = tmp / "flow_switches.json"
cl._DIR = tmp
cl._SECOND_LOOK_LOG = tmp / "second_look.jsonl"
cl._SECOND_LOOK_LOG.write_text("".join(json.dumps({"stand_id": s, "kind": k}) + "\n" for s, k in
                                       (("a", "deed"), ("b", "insight"))), encoding="utf-8")
LOG = tmp / stand_not_done.LOG_NAME


def switch(v):
    flow_switch._SWITCH_F.write_text(json.dumps({stand_not_done.SWITCH: v}), encoding="utf-8")
    flow_switch._reset_cache()


def stand(i, s):
    return {"id": i, "statement": s, "scope": "", "load_bearing": True, "held_since": 1.0, "scans": 3}


active = [stand("a", "I will harvest the nasturtiums before the moon wanes"),
          stand("b", "The harvest of nasturtiums is a kind of listening"),
          stand("c", "I will test the ants' path with a twig")]
before = json.dumps(active)
thought = "The night is cold. I didn’t harvest the nasturtiums. The cat slept."

assert stand_not_done.SWITCH in flow_switch.SWITCHES
switch(False)
assert stand_not_done.record(active, [], thought, "x", 2.0, tmp) == 0 and not LOG.exists()

switch(True)
assert stand_not_done.record(active, [], thought, "x", 2.0, tmp) == 1          # insight 'b' is not a deed stand
row = json.loads(LOG.read_text(encoding="utf-8").splitlines()[0])
assert row["stand_id"] == "a" and row["signals"] == ["own_words"] and row["record_only"] is True
assert row["thought"] == thought and row["said"][0]["sentence"] == "I didn't harvest the nasturtiums."
assert json.dumps(active) == before                                            # nothing changed or retired
assert stand_not_done.record(active, [], "I did not sleep.", "y", 3.0, tmp) == 0
drops = [{"id": "c", "why": "the ants are gone", "kind": "defeater", "relation": "abandons"},
         {"id": "a", "why": "x", "relation": "refines"}, "junk"]
assert stand_not_done.record(active, drops, "The ants left.", "z", 4.0, tmp) == 1
row = json.loads(LOG.read_text(encoding="utf-8").splitlines()[-1])
assert row["stand_id"] == "c" and row["signals"] == ["scan_abandons"] and row["stand_kind"] is None

# end to end through the scan: the row is written, the stand stays held, no ledger end event
cl._LEDGER, cl._ACTIVE = tmp / "ledger.jsonl", tmp / "active.json"
cl._SCAN_RAW_LOG, cl._OBSERVED = tmp / "raw.jsonl", tmp / "observed.jsonl"
cl._check_achievements = lambda a, *_: a
cl._spawn_deed_link_shadow = lambda *_: None
cl._save_active(active)
LOG.unlink()


async def fake(*_a, **_k):
    return {"new_commitment": None, "dissolutions": []}


asyncio.run(cl._scan_shadow_body(fake, [], thought, "e2e", {}))
assert len(LOG.read_text(encoding="utf-8").splitlines()) == 1
assert [c["id"] for c in cl._load_active()] == ["a", "b", "c"]
assert not cl._LEDGER.exists()
print("J-5606 OK")
