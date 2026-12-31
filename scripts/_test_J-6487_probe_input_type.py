"""
_test_J-6487_probe_input_type.py -- the retrieval probe row carries the caller's input_type and query_source, and the
scorecard's human-turn grounding rows count only input_type human + query_source turn.

Synthetic temp DB and temp logs only; the live store and data/ are never opened. No model is loaded (deterministic
embed from _test_retrieve_fast_pool.py).

Run from a worktree:  python scripts/_test_J-6487_probe_input_type.py
"""
from __future__ import annotations

import ast
import importlib.util
import inspect
import json
import os
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402  (import core FIRST)
from core.memory import store as M  # noqa: E402
from core import retrieval_probe as RP, r_shadow as RS  # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(TREE), f"core resolved outside tree: {core.__file__}"
_fails = 0


def check(ok: bool, msg: str) -> None:
    global _fails
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        _fails += 1


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, str(TREE / rel))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def read_rows(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="J-6487_"))
    H = load("_t_fast_J6487", "scripts/_test_retrieve_fast_pool.py")
    emb = H._det_embed_factory()
    M.DB_PATH = tmp / "a.db"
    M._embed = emb
    M._RETRIEVE_LATENCY_LOG = tmp / "latency.jsonl"
    M._POOL_TIDY_LOG = tmp / "tidy.jsonl"
    M._log_retrieve_latency = lambda *a, **k: None
    RS.log_observation = lambda *a, **k: None
    RP._LOG = tmp / "probe.jsonl"
    M._emb_reset()
    M._pool_invalidate()
    M.init_db()
    now = time.time()
    with sqlite3.connect(tmp / "a.db") as c:
        for i in range(60):
            t = f"memory {i} river garden {i}"
            c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, timestamp, embedding, origin, "
                      "cold, temp, importance, keywords) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                      (f"f{i:04d}", t, "episodic", 0.5, now - i * 60, emb(t).tobytes(),
                       "reading" if i % 6 == 0 else "lived", 0, "warm", 0.5, "river"))

    print("== 1. retrieve() passes the labels to the probe row ==")
    sig = inspect.signature(M.retrieve)
    check(sig.parameters["input_type"].default == "" and sig.parameters["query_source"].default == "",
          "retrieve() has input_type and query_source, both defaulting to blank")
    q = "which book did you read about the river garden"
    a = M.retrieve(["river"], [], time_bias="recent", query_text=q, input_type="human", query_source="turn")
    b = M.retrieve(["river"], [], time_bias="recent", query_text=q)
    M.retrieve(["river"], [], time_bias="all", query_text=q, input_type="internal", query_source="epistemic")
    rows = read_rows(RP._LOG)
    check(len(rows) == 3, f"three probe rows written to the temp log ({len(rows)})")
    if len(rows) == 3:
        check((rows[0]["input_type"], rows[0]["query_source"]) == ("human", "turn"), "labelled call -> human / turn")
        check((rows[1]["input_type"], rows[1]["query_source"]) == ("other", "other"), "unlabelled call -> other / other")
        check((rows[2]["input_type"], rows[2]["query_source"]) == ("internal", "epistemic"),
              "follow-up search -> internal / epistemic")
        check(all(r["world_query"] for r in rows), "the test query counts as a world query")
        drop = ("ts", "input_type", "query_source")
        check({k: v for k, v in rows[0].items() if k not in drop} == {k: v for k, v in rows[1].items() if k not in drop},
              "every other probe field is identical with and without the labels")
    check([f.fragment_id for f in a] == [f.fragment_id for f in b] and len(a) > 0,
          f"the labels do not change what retrieve() returns ({len(a)} fragments, same ids and order)")

    print("== 2. the three orchestrator callers pass the labels ==")
    tree = ast.parse((TREE / "core" / "orchestrator.py").read_text(encoding="utf-8"))
    found = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "retrieve"
                        and isinstance(n.func.value, ast.Name) and n.func.value.id == "memory_store"):
                    kw = {k.arg: k.value for k in n.keywords}
                    src = kw.get("query_source")
                    found[fn.name] = (ast.unparse(kw["input_type"]) if "input_type" in kw else None,
                                      src.value if isinstance(src, ast.Constant) else None)
    want = {"_retrieve_memory": "turn", "_epistemic_search": "epistemic", "_introspective_rebind_retrieve": "introspect"}
    for name, source in want.items():
        got = found.get(name)
        check(got is not None and got[1] == source and got[0] and "self.state.input_type" in got[0],
              f"{name}: input_type from self.state.input_type, query_source {source!r} (got {got})")
    check("_run_cycle_impl" not in found, "no retrieve() call sits in the frozen _run_cycle_impl")

    print("== 3. scorecard counts human-turn world queries only ==")
    data = tmp / "data"
    data.mkdir()
    t0 = time.time() - 3600
    mk = lambda it, qs, wq, gd, **x: dict({"ts": t0, "input_type": it, "query_source": qs, "world_query": wq,
                                           "grounding_deficit": gd}, **x)
    probe = [mk("human", "turn", True, True), mk("human", "turn", True, False), mk("human", "turn", True, False),
             mk("human", "turn", False, False),            # not a world query
             mk("human", "epistemic", True, True),         # his own follow-up search inside a human turn
             mk("internal", "turn", True, True), mk("timer", "turn", True, True), mk("other", "other", True, True),
             mk("", None, True, True)]                     # an old row: blank input_type, no query_source
    probe[-1].pop("query_source")
    (data / "retrieval_probe_log.jsonl").write_text("\n".join(json.dumps(r) for r in probe) + "\n", encoding="utf-8")
    S = load("_scorecard_J6487", "scripts/humanity_scorecard.py")
    S.DATA = str(data)
    S.VALS.clear()
    S.collect()
    import datetime as dt
    month = dt.datetime.fromtimestamp(t0).strftime("%Y-%m")
    tab = S.table([month])
    check(tab["world_queries"][month]["v"] == 8.0, f"all-caller world queries = 8 ({tab['world_queries'][month]['v']})")
    check(tab["world_queries_human"][month]["v"] == 3.0,
          f"human-turn world queries = 3 ({tab['world_queries_human'][month]['v']})")
    check(tab["grounding_deficit_human"][month] == {"v": round(1 / 3, 4), "n": 3},
          f"human-turn grounding deficit = 1 of 3 ({tab['grounding_deficit_human'][month]})")
    check(tab["grounding_deficit"][month] == {"v": 0.75, "n": 8},
          f"the existing grounding row is computed as before, 6 of 8 ({tab['grounding_deficit'][month]})")
    keys = [m[0] for m in S.MEASURES]
    check(len(keys) == len(set(keys)) and all(len(m) == 7 for m in S.MEASURES), "measure keys unique, rows well formed")
    lines, _ = S.render(tab, [month])
    check(any("Human-turn world queries with a grounding deficit" in x for x in lines), "the new row renders")

    print("\nRESULT:", "ALL PASS" if not _fails else f"{_fails} FAILED")
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
