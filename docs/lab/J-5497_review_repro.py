"""J-5497: offline repro of review defects in core/procedures.py and hud/server.py. Temp paths only."""
import io
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core import procedures as p          # noqa: E402
from hud import server as s               # noqa: E402

t = Path(tempfile.mkdtemp(prefix="J-5497_"))
p._F, p._LOG, p._REFUSAL_KIND_SHADOW_LOG = t / "p.json", t / "log.jsonl", t / "shadow.jsonl"

# 1. a truncated ledger is read as empty and then overwritten
p.observe_hand("tea", "the kettle boils")
p.observe_hand("fire", "the fire catches")
p._F.write_text("\0" * 64, encoding="utf-8")
p.observe_hand("lamp", "the lamp is lit")
print("1 ledger after corrupt read:", list(p._load()["procedures"]))

# 2. rust moves an unused procedure to the head of known_text
now = time.time()
d = {"procedures": {}, "archive": []}
for name, age in (("old_unused", 20), ("used_yesterday", 1)):
    row = p._new(f"world:{name}", "world", name, "x")
    row.update(rung="persisted", confidence=0.6, last_ts=now - age * 86400)
    d["procedures"][row["key"]] = row
p._save(d)
p.rust(now)
print("2 known_text after rust:", p.known_text().rsplit(": ", 1)[-1])

# 3. a success within 30 min of the last credit does not clear a dock
p._F.unlink()
p.observe_hand("knot", "the knot holds")
p.observe_hand("knot", "the knot slips")
r = p.observe_hand("knot", "the knot holds")
print("3 after ok/slip/ok:", {k: r.get(k) for k in ("successes", "failures", "dock_pending", "last_outcome")})


# 4/5. HTTP handler without a socket
def call(path):
    h = s.HUDRequestHandler.__new__(s.HUDRequestHandler)
    h.wfile, h.request_version, h.requestline, h.command = io.BytesIO(), "HTTP/1.1", "GET " + path, "GET"
    h.client_address = ("127.0.0.1", 0)
    h.log_message = lambda *a: None
    try:
        h.handle_api(path.split("?")[0], {"limit": ["x"]} if "limit" in path else {})
        err = None
    except Exception as exc:
        err = type(exc).__name__
    return h.wfile.getvalue(), err


body, _ = call("/api/nope")
print("4 unknown path status lines:", [ln for ln in body.split(b"\r\n") if ln.startswith(b"HTTP/")])
body, err = call("/api/memory?limit=x")
print("5 bad limit:", body.split(b"\r\n")[0], "body bytes:", len(body.split(b"\r\n\r\n", 1)[-1]), "raised:", err)
