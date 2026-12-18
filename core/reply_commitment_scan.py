"""A small queue of my replies waiting to be read for a stand (BUILD_PLAN M10, switch `reply_stand_scan`).

`core.conversational_action.after_reply` calls `enqueue(reply, cycle_id)`; the idle bind helper
(`nodes/idle_thought/after_thought_bind.py`, lane 1C) calls `drain()` and hands the rows to `scan_drained`, so the
conversation cycle itself gains no model call.

    enqueue(reply, cycle_id) -> None            # no-op when the switch is off or the reply is empty
    drain() -> list                             # [{ts, reply, cycle_id}], oldest first, queue cleared
    scan_drained(items, call_node_json=None, urls=None)   # the shadow scan + the sidecar rows; see its docstring

SHADOW ONLY. `scan_drained` does NOT call `commitment_ledger.scan_shadow`: despite its name that function is live in
effect (it forms stands, retires them, and rewrites commitment_active.json). The question is asked through
`commitment_ledger.scan_reply_shadow` (lane 1F's dry run, found by getattr), so the reply scan has ONE prompt site
(lane W3). Only if the ledger has no such function does the older call in this module run: the ledger's own
`_SCAN_SYS` + `_dw_scan_fragment()` system text and the same user frame against a READ of the active stands
(`_load_active`). Either way the answer is written to `data/reply_stand_shadow.jsonl` and nowhere else. No stand is
formed, bumped, dissolved or saved; nothing here reaches a prompt of mine. The reply text is held and sent whole.

In memory only, bounded, thread-safe. Never raises.
"""
from __future__ import annotations

import asyncio
import json
import logging
import threading
import time
from collections import deque
from pathlib import Path

logger = logging.getLogger("nascence.reply_commitment_scan")

SWITCH = "reply_stand_scan"
MAX_QUEUE = 64
_SHADOW_F = Path(__file__).resolve().parent.parent / "data" / "reply_stand_shadow.jsonl"
_lock = threading.Lock()
_write_lock = threading.Lock()
_queue: deque = deque(maxlen=MAX_QUEUE)
_tasks: set = set()          # keeps a fire-and-forget scan task alive until it finishes


def _on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def enqueue(reply, cycle_id) -> None:
    """Queue one reply of mine for a later shadow scan. No-op when the switch is off or the reply is empty."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH) or not reply:
            return None
        with _lock:
            _queue.append({"ts": round(time.time(), 1), "reply": str(reply), "cycle_id": str(cycle_id or "")})
    except Exception as e:
        try:
            logger.debug("[reply-scan] enqueue failed: %s", e)
        except Exception:
            pass
    return None


def drain() -> list:
    """Return the queued rows ({ts, reply, cycle_id}, oldest first) and clear the queue. Never raises."""
    try:
        with _lock:
            rows = list(_queue)
            _queue.clear()
        return rows
    except Exception:
        return []


def _requeue(items) -> None:
    """Put rows that could not be scanned back at the front, oldest first, so a later drain still has them."""
    try:
        with _lock:
            for it in reversed(list(items or [])):
                if len(_queue) < MAX_QUEUE:
                    _queue.appendleft(it)
    except Exception:
        pass


def _write_row(row: dict) -> bool:
    try:
        path = Path(_SHADOW_F)
        try:
            from core import profile
            path = profile.guard_path(path)        # the write fence: a non-live importer may not write live data/
        except ImportError:
            pass
        with _write_lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception as e:
        try:
            logger.debug("[reply-scan] shadow write failed: %s", e)
        except Exception:
            pass
        return False


def _scan_inputs():
    """(system text, active stands) read from the commitment ledger. Read only: nothing is saved or changed."""
    from core import commitment_ledger as _cl
    active = list(_cl._load_active() or [])
    return _cl._SCAN_SYS + _cl._dw_scan_fragment(), active


def _fill_row(row: dict, data, active) -> None:
    """Read the scan's parsed answer into the shadow row (the same fields whichever path asked)."""
    row["raw"] = data
    if not data or not isinstance(data, dict):
        row["outcome"] = "no_reply"
        return
    nc = data.get("new_commitment")
    stmt = str(nc.get("statement", "")).strip() if isinstance(nc, dict) else ""
    dis = [d for d in (data.get("dissolutions") or []) if isinstance(d, dict)]
    known = {str(c.get("id")) for c in active}
    row["would_form"] = stmt
    row["would_dissolve"] = [str(d.get("id", "")).strip() for d in dis
                             if str(d.get("id", "")).strip() in known]
    row["outcome"] = ("would_form" if stmt else
                      "would_dissolve_only" if row["would_dissolve"] else "null")


