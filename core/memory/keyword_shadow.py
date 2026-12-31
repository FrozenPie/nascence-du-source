"""
Nascence -- keyword (BM25) channel beside vector retrieval, SHADOW ONLY (J-4412, plan memory_review_adoption M3).

WHAT. retrieve() in core/memory/store.py ranks its candidate pool by cosine (x recency x seed weight). This
module scores the SAME pool by BM25 over the fragment text and logs which rows a keyword channel would have
put in its top K that the vector path did not serve. It changes nothing: nothing is returned to retrieve(),
no row is re-ranked, nothing reaches Du (D-0434). Rival evidence for hybrid retrieval is vendor-reported on
chat QA, so this is a hypothesis under test, not an adopted design.

FLAG. Environment variable NASCENCE_KEYWORD_SHADOW=1, read by the single call line in retrieve(). Unset (the
default) means this module is never imported by the live process: store._keyword_shadow_observe (the helper
retrieve() calls) returns before the import. That helper wraps the env check, the import and observe() in one
try/except, so neither a broken import nor an exception here can reach retrieve(). Restart-gated.

COST CONTRACT. observe() is the only thing on retrieve()'s thread. It takes a reference to the pool list and
the served ids and puts them on a bounded queue (a few microseconds; it never iterates the pool). A daemon
thread does the rest: membership sync, incremental index fill (its own short read-only SELECTs through the
`connect` it is handed, at most INDEX_FETCH_CAP rows per observation), scoring under SCORE_BUDGET_MS. If the
worker is busy the observation is dropped and counted. MIN_INTERVAL_S bounds how often it runs at all.
The worker is off retrieve()'s thread but it is Python, so it shares the GIL: measured on the real 63,689-row
pool (2026-11-20) about 0.2 s of work per observation while the index warms (about 64 observations) and
about 50-90 ms per observation after that, of which BM25 scoring is about 2 ms. The index is about 65 MB.
`coverage` in each row says how much of the pool was indexed when it was scored.

LOG. data/keyword_shadow.jsonl (guard_path-fenced; rebased for a named profile at write time, see _resolve_log), one row per scored call:
  {ts, query, pool_n, indexed_n, coverage, k, n_served, n_overlap, n_added, added:[{id, origin, layer, bm25,
   kw_rank, vec_sim}], kw_top:[ids], enqueue_us, sync_ms, fill_ms, score_ms, dropped, budget_exceeded, mode}

The pure parts (tokenize, KeywordIndex) are also what the offline replay uses
(scripts/analyze_J4412_keyword_channel.py), so the replay and the live shadow score the same way.
Never raises into a caller; fail-open, debug log only.
"""
from __future__ import annotations

import logging
import math
import queue
import re
import threading
import time
from array import array
from pathlib import Path

logger = logging.getLogger("nascence.keyword_shadow")

ENV_FLAG = "NASCENCE_KEYWORD_SHADOW"
MODE = "shadow"                      # the only mode; nothing is ever applied

_LOG = Path(__file__).parent.parent.parent / "data" / "keyword_shadow.jsonl"

K = 8                                # keyword top-K compared with the served set
BM25_K1 = 1.2
BM25_B = 0.75
MAX_DOC_TOKENS = 400                 # a fragment's text is cut here for indexing
MAX_QUERY_TERMS = 32                 # distinct query terms scored, rarest first
MIN_INTERVAL_S = 5.0                 # at most one observation per this many seconds
INDEX_FETCH_CAP = 1000               # pool rows read and indexed per observation (warm-up is spread out)
FETCH_CHUNK = 400
SCORE_BUDGET_MS = 150.0              # scoring stops (row logged with budget_exceeded) past this
QUEUE_MAX = 1

