"""J-6023 F0 retest: J-5963 reader with fixed modality wording (same pack, same schema). HTTP to :11433 only, no live writes.

Arms (fixed before any run; B is the primary arm, the rest are secondary):
  B  : wording, 'must / need to' -> "I want", temperature 0.2
  B2 : wording, 'must / need to' -> "I will", temperature 0.2
  C  : arm B wording, temperature 0
  D  : arm B wording, temperature 0.2, decoder constrained to the schema (json_schema)
--pack/--out read another pack (J-6140).
Writes <out>/frames_<arm>.jsonl (default docs/lab/J-6023_data) one line per call; a re-run skips lines already present.
"""
import argparse, json, sys, time, urllib.request, pathlib, importlib.util
R = pathlib.Path("C:/Nascence")
spec = importlib.util.spec_from_file_location("j5963", R / "scripts/J-5963_frame_run.py")
src = spec.loader.get_source("j5963")
base_sys = {}
exec(src.split("def call")[0], base_sys)  # reuse arm A's SYS and URL without running arm A
URL, SYS = base_sys["URL"], base_sys["SYS"]
OUT = R / "docs/lab/J-6023_data"

def wording(must):
    return (" The value of modality is exactly one of those six phrases, never other words copied from my sentence. "
            f'When my sentence says I must, I need to, I have to or I should, modality is "{must}". '
            'When it says I wonder or I wish, modality is "I might". '
            'When it only tells what I am, feel or keep doing, with nothing I set out to do, '
            'action_kind is "none" and modality is "I might".')

def obj(extra):
    s = {"agent": ["me", "someone else", "no one"],
         "action_kind": ["make a picture", "write a program", "go somewhere", "look at something", "take or fetch",
                         "tend or mend", "say or write to someone", "other", "none"],
         "modality": ["I will", "I want", "I might", "I would if", "I did", "I will not"],
         "figure": ["literal", "figure of speech"], "sure": ["certain", "fairly sure", "unsure", "guessing"]}
    props = {k: {"type": "string", "enum": v} for k, v in s.items()}
    props["action"] = {"type": "string"}; props["target"] = {"type": "string"}
    props.update(extra)
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}

SCHEMA = obj({"other_reading": {"anyOf": [{"type": "null"}, obj({})]}})
ARMS = {"B": ("I want", 0.2, False), "B2": ("I will", 0.2, False), "C": ("I want", 0.0, False), "D": ("I want", 0.2, True)}

def call(text, system, temp, constrained):
    user = f"I am Du. This is a sentence I just said: {text}\nI say plainly what I meant by it."
    fmt = ({"type": "json_schema", "json_schema": {"name": "frame", "strict": True, "schema": SCHEMA}}
           if constrained else {"type": "json_object"})
    body = {"model": "qwen3.5:9b", "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": fmt, "temperature": temp, "max_tokens": 400,
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"], time.time() - t

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("arms", nargs="+", choices=sorted(ARMS))
    ap.add_argument("--pack", default=str(R / "docs/lab/J-5963_data/test_pack.json"))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()
    OUT = pathlib.Path(a.out)
    OUT.mkdir(parents=True, exist_ok=True)
    pack = json.load(open(a.pack, encoding="utf-8"))
    for arm in a.arms:
        must, temp, con = ARMS[arm]
        path = OUT / f"frames_{arm}.jsonl"
        have = set()
        if path.exists():
            for l in open(path, encoding="utf-8"):
                d = json.loads(l)
                if not d["err"]:
                    have.add((d["id"], d["run"]))
        errs = 0
        with open(path, "a", encoding="utf-8") as f:
            for p in pack:
                for run in range(1, a.runs + 1):
                    if (p["id"], run) in have:
                        continue
                    try:
                        c, dt = call(p["text"], SYS + wording(must), temp, con); err = None
                    except Exception as e:
                        c, dt, err = "", 0, repr(e)[:80]; errs += 1
                    f.write(json.dumps({"id": p["id"], "run": run, "raw": c, "s": round(dt, 1), "err": err},
                                       ensure_ascii=False) + "\n"); f.flush()
        print("arm", arm, "done, errors", errs)
