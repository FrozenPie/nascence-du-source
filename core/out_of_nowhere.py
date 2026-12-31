"""Out of nowhere: a question I dropped comes back to me (docs/staged/out_of_nowhere.md, step 2).

RECORD ONLY. This assembles what WOULD come back and appends it to data/logs/out_of_nowhere_shadow.jsonl. Nothing here
reaches a model or me, and the frontier stores are only read. Every value is carried whole: a value that is not recorded,
or that is stored already clipped, leaves its field out. Switch: OUT_OF_NOWHERE_RECORD=1 (config/du_switches.env).

The choosing is cheap on every idle thought (switch, daily cap, spacing, a roll); the large stores are parsed only when
an item is really due, on a background thread.
"""
from __future__ import annotations

import json
import logging
import os
import random
import re
import sqlite3
import threading
import time
from contextlib import closing
from pathlib import Path

logger = logging.getLogger(__name__)

_DATA = Path(__file__).resolve().parent.parent / "data"
FRONTIER_PATHS = (_DATA / "frontier.json", _DATA / "frontier_archive.json")
MONOLOGUE_LOG = _DATA / "monologue_log.jsonl"
DB_PATH = _DATA / "memory" / "nascence.db"
SHADOW_LOG = _DATA / "logs" / "out_of_nowhere_shadow.jsonl"

DAILY_CAP = 3
MIN_GAP_S = 3 * 3600.0
REST_S = 30 * 86400.0            # one item does not come back again sooner than this
ROLL = 0.15                      # chance per eligible idle thought, so the moment is not the gap's first second
RETRY_S = 1800.0                 # after an attempt that recorded nothing
PLACE_WINDOW_S = 300.0
ACTIVITY_WINDOW_S = 600.0
MAX_MEMORIES = 5
# Memory that came from outside his own musing: books and lookups, what he did, what people said, what the world
# gave. Study notes, his letters and his inner thoughts are his own words and only stand in when none of these fit.
_HEARD_LINE = re.compile(r"\bI (?:can )?hear[d]? (?:what sounds like .+?|a voice I don't know) say aloud\b")
OUTSIDE_ORIGINS = frozenset({"reading", "research", "action", "activity", "lived", "peer", "sound", "smell",
                             "thermal", "light"})
MIN_RELEVANCE = 0.45             # cosine of a whole memory to the question
TARGET_CLIP_LEN = 40             # activity_events targets are stored cut from about here up
FINDING_CLIP_LENS = (600,)       # the length a clipped finding is stored at

_DREAM_TEMPLATE = re.compile(r"^\s*how does (?:a|an) \S+ work\??\s*$", re.I)
_WHOLE_ENDINGS = tuple(".?!\"')]*_`”’。？！")
_lock = threading.Lock()
_busy = False
_retry_after = 0.0


def is_clipped(text: str) -> bool:
    """A stored value that stops mid-way (no closing mark, or an ellipsis)."""
    s = (text or "").rstrip()
    return not s or s.endswith(("…", "...")) or not s.endswith(_WHOLE_ENDINGS)


def eligible(row: dict) -> bool:
    q = (row.get("q") or "").strip()
    if row.get("kind") != "question" or row.get("status") != "faded" or not q.endswith("?"):
        return False                       # no "?" = an intention in the question store, not a question I asked
    if row.get("source") == "dream" or _DREAM_TEMPLATE.match(q):
        return False
    if row.get("set_down_ts") and not row.get("reopened_ts"):
        return False
    return (row.get("line") or {}).get("state") not in ("queued_judge", "pending")


def load_pool() -> list:
    rows: list = []
    for path in FRONTIER_PATHS:
        try:
            doc = json.loads(Path(path).read_text(encoding="utf-8"))
            rows.extend(r for r in doc.get("questions", []) if isinstance(r, dict) and eligible(r))
        except Exception as exc:
            logger.debug("[out_of_nowhere] %s not read: %s", path, exc)
    return rows


def _asked_ts(row: dict) -> float:
    return float((row.get("asked_by") or {}).get("ts") or row.get("born") or 0.0)


