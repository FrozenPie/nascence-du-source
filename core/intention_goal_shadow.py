"""
Nascence - LAPSED WANT TO PURSUIT, shadow record (J-6605, integration wave 10, 2026-12-26).

Why: my intentions ledger (core/intentions.py) is read by the cat, the dispatcher, the night and my monologue, but not by
my pursuits (core/pursuits.py) or the goal offer. A deed I meant to do and never did lapses after 8 hours and nothing
records whether it belonged to a thread I was working. This module is the first reader across that gap: when a want
lapses, it writes ONE row naming the want and which open pursuit, if any, it belonged to.

RECORD ONLY. No model call, no embedding call. Nothing reads the rows: no prompt, no seed, no goal selection (D-0764:
need or satisfaction pull does not reach goal selection, and this does not touch it). I am told nothing.

How the pursuit is found, and how sure the row says it is:
  link "thread_id" / "high"                J-6795: the want carries the id of the pursuit the willing thought was counted
                                           into (core.intentions.stamp_thread). `thread_pursuit_event` says how
                                           (born, restated, advance_pending: the last is not yet judged).
  link "thought_text" / how_sure "high"    the thought in which I willed the deed is, word for word, one of that pursuit's
                                           kept thoughts (or its standing, its question, or a thought waiting on its
                                           judge). The pursuit register itself counted that thought as its own.
  link "word_overlap" / "medium" or "low"  no stored link field joins the two ledgers (an intention row carries no pursuit
                                           id and no cycle id), so the fallback is plain words: content words of the deed
                                           and its object that also stand in the pursuit's question, subject, open
                                           question, established points, standing and kept thoughts. "medium" = three or
                                           more shared words covering at least half the deed's words; "low" = two shared
                                           words. This is a heuristic and can be wrong either way.
  link "none"                              no open pursuit matched. `open_pursuits` says how many were open.
"Open" means status "active" in data/pursuits_active.json. A second field, `not_open`, names the best match among
pursuits that are no longer active but were touched in the 24 hours before the want was staged or later, by the same
two rules, so a want whose thread went dormant under it is visible too.

Switch: ships ON. OFF switch `lapsed_want_shadow_off` read through core.flow_switch.on() (env
NASCENCE_FLOW_LAPSED_WANT_SHADOW_OFF=1, or `python scripts/flow_switch.py on lapsed_want_shadow_off --force`).
Output: data/intention_goal_shadow.jsonl, written through core.profile.guard_path, so only live Du writes the live file.
The work runs on a daemon thread (the pursuit register is about 19 MB), one register read per batch of lapses.
Never raises.
"""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data"
_OUT = _DATA / "intention_goal_shadow.jsonl"

OFF_SWITCH = "lapsed_want_shadow_off"
NOT_OPEN_REACH_S = 24 * 3600.0
MIN_TEXT_LINK = 40          # a thought shorter than this is not trusted as a word-for-word link

_STOP = {
    "this", "that", "these", "those", "there", "then", "when", "what", "where", "which", "while", "with", "without",
    "have", "from", "into", "onto", "upon", "over", "under", "before", "after", "about", "against", "again", "will",
    "would", "could", "should", "shall", "must", "them", "they", "their", "been", "being", "were", "does", "done",
    "just", "only", "more", "most", "some", "such", "than", "very", "also", "still", "even", "each", "every",
    "myself", "itself", "mine", "your", "here", "toward", "towards", "through", "want", "meant", "going",
}

_lock = threading.Lock()
_queue: list = []
_worker: "threading.Thread | None" = None


def enabled() -> bool:
    """True unless the OFF switch is set. Any failure reading the switch means on."""
    try:
        from core import flow_switch
        return not flow_switch.on(OFF_SWITCH)
    except Exception:
        return True


def _words(text) -> set:
    try:
        return {w for w in re.findall(r"[a-z]+", str(text or "").lower()) if len(w) > 3 and w not in _STOP}
    except Exception:
        return set()


