"""J-5047: co_recall_status survives a NUL-overwritten ledger row."""
import json, sys, tempfile, time
from pathlib import Path
import core
from core import memory_edges as me
assert str(Path(core.__file__).resolve()).startswith(str(Path(__file__).resolve().parents[1])), core.__file__

d = Path(tempfile.mkdtemp())
f = d / "co_recall_ledger.jsonl"
now = time.time()
good = lambda ids: json.dumps({"ts": now, "ids": ids, "n_ids": len(ids), "developed": 1, "source": "x"})
f.write_bytes((good(["aaaaaaaa1", "bbbbbbbb2"]) + "\n").encode() + b"\x00" * 40 + b"\n" +
              (good(["aaaaaaaa1", "cccccccc3"]) + "\n").encode())
me._CO_LEDGER = f
r = me.co_recall_status(days=1)
assert r.get("rows") == 2, r
print("PASS", r["rows"])
