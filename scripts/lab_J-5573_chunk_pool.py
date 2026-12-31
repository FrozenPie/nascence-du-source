"""J-5573 (D-1288): the 5 embedding-slice sites, current vector against a chunk-and-pool vector of the whole text.

Read-only on every store (sqlite mode=ro); writes one report to --out. No hub calls.
  --count-only   tokenizer only, no model: how often each char slice is a no-op (the embedder stops first).
  (default)      CPU embedder: cosine(current, pooled) per slice, the dream restate gate (0.92) over consecutive
                 scenes, and core/dream_met.evaluate_arcs run twice (260-char tail vs whole narrative pooled).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
PIECES = 126                      # max_seq_length 128 minus the two special tokens
SLICES = {"dream_usage_400": 400, "redirect_600": 600, "follow_1500": 1500}
RESTATE_SIM = 0.92                # nodes/dream_node.py DREAM_RESTATE_SIM


def chunks(text: str, offsets_fn, pieces: int = PIECES) -> list[tuple[str, int]]:
    """Split the whole text into consecutive windows of at most `pieces` word pieces: [(chunk, n_pieces)]."""
    off = offsets_fn(text)
    if len(off) <= pieces:
        return [(text, max(1, len(off)))]
    starts = [off[i][0] for i in range(0, len(off), pieces)]
    starts[0] = 0
    ends = starts[1:] + [len(text)]
    return [(text[a:b], min(pieces, len(off) - n * pieces)) for n, (a, b) in enumerate(zip(starts, ends))]


def pooled(text: str, embed_fn, offsets_fn) -> np.ndarray:
    """Piece-count weighted mean of the chunk vectors, renormalised."""
    parts = chunks(text, offsets_fn)
    v = sum(np.asarray(embed_fn(c), dtype=np.float32) * n for c, n in parts)
    return v / (float(np.linalg.norm(v)) or 1.0)


def slice_is_noop(text: str, limit: int, offsets_fn) -> bool:
    """True when embed(text[:limit]) equals embed(text): nothing was cut, or the embedder stops before the cut."""
    return len(text) <= limit or len(offsets_fn(text[:limit])) > PIECES


def count_noop(texts: list[str], offsets_fn) -> dict:
    out = {}
    for name, n in SLICES.items():
        over = [t for t in texts if len(t) > n]
        out[name] = {"texts": len(texts), "longer_than_slice": len(over),
                     "slice_changes_vector": sum(not slice_is_noop(t, n, offsets_fn) for t in over),
                     "longer_than_embedder": sum(len(offsets_fn(t)) > PIECES for t in texts)}
    return out


def _q(xs: list[float]) -> dict:
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "min": round(float(min(xs)), 4), "p10": round(float(np.quantile(xs, .1)), 4),
            "median": round(float(np.median(xs)), 4)}


def vector_shift(texts: list[str], embed_fn, offsets_fn) -> dict:
    return {name: _q([float(np.dot(embed_fn(t[:n]), pooled(t, embed_fn, offsets_fn)))
                      for t in texts if len(offsets_fn(t)) > PIECES]) for name, n in SLICES.items()}


def restate_gate(arcs: list[dict], embed_fn, offsets_fn) -> dict:
    now, new, n = 0, 0, 0
    flips = []
    for r in arcs:
        s = [(d.get("narrative") or "") for d in r.get("scenes_detail") or []]
        for i, (a, b) in enumerate(zip(s, s[1:])):
            if not a.strip() or not b.strip():
                continue
            n += 1
            x = float(np.dot(embed_fn(a[:400]), embed_fn(b[:400]))) >= RESTATE_SIM
            y = float(np.dot(pooled(a, embed_fn, offsets_fn), pooled(b, embed_fn, offsets_fn))) >= RESTATE_SIM
            now, new = now + x, new + y
            if x != y:
                flips.append([r.get("dream_id"), i + 1])
    return {"pairs": n, "over_now": now, "over_pooled": new, "flips": flips}


def dream_met_compare(dm, arcs: list[dict], W, w_ts, first_ts: float, now: float, embed_fn, offsets_fn) -> dict:
    cand = [r for r in arcs if dm.arc_tension_texts(r)]
    T = [np.stack([embed_fn(t) for t in dm.arc_tension_texts(r)]) for r in cand]
    tailed = [r for r in arcs if dm.arc_tail(r)]
    res = {}
    for name, fn in (("tail_260", lambda r: embed_fn(dm.arc_tail(r))),
                     ("whole_pooled", lambda r: pooled(dm.arc_tail(r, 0), embed_fn, offsets_fn))):
        V = np.stack([fn(r) for r in tailed]) if tailed else np.zeros((0, 384), np.float32)
        res[name] = [s for s, _ in dm.evaluate_arcs([r["ts"] for r in cand], T, W, w_ts, [r["ts"] for r in tailed],
                                                    V, dm._day(now), dm._day(first_ts))]
    a, b = res["tail_260"], res["whole_pooled"]
    return {"arcs": len(cand), "states_now": {s: a.count(s) for s in sorted(set(a))},
            "states_pooled": {s: b.count(s) for s in sorted(set(b))},
            "differ": [[r.get("dream_id"), x, y] for r, x, y in zip(cand, a, b) if x != y]}


def _load_dream_met(repo: Path):
    sys.path.insert(0, str(repo))
    spec = importlib.util.find_spec("core.dream_met")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    import os
    import time
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="C:/Nascence")
    ap.add_argument("--out", required=True)
    ap.add_argument("--count-only", action="store_true")
    ap.add_argument("--sample", type=int, default=2000)
    a = ap.parse_args()
    repo = Path(a.repo)
    os.environ["HF_HUB_OFFLINE"] = "1"
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)

    def offsets(t):
        return tok(t, add_special_tokens=False, return_offsets_mapping=True, verbose=False)["offset_mapping"]

    db = sqlite3.connect(f"file:{(repo / 'data/memory/nascence.db').as_posix()}?mode=ro", uri=True, timeout=30.0)
    texts = [x[0] for x in db.execute("SELECT content FROM memory_fragments WHERE origin='inner_thought' "
                                      "ORDER BY timestamp DESC LIMIT ?", (a.sample,)) if x[0]]
    db.close()
    arcs = []
    for line in (repo / "data/dream_log.jsonl").read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if "close_reason" in r and r.get("ts"):
            arcs.append(r)
    scenes = [d.get("narrative") or "" for r in arcs for d in r.get("scenes_detail") or []]
    rep = {"noop_thoughts": count_noop(texts, offsets), "noop_dream_scenes": count_noop(scenes, offsets)}
    if not a.count_only:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(MODEL, device="cpu")
        cache = {}

        def embed(t):
            if t not in cache:
                cache[t] = model.encode(t, normalize_embeddings=True, show_progress_bar=False).astype(np.float32)
            return cache[t]

        dm = _load_dream_met(repo)
        now = time.time()
        W, w_ts, first = dm._load_waking(repo / "data/memory/nascence.db", 0.0)
        rep["shift_thoughts"] = vector_shift(texts[:500], embed, offsets)
        rep["shift_dream_scenes"] = vector_shift(scenes[-500:], embed, offsets)
        rep["restate_gate"] = restate_gate(arcs, embed, offsets)
        rep["dream_met"] = dream_met_compare(dm, arcs, W, w_ts, first, now, embed, offsets)
    Path(a.out).write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k.startswith("noop")}))


if __name__ == "__main__":
    main()
