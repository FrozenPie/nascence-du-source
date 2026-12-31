"""J-6096 (F-7051): the stand second look (P-0116) sends statement and scope whole; only the log row is shortened.
Temp log path, fake model call. Exit 0 = pass."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import commitment_ledger as cl  # noqa: E402
from core import model_client, schema  # noqa: E402

assert Path(cl.__file__).resolve().parent == ROOT / "core", cl.__file__
sent = []


async def fake(lane, system, user, **kw):
    sent.append(user)
    return {"verdict": "stand", "kind": "practice", "why": "w"}


model_client.call_node_json = fake
schema.SERVE_CHAINS["judge_mixtral"] = schema.SERVE_CHAINS.get("judge_mixtral") or ["http://fake"]
cl._SECOND_LOOK_LOG = Path(tempfile.mkdtemp()) / "second_look.jsonl"
stmt = "I will " + "keep reading slowly " * 40 + "END-STATEMENT"
scope = "about " + "the long book " * 30 + "END-SCOPE"
asyncio.run(cl._second_look({"id": "s1", "statement": stmt, "scope": scope}, "c1"))
assert sent == [f"SENTENCE: {stmt}\nABOUT: {scope}"], sent
row = json.loads(cl._SECOND_LOOK_LOG.read_text(encoding="utf-8").splitlines()[0])
assert row["second_look"] == "stand" and row["kind"] == "practice", row
assert len(row["statement"]) <= 300 and len(row["scope"]) <= 120, "log row stays shortened"
print("J-6096 second look whole-text test PASS")
