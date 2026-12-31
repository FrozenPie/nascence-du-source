"""
J-5143 harness smoke test: synthetic temp store, deterministic fake embedder, no model, no live data.
Run from a WORKTREE:  python scripts/_test_J-5143_retrieval_timing.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402  (core FIRST -- live-store safety rule)
from core import associative_recall as A, memory_levels as L  # noqa: E402
from core.memory import store as M  # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(TREE)
_fails = 0


def check(ok, msg):
    global _fails
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        _fails += 1


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, str(TREE / "scripts" / file))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


H = load("_t_h", "J-5143_retrieval_timing.py")
D = load("_t_delta", "_test_pool_delta.py")

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    tmp = Path(td)
    D.build_synth(tmp, D.H._det_embed_factory(), n=300)
    real_cache, real_embed = A._EMB_CACHE, M._embed
    with H.redirected_outputs(tmp, [TREE / "data", H.LIVE_DATA]):
        check(A._EMB_CACHE.is_relative_to(tmp), "trail matrix cache redirected")
        check(M._RETRIEVE_LATENCY_LOG.is_relative_to(tmp), "latency probe redirected")
        check(M.DB_PATH == tmp / "a.db", "DB_PATH left to the caller")
        rows = H.time_inputs([{"query": "river garden"}, {"query": "cat music"}], M, A, L)
    check(A._EMB_CACHE == real_cache and M._embed is real_embed, "paths and functions restored")
    check(len(rows) == 2 and all(r["ids"] for r in rows), "store.retrieve returned ids")
    r = rows[0]
    check({"embed", "pool_load"} <= set(r["store"]), f"store sub-steps timed ({sorted(r['store'])})")
    check({"embed", "matrix", "trail_greedy", "trail_rows"} <= set(r["trail_refresh_parts"]), "trail sub-steps timed")
    check(r["trail_warm_n"] > 0 and r["trail_refresh"] >= r["trail_refresh_parts"]["matrix"], "trail served rows")

    (tmp / "pipeline_stage_shadow.jsonl").write_text(json.dumps({
        "cycle": "abcd1234", "stages": [{"s": "retrieve_memory", "a": 100.0, "b": 105.0}],
        "parts": [{"s": "store_query", "a": 100.0, "b": 103.0}, {"s": "trail", "a": 103.0, "b": 105.0}]}) + "\n",
        encoding="utf-8")
    (tmp / "retrieve_latency_probe.jsonl").write_text(json.dumps({
        "timestamp": 102.9, "path": "legacy", "elapsed_ms_sql": 2000, "elapsed_ms_score": 300}) + "\n", encoding="utf-8")
    (tmp / "nascence.log").write_text("x [CYCLE abcd1234] human: hello\n", encoding="utf-8")
    got = H.from_logs(tmp, lambda t: False)["cycles"][0]
    check(got["total"] == 5.0 and got["store_query"] == 3.0 and got["trail"] == 2.0, "from_logs stage split")
    check(got["path"] == "legacy" and got["sql"] == 2.0 and got["farewell"] is False, "probe row joined")

print("ALL PASS" if not _fails else f"{_fails} FAIL")
sys.exit(1 if _fails else 0)