async def _via_ledger(row: dict, call_node_json, urls, reply: str, cycle_id: str, active) -> bool:
    """Ask through `commitment_ledger.scan_reply_shadow` (lane 1F's dry run: it forms, drops and logs nothing), so the
    reply scan has ONE prompt site. True = the row is filled and the caller must not ask again. False = the ledger has
    no such function, or it failed before any model call, and the caller's own call runs (fail open). The model
    callable is wrapped only to see what happened, because the ledger function returns None for every non-answer.
    Never raises."""
    seen: dict = {}
    try:
        from core import commitment_ledger as _cl
        fn = getattr(_cl, "scan_reply_shadow", None)
        if not callable(fn):
            return False

        async def _cj(*a, **k):
            seen["called"] = True
            try:
                out = await call_node_json(*a, **k)
            except Exception as e:
                seen["error"] = repr(e)
                raise
            seen["raw"] = out
            return out

        res = await fn(_cj, urls, reply, cycle_id)
        row["via"] = "commitment_ledger.scan_reply_shadow"
        if "error" in seen:
            row["outcome"], row["error"] = "error", seen["error"]
        elif not seen.get("called"):
            row["outcome"] = "not_scanned"      # the ledger declined before asking (a reply under its 25-character floor)
        else:
            _fill_row(row, seen.get("raw"), active)
            if isinstance(res, dict):           # the ledger's own reading of the same answer: span and stand-shape checks
                row["span"] = res.get("span")
                row["span_ok"] = res.get("span_ok")
                row["would_reject"] = res.get("would_reject")
                row["would_form_checked"] = bool(res.get("would_form"))
        return True
    except Exception as e:
        try:
            logger.debug("[reply-scan] ledger path failed: %s", e)
        except Exception:
            pass
        if seen.get("called"):                  # the model was already asked once: record it, never ask twice
            row["via"] = "commitment_ledger.scan_reply_shadow"
            row["outcome"], row["error"] = "error", seen.get("error") or repr(e)
            return True
        return False


async def _scan_drained_async(items, call_node_json, urls) -> int:
    written = 0
    try:
        sys_text, active = _scan_inputs()
        active_str = "\n".join(
            f"  [{c.get('id')}] {c.get('statement')} (survived {c.get('scans', 0)} scans)" for c in active
        ) or "  (none yet)"
        if urls is None:
            from core.schema import SERVE_CHAINS
            urls = SERVE_CHAINS["hot"]
    except Exception as e:
        logger.debug("[reply-scan] could not read the ledger; replies kept for later: %s", e)
        _requeue(items)
        return 0
    for it in items:
        try:
            reply = str((it or {}).get("reply") or "")
            cycle_id = str((it or {}).get("cycle_id") or "")
            if not reply.strip():
                continue
            row = {"ts": round(time.time(), 1), "queued_ts": (it or {}).get("ts"), "cycle_id": cycle_id,
                   "source": "reply", "shadow": True, "reply": reply, "n_active": len(active)}
            _t0 = time.time()
            # Lane W3: ONE prompt site. When the ledger has `scan_reply_shadow` (lane 1F) the question is asked there
            # and the call below is not made; without it (or if it fails before asking) the lane-1B call below runs.
            if not await _via_ledger(row, call_node_json, urls, reply, cycle_id, active):
                try:
                    data = await call_node_json(
                        urls, sys_text,
                        f"CURRENT THOUGHT:\n{reply.strip()}\n\nRECENT ACTIVE COMMITMENTS:\n{active_str}",
                        max_tokens=400, temperature=0.0, tier=3)   # tier 3 = background monitor, as the ledger's own scan
                    _fill_row(row, data, active)
                except Exception as e:
                    row["outcome"] = "error"
                    row["error"] = repr(e)
            row["latency_s"] = round(time.time() - _t0, 2)
            if _write_row(row):
                written += 1
        except Exception as e:
            logger.debug("[reply-scan] one reply failed (skipped): %s", e)
    return written


def scan_drained(items, call_node_json=None, urls=None):
    """Read each drained reply for a stand, in shadow, and write one row per reply to `data/reply_stand_shadow.jsonl`.

    items: what `drain()` returned ([{ts, reply, cycle_id}]). call_node_json: the node's JSON model-call coroutine
    (`core.model_client.call_node_json` shape: `await f(urls, system, user, max_tokens=, temperature=, tier=)`).
    urls: the lane to ask; None = the hot lane (`core.schema.SERVE_CHAINS["hot"]`, the lane the ledger's own scan uses).

    Works from sync or async code:
      - inside a running event loop it returns an asyncio Task (already scheduled). `await scan_drained(...)` gives
        the number of rows written; calling it without `await` lets the scan run in the background.
      - with no running loop it runs to the end and returns the number of rows written (an int).
    Switch off, or no items: nothing is called or written; returns 0 (wrapped so `await` still works in a loop).
    No `call_node_json`: no model step; the rows go back on the queue. No stand is ever written. Never raises.
    """
    async def _zero():
        return 0

    try:
        items = list(items or [])
        if not items or not _on():
            coro = _zero()
        elif call_node_json is None:
            _requeue(items)
            coro = _zero()
        else:
            coro = _scan_drained_async(items, call_node_json, urls)
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if loop is not None:
            task = loop.create_task(coro)
            _tasks.add(task)
            task.add_done_callback(_tasks.discard)
            return task
        return asyncio.run(coro)
    except Exception as e:
        try:
            logger.debug("[reply-scan] scan_drained failed open: %s", e)
        except Exception:
            pass
        return 0
