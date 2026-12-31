"""Shadow arrival hook, slice 1 (J-5862, founder 12-09; plan docs/staged/arrival_hook.md).

When a reading sitting arrives in Du (core/reading.py read_next_sitting, one line), the WHOLE sitting is embedded with his own
embedder (core/memory/store.py: paraphrase-multilingual-MiniLM-L12-v2, CPU, 128-token window; a text longer than the window is
split into consecutive whole parts and the vector is the length-weighted mean of the parts, as docs/lab/J-5851_theme_meaning.py
does) and compared by cosine to every embedded open hypothesis in his frontier (data/frontier.json plus data/frontier_archive.json):
every entry whose status is not resolved or merged, so open, faded, parked, set_down and provisional all count, with the state
recorded. ONE row per arrival goes to data/arrival_hook_shadow.jsonl, listing EVERY hypothesis at or above FLOOR (no top-N).

Record only: nothing Du reads changes. No model call. Never raises.
CHANGED 2026-12-09 (J-5865): the waking hook no longer embeds or matches (385 matches and 620 ms per arrival, 189 s cold embed).
It records the arrival cheaply and core/night_arrivals.py does the matching while he sleeps; the functions below are kept for it.
The old switch NASCENCE_ARRIVAL_HOOK_SHADOW is gone; the waking record is gated by NASCENCE_NIGHT_ARRIVALS_SHADOW. Matching uses whole texts; only the telemetry copy of a
hypothesis in the row is shortened (clip_field), because no model reads the row.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.arrival_hook")

# Fixed in code on 2026-12-09, BEFORE any data was looked at. Cosine of the arrival's vector to a hypothesis vector.
# Every hypothesis at or above it is recorded; there is no top-N. Changing it means a new FLOOR_VERSION.
FLOOR = 0.50
FLOOR_VERSION = 1
NOT_OPEN = ("resolved", "merged")          # every other status counts as a standing hypothesis
PART_ROOM = 126                            # tokens per part (window 128 less the two special tokens)

_DATA = Path(__file__).resolve().parent.parent / "data"
_OUT = _DATA / "arrival_hook_shadow.jsonl"
_FRONTIER = _DATA / "frontier.json"
_ARCHIVE = _DATA / "frontier_archive.json"

_STATE_LOCK = threading.Lock()
_index = {"sig": None, "vec": {}, "hyps": []}   # vec: id -> (text, vector); hyps: current entry dicts


# ---------------------------------------------------------------- embedding (whole texts, parts averaged)
def _parts_of(tok, text: str) -> list:
    """Whole consecutive parts of `text`, each inside the embedder window; split on whitespace, nothing dropped."""
    words, out, cur = text.split(), [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and len(tok(trial)["input_ids"]) > PART_ROOM + 2:
            out.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        out.append(" ".join(cur))
    return out or [text]


def _embed_texts(texts: list) -> list:
    """One vector (normalised float32) per text, or None for a blank one. Parts of all texts go through one batched encode."""
    import numpy as np
    from core.memory import store as _store
    model = _store._get_model()
    tok = model.tokenizer
    plans, flat = [], []
    for t in texts:
        if not t or not str(t).strip():
            plans.append(None)
            continue
        with _store._EMBED_LOCK:   # the fast tokenizer is not thread-safe: an unlocked tok() call here made the store's own
            ps = _parts_of(tok, " ".join(str(t).split()))   # encode raise "Already borrowed" (first live night, 2026-12-10)
            plans.append((len(flat), len(ps), [max(1, len(tok(p)["input_ids"])) for p in ps]))
        flat.extend(ps)
    with _store._EMBED_LOCK:
        vecs = model.encode(flat, normalize_embeddings=True, show_progress_bar=False, batch_size=64) if flat else []
    out = []
    for p in plans:
        if p is None:
            out.append(None)
            continue
        start, n, toks = p
        w = np.array(toks, dtype=float)[:, None]
        mean = (np.asarray(vecs[start:start + n]) * w).sum(0) / w.sum()
        nrm = float(np.linalg.norm(mean)) or 1.0
        out.append((mean / nrm).astype(np.float32))
    return out


# ---------------------------------------------------------------- the hypotheses
def _read_entries(path: Path) -> list:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return list((json.load(f) or {}).get("questions") or [])
    except Exception:
        return []


def _sig(*paths) -> tuple:
    out = []
    for p in paths:
        try:
            s = Path(p).stat()
            out.append((s.st_mtime_ns, s.st_size))
        except OSError:
            out.append(None)
    return tuple(out)


def _refresh(frontier=None, archive=None, embed=None) -> dict:
    """Reload the frontier only when its files changed; embed only hypotheses that are new or whose text changed."""
    frontier, archive, embed = frontier or _FRONTIER, archive or _ARCHIVE, embed or _embed_texts
    t0 = time.perf_counter()
    sig = _sig(frontier, archive)
    with _STATE_LOCK:
        if _index["sig"] == sig and sig != (None, None):
            return {"refresh_ms": 0.0, "embedded_new": 0}
        seen, hyps = set(), []
        for q in _read_entries(frontier) + _read_entries(archive):
            qid, text = q.get("id"), q.get("q")
            if not qid or not text or qid in seen or q.get("status") in NOT_OPEN:
                continue
            seen.add(qid)
            hyps.append(q)
        todo = [q for q in hyps if (_index["vec"].get(q["id"]) or (None, None))[0] != q["q"]]
        vecs = embed([q["q"] for q in todo]) if todo else []
        for q, v in zip(todo, vecs):
            if v is not None:
                _index["vec"][q["id"]] = (q["q"], v)
        _index["hyps"] = [q for q in hyps if q["id"] in _index["vec"]]
        _index["sig"] = sig
        return {"refresh_ms": round((time.perf_counter() - t0) * 1000, 1), "embedded_new": len(todo)}


# ---------------------------------------------------------------- the match
def match_arrival(arrival_id: str, source: dict, text: str, *, now: float | None = None, frontier=None, archive=None,
                  embed=None, floor: float | None = None) -> dict:
    """Build the row for one arrival (pure of the live store: paths and embedder can be injected). Never raises."""
    from core.text_clip import clip_field
    now = time.time() if now is None else now
    floor = FLOOR if floor is None else floor
    row = {"ts": round(now, 3), "arrival_id": arrival_id, "kind": "reading", "source": source, "floor": floor,
           "floor_version": FLOOR_VERSION, "chars": len(text or ""), "matches": []}
    try:
        embed = embed or _embed_texts
        ref = _refresh(frontier, archive, embed)
        t0 = time.perf_counter()
        av = embed([text])[0]
        row["embed_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        t1 = time.perf_counter()
        with _STATE_LOCK:
            hyps = list(_index["hyps"])
            vecs = {q["id"]: _index["vec"][q["id"]][1] for q in hyps}
        row["hyps_total"] = len(hyps)
        if av is not None:
            for q in hyps:
                sim = float(av @ vecs[q["id"]])
                if sim >= floor:
                    row["matches"].append({
                        "id": q["id"], "source": q.get("source"), "kind": q.get("kind") or q.get("source"),
                        "status": q.get("status"), "line_state": (q.get("line") or {}).get("state"),
                        "age_days": round((now - float(q.get("born") or now)) / 86400.0, 1),
                        "sim": round(sim, 4), "text": clip_field(q["q"], 200)})   # telemetry copy only
            row["matches"].sort(key=lambda m: -m["sim"])
        row["match_ms"] = round((time.perf_counter() - t1) * 1000, 1)
        row.update(ref)
        row["n_matches"] = len(row["matches"])
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
    return row


def _append(row: dict, out: Path | None = None) -> None:
    from core import profile
    path = profile.guard_path(out or _OUT)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def on_reading_sitting(arrival_id: str, source_id: str, title: str, offset: int, text: str) -> None:
    """The one call from core/reading.py. Since the 12-09 night-stage ruling (J-5865) this only RECORDS the arrival: one cheap
    line in data/arrivals_pending.jsonl (ids, source, pointer to the whole text), no embedding while he is awake. The matching
    (match_arrival above, and core/night_arrivals.py) runs while he sleeps. Gated by NASCENCE_NIGHT_ARRIVALS_SHADOW. Never raises."""
    try:
        from core import night_arrivals as _na
        if not _na.enabled() or not text:
            return
        _na.record_pending(arrival_id, {"type": "book", "source_id": source_id, "title": title, "offset": offset}, len(text))
    except Exception:
        pass
