"""
lab_battery: one manifest-driven runner for the family of judge-panel replay labs (many separate _lab_*.py scripts
that all do: load labelled cases -> POST to a judge hub with a system prompt -> read a JSON key -> score by label).

A *cell* is one (cases file, system prompt, hub, key, params) combination. A cell with "sweep" expands into one cell
per combination of the listed values (id gets "|name=value"), e.g. "sweep": {"temperature": [0.0, 0.7]}. A numeric
reply key needs "kind": "number" and a "threshold" (a case counts as true when value >= threshold); the threshold can
be swept too and costs no new calls, because it is applied to the cached value. The manifest lists cells; the runner
  - groups cells by hub so each hub is worked through back to back (no model-swap thrash between jobs),
  - caches every single call under data/_lab/battery_cache/ keyed by sha256(hub, params, system, user, key),
    so a rerun, a crash or a half-finished job ("10 of 20 windows cached") costs nothing for finished calls,
  - refuses Ramses hubs (LAN-HOST) unless the manifest sets allow_ramses AND the call count fits ramses_cap,
  - writes data/_lab/battery_runs/<run_id>.json with per-cell rows + scores, and prints a one-line-per-cell table.

It only POSTs to hubs and writes under data/_lab/. It never imports core/, never touches nascence.db or any live
store, so it does not need lab_env.isolate. A cell that needs real Du code or the DB (replays through live nodes,
timing harnesses, substrate labs) is NOT a sweep cell: keep it as its own lab script.

  python scripts/lab_battery.py docs/lab/battery/manifest.json --list
  python scripts/lab_battery.py docs/lab/battery/manifest.json --dry-run            # counts calls, cache hits, hubs
  python scripts/lab_battery.py docs/lab/battery/manifest.json --only J-3128/v2     # one cell
  python scripts/lab_battery.py docs/lab/battery/manifest.json --hub 11440          # every cell on one hub
  python scripts/lab_battery.py docs/lab/battery/manifest.json --max-calls 40       # wave cap (usage window)

Manifest (JSON):
  {"allow_ramses": false, "ramses_cap": 28,
   "defaults": {"model": "judge", "temperature": 0.0, "num_predict": 200, "timeout": 120, "key": "verdict"},
   "cells": [{"id": "J-3128/v2", "jobs": ["J-3128", "J-3558"], "hub": "http://127.0.0.1:11440",
              "cases": "docs/lab/P-0104/cases.json",          # list of {"id","user","label"}
              "system_file": "docs/lab/P-0104/draft.txt",     # or "system": "inline text"
              "key": "seeded",
              "bar": {"label_true": {"SPEC": ">=8", "STOCK": "<=3"}}}]}   # optional pass/fail bar
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "_lab" / "battery_cache"
RUNS = ROOT / "data" / "_lab" / "battery_runs"


def _p(s: str) -> Path:
    p = Path(s)
    return p if p.is_absolute() else ROOT / p


def load_manifest(path: str) -> dict:
    m = json.loads(_p(path).read_text(encoding="utf-8"))
    d = m.get("defaults", {})
    m["cells"] = [x for c in m["cells"] for x in expand(c)]
    for c in m["cells"]:
        for k, v in d.items():
            c.setdefault(k, v)
        if "system" not in c:
            c["system"] = _p(c["system_file"]).read_text(encoding="utf-8").strip()
        c["_cases"] = json.loads(_p(c["cases"]).read_text(encoding="utf-8"))
        if c.get("only_ids"):
            keep = set(c["only_ids"])
            c["_cases"] = [x for x in c["_cases"] if x["id"] in keep]
    return m


def expand(c: dict) -> list:
    """One cell per combination of its "sweep" values; a cell without "sweep" is returned as it is."""
    sweep = c.get("sweep")
    if not sweep:
        return [c]
    base = {k: v for k, v in c.items() if k != "sweep"}
    names = sorted(sweep)
    return [{**base, **dict(zip(names, combo)),
             "id": base["id"] + "".join("|%s=%s" % (n, v) for n, v in zip(names, combo))}
            for combo in itertools.product(*(sweep[n] for n in names))]


def is_true(c: dict, v) -> bool:
    if c.get("kind") == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool) and v >= c["threshold"]
    return v is True


def answered(c: dict, v) -> bool:
    if c.get("kind") == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    return isinstance(v, bool)


def call_key(c: dict, case: dict) -> str:
    blob = json.dumps([c["hub"], c["model"], c["temperature"], c["num_predict"], c["system"], case["user"], c["key"]],
                      ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]


def cached(k: str) -> dict | None:
    f = CACHE / (k + ".json")
    if f.exists():
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - a torn cache file is just a miss
            return None
    return None


def ask(c: dict, case: dict) -> dict:
    payload = {"model": c["model"], "stream": False, "format": "json",
               "messages": [{"role": "system", "content": c["system"]}, {"role": "user", "content": case["user"]}],
               "options": {"temperature": c["temperature"], "num_predict": c["num_predict"]}}
    req = urllib.request.Request(c["hub"].rstrip("/") + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=c["timeout"]) as r:
            body = json.loads(r.read().decode("utf-8"))
        raw = (body.get("message") or {}).get("content", "")
        obj = json.loads(raw)
        v = obj.get(c["key"]) if isinstance(obj, dict) else None
        return {"verdict": v if isinstance(v, (bool, int, float)) else None,
                "why": obj.get("why") if isinstance(obj, dict) else None, "raw": raw[:300],
                "s": round(time.monotonic() - t0, 1), "err": None}
    except Exception as exc:  # noqa: BLE001 - a lab probe records the failure, never raises
        return {"verdict": None, "why": None, "raw": "", "s": round(time.monotonic() - t0, 1), "err": repr(exc)}


def score(c: dict, rows: list) -> dict:
    by: dict = {}
    for r in rows:
        b = by.setdefault(r["label"], {"n": 0, "true": 0, "none": 0})
        b["n"] += 1
        b["true"] += is_true(c, r["verdict"])
        b["none"] += not answered(c, r["verdict"])
    out = {"by_label": by}
    bar = c.get("bar", {}).get("label_true")
    if bar:
        ok = True
        for label, rule in bar.items():
            t = by.get(label, {"true": 0})["true"]
            n = int(rule.lstrip("<>="))
            ok = ok and ((t >= n) if rule.startswith(">=") else (t <= n))
        out["passes_bar"] = ok
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="", help="comma list of cell ids")
    ap.add_argument("--hub", default="", help="substring of hub url, e.g. 11440")
    ap.add_argument("--max-calls", type=int, default=0, help="stop after this many NEW (uncached) calls")
    a = ap.parse_args()
    m = load_manifest(a.manifest)
    cells = m["cells"]
    if a.only:
        keep = set(a.only.split(","))
        cells = [c for c in cells if c["id"] in keep]
    if a.hub:
        cells = [c for c in cells if a.hub in c["hub"]]
    cells.sort(key=lambda c: (c["hub"], c["model"]))  # one hub/model at a time

    plan, ramses_new, planned = [], 0, set()
    for c in cells:
        new = {call_key(c, x) for x in c["_cases"]} - planned  # sweep cells can share calls
        new = {k for k in new if cached(k) is None}
        planned |= new
        miss = len(new)
        plan.append((c, miss))
        if "LAN-HOST" in c["hub"]:
            ramses_new += miss
    if a.list or a.dry_run:
        for c, miss in plan:
            print("%-22s %-28s %-10s cases=%-3d new_calls=%-3d jobs=%s" % (
                c["id"], c["hub"], c["model"], len(c["_cases"]), miss, ",".join(c.get("jobs", []))))
        print("total new calls: %d (ramses: %d)" % (sum(x[1] for x in plan), ramses_new))
        return 0
    if ramses_new and not m.get("allow_ramses"):
        print("REFUSED: %d new calls to a Ramses hub (founder's gaming machine); set allow_ramses in the manifest" % ramses_new)
        return 2
    if ramses_new > m.get("ramses_cap", 28):
        print("REFUSED: %d new Ramses calls > cap %d" % (ramses_new, m.get("ramses_cap", 28)))
        return 2

    CACHE.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    run_id = time.strftime("%Y%m%d_%H%M%S")
    results, new_calls, stopped = [], 0, False
    for c, _ in plan:
        rows = []
        for x in c["_cases"]:
            k = call_key(c, x)
            r = cached(k)
            if r is None:
                if a.max_calls and new_calls >= a.max_calls:
                    stopped = True
                    break
                r = ask(c, x)
                new_calls += 1
                if r["err"] is None:  # never cache a failure: a hub hiccup must be retried, not remembered
                    (CACHE / (k + ".json")).write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
            rows.append({"id": x["id"], "label": x.get("label", ""), **r})
        sc = score(c, rows)
        results.append({"cell": c["id"], "jobs": c.get("jobs", []), "hub": c["hub"], "model": c["model"],
                        "complete": len(rows) == len(c["_cases"]), "score": sc, "rows": rows})
        print("%-22s %-28s done=%d/%d %s" % (c["id"], c["hub"], len(rows), len(c["_cases"]),
                                              json.dumps(sc["by_label"]) + (" PASS" if sc.get("passes_bar") else
                                                                            " FAIL" if "passes_bar" in sc else "")))
        if stopped:
            break
    (RUNS / (run_id + ".json")).write_text(json.dumps({"run": run_id, "new_calls": new_calls, "results": results},
                                                      indent=1, ensure_ascii=False), encoding="utf-8")
    print("run %s: %d new calls%s -> data/_lab/battery_runs/%s.json" % (
        run_id, new_calls, " (STOPPED at --max-calls)" if stopped else "", run_id))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
