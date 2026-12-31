"""DuX1 N1 live write door (J-5946, plan jsondu section 11.5 step S3; D-1468, D-1470, D-1471, D-1486).

One module that appends validated records to a live native DuX1 volume under data/dux1n/ and, during the proving
period, to the plain text journal the writer keeps beside it (`text/journal.jsonl`). Nothing reads the volume here: no
reader, no read door (S5). Behind flow switch `dux1n_door`, default OFF; with the switch off `submit()` returns False
at once and touches nothing (no thread, no file, no import of the format code).

Rules it keeps
  * One owning process per volume: the writer holds `writer.lock`. A second process gets `Locked`; the door logs it,
    stays quiet and tries again after RETRY_S. It never raises into the caller.
  * Every record carries author (`by`, `who`), source (`src`) and confidence (`conf`), and the door caps conf at
    0.9999 (never 1.0). A record missing any of them is refused and counted, never written.
  * Fail open: any error is logged and swallowed; `submit()` returns False and the cycle goes on.
  * Nothing long on the event loop (D-1471): `submit()` validates the envelope and puts the record on a bounded
    queue (microseconds). A single worker thread owns the Writer and does the append, the fsync and any seal (a seal
    blocks appends for about 19 s per 65,536 records; the caller never waits for it). A full queue drops the record
    and counts it (never blocks).
  * It logs its own write time: `stats()` and one row per FLUSH_S to `data/dux1n/door_timing.jsonl` (count, mean and
    max milliseconds of the append itself, queue depth, drops, refusals, seals).
  * Reconciliation and recovery (spec 4.3.6, 4.4.4): opening the volume runs the writer's own crash recovery (a torn
    tail is set aside, a journal that ran past the tail is appended to the tail; a damaged tail is rebuilt from the
    journal, once, with repair). `reconcile()` forces a commit then runs the proving-period agreement checker
    (native rendering against the journal, the chain, the Du-view leak test) on the worker thread and writes the
    result to `text/check.log`. `python -m core.dux1n_door reconcile [volume]` does the same with Du down.

Records are built by the caller (the model constructors in `scripts/dux1n/model.py`: `link`, `reading`, `text_block`
...). Visibility defaults to `lab` (hidden from Du) unless the caller says `du`; `at` defaults to now.

Tests monkeypatch `_VOL_DIR` and `_TIMING_F` to a temp path and never touch the live data/.
"""
from __future__ import annotations

import atexit
import json
import logging
import os
import queue
import threading
import time
from pathlib import Path

log = logging.getLogger("dux1n_door")

SWITCH = "dux1n_door"
VOLUME_NAME = "du_live"
_VOL_DIR = Path(__file__).resolve().parent.parent / "data" / "dux1n"
_TIMING_F = None                    # default: <_VOL_DIR>/door_timing.jsonl, resolved at use time
QUEUE_MAX = 20000
RETRY_S = 300.0
FLUSH_S = 60.0
_REQUIRED = ("by", "who", "via", "src", "conf")

_lock = threading.Lock()
_state = {"q": None, "thread": None, "writer": None, "registry": None, "stop": None}
_stats = {"submitted": 0, "written": 0, "refused": 0, "dropped": 0, "failed": 0, "seals": 0,
          "ms_total": 0.0, "ms_max": 0.0, "last_error": None}


def _on() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def volume_path() -> str:
    return str(Path(_VOL_DIR) / (VOLUME_NAME + ".dux1n"))


def stats() -> dict:
    out = dict(_stats)
    q = _state["q"]
    out["queue"] = q.qsize() if q is not None else 0
    out["mean_ms"] = round(out["ms_total"] / out["written"], 3) if out["written"] else 0.0
    return out


def check_envelope(rec) -> str | None:
    """None when the record carries author, source and a confidence below 1.0; else the reason. Pure."""
    if not isinstance(rec, dict):
        return "a record is an object"
    for f in _REQUIRED:
        if rec.get(f) in (None, ""):
            return "missing %s" % f
    c = rec["conf"]
    if isinstance(c, bool) or not isinstance(c, (int, float)) or c < 0:
        return "conf must be a number from 0 to 0.9999"
    return None


