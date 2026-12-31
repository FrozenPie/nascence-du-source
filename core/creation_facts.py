"""Creation-time facts, recorded at the moment a thing is written (J-5957, plan knowledge, D-1479; switch `creation_facts`).

Founder 2026-12-11: "We need to start recording the cycle id ... lots of new things we need to start recording with
dux1 in mind." Record only: nothing here is read by recall, ranking, a prompt or any behaviour. DEFAULT OFF.

One side table `creation_facts` in the memory database, one row per item `kind:id` (kind 'fragment' for every memory
row; other writers may call `note` for their own kinds), written once and never changed:
  cycle_id     a thought cycle id (which one, and how sure, is `cycle_basis`), or NULL
  cycle_basis  'thread'  written inside that cycle while it was open: by the code that started it, or by a task or
                         `asyncio.to_thread` call it started (the id is certain)
               'ambient' written while that cycle was open, but not from inside it, e.g. an idle-thought task running
                         between the cycle's awaits, or a plain thread (a hint, never a join key)
               'after'   no cycle was open; the id is the last cycle that had started (never a join key)
               'none'    no cycle has started in this process (cycle_id NULL)
               'backfill' written afterwards by scripts/J-6492_creation_facts_backfill.py for a row whose writer
                         skipped this table (F-7718): cycle, moment and thread are NULL because they were never
                         known; site is the writer and ts is the item's own first-write time, not the backfill time

  Cutoff (J-6156, F-7179): before the fix nothing closed a cycle and 'thread' was stamped on rows written long after
  it. Read every 'thread' row with ts < 1797398419 (2026-12-16 18:20 NZ) as 'ambient'; if Du was booted again before this
  code was merged, so is every 'thread' row up to the first boot that has it. Those rows are not edited.
  moment_mid   the bound moment's id (core.moment.current()), moment_ts its timestamp; NULL when none
  site         module.function that asked for the write (the store's own frames skipped)
  thread       name of the writing thread
  ts           when the row was written

A fact that is not known is left NULL, never guessed. No column is added to memory_fragments (a 1.3 GB table) and
recall reads nothing from here. Every function is fail-open and does nothing while the switch is off.
"""
from __future__ import annotations

import contextvars
import logging
import sys
import threading
import time

logger = logging.getLogger("nascence.creation_facts")

SWITCH = "creation_facts"
_SKIP_FRAMES = ("store_fragment", "_store_fragment", "on_write", "stamp_fragment")

_SCHEMA = ("CREATE TABLE IF NOT EXISTS creation_facts (kind TEXT NOT NULL, id TEXT NOT NULL, cycle_id TEXT, "
           "cycle_basis TEXT, moment_mid TEXT, moment_ts REAL, site TEXT, thread TEXT, ts REAL, "
           "PRIMARY KEY (kind, id))")

_CYCLE: dict = {"id": None}   # the latest cycle started in this process
_OPEN: dict = {}              # ids of the cycles still open, in start order (a human cycle may overlap an internal one)
_MINE: contextvars.ContextVar = contextvars.ContextVar("creation_facts_cycle", default=None)   # the cycle I am inside


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def note_cycle(cycle_id) -> None:
    """A thought cycle began in this context. Memory only, cheap, never raises. Always runs (so the id is known the
    moment the switch is turned on), but it reads nothing and writes nothing."""
    try:
        cid = str(cycle_id) if cycle_id else None
        _CYCLE["id"] = cid
        _MINE.set(cid)
        if cid:
            _OPEN[cid] = True
    except Exception:
        pass


def close_cycle() -> None:
    """The cycle started in this context has ended (called from `Orchestrator.run_cycle`'s finally). Never raises."""
    try:
        _OPEN.pop(_MINE.get(), None)
        _MINE.set(None)
    except Exception:
        pass


def cycle_now() -> tuple:
    """(cycle_id or None, basis) for the caller right now."""
    try:
        mine = _MINE.get()
        if mine in _OPEN:
            return mine, "thread"
        if _OPEN:
            return next(reversed(_OPEN)), "ambient"
        last = _CYCLE.get("id")
        return (last, "after") if last else (None, "none")
    except Exception:
        return None, "none"


def _site() -> str:
    try:
        f = sys._getframe(2)
        while f and (f.f_code.co_name in _SKIP_FRAMES or str(f.f_globals.get("__name__", "")).startswith(__name__)):
            f = f.f_back
        return f"{f.f_globals.get('__name__', '?')}.{f.f_code.co_name}"
    except Exception:
        return "unknown"


def _moment() -> tuple:
    try:
        from core import moment
        cur = moment.current() or {}
        return cur.get("mid"), cur.get("ts")
    except Exception:
        return None, None


def note(kind: str, ident, *, site: str = "", conn=None) -> bool:
    """Record the creation-time facts of `kind:ident`. First write wins; a second call changes nothing. When `conn`
    is given the row goes in on that connection (the caller commits); otherwise a short connection of its own."""
    if not ident or not on():
        return False
    try:
        cid, basis = cycle_now()
        mid, mts = _moment()
        row = (str(kind), str(ident), cid, basis, mid, mts, site or _site(), threading.current_thread().name,
               time.time())
        sql = "INSERT OR IGNORE INTO creation_facts VALUES (?,?,?,?,?,?,?,?,?)"
        if conn is not None:
            conn.execute(_SCHEMA)
            conn.execute(sql, row)
            return True
        from core import profile
        from core.memory import store
        profile.guard_path(store.DB_PATH)
        own = store._connect()
        try:
            own.execute(_SCHEMA)
            own.execute(sql, row)
            own.commit()
        finally:
            own.close()
        return True
    except Exception as exc:
        logger.debug("[creation_facts] not recorded: %s", exc)
        return False


def stamp_fragment(fragment_id: str) -> bool:
    """The one-line call from `store_fragment`, next to the source record. Never raises."""
    return note("fragment", fragment_id)


def read(kind: str, ident) -> dict | None:
    """The stored row as a dict, or None. For tests and the DuX1 writer; nothing in the live mind calls it."""
    try:
        from core.memory import store
        conn = store._connect()
        try:
            r = conn.execute("SELECT cycle_id, cycle_basis, moment_mid, moment_ts, site, thread, ts FROM creation_facts "
                             "WHERE kind=? AND id=?", (str(kind), str(ident))).fetchone()
        finally:
            conn.close()
        if not r:
            return None
        return dict(zip(("cycle_id", "cycle_basis", "moment_mid", "moment_ts", "site", "thread", "ts"), tuple(r)))
    except Exception:
        return None
