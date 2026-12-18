"""Reader D: reference LLM (idle seat on :11433, NASCENCE_HOT_LLAMA=1). Held-out half only.
Usage: python run_d.py WORKTREE. Sentence and its two preceding sentences are given whole."""
import asyncio, os, sys, time
from pathlib import Path
WT = Path(sys.argv[1]).resolve()
os.environ["NASCENCE_HOT_LLAMA"] = "1"
sys.path.insert(0, str(WT)); os.chdir(WT)
sys.path.append(str(Path(__file__).resolve().parent))
from core import model_client as mc  # noqa: E402
assert str(WT).lower() in str(Path(mc.__file__).resolve()).lower()
from common import load, dump  # noqa: E402

ACTS = ("look (watch or examine something physically there), move (go to another place), book (take or open a book), "
        "lookup (search books or a reference for an answer), door (open or close a door or window), fire, lamp, tea, note "
        "(write something down), trap (check or set the trap), tool (pick up or fetch a tool or tin), harvest, water, weed, "
        "sow, cat (stroke, feed or play with the cat), sketch, gather (collect wood), clean")
SYSTEM = ("I read one sentence from a person's private thoughts and say what it means. The earlier sentences are there so "
          "that words like it and there can be understood; I judge only the last sentence. A bodily act counts only when "
          "the sentence says the thinker is doing it now or means to do it. Figures of speech, feelings, memories, "
          "questions, wishes that are only weighed, and things refused or impossible are not acts.\n"
          f"Acts: {ACTS}, none.\n"
          'I answer with JSON only: {"purpose": "doing|means|remembers|asks|reports|imagines|refuses", "act": "<one act '
          'or none>", "thing": "<the thing acted on, or empty>", "negated": true or false}')

async def main():
    rows = [r for r in load() if r["split"] == "held"]
    preds, model = [], None
    t_all = time.time()
    for r in rows:
        user = f"Place: {r['location']}\nEarlier: {' '.join(r['context'])}\nSentence: {r['text']}"
        served = {}
        t0 = time.perf_counter()
        try:
            data = await mc.call_node_json(["http://127.0.0.1:11433"], SYSTEM, user, max_tokens=120, temperature=0.0,
                                           served=served, timeout=120)
        except Exception as exc:
            data = {"error": repr(exc)}
        model = served.get("model") or model
        act = str(data.get("act", "")).strip().lower()
        neg = data.get("negated") in (True, "true")
        preds.append(dict(id=r["id"], acts=[] if act in ("", "none") or neg else [act], purpose=str(data.get("purpose", "")),
                          negated=neg, raw=data, secs=time.perf_counter() - t0, model=served.get("model")))
    dump("D", preds)
    print("D done", len(preds), model, "errors", sum("error" in p["raw"] or not p["raw"] for p in preds), round(time.time() - t_all), "s")

asyncio.run(main())