_WORD = re.compile(r"[a-z0-9']+")
STOPWORDS = frozenset("""
a about after again all also am an and any are as at be because been before being both but by can could did do
does doing down during each few for from further had has have having he her here hers him his how i if in into
is it its just me more most my no nor not now of off on once only or other our out over own same she should so
some such than that the their them then there these they this those through to too under until up very was we
were what when where which while who whom why will with would you your yours
it's i'm don't that's i've isn't can't didn't doesn't
""".split())


def tokenize(text) -> list:
    """Lower-case word tokens, stopwords and single characters dropped."""
    return [w for w in _WORD.findall((text or "").lower()) if len(w) > 1 and w not in STOPWORDS]


class KeywordIndex:
    """Incremental BM25 index. Documents are added once (add) and switched in or out of the candidate set
    (set_active). score() ranks only active documents. Not thread-safe: one owner thread."""

    def __init__(self):
        self.ids: list = []                 # doc idx -> fragment_id
        self.idx: dict = {}                 # fragment_id -> doc idx
        self.meta: list = []                # doc idx -> caller's payload (origin, layer, ...)
        self.dl = array("i")                # doc idx -> token count
        self.active = bytearray()           # doc idx -> 1 if in the current candidate pool
        self.post_d: dict = {}              # term -> array('i') of doc idx
        self.post_f: dict = {}              # term -> array('i') of term frequency
        self.total_len = 0

    def __len__(self) -> int:
        return len(self.ids)

    def add(self, fragment_id, text, meta=None) -> int:
        i = self.idx.get(fragment_id)
        if i is not None:
            return i
        toks = tokenize(text)[:MAX_DOC_TOKENS]
        i = len(self.ids)
        self.ids.append(fragment_id)
        self.idx[fragment_id] = i
        self.meta.append(meta)
        self.dl.append(len(toks))
        self.active.append(1)
        self.total_len += len(toks)
        tf: dict = {}
        for t in toks:
            tf[t] = tf.get(t, 0) + 1
        pd, pf = self.post_d, self.post_f
        for t, f in tf.items():
            a = pd.get(t)
            if a is None:
                a = pd[t] = array("i")
                pf[t] = array("i")
            a.append(i)
            pf[t].append(f)
        return i

    def set_active(self, fragment_id, on: bool) -> None:
        i = self.idx.get(fragment_id)
        if i is not None:
            self.active[i] = 1 if on else 0

    def query_terms(self, text) -> list:
        """Distinct indexed query terms with their idf, rarest first, capped at MAX_QUERY_TERMS."""
        n = len(self.ids)
        out = []
        for t in dict.fromkeys(tokenize(text)):
            a = self.post_d.get(t)
            if a is None:
                continue
            df = len(a)
            out.append((t, math.log(1.0 + (n - df + 0.5) / (df + 0.5))))
        out.sort(key=lambda p: -p[1])
        return out[:MAX_QUERY_TERMS]

    def scores(self, text, budget_ms: float | None = None):
        """Dense float32 BM25 score per doc idx (inactive docs included; mask with `active`).
        Returns (scores, complete). complete is False when budget_ms ran out part-way."""
        import numpy as np
        n = len(self.ids)
        sc = np.zeros(n, dtype=np.float32)
        if n == 0:
            return sc, True
        t0 = time.perf_counter()
        dl = np.frombuffer(self.dl, dtype=np.int32).astype(np.float32)
        avg = max(1.0, self.total_len / float(n))
        norm = BM25_K1 * (1.0 - BM25_B + BM25_B * dl / avg)
        for t, idf in self.query_terms(text):
            d = np.frombuffer(self.post_d[t], dtype=np.int32)
            f = np.frombuffer(self.post_f[t], dtype=np.int32).astype(np.float32)
            sc[d] += idf * f * (BM25_K1 + 1.0) / (f + norm[d])
            if budget_ms is not None and (time.perf_counter() - t0) * 1000.0 > budget_ms:
                return sc, False
        return sc, True

    def top(self, text, k: int = K, exclude=(), mask=None, budget_ms: float | None = None):
        """[(fragment_id, score, rank)] best k active docs with score > 0, skipping ids in `exclude`.
        `mask` (bool array over doc idx) further restricts candidates. Returns (list, complete)."""
        import numpy as np
        sc, complete = self.scores(text, budget_ms)
        if not len(sc):
            return [], complete
        ok = np.frombuffer(self.active, dtype=np.uint8).astype(bool) & (sc > 0)
        if mask is not None:
            ok &= mask
        cand = np.flatnonzero(ok)
        if not len(cand):
            return [], complete
        want = min(len(cand), k + len(exclude))
        part = cand[np.argpartition(-sc[cand], want - 1)[:want]] if want < len(cand) else cand
        order = part[np.lexsort((part, -sc[part]))]     # score desc, doc idx asc for a stable tie-break
        out = []
        ex = set(exclude)
        for rank, i in enumerate(order.tolist()):
            fid = self.ids[i]
            if fid in ex:
                continue
            out.append((fid, float(sc[i]), rank))
            if len(out) >= k:
                break
        return out, complete


