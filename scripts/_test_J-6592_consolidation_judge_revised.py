"""J-6592: the revised consolidation judge. No model: call_node_json is replaced; rows go to a temp file."""
import asyncio, json, os, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import core.model_client as mc
from nodes import consolidation_judge_revised as j

cyc = ["Q: what is a fern? A: A fern unfolds slowly, from the base upward.", "A stone keeps its shape."]
assert j.quote_check("A fern unfolds slowly, from the base upward.", cyc) == (True, 1)
assert j.quote_check("NONE", cyc) == (False, None)
assert j.quote_check("the ocean is very wide and deep", cyc) == (False, None)
assert j.quote_check("fern", cyc) == (False, None) and j.quote_check(None, cyc) == (False, None)
for literal in ("The key to ... is", "The essence of ... is", "The secret of ... lies in"):
    assert literal not in j.REVISED_SYSTEM

async def fake(urls, system, user, served=None, **kw):
    assert system == j.REVISED_SYSTEM and "WISDOM: w" in user
    served.update({"url": urls[0], "model": "hot-model", "fallback": False})
    return {"claim": "c", "quote": "not in any cycle at all", "cycle": 1, "wisdom_supported": True, "why": "y"}

mc.call_node_json = fake
log = pathlib.Path(tempfile.mkdtemp()) / "r.jsonl"
row = asyncio.run(j.judge_revised("w", "[1] x", cyc, "id", ["a"], {"url": "u", "model": "bg-model"}, log_path=log))
assert row["pass_without_quote"] is True and row["quote_in_source"] is False and row["same_model_as_minter"] is False
assert json.loads(log.read_text(encoding="utf-8"))["minted_by"]["model"] == "bg-model"
os.environ.pop(j.FLAG, None)
tasks = set()
j.schedule("w", "s", cyc, "id", [], None, tasks)
assert not j.enabled() and not tasks
print("OK J-6592")
