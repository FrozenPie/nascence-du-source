"""J-6185: J-5785's judge-shaped gate with phi4 in the seat (own hub :11447). Arms: real grounds, another item's grounds."""
import asyncio, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core import follow_line, telemetry
from core.model_client import call_node_json
telemetry.enter_lab_mode()
SRC = Path(__file__).parent / "J-5785_data"
D = Path(__file__).parent / "J-6185_data"
D.mkdir(exist_ok=True)
sys.path.insert(0, str(Path(__file__).parents[1] / "reviews" / "overnight_2026-12-18"))
from night_stop import should_stop
URL = "http://127.0.0.1:11447"
SYS = follow_line._JUDGE_A_SYS.split("When uncertain")[0] + (
    "Answer \"cannot_tell\" if the shown material does not let you decide. When the answer is \"no\" or \"cannot_tell\", "
    "say in \"missing\" the specific thing in the shown material that does not carry the claim. "
    "Answer ONLY JSON: {\"answer\": \"yes\" | \"no\" | \"cannot_tell\", \"missing\": \"...\"}")


async def main():
    items = json.loads((SRC / "items.json").read_text(encoding="utf-8"))
    # v2: the first run passed the shadow log's 220-character `q`; the whole question is in the return's head.
    end = '". You went looking in what you have lived and read.'
    for it in items:
        rt = it["return_text"]
        it["claim"] = rt[rt.index('"') + 1:rt.index(end)]
    path = D / "voice_whole.jsonl"
    done = {(r["n"], r["arm"]) for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())
            if "error" not in r["out"]} if path.exists() else set()
    with path.open("a", encoding="utf-8") as fh:
        for arm in ("real", "control"):
            for n, it in enumerate(items):
                if (n, arm) in done:
                    continue
                if should_stop():
                    return
                grounds = it["grounds"] if arm == "real" else items[(n + 20) % len(items)]["grounds"]
                user = f"CLAIM: {it['claim']}\n\nGROUNDS:\n{grounds}\n\nWHY: {it['why']}"
                t = time.time()
                try:
                    out = await call_node_json(URL, SYS, user, max_tokens=400, temperature=0.0, timeout=600)
                except Exception as e:
                    out = {"error": repr(e)}
                fh.write(json.dumps({"q_id": it["q_id"], "n": n, "arm": arm, "panel": it["panel"], "out": out,
                                     "s": round(time.time() - t, 1)}, ensure_ascii=False) + "\n")
                fh.flush()


sys.path.insert(0, r"C:\Users\USER\.claude\skills\job-queue")
from lab_env import isolate          # core is imported above
with isolate():
    asyncio.run(main())
