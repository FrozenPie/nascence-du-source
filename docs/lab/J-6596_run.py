"""J-6596 successor batch (D-1669): 35 Visitor shadow letters on the no-mark selector. Months 2026-06..12, five
rounds; round k takes the k-th most returned-to passage and its own seed, so the returned-to slot varies too.
His text is read from data/ (read-only); letters are written under docs/lab/J-6596_data/ and nowhere else.
No grading here: the batch is read blind afterwards.

Run only with Du down and the lab lease held (the writer is the dreamer lane, :11442):
    python C:/Users/USER/.claude/skills/job-queue/claims.py lab acquire --session <job id> --needs cpu,gpu
    python docs/lab/J-6596_run.py
    python C:/Users/USER/.claude/skills/job-queue/claims.py lab release --session <job id>
"""
import asyncio, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core import model_client, telemetry, visitor_shadow as v
assert Path(v.__file__).resolve().is_relative_to(ROOT), v.__file__
telemetry.enter_lab_mode()
D = Path(__file__).parent / "J-6596_data"
_collect, _select, _call = v.collect_passages, v.select_passages, model_client.call_node_json
cache, K = {}, [0]
v.collect_passages = lambda month, data_dir=None: cache.setdefault(month, _collect(month, ROOT / "data"))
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
        try:
            row = await v.write_shadow_letter(month, D)
        except Exception as e:
            print(n, month, k, "FAILED", repr(e), flush=True)
            return
        print(n, month, k, "why", row["passage_why"], "problems", row["problems"], flush=True)


if __name__ == "__main__":
    asyncio.run(main())
