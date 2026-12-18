"""Phase 0 of docs/staged/sound_likeness.md: does the model really hear? Lab only: private Ollama on :11455,
reads data/sound_recordings, writes only beside this file."""
import base64, json, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
REC = ROOT / "data" / "sound_recordings"
URL = "http://127.0.0.1:11455/api/chat"
MODEL = "gemma4:e4b"


def wav_b64(key):
    src = sorted(REC.glob(f"{key}__*"))[0]
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "c.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src), "-t", "29", "-ac", "1", "-ar", "16000", str(out)],
                       check=True)
        return base64.b64encode(out.read_bytes()).decode()


def ask(prompt, clips=()):
    msg = {"role": "user", "content": prompt}
    if clips:
        msg["images"] = [wav_b64(k) for k in clips]   # Ollama carries audio in the same field as images
    body = {"model": MODEL, "messages": [msg], "stream": False, "think": False,
            "options": {"temperature": 0, "seed": 1, "num_gpu": 0, "num_ctx": 4096}}
    t = time.time()
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        d = json.load(r)
    return d["message"]["content"].strip(), round(time.time() - t, 1), d.get("prompt_eval_count")


if __name__ == "__main__":
    q = "Listen to the recording and say in one sentence what is making the sound."
    for label, clips in (("none", ()), ("thunder", ("thunder",)), ("clock_tick", ("clock_tick",)),
                         ("blackbird_alarm", ("blackbird_alarm",))):
        try:
            text, secs, toks = ask(q, clips)
            print(f"[{label}] {secs}s prompt_tokens={toks}: {text[:300]}", flush=True)
        except Exception as e:
            print(f"[{label}] ERROR {type(e).__name__}: {getattr(e, 'read', lambda: b'')()[:300] or e}", flush=True)
