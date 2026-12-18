"""J-5914: deep memory and the eye against a llama-server hot lane. Stub HTTP server on a random port, temp paths, no model.
Run: python scripts/_test_J5914_hot_llama_raw_senders.py"""
import json, os, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import image_eye, model_client as mc, scholar, schema

ANSWER = "The lighthouse at Pharos stood in the harbour of Alexandria for many centuries."
SEEN = []          # (path, body)
ENGINE = ["llama"]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN.append((self.path, body))
        want = "/v1/chat/completions" if ENGINE[0] == "llama" else "/api/chat"
        if self.path != want:                      # what each real server does with the other's route
            self.send_response(404); self.end_headers(); return
        msg = {"role": "assistant", "content": ANSWER}
        out = json.dumps({"choices": [{"message": msg}]} if ENGINE[0] == "llama" else {"message": msg}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers()
        self.wfile.write(out)


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]
url = f"http://127.0.0.1:{port}"
tmp = Path(tempfile.mkdtemp())
schema.SERVE_CHAINS["hot"] = [url]
mc._HOT_LLAMA_PORT, mc._HOT_SELF_CHECKED = f":{port}", True      # the stub plays :11433; no real-lane self check
scholar._DEEPMEM_LOG = tmp / "deep_memory_log.jsonl"
image_eye._ART, image_eye._LOG = tmp / "art", tmp / "eye_log.jsonl"
for k in ("NASCENCE_DEEPMEM_MEMO_ONLY", "NASCENCE_DEEPMEM_BACKOFF", "NASCENCE_DEEPMEM_FEED_CAP", "NASCENCE_EYE_SEAT"):
    os.environ.pop(k, None)

# deep memory, llama engine
os.environ["NASCENCE_HOT_LLAMA"] = "1"
got = scholar.consult_sync("What was the lighthouse of Alexandria?", caller="curiosity")
assert got and got[1] == ANSWER, (got, [p for p, _ in SEEN])
path, body = SEEN[-1]
assert path == "/v1/chat/completions" and body["max_tokens"] == 220 and body["temperature"] == 0.3
assert body["chat_template_kwargs"] == {"enable_thinking": False} and "response_format" not in body
assert "options" not in body and "think" not in body
llama_messages = body["messages"]

# deep memory, ollama engine: the old route and shape, same two messages
os.environ["NASCENCE_HOT_LLAMA"] = "0"; ENGINE[0] = "ollama"
got = scholar.consult_sync("What was the lighthouse of Alexandria?", caller="curiosity")
path, body = SEEN[-1]
assert got and got[1] == ANSWER and path == "/api/chat"
assert body["options"] == {"temperature": 0.3, "num_predict": 220} and body["think"] is False
assert body["messages"] == llama_messages

# the eye, llama engine: no request, one clear row, nothing stored
os.environ["NASCENCE_HOT_LLAMA"] = "1"; ENGINE[0] = "llama"; os.environ["NASCENCE_EYE"] = "live"
image_eye._ART.mkdir()
pic = image_eye._ART / "p1.webp"; pic.write_bytes(b"x")
n = len(SEEN)
assert image_eye.look_at(pic) is None and len(SEEN) == n, SEEN[n:]
rows = [json.loads(x) for x in image_eye._LOG.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 1 and rows[0]["event"] == "skipped" and "--mmproj" in rows[0]["why"], rows
assert not (image_eye._ART / "p1.eye.json").exists()

# the eye, ollama engine: unchanged
os.environ["NASCENCE_HOT_LLAMA"] = "0"; ENGINE[0] = "ollama"
from core import telemetry
telemetry.log_llm_latency = lambda *a, **k: None
rec = image_eye.look_at(pic)
assert rec and rec["perceptual_record"]["text"] == ANSWER and SEEN[-1][0] == "/api/chat"

srv.shutdown()
print("OK J-5914")
