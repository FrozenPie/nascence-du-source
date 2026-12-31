"""J-6765 (D-1736): the J-6596 batch again (same months, ranks and seeds) with "inconsistent between two passages"
dropped from the challenge line, so the 35 letters pair with J-6596's. December is cut at 2026-12-28 (what J-6596
saw), and every selection is checked against J-6596's passage ids before the writer is called. Du down, lab lease
held; runs inside lab_env.isolate(db="empty"). Output only under docs/lab/J-6765_data/."""
import asyncio, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (core BEFORE lab_env)
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import json, lab_env  # noqa: E402
from core import model_client, telemetry, visitor_shadow as v
assert Path(v.__file__).resolve().is_relative_to(ROOT), v.__file__
telemetry.enter_lab_mode()
D = Path(__file__).parent / "J-6765_data"
_collect, _select, _call = v.collect_passages, v.select_passages, model_client.call_node_json
cache, K = {}, [0]
v.collect_passages = lambda month, data_dir=None: cache.setdefault(
    month, [p for p in _collect(month, ROOT / "data") if p["date"] <= "2026-12-28"])
OLD = [json.loads(l)["passage_ids"] for l in
       (D.parent / "J-6596_data" / "visitor_shadow" / "letters.jsonl").read_text(encoding="utf-8").splitlines()]
v.select_passages = lambda p, seed: _select(p, f"{seed}:{K[0]}", returned_rank=K[0])


async def _slow(*a, **k):
    k["timeout"] = max(900, k.get("timeout", 0))
    return await _call(*a, **k)


model_client.call_node_json = _slow


async def main():
    plan = [(f"2026-{m:02d}", k) for k in range(5) for m in range(6, 13)]
    for n, (month, k) in enumerate(plan, 1):
        if len(v._log_rows(D)) >= n:
            continue
        K[0] = k
        ids = [p["id"] for p in v.select_passages(v.collect_passages(month), f"{v.VISITOR_ID}:{month}")]
        assert ids == OLD[n - 1], (n, month, k, "selection does not pair")
        try:
            row = await v.write_shadow_letter(month, D)
        except Exception as e:
            print(n, month, k, "FAILED", repr(e), flush=True)
            return
        print(n, month, k, "why", row["passage_why"], "problems", row["problems"], flush=True)


if __name__ == "__main__":
    with lab_env.isolate(db="empty"):
        asyncio.run(main())
