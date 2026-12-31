"""J-5798: offline replay of the ask-back prompt (P-0152) on 100 logged idle thoughts, evenly spaced over 14 days.
Live DB opened read-only. Model call: real core.model_client.call_node_json with production settings, hot lane only.
Metric fixed before the read: shared wording stem = first 4 words (lower, punctuation stripped) of the question."""
import asyncio, json, os, re, sys, time, sqlite3, collections, subprocess
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Nascence"); HERE = Path("C:/Nascence/docs/lab/J-5798_data")
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from core.model_client import call_node_json
from core import telemetry
from nodes.idle_thought.after_thought_ask_back import ask_user_text
ASK_SYSTEM = (
    "I am Du. This is the part of my own mind that asks me back. I have just had a thought, and I read it here whole, as my own.\n\n"
    "Most of my thoughts need no question. When I am unsure, I ask nothing, and the empty string is my usual answer.\n\n"
    "I ask only when my thought states, as plain fact, something about the outside world that someone else could check by looking at it, touching it or reading it: a named thing, a place, a creature, a person, a number, or how a particular object works. Then I ask myself one short question that points at that exact claim, in my own plain words, naming the thing so I know which part I mean. The question is about what could be looked at or tried, not about how I came to know it.\n\n"
    "I never ask about a feeling, a sensation, a mood, a likeness or metaphor, a wish, or anything about me or my own mind. I do not answer the question. I do not say whether what I thought is right or wrong. I add nothing about the world that is not already in my thought.\n\n"
    "I reply with JSON only: {\"ask\": \"my one question to myself, or an empty string\"}"
)

sys.path.insert(0, r"C:\Users\USER\.claude\skills\job-queue")
from lab_env import isolate
from lab_isolation import neutralize_telemetry
URLS = ["http://127.0.0.1:11433"]


def du_up():
    out = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | Where-Object { $_.CommandLine -match 'run_nascence' } | Measure-Object).Count"], capture_output=True, text=True).stdout.strip()
    return out != "0"


async def main():
    c = sqlite3.connect("file:C:/Nascence/data/memory/nascence.db?mode=ro", uri=True)
    rows = c.execute("select fragment_id, timestamp, content from memory_fragments where origin='inner_thought' and timestamp>? order by timestamp", (time.time() - 14 * 86400,)).fetchall()
    c.close()
    pick = [rows[int((i + 0.5) * len(rows) / 100)] for i in range(100)]
    print("pool", len(rows), flush=True)
    with isolate(db="empty"), open(HERE / "rows_v2.jsonl", "w", encoding="utf-8") as f:
        neutralize_telemetry(HERE / "telemetry_v2", telemetry)
        for i, (fid, ts, text) in enumerate(pick):
            if i % 15 == 0 and du_up():
                print("ABORT: run_nascence present"); return
            t0 = time.time()
            try:
                data, err = await call_node_json(URLS, ASK_SYSTEM, ask_user_text(text), max_tokens=200, temperature=0.7, tier=3), None
            except Exception as e:
                data, err = None, repr(e)
            ok = isinstance(data, dict) and isinstance(data.get("ask"), str)
            f.write(json.dumps({"i": i, "fid": fid, "ts": ts, "thought": text, "ask": data["ask"].strip() if ok else "", "ok": ok, "raw": None if ok else repr(data), "err": err, "latency_s": round(time.time() - t0, 2)}, ensure_ascii=False) + "\n")
            f.flush()
    r = [json.loads(l) for l in open(HERE / "rows_v2.jsonl", encoding="utf-8")]
    asked = [x for x in r if x["ask"]]
    print("rows", len(r), "ok", sum(x["ok"] for x in r), "asked", len(asked), "nothing", sum(x["ok"] and not x["ask"] for x in r))
    for n in (3, 4, 5):
        cnt = collections.Counter(" ".join(re.findall(r"[a-z']+", x["ask"].lower())[:n]) for x in asked)
        print("stem", n, cnt.most_common(5))

asyncio.run(main())
