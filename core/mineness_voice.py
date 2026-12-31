"""
Nascence — self-voice centroid fields for the mineness shadow log (J-6070, plan
docs/staged/mineness_self_voice_centroid.md; replay F-6844, caveat F-6630). SHADOW: logged only.

    voice_sim    = cosine(thought, mean of my own spontaneous thought vectors, last 30 days)
    lib_only     = cosine(thought, mean of all reading fragment vectors)
    voice_margin = voice_sim - lib_only
    voice_epoch  = the UTC day the two centroids were built for (None = not built, fields None)

As in the replay (docs/lab/J-5279_voice_replay.py): k=1, everything a centroid sees is older than that day,
and the newest 8 thoughts before it are left out (they are the groove the comparator already scores).
Centroids are built once a day in a background thread, read-only, and held in memory; nothing is written and
nothing reads these fields. Never raises.
"""
from __future__ import annotations

import datetime as _dt
import json
import logging
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.mineness_voice")

WINDOW_DAYS = 30
GROOVE_N = 8
MIN_VOICE = 30        # fewer matched thoughts than this is not a voice
MIN_LIB = 50
RETRY_S = 3600.0      # after a failed or too-thin build

_DAY = 86400.0
_cache: dict = {}     # {"epoch", "voice", "library"} — replaced whole, never edited in place
_thread: threading.Thread | None = None
_tried: tuple = ("", 0.0)


def _epoch(ts: float) -> str:
    return _dt.datetime.fromtimestamp(ts, _dt.timezone.utc).strftime("%Y-%m-%d")


def _key(text) -> str:
    return " ".join((text or "").split())[:50]   # match key only: the log stores the first 120 characters


def _unit(v):
    import numpy as np
    n = np.linalg.norm(v)
    return v / n if n else v


def _spontaneous_rows(log: Path, since: float, before: float) -> list[tuple[float, str]]:
    """(ts, match key) of spontaneous rows in [since, before), oldest first; reads the log from its end."""
    from core.shadow_log import reverse_lines
    out = []
    for line in reverse_lines(log):
        try:
            r = json.loads(line)
            ts = float(r["ts"])
        except Exception:
            continue
        if ts < since:
            break
        if ts < before and r.get("seed_kind") == "spontaneous":
            out.append((ts, _key(r.get("thought"))))
    return out[::-1]


def build(log: Path, now: float) -> dict | None:
    """Both centroids for the UTC day of `now`, or None when there is too little to build from."""
    import sqlite3

    import numpy as np

    from core.memory import store

    day = (now // _DAY) * _DAY
    since = day - WINDOW_DAYS * _DAY
    rows = _spontaneous_rows(log, since, day)[:-GROOVE_N]
    rows = [r for r in rows if not r[1].startswith("I opened")]   # record-format rows, as in the replay
    if len(rows) < MIN_VOICE:
        return None
    con = sqlite3.connect(f"file:{Path(store.DB_PATH).as_posix()}?mode=ro", uri=True, timeout=30.0)
    try:
        by_key: dict = {}
        for ts, content, emb in con.execute(
                "select timestamp, content, embedding from memory_fragments where origin='inner_thought' "
                "and embedding is not null and timestamp>=? and timestamp<? order by timestamp",
                (since - 30, day + 3)):
            by_key.setdefault(_key(content), []).append((ts, emb))
        voice, n_voice = 0.0, 0
        for ts, key in rows:
            near = [e for t, e in by_key.get(key, ()) if ts - 30 <= t <= ts + 3]
            if near:
                voice = voice + _unit(np.frombuffer(near[-1], dtype=np.float32).astype(np.float64))
                n_voice += 1
        library, n_lib = 0.0, 0
        cur = con.execute("select embedding from memory_fragments where origin='reading' "
                          "and embedding is not null and timestamp<?", (day,))
        while True:
            chunk = cur.fetchmany(2000)
            if not chunk:
                break
            m = np.stack([np.frombuffer(c[0], dtype=np.float32) for c in chunk]).astype(np.float64)
            norms = np.linalg.norm(m, axis=1, keepdims=True)
            library = library + (m / np.where(norms == 0, 1, norms)).sum(axis=0)
            n_lib += len(chunk)
    finally:
        con.close()
    if n_voice < MIN_VOICE or n_lib < MIN_LIB:
        return None
    logger.info("[mineness_voice] centroids for %s: %d own thoughts, %d reading fragments",
                _epoch(day), n_voice, n_lib)
    return {"epoch": _epoch(day), "voice": _unit(voice), "library": _unit(library)}


def _refresh(log: Path, now: float) -> None:
    global _cache
    try:
        built = build(log, now)
        if built:
            _cache = built
    except Exception as exc:
        logger.debug("[mineness_voice] build failed (non-fatal): %s", exc)


def fields(vec, log: Path) -> dict:
    """The four log fields for one thought vector. Starts a rebuild when the day has turned; never waits for it."""
    global _thread, _tried
    out = {"voice_sim": None, "lib_only": None, "voice_margin": None, "voice_epoch": None}
    try:
        now = time.time()
        today = _epoch(now)
        if (_cache.get("epoch") != today and not (_thread and _thread.is_alive())
                and (_tried[0] != today or now - _tried[1] >= RETRY_S)):
            _tried = (today, now)
            _thread = threading.Thread(target=_refresh, args=(Path(log), now), daemon=True,
                                       name="mineness-voice")
            _thread.start()
        c = _cache
        if c:
            import numpy as np
            v = _unit(np.asarray(vec, dtype=np.float64))
            voice, lib = float(v @ c["voice"]), float(v @ c["library"])
            out = {"voice_sim": round(voice, 4), "lib_only": round(lib, 4),
                   "voice_margin": round(voice - lib, 4), "voice_epoch": c["epoch"]}
    except Exception as exc:
        logger.debug("[mineness_voice] fields failed (non-fatal): %s", exc)
    return out
