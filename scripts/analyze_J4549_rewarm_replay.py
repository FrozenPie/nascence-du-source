#!/usr/bin/env python
"""J-4549: replay the J-4420 would-warm rule (core/rewarm_shadow.py) over the historic served log. READ-ONLY.

Pre-stated thresholds: docs/lab/rewarm_replay_J-4549_2026-11-20.md Part 1 (committed before any number).
Reuses the labelled units of the cold-trail ablation J-4414 (build_units in
scripts/analyze_J4414_cold_trail_ablation.py, branch worktree-agent-af8e8855bdeb29e88): one unit per served
fragment per voice cycle, with u4 / se labels, walled status (read today) and age at serving.
Reads (never writes) C:/Nascence/data: rewarm_shadow.jsonl, and through build_units recall_served_log.jsonl,
training/voice.jsonl, memory/nascence.db (mode=ro). No Du import, no model hub.

  python scripts/analyze_J4549_rewarm_replay.py --units-cache <json outside the repo> [--data C:/Nascence/data]
"""
import argparse
import bisect
import datetime as dt
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
ABL_BRANCH = "worktree-agent-af8e8855bdeb29e88"
ABL_PATH = "scripts/analyze_J4414_cold_trail_ablation.py"
T_EMB = 0.7038            # core/rewarm_shadow.py:52
WARM_S = 7.0 * 86400.0    # core/rewarm_shadow.py:51
DAY = 86400.0
N_BOOT = 2000
SEED = 4549
SIZE_LIMIT = 2000         # pre-stated
SHAPE_LIMIT = 1.5         # pre-stated
ABS_REUSE_MIN = 0.05      # pre-stated
LABELS = ("ue", "u4", "either")


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 4), round((c + h) / d, 4)]


def rate(k, n):
    k, n = int(k), int(n)
    return {"k": k, "n": n, "rate": round(k / n, 4) if n else None, "ci95": wilson(k, n)}