def submit(rec) -> bool:
    """Queue one record for the live volume. True when queued. Never raises, never blocks, never waits for disk."""
    try:
        if not _on():
            return False
        why = check_envelope(rec)
        if why:
            _stats["refused"] += 1
            log.warning("DuX1 door refused a record: %s", why)
            return False
        r = dict(rec)
        r.setdefault("visibility", "lab")
        r.setdefault("at", time.time())
        q = _ensure_worker()
        if q is None:
            return False
        try:
            q.put_nowait(("rec", r))
        except queue.Full:
            _stats["dropped"] += 1
            if _stats["dropped"] % 1000 == 1:
                log.warning("DuX1 door queue full, %d records dropped so far", _stats["dropped"])
            return False
        _stats["submitted"] += 1
        return True
    except Exception as e:
        _fail("submit", e)
        return False


def reconcile(timeout: float = 600.0):
    """Commit, then run the agreement checker on the worker thread. Returns its result dict, or None (door off,
    nothing open, timed out, or an error: logged)."""
    try:
        if not _on():
            return None
        q = _ensure_worker()
        if q is None:
            return None
        box = {"ev": threading.Event(), "out": None}
        q.put(("reconcile", box), timeout=5)
        if not box["ev"].wait(timeout):
            return None
        return box["out"]
    except Exception as e:
        _fail("reconcile", e)
        return None


def commit(timeout: float = 30.0) -> bool:
    """Force the writer's group commit now (tests, clean points). True when done."""
    try:
        q = _state["q"]
        if q is None:
            return False
        box = {"ev": threading.Event(), "out": None}
        q.put(("commit", box), timeout=5)
        return box["ev"].wait(timeout) and bool(box["out"])
    except Exception as e:
        _fail("commit", e)
        return False


def close(seal=None, timeout: float = 60.0) -> None:
    """Stop the worker and close the volume cleanly. Safe to call twice."""
    try:
        with _lock:
            th, q, stop = _state["thread"], _state["q"], _state["stop"]
            if th is None:
                return
            stop.set()
            try:
                q.put_nowait(("close", seal))
            except queue.Full:
                pass
        th.join(timeout)
        with _lock:
            if _state["thread"] is th:
                _state.update(q=None, thread=None, writer=None, stop=None)
    except Exception as e:
        _fail("close", e)


atexit.register(close)


# ------------------------------------------------------------------------------------------------ worker

def _fail(where, e):
    _stats["failed"] += 1
    _stats["last_error"] = "%s: %s: %s" % (where, type(e).__name__, e)
    log.warning("DuX1 door %s failed (fail open): %s: %s", where, type(e).__name__, e)


def _ensure_worker():
    with _lock:
        th = _state["thread"]
        if th is not None and th.is_alive():
            return _state["q"]
        q = queue.Queue(maxsize=QUEUE_MAX)
        stop = threading.Event()
        th = threading.Thread(target=_run, args=(q, stop), name="dux1n-door", daemon=True)
        _state.update(q=q, thread=th, stop=stop)
        th.start()
        return q


def _open_writer():
    from scripts.dux1n.writer import Writer, TailDamaged
    from scripts.dux1n.model import TypeRegistry
    vp = volume_path()
    from core import profile
    profile.guard_path(Path(vp))
    os.makedirs(os.path.dirname(vp), exist_ok=True)
    reg = _state["registry"] or TypeRegistry()
    try:
        w = Writer(vp, name=VOLUME_NAME, create=True, registry=reg, proving=True)
    except TailDamaged as e:
        log.warning("DuX1 door: tail damaged (%s); rebuilding from the text journal", e)
        w = Writer(vp, name=VOLUME_NAME, create=True, registry=reg, proving=True, repair=True)
    for note in w.recovery:
        log.warning("DuX1 door recovery: %s", note)
    return w


