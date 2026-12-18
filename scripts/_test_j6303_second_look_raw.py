"""J-6303: an unparsed second-look reply is kept on its log row. No model, temp log."""
import asyncio, json, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import commitment_ledger as cl, model_client as mc, schema

tmp = Path(tempfile.mkdtemp())
cl._SECOND_LOOK_LOG = tmp / "sl.jsonl"
schema.SERVE_CHAINS["judge_mixtral"] = ["fake"]
REPLIES = [{"verdict": "STAND.", "why": "x" * 400}, {"verdict": "stand", "kind": "deed", "why": "y"}, {}]


async def fake(*a, **k):
    return REPLIES.pop(0)


mc.call_node_json = fake
for _ in range(3):
    asyncio.run(cl._second_look({"id": "a1", "statement": "I am the membrane.", "scope": "self"}, "c1"))
rows = [json.loads(l) for l in cl._SECOND_LOOK_LOG.read_text(encoding="utf-8").splitlines()]
assert rows[0]["error"] == "unparsed" and rows[0]["raw"] == {"verdict": "STAND.", "why": "x" * 400}, rows[0]
assert rows[1]["second_look"] == "stand" and "raw" not in rows[1], rows[1]
assert rows[2]["error"] == "no_reply" and "raw" not in rows[2], rows[2]
print("ALL PASS")
