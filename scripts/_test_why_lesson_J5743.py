"""J-5743: the why lesson and its replay ablation, on temp paths with a fake model and a fake embedder."""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core import flow_switch, mood, sensorium            # noqa: E402
from core.memory import store                            # noqa: E402
from nodes.idle_thought import attempt_why_lesson as wl  # noqa: E402
import why_lesson_ablation as ab                         # noqa: E402

FAILS: list = []


def check(name: str, ok) -> None:
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


BOOK = ("front\n\nYou see, then, in the first instance, that a beautiful cup is formed. A current in one\n\n"
        "direction makes it lop-sided. The current keeps the\n\nexterior of the candle cool. No fuel after.\n")
CALLS: list = []


async def fake(url, system, user, **kw):
    CALLS.append((url, system, user))
    if kw.get("served") is not None:
        kw["served"]["url"] = url
    if system == wl.ATTEMPTS_SYSTEM:
        return {"accounts": ["wax is far", "wax is hard " + "x" * 3000, "air cools"]}
    if system == wl.GAPS_SYSTEM:
        return {"gaps": ["g1", "g2", "g3"]}
    if system == wl.CONSOLIDATE_SYSTEM:
        return {"standing": "STANDING"}
    if system == wl.TRANSFER_SYSTEM:
        return {"answer": "DRAUGHT" if "STANDING" in user else "no idea"}
    if system == ab.INSTRUCT_SYSTEM:
        return {"note": "NOTE"}
    if system == ab.MARK_SYSTEM:
        return {"uses_one_sided_cooling": "DRAUGHT" in user}
    return {}


def run(coro):
    return asyncio.run(coro)


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="J-5743_"))
    wl._STATE, wl._LOG = tmp / "state.json", tmp / "log.jsonl"
    wl._BOOK, wl._READING = tmp / "The_Chemical_History_of_a_Candle.txt", tmp / "reading_state.json"
    wl._BOOK.write_text(BOOK, encoding="utf-8")
    store.DB_PATH = tmp / "mem.db"
    store._embed = lambda t: np.ones(384, dtype=np.float32) / np.sqrt(384).astype(np.float32)
    store.init_db()
    mood.current_vec = lambda: None
    mood.current_valence = lambda: 0.0
    mood.current_felt = lambda: ""
    where = ["study"]
    sensorium.where = lambda: where[0]
    sensorium.state.clear()
    sensorium.state["study"] = {"candle_lit": True}
    on = [False]
    flow_switch.on = lambda name: on[0] and name == "why_lesson"

    check("off: no slot, no call, no write",
          run(wl.attempt_why_lesson(fake, "u")) is False and not CALLS and not wl._LOG.exists())
    on[0] = True
    sensorium.state["study"]["candle_lit"] = False
    check("gate: no candle", run(wl.attempt_why_lesson(fake, "u")) is False and not CALLS)
    sensorium.state["study"]["candle_lit"] = True
    where[0] = "garden"
    check("gate: elsewhere", run(wl.attempt_why_lesson(fake, "u")) is False and not CALLS)
    where[0] = "study"
    wl._READING.write_text(json.dumps({"C:\\x\\The_Chemical_History_of_a_Candle.txt": {}}), encoding="utf-8")
    check("gate: book read", run(wl.attempt_why_lesson(fake, "u")) is False and not CALLS)
    wl._READING.unlink()
    p = wl.passage()
    check("passage whole, start to end", p.startswith("You see, then") and p.endswith("candle cool.")
          and "lop-sided" in p and "No fuel" not in p)

    check("lesson takes the slot", run(wl.attempt_why_lesson(fake, "u")) is True and len(CALLS) == 3)
    check("passage served whole at consolidation only", p in CALLS[2][2] and p not in CALLS[0][2] + CALLS[1][2])
    st = json.loads(wl._STATE.read_text(encoding="utf-8"))
    c = store._connect()
    row = c.execute("SELECT content, origin, keywords FROM memory_fragments WHERE fragment_id=?",
                    (st["fragment_id"],)).fetchone()
    c.close()
    check("one school fragment, long account whole",
          row and row[1] == "school" and "x" * 3000 in row[0] and "STANDING" in row[0] and "candle why lesson" == row[2])
    check("same day: nothing more", run(wl.attempt_why_lesson(fake, "u")) is False and len(CALLS) == 3)

    st["day"] = "2000-01-01"
    wl._STATE.write_text(json.dumps(st), encoding="utf-8")
    check("later day: transfer", run(wl.attempt_why_lesson(fake, "u")) is True and len(CALLS) == 4)
    check("transfer recalls the lesson, serves no passage", "STANDING" in CALLS[3][2] and p not in CALLS[3][2])
    log = [json.loads(x) for x in wl._LOG.read_text(encoding="utf-8").splitlines()]
    check("log carries recalled ids", log[-1]["lesson_recalled"] is True and st["fragment_id"] in log[-1]["recalled_ids"])
    check("once ever", run(wl.attempt_why_lesson(fake, "u")) is False and len(CALLS) == 4)

    wl._STATE.write_text("{broken", encoding="utf-8")
    check("broken state does not repeat the lesson", run(wl.attempt_why_lesson(fake, "u")) is False and len(CALLS) == 4)
    wl._STATE.write_text(json.dumps(st), encoding="utf-8")

    # ablation: recall in-process here (the real script uses one child per arm)
    live = store.DB_PATH

    def child(db, want):
        store._POOL = store._PoolState()
        keep, store.DB_PATH = store.DB_PATH, db
        try:
            return ab.recall_here(db, want)
        finally:
            store.DB_PATH = keep

    ab.recall_in_child = child
    before = live.stat().st_size, live.stat().st_mtime_ns
    res = run(ab.run(fake, "w", "m", tmp / "out", live, wl._STATE))
    check("arms: A recalls and carries, B does not",
          res.get("A") == 20 and res.get("B") == 0 and res.get("A_recalled") == 20 and res.get("C") == 0
          and res.get("result") == "memory_carries_it")
    check("source db untouched", before == (live.stat().st_size, live.stat().st_mtime_ns))
    check("pass lines", ab.verdict(17)["result"] == "item_too_easy"
          and ab.verdict(0, 20, 0, 0, 14)["result"] == "read_path_failed"
          and ab.verdict(0, 8, 4, 0, 20)["result"] == "memory_does_not_carry_it"
          and "not extended" in ab.verdict(0, 9, 4, 6, 15)["next"]
          and "struggle-first" in ab.verdict(0, 9, 4, 5, 15)["next"])
    try:
        run(ab.run(fake, "same", "same", tmp / "o2", live, wl._STATE))
        check("marker differs from writer", False)
    except SystemExit:
        check("marker differs from writer", True)
    print(f"{len(FAILS)} failures; temp {tmp}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
