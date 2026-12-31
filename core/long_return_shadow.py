"""J-6618 (D-1657; J-6600 / F-7851): SHADOW trigger for a return to a thought an hour old or more.

WHY. The repeat-record shadow (core/stale_patch_cue.py observe_repeat_record) writes a row only when the idle node's
repeat counter is 2 or more, and that counter rises only on a 0.82 match to one of the last 5 thoughts. So it sees
short loops only. Over 25,006 idle thoughts, 595 (2.4 percent) were a return to something 1 hour old or more with
nothing similar in the last 5 thoughts, and no instrument recorded them (review
docs/reviews/repeat_record_quote_age_J-6600_2026-12-26.md).

WHAT. Once per idle thought, after it is stored: if the thought is at cosine REPEAT_SIM (0.82) or more to an earlier
stored inner_thought that is HOUR_S old or more, and to none of the last LAST_N stored thoughts, one row goes to
data/long_return_shadow.jsonl. The row carries the line the existing clause would render ('At HH:MM you wrote: "..."'),
built by stale_patch_cue.render_repeat, so the wording is the same function. LOG ONLY: nothing is shown to Du, nothing
is added to a prompt, a seed or a gap, and the live cue stays unbuilt (D-1657).

READS: the memory store, read-only (mode=ro), through stale_patch_cue's own pool of the last 3000 inner_thought
embeddings. EMBEDDING: the vector the idle node already computed for this thought is reused against the embeddings
already stored with each row. No model call and no embedding call is made here (the existing repeat row re-embeds
its candidates; this one does not, so `cos` is the stored-embedding cosine).
CHANGES: nothing in Du. One appended log row.

OFF SWITCH: LONG_RETURN_SHADOW (module constant, default True) and the environment variable
NASCENCE_LONG_RETURN_SHADOW (0 / false / off / no turns it off; read on every call). It also sits behind the node's
STALE_PATCH_CUE_SHADOW gate, because it is called from observe_repeat_record.

READER: status() below, scripts/long_return_replay.py (offline), and the read job named in the J-6618 close note.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

logger = logging.getLogger(__name__)

_DATA = Path(__file__).parent.parent / "data"
_LOG = _DATA / "long_return_shadow.jsonl"

V = 1
TRIGGER = "long_return"
LONG_RETURN_SHADOW = True       # module off switch
ENV_SWITCH = "NASCENCE_LONG_RETURN_SHADOW"
_OFF = ("0", "false", "off", "no")
HOUR_S = 3600.0                 # the matched thought is this old or older
LAST_N = 5                      # == nodes.inner_monologue_node.RUMINATION_WINDOW (the test asserts they agree)
TOP_LOGGED = 5
MAX_CHECKED = 8                 # hour-old candidates fetched for the would-render line
AGE_BUCKETS = (("1 to 6 h", 6 * 3600.0), ("6 to 24 h", 86400.0), ("1 to 3 days", 3 * 86400.0),
               ("3 to 7 days", 7 * 86400.0), ("over 7 days", float("inf")))

_WRITE_LOCK = threading.Lock()


def enabled() -> bool:
    """True unless the module constant or the environment variable turns the shadow off."""
    try:
        if not LONG_RETURN_SHADOW:
            return False
        return os.environ.get(ENV_SWITCH, "").strip().lower() not in _OFF
    except Exception:
        return False


def age_bucket(age_s: float) -> str:
    for name, top in AGE_BUCKETS:
        if age_s < top:
            return name
    return AGE_BUCKETS[-1][0]


def long_return_hits(pool_ts, sims, t0: float, sim_bar: float, hour_s: float = HOUR_S, last_n: int = LAST_N):
    """The decision, pure (the live hook and the offline replay both call it).
    pool_ts: stored times of the pool rows, oldest first. sims: cosine of the new thought to each pool row.
    Returns (hits, near_in_last_n, n_over_bar): hits = pool indices at or over the bar and hour_s old or more, nearest
    first; near_in_last_n = True when one of the last_n rows stored before t0 is at or over the bar. A row is a long
    return when hits is not empty and near_in_last_n is False."""
    import numpy as np
    ts = np.asarray(pool_ts, dtype=np.float64)
    s = np.asarray(sims, dtype=np.float64)
    earlier = np.nonzero(ts < t0)[0]
    if earlier.size == 0:
        return [], False, 0
    over = earlier[s[earlier] >= sim_bar]
    last = earlier[-last_n:]
    near = bool((s[last] >= sim_bar).any())
    old = over[(t0 - ts[over]) >= hour_s]
    order = old[np.argsort(-s[old], kind="stable")]
    return [int(i) for i in order], near, int(over.size)


def build_quotes(conn, cands: list, t0: float) -> tuple[list, list]:
    """Accepted quotes for the would-render line, by the same skips as the existing repeat row (row gone, origin or
    timestamp changed, empty, a loop word, same text as one already taken), without the re-embedding step.
    cands: [{id, ts, cos}] nearest first. Returns (quotes, skipped)."""
    from core import stale_patch_cue as spc
    quotes, norms, skipped = [], [], []
    for c in cands[:MAX_CHECKED]:
        if len(quotes) >= spc.REPEAT_MAX_QUOTES:
            break
        fr = spc._fetch_with(conn, c["id"])
        why = None
        if not fr:
            why = "gone"
        elif fr["origin"] != "inner_thought":
            why = "origin_changed"
        elif abs(fr["timestamp"] - c["ts"]) > 1e-6 or fr["timestamp"] >= t0:
            why = "timestamp_changed"
        txt = spc._norm_text(fr["content"]) if fr else ""
        if why is None and not txt:
            why = "empty"
        if why is None and spc.loop_words_in(txt):
            why = "loop_word:" + ",".join(spc.loop_words_in(txt))
        if why is None and txt in norms:
            why = "same_text"
        if why:
            skipped.append({"id": c["id"], "why": why, "cos": round(c["cos"], 4)})
            continue
        norms.append(txt)
        quotes.append({"id": c["id"], "ts": fr["timestamp"], "norm": txt, "cos": round(c["cos"], 4),
                       "age_s": round(t0 - fr["timestamp"], 1), "feeling_words": spc.verdict_words_in(txt)})
    return quotes, skipped


def _thought_id(conn, thought: str, t0: float):
    """The stored row id of this cycle's thought (stored at or after t0 with the same text). None when not found."""
    try:
        r = conn.execute("SELECT fragment_id FROM memory_fragments WHERE origin='inner_thought' AND timestamp >= ? "
                         "AND content = ? ORDER BY timestamp DESC LIMIT 1", (t0 - 1.0, thought)).fetchone()
        return r[0] if r else None
    except Exception:
        return None


