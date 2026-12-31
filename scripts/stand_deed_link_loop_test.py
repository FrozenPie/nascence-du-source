"""J-5916 test: the deed-link shadow batch (core/stand_deed_link.py) must not hold the event loop.

Checks: the deeds are read once per batch, off the loop thread; the loop keeps ticking while that read is slow; and the
judged rows are the same ones a read per stand would give (including the 40-row cap, with stands of different age).

Hermetic: temp sqlite DB and temp logs only, stub judge, no network. Run:  python scripts/stand_deed_link_loop_test.py
"""
import asyncio
import sqlite3
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core.commitment_ledger as cl            # noqa: E402  (core BEFORE anything else)
import core.stand_deed_link as dl              # noqa: E402
import core.model_client as mc                 # noqa: E402
import core.schema as schema                   # noqa: E402
import core.done_when as dw                    # noqa: E402

for _m in (cl, dl):
    assert Path(_m.__file__).resolve().is_relative_to(ROOT), f"{_m.__name__} imported from {_m.__file__}, not {ROOT}"

TMP = Path(tempfile.mkdtemp(prefix="J5916_"))
DATA = TMP / "data"
(DATA / "memory").mkdir(parents=True)
cl._DIR = DATA
cl._LEDGER = DATA / "commitment_ledger.jsonl"
cl._SECOND_LOOK_LOG = DATA / "commitment_second_look_shadow.jsonl"
dw.STORE = DATA / "logs" / "done_when.jsonl"
dl._LOG = DATA / "logs" / "deed_link_shadow.jsonl"
schema.SERVE_CHAINS["judge_deed_link"] = ["http://stub.invalid"]

NOW = time.time()
con = sqlite3.connect(DATA / "memory" / "nascence.db")
con.execute("CREATE TABLE memory_fragments (id INTEGER PRIMARY KEY, content TEXT, origin TEXT, timestamp REAL)")
con.execute("CREATE TABLE activity_events (ts REAL, action_type TEXT, target TEXT)")
# 120 deeds, 100 s apart, alternating source: more than the 40-row cap reaches back from an old stand.
for i in range(120):
    ts = NOW - 100 * (i + 1)
    if i % 2:
        con.execute("INSERT INTO activity_events VALUES (?,?,?)", (ts, "read", f"book {i}"))
    else:
        con.execute("INSERT INTO memory_fragments (content, origin, timestamp) VALUES (?,?,?)",
                    (f"letter number {i}", "letter", ts))
con.commit()
con.close()

# ages: older than every deed, middling, very young (fewer than 3 deeds), no deed at all, never stamped
STANDS = [{"id": sid, "statement": f"I will write letter {sid}", "scope": "letters", "held_since": held}
          for sid, held in (("old", NOW - 90000), ("mid", NOW - 2050), ("young", NOW - 250),
                            ("none", NOW - 50), ("unstamped", None))]


async def fake_judge(*a, **k):
    await asyncio.sleep(0)
    return {"verdict": "unclear", "why": "stub"}


mc.call_node_json = fake_judge

FAILS = []


def check(label, cond):
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond:
        FAILS.append(label)


# reference: what a read per stand picks
dl._pairs = {}
EXPECTED = [(s["id"], c["ref"], c["content"]) for s in STANDS for c in dl._candidates(s, NOW)]

READS = []
_orig_read = cl._recent_enactments


def slow_read(since):
    READS.append(threading.current_thread() is threading.main_thread())
    time.sleep(0.4)
    return _orig_read(since)


cl._recent_enactments = slow_read


async def main():
    dl._pairs = None
    gap = 0.0
    done = False

    async def beat():
        nonlocal gap
        last = time.perf_counter()
        while not done:
            await asyncio.sleep(0.01)
            now = time.perf_counter()
            gap = max(gap, now - last)
            last = now

    t = asyncio.create_task(beat())
    await asyncio.sleep(0.05)
    out = await dl._run_batch(STANDS, "t")
    done = True
    await t
    return out, gap


rows, gap = asyncio.run(main())

check("the reference reaches every kind of stand", {e[0] for e in EXPECTED} == {"old", "mid", "young", "unstamped"})
check("same stand and candidate rows, same order, as a read per stand",
      [(r["stand_id"], r["candidate_ref"], r["candidate_text"]) for r in rows] == EXPECTED)
check(f"one deed read per batch (got {len(READS)})", len(READS) == 1)
check("the deed read runs off the event loop thread", bool(READS) and not any(READS))
check(f"the loop keeps ticking during the read (longest gap {gap:.3f}s)", gap < 0.25)

READS.clear()
rows2 = asyncio.run(dl._run_batch(STANDS, "t2"))
check("a second batch re-judges nothing", rows2 == [])


def boom(since):
    raise RuntimeError("db gone")


cl._recent_enactments = boom
dl._pairs = {}
check("a failed deed read fails open (no rows, no raise)", asyncio.run(dl._run_batch(STANDS, "t3")) == [])

print("FAILED: " + "; ".join(FAILS) if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
