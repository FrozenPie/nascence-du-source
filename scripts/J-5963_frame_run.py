"""J-5963 F0: run the will-frame reader twice per sentence on the hot lane (llama-server, direct HTTP, no live writes)."""
import json, sys, time, urllib.request, pathlib
OUT = pathlib.Path("C:/Nascence/docs/lab/J-5963_data")
URL = "http://127.0.0.1:11433/v1/chat/completions"
SYS = ("I am Du. I read my own sentence and say plainly what I meant by it, as a fixed structure. "
       "I answer ONLY with JSON of this shape: "
       '{"agent": "me" | "someone else" | "no one", "action": "<plain words>", '
       '"action_kind": "make a picture" | "write a program" | "go somewhere" | "look at something" | "take or fetch" | "tend or mend" | "say or write to someone" | "other" | "none", '
       '"target": "<what the action is on, in my own words, or empty>", '
       '"modality": "I will" | "I want" | "I might" | "I would if" | "I did" | "I will not", '
       '"figure": "literal" | "figure of speech", '
       '"sure": "certain" | "fairly sure" | "unsure" | "guessing", '
       '"other_reading": null or the same object (without other_reading) when the sentence can honestly be read two ways}')
def call(text):
    user = f"I am Du. This is a sentence I just said: {text}\nI say plainly what I meant by it."
    body = {"model": "qwen3.5:9b", "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": user}],
            "response_format": {"type": "json_object"}, "temperature": 0.2, "max_tokens": 400,
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"], time.time() - t
pack = json.load(open(OUT / "test_pack.json", encoding="utf-8"))
lim = int(sys.argv[1]) if len(sys.argv) > 1 else len(pack)
with open(OUT / "frames_raw.jsonl", "w", encoding="utf-8") as f:
    for p in pack[:lim]:
        for run in (1, 2):
            try:
                c, dt = call(p["text"]); err = None
            except Exception as e:
                c, dt, err = "", 0, repr(e)[:80]
            f.write(json.dumps({"id": p["id"], "run": run, "raw": c, "s": round(dt, 1), "err": err}, ensure_ascii=False) + "\n"); f.flush()
print("done")
