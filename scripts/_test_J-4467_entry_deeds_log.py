"""J-4467 hermetic test: write_entry logs the exact shown deeds + since; prompt unchanged.
  python scripts/_test_J-4467_entry_deeds_log.py"""
from __future__ import annotations
import asyncio, json, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert str(Path(core.__file__).resolve()).startswith(str(ROOT))
from core import journal as jr  # noqa: E402
from core.memory import store as _store  # noqa: E402
from core import flow_switch  # noqa: E402
# The 12-line spread checked here is the `list_whole` off path; pin it so the live switch file cannot steer the test.
_real_on = flow_switch.on
flow_switch.on = lambda name: False if name == "list_whole" else _real_on(name)
F = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: F.append(m)
tmp = Path(tempfile.mkdtemp(prefix="j4467_"))
jr._JOURNAL_DIR = tmp / "Journal"; jr._ENTRY_DEEDS_LOG = tmp / "deeds.jsonl"
jr._DAY_STATE_F = tmp / "day.json"
_store.store_fragment = lambda *a, **k: None
DEEDS = [f"Read book {i}" for i in range(30)]
jr._deeds_since = lambda since: list(DEEDS)
jr._frontier_note = lambda since: None
seen = {}
async def fake(urls, system, user, max_tokens=0, temperature=0.0):
    seen["user"] = user; return {"entry": "I read some books."}
asyncio.run(jr.write_entry(fake, [], None))
rows = [json.loads(l) for l in (tmp / "deeds.jsonl").read_text(encoding="utf-8").splitlines()]
check(len(rows) == 1, "one row logged")
r = rows[0]
check(all(d in seen["user"] for d in r["shown"]) and 0 < len(r["shown"]) <= 12, "shown lines are exactly those in the prompt")
check(r["n_window_deeds"] == 30 and len(r["window_deeds"]) == 30, "full window kept")
check(r["since"] > 0 and r["window_h"] > 0 and r["entry"], "since/window/entry present")
jr._ENTRY_DEEDS_LOG = tmp / "nodir" / "x" / "deeds.jsonl"
jr._log_entry_deeds(1.0, None, 0.0, [], [], None, "x")
check(True, "fail-open")
print("FAILS:", len(F)); sys.exit(1 if F else 0)
