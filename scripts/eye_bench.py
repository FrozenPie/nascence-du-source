"""Eye test for the drawing hand (docs/staged/drawing_hand.md): vision models describe the engine's test drawings.
Screening only: a keyword check against what each picture was prompted to show; descriptions are kept for a human or second-family read.
    python scripts/eye_bench.py --base http://127.0.0.1:11433 --models gemma4:12b,gemma4:e4b,qwen3.5:9b --out docs/lab/moe_bench/eye_bench.json
"""
import argparse, base64, json, time, urllib.request
from pathlib import Path
IMG = Path(__file__).resolve().parent.parent / "docs" / "lab" / "moe_bench" / "drawing"
CASES = {"t32_512x384_r0.png": ["cat", "window"], "t32_512x384_r1.png": ["desk", "candle", "book"], "t16_512x384_r0.png": ["desk", "candle", "book"], "t32_384x384_r0.png": ["hill", "tree"]}
ap = argparse.ArgumentParser(); ap.add_argument("--base", required=True); ap.add_argument("--models", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); res = {}
def post(url, p):
    req = urllib.request.Request(url, json.dumps(p).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=600).read().decode())
for m in a.models.split(","):
    rows = []
    for fn, kws in CASES.items():
        b64 = base64.b64encode((IMG / fn).read_bytes()).decode(); t0 = time.time()
        try:
            body = {"model": m, "stream": False, "keep_alive": "5m", "think": False,
                    "messages": [{"role": "user", "content": "Describe this picture in two sentences. Say what is in it and what medium it looks like.", "images": [b64]}],
                    "options": {"temperature": 0, "num_predict": 200, "num_ctx": 8192}}
            try: d = post(a.base + "/api/chat", body)
            except urllib.error.HTTPError as e:
                if e.code == 400: body.pop("think"); d = post(a.base + "/api/chat", body)
                else: raise
            txt = (d.get("message") or {}).get("content", "")
            rows.append({"image": fn, "wall_s": round(time.time() - t0, 1), "hits": [k for k in kws if k in txt.lower()], "of": kws, "text": txt})
        except Exception as e:
            rows.append({"image": fn, "error": repr(e)[:150]})
        print(m, fn, rows[-1].get("hits"), rows[-1].get("error", ""), flush=True)
    res[m] = rows
    try: post(a.base + "/api/generate", {"model": m, "keep_alive": 0, "prompt": ""})
    except Exception: pass
Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
