"""J-5780 / D-1317: the 'seeded' active-imagination judge is gone; the first ('genuine') judge still logs.
Hermetic: temp log, stubbed judge_panel, no model, no live data."""
import asyncio
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import judge_panel as jp
from core import shadow_log as sl
from nodes import subconscious_node as sn

for name in ("_AI_JUDGE_V2_ON", "_AI_JUDGE_V2_LOG", "_AI_JUDGE_V2_SYSTEM",
             "_quoted_phrase_in_entry", "active_imagination_judge_v2_status"):
    assert not hasattr(sn, name), name
assert not hasattr(sn.SubconsciousNode, "_judge_active_imagination_seeded")
assert (ROOT / "docs" / "lab" / "P-0104" / "seeded_system_retired.txt").read_text(encoding="utf-8").startswith("/no_think")

calls = []


async def _stub(system, user, key, context=""):
    calls.append((key, context))
    return {"verdict": True, "how": "stub", "v1": True, "v2": True}


jp.rule_detail = _stub
sn._AI_JUDGE_LOG = Path(tempfile.mkdtemp()) / "v1.jsonl"
node = sn.SubconsciousNode.__new__(sn.SubconsciousNode)
asyncio.run(node._judge_active_imagination_novelty("paper", "tension", "an entry", 0.5))
assert calls == [("genuine", "active_imagination_novelty")], calls
assert len(sl.read_rows(sn._AI_JUDGE_LOG)) == 1
print("ALL OK J-5780")
