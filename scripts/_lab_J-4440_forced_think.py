"""J-4440 lab: forced licensed (think=true) Critic and Executive calls through the REAL call_node_json path.

Replays the most recent real human-turn Critic and Executive prompts (read-only from the live training logs)
through core.model_client.call_node_json with think=True, exactly as NodeBase.run passes a think licence
(same base_urls, max_tokens, temperature, default retries), then once more with think=False as the control.
Reads: did think=true return parsed JSON without the J-2852 downgrade, what num_predict did the gearbox ask
for, and the per-call latency and eval counts from the lab copy of llm_latency.jsonl.

Writes only under docs/lab/J-4440_data/ in this worktree (plus lab_env's own sandbox dir for the empty DB).
Never writes a live data file. Hot lane only: no failover onto another agent's hub.

  python scripts/_lab_J-4440_forced_think.py [--n 3]
"""
from __future__ import annotations
import argparse, asyncio, json, logging, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (core BEFORE lab_env)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
assert "wt_J-4440" in str(ROOT), ROOT
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT)

from core import model_client as mc, telemetry as tel, speech_timing_shadow as sts  # noqa: E402

OUT = ROOT / "docs" / "lab" / "J-4440_data"
LIVE_TRAINING = Path("C:/Nascence/data/training")   # READ ONLY
HOT = "http://127.0.0.1:11433"


class Capture(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.INFO)
        self.lines: list[str] = []

    def emit(self, record):
        try:
            self.lines.append(f"{record.levelname} {record.getMessage()}")
        except Exception:
            pass


def recent_human_rows(node: str, n: int) -> list[dict]:
    p = LIVE_TRAINING / f"{node}.jsonl"
    size = p.stat().st_size
    with open(p, "rb") as f:                       # read-only tail
        f.seek(max(0, size - 12_000_000))
        blob = f.read().decode("utf-8", errors="replace")
    rows, seen = [], set()
    for line in reversed(blob.splitlines()):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("input_type") != "human" or not r.get("user_prompt") or not r.get("system_prompt"):
            continue
        if r.get("cycle_id") in seen:
            continue
        seen.add(r.get("cycle_id"))
        rows.append(r)
        if len(rows) >= n:
            break
    return rows


async def one_call(node, row, think: bool, cap: Capture) -> dict:
    cap.lines.clear()
    served: dict = {}
    t0 = time.time()
    res = {"node": node.node_id, "cycle_id": row.get("cycle_id"), "think": think,
           "prompt_chars": len(row["user_prompt"]), "system_chars": len(row["system_prompt"]),
           "max_tokens": node.max_tokens}
    try:
        data = await mc.call_node_json([HOT], row["system_prompt"], row["user_prompt"],
                                       max_tokens=node.max_tokens, temperature=node.base_temperature,
                                       think=think, served=served)
        res.update(ok=True, keys=sorted(data.keys()), output_chars=len(json.dumps(data, ensure_ascii=False)))
        out_row = {"ts": time.time(), "cycle_id": row.get("cycle_id"), "node": node.node_id,
                   "input_type": "human", "user_prompt": row["user_prompt"], "output": data,
                   "think": think, "lab": "J-4440"}
        with open(OUT / "training" / f"{node.node_id}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(out_row, ensure_ascii=False) + "\n")
    except Exception as exc:
        res.update(ok=False, error=repr(exc))
    res["secs"] = round(time.time() - t0, 1)
    res["served"] = served
    res["gearbox"] = [l for l in cap.lines if "System-2 engaged" in l]
    res["downgraded"] = any("returned no parseable content" in l for l in cap.lines)
    res["parse_fail_lines"] = sum(1 for l in cap.lines if "JSON parse failed" in l)
    res["transport_errors"] = [l for l in cap.lines if "transport error" in l]
    return res


async def main_async(n: int) -> list[dict]:
    from nodes.critic_node import CriticNode
    from nodes.executive_node import ExecutiveNode
    cap = Capture()
    lg = logging.getLogger("nascence.model_client")
    lg.setLevel(logging.INFO)
    lg.addHandler(cap)
    results = []
    for node in (CriticNode(), ExecutiveNode()):
        print(f"[{node.node_id}] base_urls={node.base_urls} max_tokens={node.max_tokens} "
              f"temp={node.base_temperature}", flush=True)
        for row in recent_human_rows(node.node_id, n):
            for think in (True, False):
                r = await one_call(node, row, think, cap)
                results.append(r)
                print(json.dumps({k: v for k, v in r.items() if k != "keys"}, ensure_ascii=False), flush=True)
                (OUT / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False),
                                                  encoding="utf-8")
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()
    (OUT / "training").mkdir(parents=True, exist_ok=True)
    # telemetry and speech-timing rows go to the lab output dir, never a live data file
    for attr in ("_CALLS", "_LAT", "_JSONFAIL", "_BREAKER", "_STATIONS"):
        setattr(tel, attr, OUT / getattr(tel, attr).name)
    sts._LOG = OUT / "speech_timing_shadow.jsonl"
    print("model", mc._model_for(HOT), "num_ctx", mc._num_ctx_for(HOT), flush=True)
    with lab_env.isolate(db="empty"):
        results = asyncio.run(main_async(a.n))
    lat = []
    p = OUT / "llm_latency.jsonl"
    if p.exists():
        lat = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    trows = [r for r in lat if r.get("t")]
    summ = {
        "think_calls": sum(1 for r in results if r["think"]),
        "think_ok": sum(1 for r in results if r["think"] and r["ok"]),
        "think_downgraded": sum(1 for r in results if r["think"] and r["downgraded"]),
        "think_secs": [r["secs"] for r in results if r["think"]],
        "plain_secs": [r["secs"] for r in results if not r["think"]],
        "latency_rows": len(lat), "latency_think_rows": len(trows),
        "think_row_s": [r.get("s") for r in trows], "think_row_ec": [r.get("ec") for r in trows],
        "think_row_ok": [r.get("ok") for r in trows],
    }
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print("SUMMARY", json.dumps(summ), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