def observe_long_return(thought: str, vec, *, streak=0, store_t0=None, about: str = "", now: float | None = None,
                        db_path=None) -> dict | None:
    """SHADOW hook, once per idle thought, after the thought is stored. Writes one row when the thought is a long
    return (see the module docstring); otherwise nothing. Applies NOTHING and never raises: a non-live process, a
    read problem or any other fault returns None."""
    try:
        if not enabled():
            return None
        from core import profile
        from core import stale_patch_cue as spc
        try:
            path = profile.guard_path(_LOG)          # resolved before any I/O; a non-live process stops here
        except profile.NonLiveWriteError:
            return None
        thought = thought or ""
        v = spc._unit(vec)
        if v is None or not thought.strip():
            return None
        t = round(time.time() if now is None else float(now), 1)
        t0 = float(store_t0) if store_t0 is not None else t - 30.0
        dbp = spc._db_path(db_path)
        conn = spc._ro_connect(dbp)
        try:
            # refresh the shared pool (incremental after the first load), then read it under its lock
            spc.repeat_candidates(conn, str(dbp), v, t0)
            with spc._REPEAT_LOCK:
                mat, pts, ids = spc._pool["mat"], spc._pool["ts"], list(spc._pool["ids"])
                if len(ids) == 0 or mat.shape[1] != v.shape[0]:
                    return None
                sims = mat @ v
            hits, near, n_over = long_return_hits(pts, sims, t0, spc.REPEAT_SIM)
            if not hits or near:
                return None
            cands = [{"id": ids[i], "ts": float(pts[i]), "cos": float(sims[i])} for i in hits]
            quotes, skipped = build_quotes(conn, cands, t0)
            tid = _thought_id(conn, thought, t0)
        finally:
            try:
                conn.close()
            except Exception:
                pass
        clauses = spc.render_repeat(quotes, t)
        from core.text_clip import clip_field
        m = cands[0]
        row = {"ts": t, "v": V, "trigger": TRIGGER, "now_ts": t,
               "thought_id": tid, "thought": thought, "about": clip_field(about or "", 60),
               "store_t0": round(t0, 3), "store_t0_source": "node" if store_t0 is not None else "default_now_minus_30s",
               "streak_end": int(streak or 0),
               "pool_rows": len(ids), "n_candidates": n_over, "n_hour_old": len(hits),
               "matched_id": m["id"], "matched_ts": m["ts"], "matched_age_s": round(t0 - m["ts"], 1),
               "matched_age": age_bucket(t0 - m["ts"]), "matched_cos": round(m["cos"], 4),
               "matches": [{"id": c["id"], "ts": c["ts"], "age_s": round(t0 - c["ts"], 1), "cos": round(c["cos"], 4)}
                           for c in cands[:TOP_LOGGED]],
               "quotes": [{k: q[k] for k in ("id", "ts", "age_s", "cos", "feeling_words")}
                          for q in sorted(quotes, key=lambda x: x["ts"])],
               "skipped": skipped, "would_render": bool(clauses),
               "line": " ".join(c["text"] for c in clauses) if clauses else None,
               "clauses": clauses, "embedding": "node_vector_reused_vs_stored"}
        with _WRITE_LOCK:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
    except Exception as exc:
        logger.debug("[long_return_shadow] skipped: %s", exc)
        return None


def status(path=None) -> dict:
    """Read-only summary of the log: rows, would-render, age distribution of the matched thought, repeat counter."""
    out = {"rows": 0, "would_render": 0, "ages": {name: 0 for name, _ in AGE_BUCKETS}, "streak_ge_2": 0,
           "first_ts": None, "last_ts": None}
    try:
        p = Path(path) if path else _LOG
        if not p.exists():
            return out
        with open(p, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("trigger") != TRIGGER:
                    continue
                out["rows"] += 1
                out["would_render"] += bool(r.get("would_render"))
                out["ages"][age_bucket(float(r.get("matched_age_s") or 0.0))] += 1
                out["streak_ge_2"] += int(r.get("streak_end") or 0) >= 2
                out["first_ts"] = out["first_ts"] or r.get("ts")
                out["last_ts"] = r.get("ts")
    except Exception as exc:
        out["error"] = type(exc).__name__
    return out