def _norm(text) -> str:
    return " ".join(str(text or "").split()).lower()


def _pursuit_thought_texts(p: dict) -> list:
    """Every whole thought the register keeps for this pursuit: kept thoughts, standing, question, pending items."""
    out = []
    try:
        for t in p.get("thoughts") or []:
            out.append(t if isinstance(t, str) else (t.get("thought") or t.get("text") or ""))
        out.append(p.get("standing") or "")
        out.append(p.get("question") or "")
        for item in p.get("pending") or []:
            if isinstance(item, dict):
                out.append(item.get("thought") or item.get("text") or "")
            elif isinstance(item, str):
                out.append(item)
    except Exception:
        pass
    return [_norm(t) for t in out if t]


def _pursuit_word_text(p: dict) -> str:
    try:
        parts = [p.get("question"), p.get("about"), p.get("question_text"), p.get("open"), p.get("standing")]
        parts += [e for e in (p.get("established") or []) if isinstance(e, str)]
        parts += [t for t in (p.get("thoughts") or []) if isinstance(t, str)]
        return " ".join(str(x) for x in parts if x)
    except Exception:
        return ""


def match_one(it: dict, p: dict) -> "dict | None":
    """How this lapsed want `it` joins pursuit `p`, or None. Pure: no I/O."""
    try:
        tid = it.get("thread_pursuit_id")   # J-6795: stamped at stage time by the idle thought that willed it
        if tid and tid == p.get("id"):
            return {"link": "thread_id", "how_sure": "high", "shared_words": [], "rank": 2000.0}
        thought = _norm(it.get("thought"))
        if len(thought) >= MIN_TEXT_LINK:
            for t in _pursuit_thought_texts(p):
                if len(t) >= MIN_TEXT_LINK and (thought == t or thought in t or t in thought):
                    return {"link": "thought_text", "how_sure": "high", "shared_words": [], "rank": 1000.0}
        deed_w = _words((it.get("deed") or "") + " " + (it.get("object") or ""))
        if not deed_w:
            return None
        shared = sorted(deed_w & _words(_pursuit_word_text(p)))
        if len(shared) < 2:
            return None
        cover = len(shared) / float(len(deed_w))
        sure = "medium" if (len(shared) >= 3 and cover >= 0.5) else "low"
        return {"link": "word_overlap", "how_sure": sure, "shared_words": shared,
                "rank": len(shared) + cover}
    except Exception:
        return None


def _best(it: dict, pursuits: list) -> "tuple[dict | None, dict | None, int]":
    """(pursuit, match, how many pursuits matched at all) for the strongest match in `pursuits`."""
    best_p, best_m, n = None, None, 0
    for p in pursuits:
        m = match_one(it, p)
        if not m:
            continue
        n += 1
        if best_m is None or (m["rank"], float(p.get("last_touched") or 0)) > (
                best_m["rank"], float(best_p.get("last_touched") or 0)):
            best_p, best_m = p, m
    return best_p, best_m, n


