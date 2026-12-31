"""PEC-1 Phase 1 scorer: scores each store arm against the generator's truth file, by script, no model (plan sec 3).

Usage: python scripts/pec1/scorer.py [--seed N | --seeds 0-20] [--scale 1,10,100] [--out results.jsonl]
(stores go to a temp folder; nothing is written but --out, one row appended as each result is produced)
Scored: identity continuity, correction readable and marked superseded, belief as of step N, unresolved stays
unresolved, state after restart equals state before, cost (lines, special-case rules, time and bytes at scale).
"""
from __future__ import annotations

import argparse
import inspect
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arms as A  # noqa: E402
import world_gen as G  # noqa: E402


def _label_map(truth: dict, beliefs_at_first: dict) -> dict:
    """store label -> true entity, from each true entity's first sighting."""
    m, seen = {}, set()
    for st in truth["steps"]:
        for s in st["sightings"]:
            if s["true_entity"] not in seen:
                seen.add(s["true_entity"])
                m[beliefs_at_first.get(s["obs"])] = s["true_entity"]
    m[A.UNRESOLVED] = A.UNRESOLVED
    return m


def score_arm(arm_cls, seed: int = 0) -> dict:
    stream, truth = G.generate(seed)
    folder = tempfile.mkdtemp(prefix=f"pec1_{arm_cls.name}_")
    try:
        store = arm_cls(folder)
        before = None
        # run to step 9 state, remember it, then the restart record reopens the store
        store, _ = A.run_world(store, stream, truth)
        final = store.beliefs_now()
        pre_restart = store.beliefs_as_of(9)
        m = _label_map(truth, store.beliefs_as_of(10) or final)
        mapped = lambda d: {o: m.get(l, l) for o, l in d.items()}  # noqa: E731
        res = {}
        # identity continuity: final belief is the true entity, or honestly unresolved where evidence never settled
        fin, true = mapped(final), truth["final_true_entity"]
        res["identity_continuity"] = sum(1 for o, e in true.items() if fin.get(o) in (e, A.UNRESOLVED)) / len(true)
        res["wrong_final_calls"] = sorted(o for o, e in true.items() if fin.get(o) not in (e, A.UNRESOLVED))
        # correction readable and marked superseded
        rev = truth["steps"][8]["revisions"][0]
        h = store.history(rev["obs"])
        res["correction_readable"] = bool(len(h) >= 2 and h[0]["superseded"] and not h[-1]["superseded"]
                                         and m.get(h[0]["label"]) == rev["was"] and m.get(h[-1]["label"]) == rev["now"])
        # belief as of step N versus the generator's belief_history
        ok = tot = 0
        for hist in truth["belief_history"]:
            got = mapped(store.beliefs_as_of(hist["step"]))
            for o, want in hist["beliefs"].items():
                tot += 1
                ok += int(got.get(o) == want)
        res["belief_as_of_step"] = round(ok / tot, 3)
        # uncertainty: the partly hidden sighting is still unresolved at the end
        hidden = truth["steps"][3]["sightings"][0]["obs"]
        res["unresolved_kept"] = fin.get(hidden) == A.UNRESOLVED
        # restart: a fresh object over the same files gives the same state
        res["restart_equal"] = store.reopen().beliefs_now() == final and mapped(final) == fin
        src = "".join(inspect.getsource(c) for c in arm_cls.__mro__ if c is not object)   # an arm pays for its base
        res["cost_lines"] = len(src.splitlines())
        res["cost_special_rules"] = src.count("# SPECIAL")
        return res
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def scale_cost(arm_cls, copies: int, seed: int = 0) -> dict:
    stream, truth = G.generate(seed)
    folder = tempfile.mkdtemp(prefix=f"pec1s_{arm_cls.name}_")
    try:
        store = arm_cls(folder)
        t0 = time.time()
        open_read_s = 0.0
        for c in range(copies):
            t = time.time()
            res = A.Resolver(store, prefix=f"c{c}:")      # reads every entity: a read cost inside write_s
            open_read_s += time.time() - t
            for r in stream:
                if r["kind"] == "sighting":
                    res.sighting(r)
            res.reconcile()
        write_s = time.time() - t0
        t1 = time.time()
        now = store.beliefs_now()
        n, read_s = len(now), time.time() - t1
        t2 = time.time()
        store.history("c0:o05")
        history_s = time.time() - t2
        size = sum(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder)
                   if os.path.isfile(os.path.join(folder, f)))
        t3 = time.time()
        store = store.reopen()
        same = store.beliefs_now() == now
        restart_s = time.time() - t3
        return {"copies": copies, "beliefs": n, "write_s": round(write_s, 2), "open_read_s": round(open_read_s, 2),
                "read_now_s": round(read_s, 3), "history_s": round(history_s, 3), "restart_read_s": round(restart_s, 3),
                "restart_equal": same, "bytes": size}
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--scale", default="")
    ap.add_argument("--seeds", default="", help="first-last, e.g. 0-20")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    lo, _, hi = a.seeds.partition("-")
    seeds = range(int(lo), int(hi or lo) + 1) if a.seeds else [a.seed]

    def emit(kind, arm, seed, row):
        print(kind, arm, seed, json.dumps(row, sort_keys=True), flush=True)
        if a.out:
            with open(a.out, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps({"kind": kind, "arm": arm, "seed": seed, **row}, sort_keys=True) + "\n")

    for seed in seeds:
        for cls in A.ARMS:
            emit("score", cls.name, seed, score_arm(cls, seed))
    for k in [int(x) for x in a.scale.split(",") if x]:
        for cls in A.ARMS:
            emit("scale", cls.name, seeds[0], scale_cost(cls, k, seeds[0]))

if __name__ == "__main__":
    main()
