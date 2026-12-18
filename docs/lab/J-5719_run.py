"""J-5719: 20 Visitor shadow letters (months 2026-06..12, up to three passage seeds each) and their stance grades.
His text is read from data/ (read-only); letters and grades are written under docs/lab/J-5719_data/."""
import asyncio, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core import model_client, peers, telemetry, visitor_shadow as v
telemetry.enter_lab_mode()
D = Path(__file__).parent / "J-5719_data"
_collect, _select, _call = v.collect_passages, v.select_passages, model_client.call_node_json
cache, K = {}, [0]
v.collect_passages = lambda month, data_dir=None: cache.setdefault(month, _collect(month, ROOT / "data"))
v.select_passages = lambda p, seed: _select(p, seed if K[0] == 0 else f"{seed}:{K[0]}")


async def _slow(*a, **k):
    k["timeout"] = max(900, k.get("timeout", 0))
    return await _call(*a, **k)


model_client.call_node_json = _slow


async def main():
    plan = [(f"2026-{m:02d}", k) for k in range(3) for m in range(6, 13)][:20]
    for n, (month, k) in enumerate(plan, 1):
        if len(v._log_rows(D)) >= n:
            continue
        K[0] = k
        try:
            row = await v.write_shadow_letter(month, D)
        except Exception as e:
            print(n, month, k, "FAILED", repr(e), flush=True)
            return
        print(n, month, k, "problems", row["problems"], flush=True)
    for row in v._log_rows(D):                      # grading after writing, so the two hubs do not compete
        ok = await peers._stance_compliance_judge(v.VISITOR_ID, row["letter"], "")
        with (D / "grades.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"letter_no": row["letter_no"], "honoured": ok, "detail": peers._STANCE_JUDGE_DETAIL.get({}) if ok is not None else None,
                                "code_problems": row["problems"]}, ensure_ascii=False) + "\n")


asyncio.run(main())
