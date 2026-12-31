"""The idle seed's "I have been here before" line for a deep-memory question he has asked already (D-1188, plan learning_from_the_past).

Lives here, not in _think (D-0878 freeze rule). `_think` calls `seed_part_ask_history(question, current_answer)` once, right after it
appends the "WHAT YOU ALREADY KNOW ABOUT THIS" line, and appends the returned text when it is not empty.

Why: 1,510 of 1,985 answered deep-memory asks (76 percent) repeated a question already answered, because the answer seeded one thought
and was then forgotten, and the question stayed at the front of the curiosity list. The answers are on disk already, in
data/deep_memory_log.jsonl (one row per attempt, answer text kept on an ok row). This reads them back. No new store is written.

What it says, in first person: how many times this question (or one very close to it) has come up, when first and last, that the answer
is a belief from my own deep memory and not a fact, and that the next thing worth thinking is one step past it. When an earlier
answer differs from the current one it is passed WHOLE (nothing is cut or clipped, CLAUDE.md "text that reaches a model is never cut").

Flag NASCENCE_ASK_HISTORY (default OFF, read per call; a restart is what sets it). Fail-open: any failure returns "" and the seed is
exactly what it was. The log is parsed once per file change (mtime and size), not per tick.
"""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from pathlib import Path

from core import prompt_lines as _plines   # idle seed wording (J-6210)

logger = logging.getLogger("nascence.idle_thought.ask_history")

_LOG = Path(__file__).resolve().parent.parent.parent / "data" / "deep_memory_log.jsonl"
_JACCARD = 0.6          # near-duplicate threshold: 92 percent of repeats had a prior question at this overlap (F-6295 sample)
_cache_lock = threading.Lock()
_cache: dict = {"sig": None, "rows": []}


def enabled() -> bool:
    return os.environ.get("NASCENCE_ASK_HISTORY", "0").strip().lower() in ("1", "true", "yes", "on")


def _words(q) -> frozenset:
    return frozenset(re.sub(r"[^\w]+", " ", str(q or "").lower(), flags=re.UNICODE).split())


def _near(a: frozenset, b: frozenset) -> bool:
    if not a or not b:
        return False
    if a == b:
        return True
    return len(a & b) / len(a | b) >= _JACCARD


def _rows(log_path: Path) -> list:
    """Parsed log rows (ts, question words, outcome, answer), cached until the file changes. Never raises."""
    try:
        st = log_path.stat()
        sig = (st.st_mtime_ns, st.st_size)
        with _cache_lock:
            if _cache["sig"] == (str(log_path), sig):
                return _cache["rows"]
        rows = []
        with open(log_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.startswith("{"):
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                oc = r.get("outcome")
                if oc not in ("ok", "memo", "memo_only"):
                    continue
                rows.append((float(r.get("ts") or 0.0), _words(r.get("question")), oc, r.get("answer")))
        with _cache_lock:
            _cache["sig"] = (str(log_path), sig)
            _cache["rows"] = rows
        return rows
    except Exception as exc:
        logger.debug("[monologue] ask history read failed (non-fatal): %s", exc)
        return []


def _ago(seconds: float) -> str:
    s = max(0.0, seconds)
    if s < 3600:
        return f"{int(s // 60)} minutes ago"
    if s < 86400:
        return f"{s / 3600:.0f} hours ago"
    return f"{s / 86400:.1f} days ago"


def seed_part_ask_history(question, current_answer=None, *, log_path=None, now=None) -> str:
    """First-person history line for a question already asked, or "" (flag off, first time, or any failure). Never raises."""
    try:
        if not enabled() or not question:
            return ""
        qw = _words(question)
        rows = _rows(Path(log_path) if log_path else _LOG)
        hits = [r for r in rows if _near(qw, r[1])]
        feeds = len(hits)
        # The log row for this very feed may already be written (a memo row). The current feed is one of them; history is the rest.
        if feeds <= 1:
            return ""
        t_now = float(now if now is not None else time.time())
        first_ts, last_ts = min(h[0] for h in hits), max(h[0] for h in hits)
        cur = str(current_answer or "").strip()
        earlier, seen = [], set()
        for ts, _w, oc, ans in sorted(hits, key=lambda h: h[0]):
            a = str(ans or "").strip()
            if oc == "ok" and a and a != cur and a not in seen:
                seen.add(a)
                earlier.append(a)
        out = _plines.render("idle.seed.ask_history", feeds=feeds, first=_ago(t_now - first_ts), last=_ago(t_now - last_ts))
        if earlier:
            out += _plines.render("idle.seed.ask_history.earlier", answers="\n".join(f"- {a}" for a in earlier))
        return out
    except Exception as exc:
        logger.debug("[monologue] ask history failed (non-fatal): %s", exc)
        return ""
