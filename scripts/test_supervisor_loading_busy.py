"""J-6573 / F-7823: a loading (503) or busy llama-server is not restarted, and neither excuse is unbounded.
Stub HTTP servers on temp ports; restart() is replaced, so nothing real is started, stopped or killed."""
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import supervisor as sup

SPIN = ("import socket,sys\ns=socket.socket();s.bind(('127.0.0.1',0));s.listen()\n"
        "print(s.getsockname()[1],flush=True)\nwhile True: pass\n")


def stub(mode):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            if mode == "hang":
                time.sleep(2)
                return
            self.send_response(503)
            self.end_headers()

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def spec(port, **kw):
    sup.SERVERS.clear()
    sup.SERVERS["fake"] = {"port": port, "proc_match": "llama-server", "health_timeout": 0.5, **kw}
    sup._clear_excuses("fake")
    return {"fake": 0}


def sweeps(counts, n):
    return sum(len(sup.sweep(counts)) for _ in range(n))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        sup.EVENTS_LOG = Path(tmp) / "events.log"
        for name in ("_du_uptime_sample", "_record_probe"):
            setattr(sup, name, lambda *a: None)
        sup._stats.maybe_emit_summary = lambda: None
        sup._host_snapshot = lambda *a, **k: "(test)"
        sup._host_starved = lambda port: ""
        sup.restart = lambda name: None
        sup.LOADING_MAX_SWEEPS = 3

        srv = stub("503")
        c = spec(srv.server_port)
        assert sweeps(c, 3) == 0, "loading server restarted inside the bound"
        assert sweeps(c, 2) == 1, "stuck loading server never restarted"
        c = spec(srv.server_port, proc_match="python")
        assert sweeps(c, 2) == 1, "503 from a non-llama lane must still count"
        srv.shutdown()

        srv = stub("hang")
        real_cores = sup._server_cores
        sup._server_cores = lambda port, match: 4.0
        c = spec(srv.server_port, busy_max_s=600)
        assert sweeps(c, 4) == 0, "busy server restarted"
        sup._busy_since["fake"] -= 601
        assert sweeps(c, 2) == 1, "busy excuse is unbounded"
        c = spec(srv.server_port)
        assert sweeps(c, 2) == 1, "a lane without busy_max_s must behave as before"
        sup._server_cores = lambda port, match: 0.0
        c = spec(srv.server_port, busy_max_s=600)
        assert sweeps(c, 2) == 1, "idle and silent is a wedge"
        srv.shutdown()

        child = subprocess.Popen([sys.executable, "-c", SPIN], stdout=subprocess.PIPE, text=True)
        try:
            port = int(child.stdout.readline())
            cores = real_cores(port, "python")
            assert cores >= sup.BUSY_MIN_CORES, cores
        finally:
            child.kill()
    print("PASS test_supervisor_loading_busy")


if __name__ == "__main__":
    main()