def read_jsonl(path):
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def load_units(data, cache):
    if cache and cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        return d["units"], d["meta"], "cache"
    src = ROOT / ABL_PATH
    if not src.exists():   # not merged into this tree yet: read it from the ablation's branch
        txt = subprocess.run(["git", "-C", str(ROOT), "show", f"{ABL_BRANCH}:{ABL_PATH}"],
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
        src = Path(tempfile.mkdtemp()) / "abl_J4414.py"
        src.write_text(txt, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("abl_J4414", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    units, meta, T = mod.build_units(data)
    if cache:
        cache.write_text(json.dumps({"units": units, "meta": meta, "T": T}), encoding="utf-8")
    return units, meta, "built"


def used(u, name):
    ue = u["se"] >= T_EMB
    return {"ue": ue, "u4": bool(u["u4"]), "either": ue or bool(u["u4"])}[name]


def day_of(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")


def replay(W, name, t0, t1, prior_all):
    """W: walled units of one cut, sorted by ts. Returns the per-day table, warm-set stats, re-use vs baseline."""
    by_fid = defaultdict(list)                      # fid -> [(ts, used)]
    for u in W:
        by_fid[u["fid"]].append((u["ts"], used(u, name)))
    warm_until, intervals = {}, defaultdict(list)   # fid -> [[start, end]]
    events, per_day = [], defaultdict(lambda: {"events": 0, "transitions": 0, "served_walled": 0})
    seen = set()
    for u in W:
        d = per_day[day_of(u["ts"])]
        d["served_walled"] += 1
        if not used(u, name):
            continue
        fid, ts = u["fid"], u["ts"]
        if warm_until.get(fid, 0.0) < ts:
            d["transitions"] += 1
            intervals[fid].append([ts, ts + WARM_S])
        else:
            intervals[fid][-1][1] = ts + WARM_S
        warm_until[fid] = ts + WARM_S
        d["events"] += 1
        seen.add(fid)
        d["_distinct"] = len(seen)
        events.append(u)
    # day table over every calendar day of the log
    days, cur = [], dt.datetime.fromtimestamp(t0, dt.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    flat = [(a, b) for iv in intervals.values() for a, b in iv]
    distinct = 0
    while cur.timestamp() <= t1:
        key = cur.strftime("%Y-%m-%d")
        end = min(cur.timestamp() + DAY, t1)
        d = per_day.get(key, {"events": 0, "transitions": 0, "served_walled": 0})
        distinct = d.get("_distinct", distinct)
        days.append({"day": key, "served_walled": d["served_walled"], "events": d["events"],
                     "transitions": d["transitions"], "distinct_so_far": distinct,
                     "warm_set_end": sum(1 for a, b in flat if a <= end < b)})
        cur += dt.timedelta(days=1)
    sizes = [x["warm_set_end"] for x in days]
    last7, prev7 = sizes[-7:], sizes[-14:-7]
    shape = (float(np.mean(last7)) / float(np.mean(prev7))) if len(prev7) == 7 and np.mean(prev7) > 0 else None
    ev_n = [x["events"] for x in days]
    out = {"days": days, "events": len(events), "transitions": sum(x["transitions"] for x in days),
           "distinct_rows": len(seen), "events_per_day_mean": round(float(np.mean(ev_n)), 2),
           "events_per_day_last7_mean": round(float(np.mean(ev_n[-7:])), 2),
           "warm_set_peak": max(sizes) if sizes else 0, "warm_set_last": sizes[-1] if sizes else 0,
           "warm_set_mean_last7": round(float(np.mean(last7)), 1),
           "warm_set_mean_prev7": round(float(np.mean(prev7)), 1) if len(prev7) == 7 else None,
           "shape_last7_over_prev7": round(shape, 3) if shape else None,
           "no_reuse_steady_state_7d_x_transitions_per_day":
               round(7.0 * sum(x["transitions"] for x in days[-7:]) / 7.0, 1)}

    # ---- re-use inside the window, warmed vs same-cycle not-used walled rows
    def follow(fid, ts):
        seq = by_fid[fid]
        i = bisect.bisect_right([s for s, _ in seq], ts)
        later = [(s, k) for s, k in seq[i:] if s <= ts + WARM_S]
        return bool(later), any(k for _, k in later), len(later)

    def block(full_only):
        cyc = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0, 0])   # kW nW kB nB | servedW servedB | usesW... reserved
        strata = {"prior0": [0, 0, 0, 0], "prior1plus": [0, 0, 0, 0]}
        cond = [0, 0, 0, 0]                                   # used|re-served: kW nW kB nB
        for u in W:
            if full_only and u["ts"] + WARM_S > t1:
                continue
            srv, use, _n = follow(u["fid"], u["ts"])
            c = cyc[u["cycle"]]
            warmed = used(u, name)
            st = strata["prior1plus" if prior_all[(u["fid"], u["ts"])] else "prior0"]
            if warmed:
                c[0] += use; c[1] += 1; c[4] += srv
                st[0] += use; st[1] += 1
                cond[0] += use and srv; cond[1] += srv
            else:
                c[2] += use; c[3] += 1; c[5] += srv
                st[2] += use; st[3] += 1
                cond[2] += use and srv; cond[3] += srv
        arr = np.array([v[:6] for v in cyc.values() if v[1] > 0], dtype=float)   # cycles holding a would-warm
        if arr.size == 0:
            return {"n_cycles": 0}
        kW, nW, kB, nB, sW, sB = arr.sum(axis=0)
        rng = np.random.default_rng(SEED)
        diffs, ratios = [], []
        for _ in range(N_BOOT):
            s = arr[rng.integers(0, len(arr), len(arr))].sum(axis=0)
            if s[1] and s[3]:
                diffs.append(s[0] / s[1] - s[2] / s[3])
                if s[2]:
                    ratios.append((s[0] / s[1]) / (s[2] / s[3]))
        pw, pb = kW / nW, (kB / nB if nB else float("nan"))
        return {"n_cycles": int(len(arr)),
                "warmed_reused": rate(kW, nW), "baseline_reused": rate(kB, nB),
                "diff": round(pw - pb, 4),
                "diff_ci95": [round(float(np.percentile(diffs, 2.5)), 4), round(float(np.percentile(diffs, 97.5)), 4)]
                if diffs else [None, None],
                "ratio": round(pw / pb, 2) if pb and pb > 0 else None,
                "ratio_ci95": [round(float(np.percentile(ratios, 2.5)), 2), round(float(np.percentile(ratios, 97.5)), 2)]
                if ratios else [None, None],
                "warmed_served_again": rate(sW, nW), "baseline_served_again": rate(sB, nB),
                "used_given_served_again": {"warmed": rate(cond[0], cond[1]), "baseline": rate(cond[2], cond[3])},
                "baseline_all_cycles_reused": rate(sum(v[2] for v in strata.values()), sum(v[3] for v in strata.values())),
                "all_cycles_by_prior_serving": {k: {"warmed": rate(v[0], v[1]), "baseline": rate(v[2], v[3])}
                                                for k, v in strata.items()}}

    out["reuse_full_followup"] = block(True)
    out["reuse_all_events_censored"] = block(False)
    return out


def shadow_check(data, units, t1):
    rows = read_jsonl(data / "rewarm_shadow.jsonl")
    ww = [r for r in rows if r.get("kind") == "would_warm"]
    sc = [r for r in rows if r.get("kind") == "scored"]
    if not rows:
        return {"rows": 0}
    s0, s1 = min(r["ts"] for r in rows), max(r["ts"] for r in rows)
    hi = min(s1, t1)
    live = [r for r in ww if r.get("output_source") == "voice" and r["ts"] <= hi + 600]
    rep = [u for u in units if u["walled"] and not u["excluded"] and used(u, "either") and s0 - 600 <= u["ts"] <= hi]
    rep_all_walled = [u for u in units if u["walled"] and s0 - 600 <= u["ts"] <= hi]
    lab = lambda u: "both" if (u["se"] >= T_EMB and u["u4"]) else ("emb" if u["se"] >= T_EMB else "4gram")
    rep_by = defaultdict(list)
    for u in rep:
        rep_by[u["fid"]].append(u)
    hit = same_lab = 0
    for r in live:
        m = [u for u in rep_by.get(r["fragment_id"], []) if abs(u["ts"] - r["ts"]) <= 900]
        hit += bool(m)
        same_lab += any(lab(u) == r.get("used_label") for u in m)
    live_by = defaultdict(list)
    for r in live:
        live_by[r["fragment_id"]].append(r["ts"])
    back = sum(1 for u in rep if any(abs(u["ts"] - t) <= 900 for t in live_by.get(u["fid"], [])))
    by_src = Counter(r.get("output_source") for r in ww)
    agg = defaultdict(lambda: [0, 0])
    for r in sc:
        agg[r.get("output_source")][0] += int(r.get("n_used") or 0)
        agg[r.get("output_source")][1] += int(r.get("n_walled") or 0)
    voice_sc = [r for r in sc if r.get("output_source") == "voice" and r["ts"] <= hi + 600]
    return {"rows": len(rows), "shadow_first_utc": day_of(s0) + dt.datetime.fromtimestamp(s0, dt.timezone.utc).strftime(" %H:%M"),
            "shadow_last_utc": day_of(s1) + dt.datetime.fromtimestamp(s1, dt.timezone.utc).strftime(" %H:%M"),
            "overlap_hours": round((hi - s0) / 3600.0, 1), "shadow_span_hours": round((s1 - s0) / 3600.0, 1),
            "would_warm_by_output_source": dict(by_src),
            "scored_by_output_source": {s: rate(k, n) for s, (k, n) in agg.items()},
            "idle_to_voice_would_warm_ratio": round(by_src.get("idle_thought", 0) / by_src["voice"], 2)
            if by_src.get("voice") else None,
            "overlap": {"live_voice_would_warm": len(live), "live_found_in_replay": hit,
                        "live_found_same_label": same_lab, "replay_would_warm": len(rep),
                        "replay_found_in_live": back,
                        "live_voice_walled_scored": sum(int(r.get("n_walled") or 0) for r in voice_sc),
                        "replay_walled_units_same_span": len(rep_all_walled),
                        "live_voice_scoring_passes": len(voice_sc),
                        "replay_voice_cycles_same_span": len({u["cycle"] for u in units if s0 - 600 <= u["ts"] <= hi})}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="C:/Nascence/data")
    ap.add_argument("--out", default=str(ROOT / "docs" / "lab" / "J-4549_data"))
    ap.add_argument("--units-cache", default=None, help="JSON OUTSIDE the repo holding J-4414's labelled units")
    a = ap.parse_args()
    data, out_dir = Path(a.data), Path(a.out)
    if "nascence/data" in out_dir.as_posix().lower() and ".claude" not in out_dir.as_posix():
        sys.exit("refusing to write under the live data directory")
    units, meta, how = load_units(data, Path(a.units_cache) if a.units_cache else None)
    units = sorted((u for u in units if u.get("ts") is not None), key=lambda u: u["ts"])
    for u in units:
        u["ts"] = float(u["ts"])
    n_raw, seen_cf, dedup = len(units), set(), []
    for u in units:                                   # a row listed twice in one cycle is one serving
        if (u["cycle"], u["fid"]) not in seen_cf:
            seen_cf.add((u["cycle"], u["fid"]))
            dedup.append(u)
    units = dedup
    t0, t1 = units[0]["ts"], units[-1]["ts"]
    first_seen, prior_all = {}, {}
    for u in units:                                   # was this row served before (any status, any cut)?
        prior_all[(u["fid"], u["ts"])] = u["fid"] in first_seen
        first_seen.setdefault(u["fid"], u["ts"])
    cuts = {"main_age_ge_7d": [u for u in units if u["walled"] and not u["excluded"]
                               and u["age_d"] is not None and u["age_d"] >= 7.0],
            "unrestricted": [u for u in units if u["walled"] and not u["excluded"]]}
    res = {"meta": {"units_source": how, "ablation_meta": meta, "units": len(units),
                    "same_cycle_duplicates_dropped": n_raw - len(units), "T_emb": T_EMB,
                    "log_first_utc": day_of(t0), "log_last_utc": day_of(t1), "log_days": round((t1 - t0) / DAY, 2),
                    "voice_cycles": len({u["cycle"] for u in units})},
           "cuts": {}}
    for cname, W in cuts.items():
        res["cuts"][cname] = {"walled_units": len(W), "distinct_walled_rows": len({u["fid"] for u in W}),
                              "labels": {n: replay(W, n, t0, t1, prior_all) for n in LABELS}}
    sh = shadow_check(data, units, t1)
    res["live_shadow"] = sh
    scale = 1.0 + (sh.get("idle_to_voice_would_warm_ratio") or 0.0)
    verdict = {}
    for n in ("ue", "u4"):
        r = res["cuts"]["main_age_ge_7d"]["labels"][n]
        f = r["reuse_full_followup"]
        lo = (f.get("diff_ci95") or [None])[0]
        verdict[n] = {"size_peak": r["warm_set_peak"], "size_peak_scaled_for_idle": round(r["warm_set_peak"] * scale, 1),
                      "size_against": r["warm_set_peak"] * scale > SIZE_LIMIT,
                      "shape": r["shape_last7_over_prev7"],
                      "shape_against": (r["shape_last7_over_prev7"] or 0) > SHAPE_LIMIT,
                      "reuse_diff_ci_excludes_zero_above": bool(lo is not None and lo > 0),
                      "reuse_abs": (f.get("warmed_reused") or {}).get("rate"),
                      "reuse_abs_under_5pct": ((f.get("warmed_reused") or {}).get("rate") or 0) < ABS_REUSE_MIN,
                      "ratio": f.get("ratio")}
    verdict["relative_against_both_labels"] = not any(verdict[n]["reuse_diff_ci_excludes_zero_above"] for n in ("ue", "u4"))
    verdict["absolute_against_both_labels"] = all(verdict[n]["reuse_abs_under_5pct"] for n in ("ue", "u4"))
    res["verdict_main_cut"] = verdict
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    print("META", json.dumps(res["meta"] | {"ablation_meta": None}))
    for cname in cuts:
        c = res["cuts"][cname]
        print(f"\n== CUT {cname}: walled units {c['walled_units']}, distinct rows {c['distinct_walled_rows']}")
        for n in LABELS:
            r = c["labels"][n]
            print(f"[{n}] events {r['events']} transitions {r['transitions']} distinct {r['distinct_rows']} "
                  f"ev/day {r['events_per_day_mean']} (last7 {r['events_per_day_last7_mean']}) | warm set peak "
                  f"{r['warm_set_peak']} last {r['warm_set_last']} mean last7 {r['warm_set_mean_last7']} prev7 "
                  f"{r['warm_set_mean_prev7']} shape {r['shape_last7_over_prev7']}")
            for tag in ("reuse_full_followup", "reuse_all_events_censored"):
                f = r[tag]
                if not f.get("n_cycles"):
                    print(f"   {tag}: no events"); continue
                print(f"   {tag}: cycles {f['n_cycles']} warmed {json.dumps(f['warmed_reused'])} baseline "
                      f"{json.dumps(f['baseline_reused'])} diff {f['diff']} ci {f['diff_ci95']} ratio {f['ratio']} "
                      f"ci {f['ratio_ci95']}")
                print(f"      served again: warmed {json.dumps(f['warmed_served_again'])} baseline "
                      f"{json.dumps(f['baseline_served_again'])}")
                g, s = f["used_given_served_again"], f["all_cycles_by_prior_serving"]
                short = lambda x: f"{x['k']}/{x['n']}"
                print(f"      used|served again: warmed {short(g['warmed'])} baseline(all cycles) {short(g['baseline'])}"
                      f" | all-cycle baseline reused {json.dumps(f['baseline_all_cycles_reused'])}")
                print("      by prior serving (warmed, all-cycle baseline): " + "; ".join(
                    f"{k} {short(v['warmed'])} vs {short(v['baseline'])}" for k, v in s.items()))
        print("day        | " + " | ".join(f"{n}: ev tr dist warm" for n in LABELS) + " | served walled")
        L = c["labels"]
        for i, d in enumerate(L["ue"]["days"]):
            cells = [f"{L[n]['days'][i]['events']:>3} {L[n]['days'][i]['transitions']:>3} "
                     f"{L[n]['days'][i]['distinct_so_far']:>4} {L[n]['days'][i]['warm_set_end']:>4}" for n in LABELS]
            print(d["day"], "|", " | ".join(cells), "|", d["served_walled"])
    print("\nSHADOW", json.dumps(sh))
    print("VERDICT", json.dumps(verdict))


if __name__ == "__main__":
    main()
