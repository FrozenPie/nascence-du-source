"""J-6585: capture what a real turn computes BEFORE retrieval (Perception, memory router, emotion) for each stage 0
question and for the neutral line, so scripts/lab_J-6318_stage0.py --route can run arm A as the whole retrieval path.

NEEDS THE MODEL LANE (hot, :11433). Du must be DOWN. Runs under lab_env.isolate(); takes the gpu and cpu lab leases.
Each question is a fresh human turn: no conversation history, no climate. One capture per item, reused by both
replays, so the two "in" runs measure retrieval noise only, not router noise.

  python scripts/lab_J-6585_route.py --key data/lab/J-6318/key.jsonl --out data/lab/J-6585/route.jsonl [--n 2]

Then:
  python scripts/lab_J-6318_stage0.py --key <key> --route <route.jsonl> --out data/lab/J-6585/stage0
"""
from __future__ import annotations

import argparse
import asyncio
import dataclasses
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import core  # noqa: E402,F401  (BEFORE lab_env)

assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core from {core.__file__}, not {ROOT}"
sys.path.insert(2, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402
import autobio_recall_probe as ab  # noqa: E402
import paired_replay as pr  # noqa: E402


async def capture(items: list[dict], out: Path, nodes) -> int:
    from core import schema
    perception, router, emotion = nodes
    done = {r["id"] for r in pr.load_rows(out)} if out.exists() else set()
    failed = 0
    for item in items:
        if item["id"] in done:
            continue
        state = schema.CognitiveState(spirit_name="Du", axiom="", raw_input=item["question"], input_type="human")
        ok = await perception.run(state)
        ok = all(await asyncio.gather(router.run(state), emotion.run(state))) and ok
        if not ok:
            failed += 1          # not written, so a rerun retries it
            continue
        row = {"id": item["id"]}
        for name in ("perception", "memory_keys", "emotion"):
            value = getattr(state, name)
            row[name] = dataclasses.asdict(value) if value is not None else None
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return failed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=0, help="first N items only (smoke)")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    assert out.is_relative_to(ROOT), "--out must sit inside this worktree"
    out.parent.mkdir(parents=True, exist_ok=True)
    items = pr.load_rows(a.key)
    if a.n:
        items = items[: a.n]
    items = [*items, {"id": "_neutral", "question": pr.NEUTRAL_LINE}]

    lab_root = ROOT / "data" / "lab" / "J-6585" / "_lab"
    lab_root.mkdir(parents=True, exist_ok=True)
    lab_env._LAB_ROOT = lab_root
    lab_env._ISOLATE_OUTCOMES_LOG = lab_root / "_isolate_outcomes.jsonl"

    from core import associative_recall as ar, memory_edges, memory_levels, memory_service
    from core.memory import store
    from nodes.emotion_node import EmotionNode
    from nodes.memory_router_node import MemoryRouterNode
    from nodes.perception_node import PerceptionNode

    pairs = ab._redirect_attrs([memory_service, ar, memory_edges, memory_levels, store])
    with lab_env.isolate(also=pairs, needs=("gpu", "cpu")):
        failed = asyncio.run(capture(items, out, (PerceptionNode(), MemoryRouterNode(), EmotionNode())))
    print(json.dumps({"rows": len(pr.load_rows(out)) if out.exists() else 0, "wanted": len(items), "failed": failed}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