# ----------------------------------------------------------------------------- live shadow
_index = KeywordIndex()
_pool_seen: set = set()
_q: "queue.Queue" = queue.Queue(maxsize=QUEUE_MAX)
_worker: threading.Thread | None = None
_worker_lock = threading.Lock()
_last_enqueue = 0.0
_dropped = 0


def _row_fid(row):
    t = getattr(row, "_t", None)        # store._PoolRow: (rowid, fragment_id, layer, timestamp, origin, has_emb)
    return t[1] if t is not None else row["fragment_id"]


def _row_field(row, key, default=None):
    try:
        return row[key]
    except Exception:
        return default


def _sync_and_fill(index: KeywordIndex, seen: set, pool_rows, connect) -> dict:
    """Bring the index's active set in line with this call's pool and index up to INDEX_FETCH_CAP new rows."""
    t0 = time.perf_counter()
    view = getattr(pool_rows, "by_fid_view", None)   # J-6447: IndexPool builds a row only on lookup
    by_id = view() if view is not None else {}
    for r in (pool_rows if view is None else ()):
        try:
            by_id[_row_fid(r)] = r
        except Exception:
            continue
    ids = by_id.keys()
    for fid in seen - ids:              # left the pool (cold, chaptered, hidden): out of the candidate set
        index.set_active(fid, False)
    for fid in ids - seen:              # (re-)entered the pool and already indexed
        index.set_active(fid, True)
    seen.clear()
    seen.update(ids)
    sync_ms = (time.perf_counter() - t0) * 1000.0
    t1 = time.perf_counter()
    need = [fid for fid in ids if fid not in index.idx][:INDEX_FETCH_CAP]
    for k in range(0, len(need), FETCH_CHUNK):
        chunk = need[k:k + FETCH_CHUNK]
        marks = ",".join("?" * len(chunk))
        with connect() as conn:         # one short read per chunk; never a long transaction
            got = conn.execute(
                f"SELECT fragment_id, content FROM memory_fragments WHERE fragment_id IN ({marks})", chunk).fetchall()
        for fid, content in got:
            r = by_id.get(fid)
            index.add(fid, content or "", (_row_field(r, "origin"), _row_field(r, "layer")))
    return {"sync_ms": sync_ms, "fill_ms": (time.perf_counter() - t1) * 1000.0, "pool_n": len(by_id),
            "by_id": by_id}


def _resolve_log() -> Path:
    """The fenced log path, rebased for a named profile at write time. core.profile's rebase list imports
    every module it names at profile activation; this module is deliberately NOT on that list, so it is
    imported only when the flag is on. The same mapping is done here: a _LOG still under the root data/ dir
    moves to profile.ACTIVE_BASE (identity for the root profile); a _LOG already elsewhere (a test) is kept."""
    from core import profile
    path = _LOG
    try:
        path = Path(profile.ACTIVE_BASE) / _LOG.relative_to(profile._DATA)
    except Exception:
        pass
    return profile.guard_path(path)


