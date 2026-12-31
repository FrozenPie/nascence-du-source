"""J-4919 test: moe_seat_benchmark speed/verdict against a fake llama-server (no model, no lock in the live tree)."""
import contextlib, json, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpu_lock, moe_seat_benchmark as M
gpu_lock.hold = lambda name: contextlib.nullcontext()   # never touch the shared lock dir in a test

class H(BaseHTTPRequestHandler):
    delay = 0.0
    def do_POST(self):
        import time; time.sleep(0.1)
        self.rfile.read(int(self.headers["Content-Length"]))
        b = json.dumps({"choices": [{"message": {"content": "ok"}}], "timings": {"prompt_n": 100, "prompt_per_second": 500, "predicted_n": 20,
                        "predicted_per_second": 40, "prompt_ms": 200}}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass

srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"
d = tempfile.mkdtemp()
for tag in ("cand", "inc"):
    sys.argv = ["x", "speed", "--backend", "openai", "--base", base, "--model", "m", "--tag", tag, "--out-dir", d, "--reps", "4", "--shapes", "560", "--sample-s", "1",
                "--bios", "DDR4 3200 test", "--pbo", "off", "--contend", "1" if tag == "cand" else "0"]
    M.main()
r = json.loads(Path(d, "cand_speed.json").read_text())
assert r["header"]["bios_ram"] == "DDR4 3200 test" and r["contend_background_calls"] >= 1
assert r["by_ctx"]["8192"]["560"]["stats"]["errors"] == 0
# incumbent slower by editing the stored wall: candidate 0.5x -> speed pass; 1.0x -> fail
r["hw_peak"]["swap_used_gb"] = 0; Path(d, "cand_speed.json").write_text(json.dumps(r))   # swap is host state, not under test
inc = json.loads(Path(d, "inc_speed.json").read_text())
inc["by_ctx"]["8192"]["560"]["stats"]["wall_p90"] = r["by_ctx"]["8192"]["560"]["stats"]["wall_p90"] * 2
inc["by_ctx"]["8192"]["560"]["stats"]["ttft_p90"] = 9
Path(d, "inc2.json").write_text(json.dumps(inc))
sys.argv = ["x", "verdict", "--candidate", f"{d}/cand_speed.json", "--incumbent", f"{d}/inc2.json", "--shape", "560"]
assert M.main() == 0
sys.argv = ["x", "verdict", "--candidate", f"{d}/cand_speed.json", "--incumbent", f"{d}/inc_speed.json", "--shape", "560"]
assert M.main() == 2
print("J-4919 TEST OK")
