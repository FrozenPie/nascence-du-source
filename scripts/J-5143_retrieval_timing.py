"""
J-5143 -- where do the seconds of Orchestrator._retrieve_memory go? (plan pre_speech_pipeline_latency, F-5965)

  --from-logs   read-only split of the live rows already logged (data/pipeline_stage_shadow.jsonl "parts",
                joined to data/retrieve_latency_probe.jsonl and, for the farewell flag, data/nascence.log).
                No core store access, no model. Prints numbers and cycle ids only, never message text.
  --replay F    ISOLATED replay (lab_env.isolate(): copy of the store). F is JSONL, one object per line:
                {"query": "...", "episodic_keys": [], "semantic_keys": [], "time_bias": "all"}.
                Loads the CPU embedder; needs the cpu lab lease. Run from a worktree.

Run:  python scripts/J-5143_retrieval_timing.py --from-logs --data C:/Nascence/data
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import shutil
import statistics
import sys
import time
from contextlib import contextmanager
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
LIVE_DATA = Path(r"C:\Nascence\data")


def _rows(path: Path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def _summary(values: list) -> str:
    v = sorted(values)
    return (f"n={len(v)} med={statistics.median(v):.2f} p90={v[int(0.9 * (len(v) - 1))]:.2f} "
            f"max={v[-1]:.2f}")


def from_logs(data: Path, is_farewell) -> dict:
    """Per-cycle sub-stage seconds of retrieve_memory, joined to the store probe row written inside store_query."""
    cycles = [r for r in _rows(data / "pipeline_stage_shadow.jsonl") if r.get("parts")]
    probe = list(_rows(data / "retrieve_latency_probe.jsonl"))
    wanted = {c["cycle"] for c in cycles}
    farewell: dict = {}
    log = data / "nascence.log"
    if log.exists():
        pat = re.compile(r"\[CYCLE ([0-9a-f]{8})\] human: (.*)")
        with open(log, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = pat.search(line)
                if m and m.group(1) in wanted:
                    farewell[m.group(1)] = bool(is_farewell(m.group(2)))
    out = []
    for c in cycles:
        total = next((s["b"] - s["a"] for s in c.get("stages", []) if s["s"] == "retrieve_memory"), None)
        if total is None:
            continue
        row = {"cycle": c["cycle"], "total": total, "farewell": farewell.get(c["cycle"])}
        for p in c["parts"]:
            if p["s"] in ("climate_bias", "store_query", "deep_recall", "trail", "shadow_schedule"):
                row[p["s"]] = row.get(p["s"], 0.0) + p["b"] - p["a"]
            if p["s"] == "store_query":
                hits = [x for x in probe if p["a"] - 0.1 <= x.get("timestamp", 0) <= p["b"] + 0.3]
                if hits:
                    h = hits[-1]
                    row.update(path=h.get("path"), sql=h["elapsed_ms_sql"] / 1000.0,
                               score=h["elapsed_ms_score"] / 1000.0, gc=h.get("gc_ms", 0.0) / 1000.0)
        out.append(row)
    return {"cycles": out}


def print_logs(res: dict) -> None:
    rows = res["cycles"]
    print(f"{'cycle':9} {'total':>6} {'store':>6} {'sql':>5} {'score':>5} {'trail':>6} {'path':>10} farewell")
    for r in rows:
        print(f"{r['cycle']:9} {r['total']:6.2f} {r.get('store_query', 0):6.2f} {r.get('sql', 0):5.2f} "
              f"{r.get('score', 0):5.2f} {r.get('trail', 0):6.2f} {str(r.get('path')):>10} {r['farewell']}")
    for key in ("total", "store_query", "trail", "deep_recall"):
        vals = [r[key] for r in rows if key in r]
        if vals:
            print(f"{key:12} {_summary(vals)}")
    for flag in (True, False):
        vals = [r["store_query"] for r in rows if r["farewell"] is flag and "store_query" in r]
        if vals:
            print(f"store_query farewell={flag}: {_summary(vals)}")
    both = [min(r["store_query"], r["trail"]) for r in rows if "store_query" in r and "trail" in r]
    if both:
        print(f"ceiling if trail ran beside store_query (min of the two): {_summary(both)}")


class Timer:
    """Wraps module functions in place and collects (name, seconds) per call. Nested calls are counted in both."""

    def __init__(self):
        self.calls: list = []
        self._undo: list = []

    def wrap(self, module, attr: str, name: str) -> None:
        real = getattr(module, attr)

        def timed(*a, **k):
            t0 = time.perf_counter()
            try:
                return real(*a, **k)
            finally:
                self.calls.append((name, time.perf_counter() - t0))

        setattr(module, attr, timed)
        self._undo.append((module, attr, real))

    def take(self) -> dict:
        out: dict = {}
        for name, secs in self.calls:
            out[name] = out.get(name, 0.0) + secs
        self.calls.clear()
        return out

    def restore(self) -> None:
        for module, attr, real in reversed(self._undo):
            setattr(module, attr, real)
        self._undo.clear()


@contextmanager
def redirected_outputs(lab_dir: Path, data_roots: list):
    """Point every module-level Path of every loaded core.* module that sits under a data root (except DB_PATH,
    which lab_env owns) into lab_dir, so a replay appends to no real log or cache. The persisted trail matrix is
    copied first, so the trail is timed against the same cache the live process starts from."""
    for name in ("core.retrieval_probe", "core.r_shadow", "core.farewell_echo", "core.assoc_cache_sig"):
        importlib.import_module(name)   # retrieve() imports these late; load them now so their paths move too
    roots = [Path(r).resolve() for r in data_roots]
    undo = []
    for mod_name, mod in list(sys.modules.items()):
        if mod is None or not (mod_name == "core" or mod_name.startswith("core.")):
            continue
        for attr, val in list(vars(mod).items()):
            if attr == "DB_PATH" or not isinstance(val, Path) or not val.suffix:
                continue
            p = val.resolve()
            if p.is_relative_to(lab_dir.resolve()) or not any(p.is_relative_to(r) for r in roots):
                continue
            target = lab_dir / "redirected" / p.name
            target.parent.mkdir(parents=True, exist_ok=True)
            if attr == "_EMB_CACHE" and p.exists():
                shutil.copy2(p, target)
            undo.append((mod, attr, val))
            setattr(mod, attr, target)
    try:
        yield
    finally:
        for mod, attr, val in undo:
            setattr(mod, attr, val)


def time_inputs(inputs: list, store, assoc, levels) -> list:
    """The live order of _retrieve_memory, minus the shadows: store.retrieve, deep recall for up to 2 gists, the
    trail. The trail is timed twice: with a forced matrix refresh (what a call pays every _REFRESH_S) and warm."""
    timer = Timer()
    timer.wrap(store, "_embed", "embed")
    timer.wrap(store, "_load_pool", "pool_load")
    timer.wrap(assoc, "_matrix", "matrix")
    timer.wrap(assoc, "recall_trail", "trail_greedy")
    timer.wrap(assoc, "recall_trail_edge_aware", "trail_edges")
    timer.wrap(assoc, "_load_rows", "trail_rows")
    out = []
    try:
        for i, item in enumerate(inputs):
            row: dict = {"i": i}
            t0, c0 = time.perf_counter(), time.process_time()
            frags = store.retrieve(item.get("episodic_keys") or [], item.get("semantic_keys") or [],
                                   item.get("time_bias") or "all", query_text=item["query"])
            row["store_query"] = time.perf_counter() - t0
            row["store_query_cpu"] = time.process_time() - c0   # all threads; above wall = parallel, far below = waiting
            row["store"] = timer.take()
            gists = [f.fragment_id for f in frags if f.origin in ("gist", "standing_insight", "journal_week")][:2]
            t0 = time.perf_counter()
            for gid in gists:
                levels.deep_recall([gid], hops=1)
            row["deep_recall"] = time.perf_counter() - t0
            timer.take()
            for label, stale in (("trail_refresh", True), ("trail_warm", False)):
                if stale:
                    assoc._cache["ts"] = 0.0
                t0 = time.perf_counter()
                got = assoc.recall_memory_fragments(item["query"])
                row[label] = time.perf_counter() - t0
                row[label + "_parts"] = timer.take()
                row[label + "_n"] = len(got)
            row["ids"] = [f.fragment_id for f in frags]
            out.append(row)
    finally:
        timer.restore()
    return out


def replay(inputs_path: Path, out_path: Path | None = None) -> None:
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    inputs = [r for r in _rows(inputs_path) if r.get("query")]
    sys.path.insert(0, str(TREE))
    import core  # noqa: E402  (core FIRST, then lab_env -- F-2423)
    from core import associative_recall as assoc, memory_levels as levels
    from core.memory import store
    assert Path(core.__file__).resolve().is_relative_to(TREE), core.__file__
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    from lab_env import isolate
    with isolate() as lab_dir:
        with redirected_outputs(Path(lab_dir), [TREE / "data", LIVE_DATA]):
            # the persisted matrix lives in the live data dir, not in this worktree
            live_npz = LIVE_DATA / "embedding_matrix.npz"
            if live_npz.exists() and not assoc._EMB_CACHE.exists():
                assoc._EMB_CACHE.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(live_npz, assoc._EMB_CACHE)
            t0 = time.perf_counter()
            store._get_model().encode("warmup", normalize_embeddings=True, show_progress_bar=False)
            print(f"embedder load {time.perf_counter() - t0:.2f}s")
            rows = time_inputs(inputs, store, assoc, levels)
        out = Path(out_path or Path(lab_dir) / "J-5143_timing.json")   # the lab dir may be swept: pass --out to keep
        out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
        if rows:
            for key in ("store_query", "store_query_cpu", "deep_recall", "trail_refresh", "trail_warm"):
                print(f"{key:16} {_summary([r[key] for r in rows])}")
            for group in ("store", "trail_refresh_parts", "trail_warm_parts"):
                for name in sorted({k for r in rows for k in r[group]}):
                    print(f"  {group}.{name:14} {_summary([r[group].get(name, 0.0) for r in rows])}")
        print(f"rows written to {out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-logs", action="store_true")
    ap.add_argument("--data", type=Path, default=TREE / "data")
    ap.add_argument("--replay", type=Path)
    ap.add_argument("--out", type=Path, help="where the replay writes its per-input rows")
    args = ap.parse_args()
    if args.replay:
        replay(args.replay, args.out)
    elif args.from_logs:
        sys.path.insert(0, str(TREE))
        from core.farewell_echo import is_farewell
        print_logs(from_logs(args.data, is_farewell))
    else:
        ap.error("give --from-logs or --replay FILE")


if __name__ == "__main__":
    main()
