"""J-6659 / D-1683: widened belief-ledger feed (temp-path ledger; item stores are stubbed)."""
import json, sys, tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
from core import belief_feed as bf, sensorium as s  # noqa: E402
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__

STORES = [("garden:", {"watering_can": {"place": "garden"}, "seed_tin": {"place": "wood"}},
           {"watering_can": ("watering can", "can"), "seed_tin": ("seed tin",)}, {"watering_can", "seed_tin"}),
          ("", {"poker": {"carried": True}, "clock": {"place": "study"}},
           {"poker": ("poker",), "clock": ("clock",)}, {"poker"})]
d = Path(tempfile.mkdtemp(prefix="J-6659_")) / "b.jsonl"
rows = lambda: [json.loads(x) for x in d.read_text(encoding="utf-8").splitlines()] if d.exists() else []
with mock.patch.object(bf, "_stores", lambda: STORES):
    bf.seen("You can hear it. The seed tin is not here, nor the clock.", "use", here="garden", path=d)
    assert rows() == [], rows()                       # absent things and the verb "can" are never noted
    bf.seen("You take the watering can and the poker.", "use", here="garden", path=d)
    assert {r["item_key"] for r in rows()} == {"garden:watering_can", "poker"}, rows()
    n = len(rows())
    bf.seen("The watering can.", "look", here="garden", path=d)
    assert len(rows()) == n                           # within GAP_S
    d.unlink()
    with mock.patch.object(s, "resting_clause_rendered", lambda a: True):
        bf.seen("The garden. By the cottage wall, something.", "look", here="garden", path=d)
    assert {r["item_key"] for r in rows()} == {"garden:watering_can"}, rows()
    assert bf.carryable_keys() == ["garden:watering_can", "garden:seed_tin", "poker"]
print("PASS J-6659 belief feed")
