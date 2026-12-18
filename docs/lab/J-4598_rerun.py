"""J-4598: rerun the items that timed out at 120 s (600 s allowed) and judge the 15 extra known-bad gists the same way.
Run through J-4598_run.py (telemetry off). Writes only under docs/lab/J-4598_data/."""
import asyncio, json, sys
from pathlib import Path
from core import model_client
H = Path(__file__).resolve().parent / "J-4598_data"
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import gist_claims_score as s

_orig = model_client.call_node_json


async def _slow(*a, **k):
    k["timeout"] = 600
    return await _orig(*a, **k)


model_client.call_node_json = _slow
items, _ = s.load()
first = [json.loads(x) for x in (H / "judge_falcon.jsonl").read_text(encoding="utf-8").splitlines()]
late = {r["idx"] for r in first if r["claims"] is None}
URL = "http://127.0.0.1:11440"
extra = json.loads((H / "J-4598_known_bad_items.json").read_text(encoding="utf-8"))
asyncio.run(s.run(URL, [x for x in items if int(x["idx"]) in late], str(H / "judge_falcon_retry.jsonl")))
asyncio.run(s.run(URL, extra, str(H / "judge_falcon_extra.jsonl")))
print("done")