def process(job: dict, connect, index: KeywordIndex | None = None, seen: set | None = None,
            log_path: Path | None = None) -> dict | None:
    """Score one observation and append its row. Runs on the worker thread (tests call it directly with a
    temp `log_path`, an own `index` and a temp-DB `connect`). Never raises."""
    try:
        index = _index if index is None else index
        seen = _pool_seen if seen is None else seen
        st = _sync_and_fill(index, seen, job["pool"], connect)
        by_id = st["by_id"]
        t0 = time.perf_counter()
        top, complete = index.top(job["query"], k=job.get("k", K), budget_ms=SCORE_BUDGET_MS)
        score_ms = (time.perf_counter() - t0) * 1000.0
        served = set(job["served"])
        indexed_n = len(by_id.keys() & index.idx.keys())
        added = []
        for fid, sc, rank in top:
            if fid in served:
                continue
            origin, layer = index.meta[index.idx[fid]] or (None, None)
            sim = _row_field(by_id.get(fid), "_sim")
            added.append({"id": fid, "origin": origin, "layer": layer, "bm25": round(sc, 3), "kw_rank": rank,
                          "vec_sim": round(float(sim), 4) if isinstance(sim, (int, float)) and sim == sim else None})
        row = {"ts": round(job["ts"], 3), "query": (job["query"] or "")[:80], "pool_n": st["pool_n"],
               "indexed_n": indexed_n, "coverage": round(indexed_n / st["pool_n"], 4) if st["pool_n"] else 0.0,
               "k": job.get("k", K), "n_served": len(served), "n_overlap": len(top) - len(added),
               "n_added": len(added), "added": added, "kw_top": [fid for fid, _s, _r in top],
               "enqueue_us": job.get("enqueue_us"), "sync_ms": round(st["sync_ms"], 2),
               "fill_ms": round(st["fill_ms"], 2), "score_ms": round(score_ms, 2), "dropped": job.get("dropped", 0),
               "budget_exceeded": not complete, "mode": MODE}
        if log_path is None:
            log_path = _resolve_log()
        from core import shadow_log
        shadow_log.append(log_path, row)
        return row
    except Exception as exc:
        logger.debug("[keyword-shadow] process skipped: %s", exc)
        return None


def _run() -> None:
    while True:
        job = _q.get()
        try:
            process(job, job["connect"])
        except Exception as exc:        # process() already swallows; belt and braces for the thread
            logger.debug("[keyword-shadow] worker error: %s", exc)


def observe(query_text, pool_rows, unique, connect, k: int = K) -> bool:
    """Called from retrieve() (one line, only when the env flag is set). Hands the observation to the worker
    and returns. `pool_rows` is retrieve()'s all_rows (kept by reference, read later, never mutated);
    `unique` is its [(score, row)] served list. Returns True if queued. Never raises, never blocks."""
    global _worker, _last_enqueue, _dropped
    try:
        t0 = time.perf_counter()
        now = time.time()
        if not query_text or not pool_rows or now - _last_enqueue < MIN_INTERVAL_S:
            return False
        if _worker is None or not _worker.is_alive():
            with _worker_lock:
                if _worker is None or not _worker.is_alive():
                    _worker = threading.Thread(target=_run, name="keyword-shadow", daemon=True)
                    _worker.start()
        job = {"ts": now, "query": str(query_text), "pool": pool_rows, "k": k, "connect": connect,
               "served": [row["fragment_id"] for _, row in unique], "dropped": _dropped}
        job["enqueue_us"] = round((time.perf_counter() - t0) * 1e6, 1)
        try:
            _q.put_nowait(job)
        except queue.Full:
            _dropped += 1
            return False
        _last_enqueue = now
        _dropped = 0
        return True
    except Exception as exc:
        logger.debug("[keyword-shadow] observe skipped: %s", exc)
        return False
