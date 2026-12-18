"""What I perceived in a moment, written down beside the moment (BUILD_PLAN M2, switch `percept_ledger`, default OFF).

A sense module calls `note(family, text, ...)` for each percept line it renders. The rows wait in a small in-memory
buffer. When the thought binds, `flush(mid, fid)` appends them to `data/percepts_by_moment.jsonl` with the moment id,
so a later reader can answer "what did I perceive then". `drain()` hands the buffered rows to a caller that wants to
use them first (the deed record, M3) and clears the buffer.

With the switch off every function is a no-op: nothing is buffered, nothing is written, no file is created. The text
passed in is never altered, cut or returned changed; this module only records. Thread-safe. Never raises.
`_LEDGER_F` is a module-level path so tests monkeypatch it.

Row on disk: {ts, mid, fid, family, text, earned, asked, place, engine}. `ts` is when the percept was noted.

Lane 1C (Wave 1): the buffer also fills while `deed_record` is on, because the deed record (M3) is built from the
asked-for rows; the FILE is still written only while `percept_ledger` is on. `note` takes an optional `extra` dict
(for example the deed phrase, the hand, where the call came from) kept on the row as `extra`. `peek()` reads the buffer
without clearing it (the seed gate uses it to recognise this tick's earned percepts).
"""
from __future__ import annotations

import json
import logging
import threading
import time
from collections import deque
from pathlib import Path

logger = logging.getLogger("nascence.percept_ledger")

_DATA = Path(__file__).resolve().parent.parent / "data"
_LEDGER_F = _DATA / "percepts_by_moment.jsonl"      # tests monkeypatch this
SWITCH = "percept_ledger"
DEED_SWITCH = "deed_record"                         # M3 reads the asked-for rows from this same buffer
MAX_BUFFER = 512                                    # rows held between binds; the oldest fall off (a record, not a prompt)
_lock = threading.Lock()
_buf: deque = deque(maxlen=MAX_BUFFER)


def _on() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def _buffering() -> bool:
    """Rows are held while the ledger OR the deed record wants them. Any failure = not buffering."""
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH) or flow_switch.on(DEED_SWITCH))
    except Exception:
        return False


def note(family, text, earned: bool = True, asked: bool = False, place: str = "", engine: str = "",
         extra: dict | None = None, deed: str = "") -> None:
    """Buffer one percept row. `family` is the sense (sight, sound, thermal, smell, touch, hands...). `earned` = I was
    where it could be perceived; `asked` = it answers something I did. `extra` is an optional dict kept on the row; `deed` is my
    deed phrase for an asked-for answer (kept whole as `deed`; hands that predate it send engine="deed:<phrase>").
    No-op when both `percept_ledger` and `deed_record` are off. Never raises."""
    try:
        if not _buffering():
            return None
        row = {"ts": round(time.time(), 2), "family": str(family or ""), "text": "" if text is None else str(text),
               "earned": bool(earned), "asked": bool(asked), "place": str(place or ""), "engine": str(engine or "")}
        if extra and isinstance(extra, dict):
            row["extra"] = dict(extra)
        if deed:
            row["deed"] = str(deed)
        with _lock:
            _buf.append(row)
    except Exception as e:
        try:
            logger.debug("[percept_ledger] note failed: %s", e)
        except Exception:
            pass
    return None


def drain() -> list:
    """Return the buffered rows (oldest first) and clear the buffer. [] when both switches are off. Never raises."""
    try:
        with _lock:
            rows = list(_buf)
            _buf.clear()
        return rows if _buffering() else []
    except Exception:
        return []


def peek() -> list:
    """The buffered rows (oldest first) WITHOUT clearing the buffer. [] when both switches are off. Never raises."""
    try:
        if not _buffering():
            return []
        with _lock:
            return [dict(r) for r in _buf]
    except Exception:
        return []


_GENERIC_FAMILIES = ("", "trail", "hands")           # what wandering.perceive writes when its caller named no family


def _weight(r: dict) -> int:
    """How much one row says: its non-empty fields plus the keys of its `extra` dict."""
    ex = r.get("extra") if isinstance(r.get("extra"), dict) else {}
    return sum(1 for k, v in r.items() if k != "extra" and v not in ("", None)) + len(ex)


def _one_row_per_percept(rows: list) -> list:
    """One row per percept (review R1, defect 3). The same rendered line can be noted two or three times before a
    bind: by the sense that rendered it, by wandering.perceive when it enters the trail, and by the hand whose deed it
    answers. Rows with the same non-empty text become one. The more specific row is kept (a named family before
    "trail" / "hands", then the row that says more), its empty fields are filled from the others, `asked` is true if
    any of them said so, and `ts` is the earliest. Rows with no text (fragment stamps) are left alone. The input rows
    are not changed. Order is that of first appearance."""
    out, by_text = [], {}
    for r in rows:
        if not isinstance(r, dict):
            continue
        cur = dict(r)
        if isinstance(cur.get("extra"), dict):
            cur["extra"] = dict(cur["extra"])
        text = cur.get("text")
        if not text:
            out.append(cur)
            continue
        i = by_text.get(text)
        if i is None:
            by_text[text] = len(out)
            out.append(cur)
            continue
        prev = out[i]
        p_gen = (prev.get("family") or "") in _GENERIC_FAMILIES
        c_gen = (cur.get("family") or "") in _GENERIC_FAMILIES
        if (p_gen and not c_gen) or (p_gen == c_gen and _weight(cur) > _weight(prev)):
            keep, other = cur, prev
        else:
            keep, other = prev, cur
        for k, v in other.items():
            if k == "extra":
                continue
            if keep.get(k) in ("", None) and v not in ("", None):
                keep[k] = v
        if isinstance(other.get("extra"), dict):
            ex = dict(other["extra"])
            ex.update(keep.get("extra") if isinstance(keep.get("extra"), dict) else {})
            keep["extra"] = ex
        keep["asked"] = bool(prev.get("asked") or cur.get("asked"))
        ts = [t for t in (prev.get("ts"), cur.get("ts")) if isinstance(t, (int, float))]
        if ts:
            keep["ts"] = min(ts)
        out[i] = keep
    return out


def flush(mid, fid=None, rows=None) -> int:
    """Append the buffered rows (or `rows`, when a caller drained them first) to the ledger file, stamped with moment
    id `mid` and fragment id `fid`. Returns the number of rows written; 0 when the switch is off. Never raises."""
    try:
        if rows is None:
            rows = drain()
        if not rows or not _on():
            return 0
        path = Path(_LEDGER_F)
        try:
            from core import profile
            path = profile.guard_path(path)        # the write fence: a non-live importer may not write live data/
        except ImportError:
            pass
        try:
            rows = _one_row_per_percept(rows)      # R1 fix 3: the same line noted by two or three sites is one row
        except Exception as e:
            logger.debug("[percept_ledger] dedupe failed open (rows written as noted): %s", e)
        lines = []
        for r in rows:
            rec = {"ts": r.get("ts"), "mid": mid, "fid": fid}
            rec.update({k: v for k, v in r.items() if k != "ts"})
            lines.append(json.dumps(rec, ensure_ascii=False, default=str))
        with _lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines) + "\n")
        return len(lines)
    except Exception as e:
        try:
            logger.debug("[percept_ledger] flush failed: %s", e)
        except Exception:
            pass
        return 0
