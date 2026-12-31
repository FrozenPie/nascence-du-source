"""J-5644: a hub HTTP 500 body reaches the log, and a 200 logs nothing. No network, no model."""
import asyncio, logging, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import left_lane as ll


class _Resp:
    def __init__(self, status, body):
        self.status, self._body = status, body

    async def text(self):
        return self._body


class _Rows(logging.Handler):
    def __init__(self):
        super().__init__()
        self.rows = []

    def emit(self, record):
        self.rows.append(record.getMessage())


rows = _Rows()
ll.logger.addHandler(rows)
asyncio.run(ll._log_error_body(_Resp(200, "ok"), "essay-grade"))
assert not rows.rows, rows.rows
asyncio.run(ll._log_error_body(_Resp(500, '{"detail":"inference failed: Requested tokens exceed context window"}'), "essay-grade"))
assert len(rows.rows) == 1 and "500" in rows.rows[0] and "exceed context window" in rows.rows[0], rows.rows

src = (Path(__file__).resolve().parent / "nascence_cpu_server.py").read_text(encoding="utf-8")
for kind in ("chat", "generate"):
    assert f"[{kind}] inference failed (500)" in src, kind
print("OK J-5644")
