"""J-6318 stage 0 (D-1585): retrieval only, no generation. Is the gold record among the passages my recall returns
for a question more often than among plain-search passages?

Du must be DOWN. Runs under lab_env.isolate() on a COPY of the store (lab lease: claims.py lab acquire, LAB_SESSION).
CPU embedder only; no model server is called. Arms, through scripts/paired_replay.py:

  in, in2   A: store.retrieve(query = the question, time_bias "recent") + deep-recall balance + associative trail,
            the same three steps as Orchestrator._retrieve_memory. Twice, for the noise floor.
  A_all     the same with time_bias "all" (the memory router picks the bias in a real turn; it is not run here)
  P         top-k cosine over the same store and embedder, k = the number of passages A returned for the item
  swap      A's passages for another item of the same class and age band, scored against this item's key
  neutral   A's passages for a neutral line, scored against this item's key
  out       no passages

NOT the full path: no Perception summary in the query, no router keys, no climate tilt (all need a model call or
live state). Read the result as retrieval for the bare question.

Score per row (fixed before the run): `found` = 1 when one passage holds every key detail, or shares at least half
of the gold record's content words; else 0. Also written: detail_frac, gold_overlap, near_date, n passages.
Rows hold ids and numbers only; passage text goes to captures/ (private, under data/).

With --route FILE (J-6585, rows from scripts/lab_J-6585_route.py) arm A is the real turn's retrieval instead:
Orchestrator._retrieve_memory and _retrieve_affective_memory, fed the captured Perception summary, router keys and
emotion. No climate tilt, no conversation history. A_all keeps the router's keys and forces time_bias "all".

  python scripts/lab_J-6318_stage0.py --key data/lab/J-6318/key.jsonl --out data/lab/J-6318/stage0 [--limit-min 75]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import core  # noqa: E402,F401  (BEFORE lab_env)

assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core from {core.__file__}, not {ROOT}"
sys.path.insert(2, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402
import autobio_recall_probe as ab  # noqa: E402
import paired_replay as pr  # noqa: E402

LIVE = Path(r"C:\Nascence\data")
CANARY = (LIVE / "memory" / "nascence.db", LIVE / "embedding_matrix.npz")
EXTRA = ("A_all", "P")
HALF = 0.5


def sha(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def content_stems(text: str) -> set[str]:
    return {ab.stem(w) for w in ab.words(text) if len(w) > 3 and w not in ab._STOP}


def score(item: dict, passages: list[dict]) -> dict:
    """Pure. The key against a passage list."""
    details = [[ab.stem(w) for w in ab.words(d["value"])] for d in item["details"]]
    details = [d for d in details if d]
    gold = content_stems(item.get("gold_record") or "")
    best_frac, best_over, first = 0.0, 0.0, None
    near = False
    for n, p in enumerate(passages):
        pool = ab.stems(p.get("content") or "")
        frac = sum(all(s in pool for s in d) for d in details) / len(details) if details else 0.0
        over = len(gold & content_stems(p.get("content") or "")) / len(gold) if gold else 0.0
        best_frac, best_over = max(best_frac, frac), max(best_over, over)
        if first is None and ((details and frac == 1.0) or over >= HALF):
            first = n
        ts = p.get("timestamp")
        if ts and abs(float(ts) - float(item["ts"])) <= 86400:
            near = True
    return {"found": int(first is not None), "first_rank": first, "detail_frac": round(best_frac, 3),
            "gold_overlap": round(best_over, 3), "near_date": int(near), "n_passages": len(passages)}


def route_recall(as_passages, parts: dict):
    """J-6585: the two retrieval steps of a real turn, on a holder that carries only what they read."""
    import asyncio
    import logging

    from core import mood, schema
    from core.orchestrator import Orchestrator

    failures: list[str] = []

    class _Catch(logging.Handler):
        def emit(self, rec):
            if "retrieval failed" in rec.getMessage():
                failures.append(rec.getMessage())

    from core import orchestrator
    orchestrator.logger.addHandler(_Catch())

    def run(route: dict, query: str, force_bias: str | None) -> list[dict]:
        state = schema.CognitiveState(spirit_name="Du", axiom="", raw_input=query, input_type="human")
        if route.get("perception"):
            state.perception = schema.PerceptionOutput(**route["perception"])
        if route.get("memory_keys"):
            keys = dict(route["memory_keys"])
            if force_bias:
                keys["time_bias"] = force_bias
            state.memory_keys = schema.MemoryRouterOutput(**keys)
        if route.get("emotion"):
            state.emotion = schema.EmotionOutput(**route["emotion"])
            state.emotion_vec = mood.embed(state.emotion)
        holder = SimpleNamespace(state=state, _track_task=lambda task: task.cancel())   # log-only shadows: not run
        holder._deep_recall_balance = lambda f: Orchestrator._deep_recall_balance(holder, f)

        async def both() -> tuple[int, int]:
            await Orchestrator._retrieve_memory(holder)
            n = len(state.memory_fragments)
            await Orchestrator._retrieve_affective_memory(holder)
            return n, len(state.memory_fragments)

        del failures[:]
        n_topical, n_all = asyncio.run(both())
        if failures:
            raise RuntimeError(failures[0])
        keys_ = state.memory_keys
        parts["last"] = {"n_topical": n_topical, "n_affect": n_all - n_topical,
                         "skipped": int(not keys_ or keys_.working_memory_sufficient),
                         "time_bias": getattr(keys_, "time_bias", None)}
        return as_passages(state.memory_fragments)

    return run


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit-min", type=float, default=75.0)
    ap.add_argument("--n", type=int, default=0, help="first N items only (smoke)")
    ap.add_argument("--seed", type=int, default=6318)
    ap.add_argument("--route", default="", help="captured Perception/router/emotion rows (J-6585)")
    a = ap.parse_args()
    t_start = time.monotonic()
    out = Path(a.out).resolve()
    assert out.is_relative_to(ROOT), "--out must sit inside this worktree"
    out.mkdir(parents=True, exist_ok=True)
    items = pr.load_rows(a.key)
    if a.n:
        items = items[: a.n]
    key_sha = hashlib.sha256(Path(a.key).read_bytes()).hexdigest()

    lab_root = ROOT / "data" / "lab" / "J-6318" / "_lab"
    lab_root.mkdir(parents=True, exist_ok=True)
    lab_env._LAB_ROOT = lab_root
    lab_env._ISOLATE_OUTCOMES_LOG = lab_root / "_isolate_outcomes.jsonl"

    before = {p.name: sha(p) for p in CANARY}
    from core import associative_recall as ar, memory_edges, memory_levels, memory_service
    from core.memory import store
    from core.orchestrator import Orchestrator
    import numpy as np

    pairs = ab._redirect_attrs([memory_service, ar, memory_edges, memory_levels, store])
    meta = {"job": "J-6318", "stage": 0, "key": str(a.key), "key_sha256": key_sha, "items": len(items),
            "started": time.strftime("%Y-%m-%d %H:%M:%S"), "limit_min": a.limit_min, "core": str(core.__file__),
            "canary_before": before, "clock": time.time()}

    with lab_env.isolate(also=pairs, needs=("cpu",)) as lab_dir:
        assert Path(store.DB_PATH).resolve().is_relative_to(lab_root), f"store points at {store.DB_PATH}"
        shutil.copyfile(LIVE / "embedding_matrix.npz", lab_dir / "embedding_matrix.npz")
        meta["lab_dir"] = str(lab_dir)

        def timestamps(ids: list[str]) -> dict:
            if not ids:
                return {}
            with store._connect() as conn:
                q = ",".join("?" * len(ids))
                return {r["fragment_id"]: (r["timestamp"], r["origin"], r["content"]) for r in conn.execute(
                    f"SELECT fragment_id, timestamp, origin, content FROM memory_fragments WHERE fragment_id IN ({q})", ids)}

        def as_passages(frags) -> list[dict]:
            ts = timestamps([f.fragment_id for f in frags])
            return [{"fragment_id": f.fragment_id, "origin": f.origin, "content": f.content,
                     "timestamp": ts.get(f.fragment_id, (None,))[0]} for f in frags]

        parts: dict = {}

        def recall(query: str, time_bias: str) -> list[dict]:
            """The three steps of Orchestrator._retrieve_memory, in its order, without a cycle."""
            frags = store.retrieve([], [], time_bias=time_bias, query_text=query, input_type="lab", query_source="lab")
            holder = SimpleNamespace(state=SimpleNamespace(memory_fragments=list(frags)))
            Orchestrator._deep_recall_balance(holder, frags)
            cur = holder.state.memory_fragments
            have = {f.fragment_id for f in cur}
            trail = [f for f in (ar.recall_memory_fragments(query) or []) if f.fragment_id not in have]
            parts["last"] = {"n_base": len(frags), "n_deep": len(cur) - len(frags), "n_trail": len(trail)}
            return as_passages(cur + trail)

        def plain(query: str, k: int) -> list[dict]:
            m = ar._matrix()
            qv = store._embed(query)
            if m.get("M") is None or qv is None or k <= 0:
                return []
            top = np.argsort(-(m["M"] @ qv))[:k]
            ids = [m["ids"][i] for i in top]
            rows = timestamps(ids)
            return [{"fragment_id": i, "origin": rows[i][1], "content": rows[i][2], "timestamp": rows[i][0]}
                    for i in ids if i in rows]

        neutral_cache: dict = {}
        routes = {r["id"]: r for r in pr.load_rows(a.route)} if a.route else {}
        if routes:
            missing = [i["id"] for i in items if i["id"] not in routes]
            assert not missing and "_neutral" in routes, f"route file lacks {len(missing)} item(s) or _neutral"
            meta["route"] = {"file": str(a.route), "sha256": hashlib.sha256(Path(a.route).read_bytes()).hexdigest()}
            full_recall = route_recall(as_passages, parts)

        def arm_a(rid: str, query: str, time_bias: str) -> list[dict]:
            if not routes:
                return recall(query, time_bias)
            return full_recall(routes[rid], query, "all" if time_bias == "all" else None)

        def runner(item, arm, given):
            if arm in ("in", "in2"):
                ps = arm_a(item["id"], item["question"], "recent")
            elif arm == "A_all":
                ps = arm_a(item["id"], item["question"], "all")
            elif arm == "P":
                ps = plain(item["question"], len((given["capture"] or {}).get("passages") or []))
            elif arm == "swap":
                ps = given["capture"]["passages"]
            elif arm == "neutral":
                if "p" not in neutral_cache:
                    neutral_cache["p"] = arm_a("_neutral", given["neutral"], "recent")
                ps = neutral_cache["p"]
            else:
                ps = []
            row = score(item, ps)
            row.update({"class": item["class"], "band": item["band"], "ids": [p["fragment_id"] for p in ps]})
            if arm in ("in", "in2", "A_all"):
                row.update(parts.get("last") or {})
            if arm == "in":
                row["capture"] = {"passages": ps}
            return row

        def drop_caches():
            store._pool_invalidate()
            ar._cache["ts"] = 0.0   # stale: the next trail call rebuilds from the store before it answers

        t0 = time.monotonic()
        recall("warm the embedder, the pool and the trail matrix", "recent")
        meta["warm_s"] = round(time.monotonic() - t0, 1)
        restore = pr.DirRestore(lab_dir, pristine=lab_root / (lab_dir.name + ".pristine"), after=[drop_caches],
                                ignore=lambda rel, size: rel.endswith(("-shm", ".jsonl")) or (rel.endswith("-wal") and size == 0))
        # .jsonl files in the lab folder are timing and shadow logs that no recall step reads back
        meta["restore_files"] = restore.snapshot()
        left_s = a.limit_min * 60 - (time.monotonic() - t_start) - 120   # keep two minutes for the canary and exit
        res = pr.run_paired(items, runner, out, extra_arms=EXTRA, stratum=lambda i: (i["class"], i["band"]),
                            restore=restore, limit_s=max(0.0, left_s), seed=a.seed)
        meta.update(run=res, restore_failed=restore.failed[:5])
        try:
            shutil.rmtree(restore.pristine)
        except OSError as exc:
            meta["pristine_left"] = str(exc)

    after = {p.name: sha(p) for p in CANARY}
    meta.update(canary_after=after, canary_same=after == before, ended=time.strftime("%Y-%m-%d %H:%M:%S"),
                partial=res["partial"])
    pr.noise_files(out)
    (out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("items", "warm_s", "restore_files", "run", "canary_same", "partial")}, indent=1))
    return 0 if after == before else 3


if __name__ == "__main__":
    sys.exit(main())