def _timing_path() -> Path:
    return Path(_TIMING_F) if _TIMING_F else Path(_VOL_DIR) / "door_timing.jsonl"


def _flush_timing(last):
    try:
        row = stats()
        row.update(ts=round(time.time(), 1))
        row = {k: v for k, v in row.items() if k != "last_error" or v}
        with open(_timing_path(), "a", encoding="utf-8") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")
        log.info("DuX1 door: %d written, mean %.3f ms, max %.3f ms, queue %d, dropped %d",
                 row["written"], row["mean_ms"], row["ms_max"], row["queue"], row["dropped"])
    except Exception as e:
        _fail("timing", e)


def _run(q, stop):
    w = None
    next_try = 0.0
    last_flush = time.monotonic()
    while True:
        try:
            item = q.get(timeout=1.0)
        except queue.Empty:
            item = None
        now = time.monotonic()
        if item is not None and item[0] == "close":
            break
        if item is not None:
            kind, payload = item
            if w is None and now >= next_try:
                try:
                    w = _open_writer()
                    _state["writer"] = w
                except Exception as e:
                    _fail("open", e)
                    next_try = now + RETRY_S
            if kind == "rec":
                if w is None:
                    _stats["dropped"] += 1
                else:
                    t0 = time.perf_counter()
                    try:
                        had = len(w.entries)
                        w.append(payload)
                        ms = (time.perf_counter() - t0) * 1000.0
                        _stats["written"] += 1
                        _stats["ms_total"] += ms
                        _stats["ms_max"] = max(_stats["ms_max"], ms)
                        _stats["seals"] += max(0, len(w.entries) - had)
                    except Exception as e:
                        _stats["refused"] += 1
                        _fail("append", e)
            elif kind == "commit":
                try:
                    if w is not None:
                        w.commit()
                    payload["out"] = w is not None
                except Exception as e:
                    _fail("commit", e)
                payload["ev"].set()
            elif kind == "reconcile":
                try:
                    if w is not None:
                        w.commit()
                        from scripts.dux1n.prove import check_volume
                        payload["out"] = check_volume(volume_path(), registry=w.registry)
                        if not payload["out"]["ok"]:
                            log.warning("DuX1 door reconcile: %d problems, first: %s", len(payload["out"]["problems"]),
                                        payload["out"]["problems"][:1])
                except Exception as e:
                    _fail("reconcile", e)
                payload["ev"].set()
        if now - last_flush >= FLUSH_S:
            last_flush = now
            _flush_timing(w)
        if stop.is_set() and q.empty():
            break
    seal = item[1] if item is not None and item[0] == "close" else None
    if w is not None:
        try:
            w.close(seal=seal)
        except Exception as e:
            _fail("close", e)
    if _stats["written"]:
        _flush_timing(None)


def recover(path=None) -> dict:
    """Open the volume with the writer's own recovery (repair on), report its notes, close it. For use with Du down
    (the writer lock must be free). Returns {"notes": [...], "last_seq": n}."""
    from scripts.dux1n.writer import Writer
    w = Writer(path or volume_path(), name=VOLUME_NAME, create=False, proving=True, repair=True)
    try:
        return {"notes": list(w.recovery), "last_seq": w.last_seq}
    finally:
        w.close(seal=False)


def _main(argv):
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = argv[1] if len(argv) > 1 else ""
    path = argv[2] if len(argv) > 2 else volume_path()
    if cmd == "reconcile":
        from scripts.dux1n.prove import check_volume
        res = check_volume(path)
        print(json.dumps({k: v for k, v in res.items() if k != "problems"}), "problems:", res["problems"][:10])
        return 0 if res["ok"] else 1
    if cmd == "recover":
        print(json.dumps(recover(path)))
        return 0
    print("usage: python -m core.dux1n_door reconcile|recover [volume]")
    return 2


if __name__ == "__main__":
    import sys
    sys.exit(_main(sys.argv))