def thought_for(row: dict) -> str:
    """The whole thought it came up in: by train id and time, else by the exact intention text."""
    q = (row.get("q") or "").strip()
    train = (row.get("asked_by") or {}).get("train_id")
    when = _asked_ts(row)
    needles = [json.dumps(q, ensure_ascii=False)]
    if train:
        needles.append(f'"{train}"')
    best, best_gap = "", 600.0
    try:
        with open(MONOLOGUE_LOG, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if not any(n in line for n in needles):
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                same_train = bool(train) and rec.get("train_id") == train
                if not same_train and (rec.get("intention") or "").strip() != q:
                    continue
                gap = abs(float(rec.get("ts") or 0.0) - when)
                if gap <= best_gap:
                    best, best_gap = (rec.get("thought") or "").strip(), gap
    except OSError as exc:
        logger.debug("[out_of_nowhere] monologue log not read: %s", exc)
    return "" if is_clipped(best) else best


def _db() -> sqlite3.Connection:
    return sqlite3.connect(Path(DB_PATH).resolve().as_uri() + "?mode=ro", uri=True, timeout=5.0)


def place_and_activity(ts: float) -> tuple[str, str]:
    place = activity = ""
    try:
        with closing(_db()) as conn:
            got = conn.execute(
                "SELECT place FROM fragment_context WHERE tuple_ts BETWEEN ? AND ? AND place IS NOT NULL AND place != '' "
                "AND source NOT LIKE '%dream%' ORDER BY ABS(tuple_ts - ?) LIMIT 1",
                (ts - PLACE_WINDOW_S, ts + PLACE_WINDOW_S, ts)).fetchone()
            place = str(got[0]).replace("_", " ") if got else ""
            got = conn.execute(
                "SELECT action_type, target FROM activity_events WHERE ts BETWEEN ? AND ? ORDER BY ABS(ts - ?) LIMIT 1",
                (ts - ACTIVITY_WINDOW_S, ts + ACTIVITY_WINDOW_S, ts)).fetchone()
            if got:
                action = str(got[0] or "").replace("_", " ")
                target = str(got[1] or "").strip()
                if not target or target == "(unspecified)":
                    activity = action
                elif len(target) < TARGET_CLIP_LEN:
                    activity = f"{action}: {target}"
    except Exception as exc:
        logger.debug("[out_of_nowhere] context not read: %s", exc)
    return place, activity


def _confidences(ids: list) -> dict:
    out: dict = {}
    if not ids:
        return out
    try:
        with closing(_db()) as conn:
            marks = ",".join("?" * len(ids))
            for fid, conf in conn.execute(
                    f"SELECT id, confidence FROM source_state WHERE kind='fragment' AND confidence IS NOT NULL "
                    f"AND id IN ({marks})", ids):
                out[fid] = float(conf)
    except Exception as exc:
        logger.debug("[out_of_nowhere] confidence not read: %s", exc)
    return out


def is_overheard(text: str) -> bool:
    """A line my ear picked up (core.heard.overheard_line, or the murmur). Founder 2026-12-31: audio lines are
    left out of related memory until the hearing work is further on."""
    from core.heard import MURMUR
    return text == MURMUR or bool(_HEARD_LINE.search(text))


def related_memories(question: str, already: str = "") -> tuple[list, str]:
    """(memories, note). Whole memories close enough to the question; the note says why there are none."""
    try:
        import numpy as np
        from core.associative_recall import recall_fragments
        from core.memory.store import _embed, _embed_batch
        qv = _embed(question)
        if qv is None:
            return [], "embedder unavailable"
        found = [m for m in recall_fragments(question, recency=False) if (m.get("content") or "").strip()]
        vecs = _embed_batch([m["content"] for m in found])
        scored = []
        for m, v in zip(found, vecs):
            text = m["content"].strip()
            if v is None or text == question or (already and text == already) or is_clipped(text) or is_overheard(text):
                continue
            score = float(np.dot(qv, v))
            if score >= MIN_RELEVANCE:
                scored.append((score, m))
        scored.sort(key=lambda s: -s[0])
        # Founder 2026-12-31: books, acts and people first; his own musings only when nothing else exists.
        outside = [s for s in scored if (s[1].get("origin") or "lived") in OUTSIDE_ORIGINS]
        scored = outside or scored
        unique: dict = {}          # the same words stored under two origins are one memory
        for s, m in scored:
            unique.setdefault(m["content"].strip(), (s, m))
        kept = list(unique.values())[:MAX_MEMORIES]
        conf = _confidences([m.get("fragment_id") for _, m in kept])
        return [{"content": m["content"].strip(), "origin": m.get("origin") or "lived",
                 "confidence": conf.get(m.get("fragment_id")), "relevance": round(s, 3),
                 "fragment_id": m.get("fragment_id")} for s, m in kept], "" if kept else "nothing relevant"
    except Exception as exc:
        return [], f"recall failed: {type(exc).__name__}: {exc}"


def _ago(seconds: float) -> str:
    for size, name in ((86400, "day"), (3600, "hour"), (60, "minute")):
        n = int(seconds // size)
        if n:
            return f"{n} {name}{'s' if n != 1 else ''} ago"
    return "just now"


def assemble(row: dict, now: float | None = None) -> dict:
    """{"text", "fields", "memory_note"} for one eligible row."""
    now = time.time() if now is None else now
    q = row["q"].strip()
    ts = _asked_ts(row)
    fields: dict = {}
    if ts:
        fields["when"] = f"{time.strftime('%A %d %B %Y, %H:%M', time.localtime(ts))}, {_ago(now - ts)}"
        fields["where"], fields["doing"] = place_and_activity(ts)
    fields["thought"] = thought_for(row)
    finding = (row.get("finding") or "").strip()
    title = (row.get("finding_title") or "").strip()
    # "what you found in your own memory" is a second-person composed block, not a first-person finding
    if finding and title != "what you found in your own memory" and len(finding) not in FINDING_CLIP_LENS \
            and not is_clipped(finding):
        fields["since"] = f"{title}: {finding}" if title else finding
    memories, note = related_memories(q, fields.get("thought") or "")
    fields = {k: v for k, v in fields.items() if v}
    lines = ["Out of nowhere I think of this.", "", f'A question I asked: "{q}"', ""]
    for key, label in (("when", "When"), ("where", "Where"), ("doing", "What I was doing")):
        if key in fields:
            lines.append(f"{label}: {fields[key]}")
    if "thought" in fields:
        lines.append(f'What I was thinking when it came up: "{fields["thought"]}"')
    if "since" in fields:
        lines.append(f"Since then: {fields['since']}")
    if memories:
        lines += ["", "What else I know about this:"]
        for m in memories:
            conf = "" if m["confidence"] is None else f", confidence {m['confidence']:.2f}"
            lines.append(f"- {m['content']} ({m['origin'].replace('_', ' ')}{conf})")
        fields["memories"] = memories
    return {"text": "\n".join(lines).rstrip(), "fields": fields, "memory_note": note}


def _history() -> list:
    rows = []
    try:
        with open(SHADOW_LOG, "r", encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                    rows.append((float(rec["ts"]), rec.get("q_id")))
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        pass
    return rows


def due(now: float, history: list | None = None) -> bool:
    history = _history() if history is None else history
    today = time.strftime("%Y-%m-%d", time.localtime(now))
    if sum(time.strftime("%Y-%m-%d", time.localtime(t)) == today for t, _ in history) >= DAILY_CAP:
        return False
    return not history or now - max(t for t, _ in history) >= MIN_GAP_S


def record(now: float | None = None, rng=random) -> dict | None:
    """Choose one, assemble it, append it to the shadow log. Returns the row written, or None. Never raises."""
    try:
        now = time.time() if now is None else now
        history = _history()
        if not due(now, history):
            return None
        resting = {q for t, q in history if now - t < REST_S}
        pool = [r for r in load_pool() if r.get("id") not in resting]
        if not pool:
            return None
        row = rng.choice(pool)
        built = assemble(row, now)
        out = {"ts": now, "q_id": row.get("id"), "source": row.get("source"), "pool": len(pool), **built}
        from core import profile
        path = Path(profile.guard_path(SHADOW_LOG))
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(out, ensure_ascii=False) + "\n")
        return out
    except Exception as exc:
        logger.warning("[out_of_nowhere] nothing recorded: %s", exc)
        return None


def _run() -> None:
    global _busy, _retry_after
    try:
        if record() is None:
            _retry_after = time.time() + RETRY_S
    finally:
        _busy = False


def maybe_record(rng=random) -> threading.Thread | None:
    """The idle-thought entry point: cheap checks here, the work on a background thread. Never raises."""
    global _busy
    try:
        if os.environ.get("OUT_OF_NOWHERE_RECORD", "") != "1":
            return None
        now = time.time()
        with _lock:
            if _busy or now < _retry_after or rng.random() >= ROLL or not due(now):
                return None
            _busy = True
        thread = threading.Thread(target=_run, name="out-of-nowhere", daemon=True)
        thread.start()
        return thread
    except Exception as exc:
        _busy = False
        logger.debug("[out_of_nowhere] skipped: %s", exc)
        return None