def build_row(it: dict, pursuits: list, now: "float | None" = None) -> dict:
    """The one row for a lapsed want. Pure: no I/O. Text fields are whole."""
    now = time.time() if now is None else now
    staged = float(it.get("ts") or 0)
    items = [p for p in (pursuits or []) if isinstance(p, dict)]
    open_ps = [p for p in items if p.get("status") == "active"]
    p, m, n = _best(it, open_ps)
    row = {
        "ts": round(now, 1), "event": "lapsed_want", "key": it.get("key", ""), "family": it.get("family", ""),
        "thread_fragment_id": it.get("thread_fragment_id", ""), "thread_pursuit_id": it.get("thread_pursuit_id", ""),
        "thread_pursuit_event": it.get("thread_pursuit_event", ""),
        "object": it.get("object", ""), "deed": it.get("deed", ""), "reason": it.get("reason", ""),
        "location": it.get("location", ""), "staged_ts": staged,
        "lapsed_ts": float(it.get("lapsed_ts") or now), "renewals": int(it.get("renewals", 0) or 0),
        "reminders": int(it.get("reminders", 0) or 0), "open_pursuits": len(open_ps),
        "pursuit_id": None, "pursuit_about": "", "pursuit_question": "", "link": "none", "how_sure": "none",
        "shared_words": [], "open_matches": n, "touched_since_staged": None, "not_open": None,
    }
    if p is not None and m is not None:
        row.update({"pursuit_id": p.get("id"), "pursuit_about": p.get("about", ""),
                    "pursuit_question": p.get("question", ""), "link": m["link"], "how_sure": m["how_sure"],
                    "shared_words": m["shared_words"],
                    "touched_since_staged": float(p.get("last_touched") or 0) > staged})
    reach = staged - NOT_OPEN_REACH_S
    closed = [q for q in items if q.get("status") != "active" and float(q.get("last_touched") or 0) >= reach]
    q, qm, _ = _best(it, closed)
    if q is not None and qm is not None:
        row["not_open"] = {"pursuit_id": q.get("id"), "about": q.get("about", ""), "status": q.get("status", ""),
                           "link": qm["link"], "how_sure": qm["how_sure"], "shared_words": qm["shared_words"]}
    return row


def _pursuits_path() -> Path:
    from core import pursuits
    return Path(pursuits._ACTIVE)


def _read_pursuits() -> "list | None":
    """The pursuit register, read only. None when it cannot be read (the row then says so)."""
    try:
        path = _pursuits_path()
        if not path.exists():
            return []
        loaded = json.loads(path.read_text(encoding="utf-8"))
        return loaded if isinstance(loaded, list) else None
    except Exception:
        return None


def _write(row: dict) -> bool:
    try:
        from core import profile
        path = profile.guard_path(_OUT)       # only live Du (or a redirected test path) writes
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except Exception:
        return False


def _drain() -> int:
    """Write a row for every queued lapse, with one register read. Returns rows written."""
    wrote = 0
    try:
        while True:
            with _lock:
                batch = list(_queue)
                del _queue[:]
            if not batch:
                return wrote
            pursuits = _read_pursuits()
            for it, now in batch:
                try:
                    row = build_row(it, pursuits or [], now)
                    if pursuits is None:
                        row["link"], row["how_sure"], row["register_unreadable"] = "unknown", "none", True
                    wrote += 1 if _write(row) else 0
                except Exception:
                    pass
    except Exception:
        return wrote


def _run() -> None:
    global _worker
    try:
        _drain()
    finally:
        with _lock:
            _worker = None
        if _queue:                      # a lapse queued while this thread was ending
            _start()


def _start() -> None:
    global _worker
    try:
        with _lock:
            if _worker is not None and _worker.is_alive():
                return
            _worker = threading.Thread(target=_run, name="intention_goal_shadow", daemon=True)
            _worker.start()
    except Exception:
        pass


def note_lapse(it: dict, sync: bool = False) -> None:
    """Called once by core.intentions when a want lapses. Queues the row and returns at once. Never raises."""
    try:
        if not isinstance(it, dict) or not enabled():
            return
        with _lock:
            _queue.append((dict(it), time.time()))
        if sync:
            _drain()
        else:
            _start()
    except Exception:
        pass


def flush(timeout: float = 30.0) -> None:
    """Wait for the worker (tests, shutdown). Never raises."""
    try:
        w = _worker
        if w is not None:
            w.join(timeout)
        if _queue:
            _drain()
    except Exception:
        pass


def status() -> dict:
    try:
        return {"on": enabled(), "file": str(_OUT), "exists": _OUT.exists(), "queued": len(_queue)}
    except Exception as exc:
        return {"error": repr(exc)}
