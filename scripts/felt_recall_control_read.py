"""Felt recall section 8 control read (J-4550; re-implements the J-2069 / J-2131 method).

READ-ONLY. No core import, no writes under data/. Opens the memory DB with a read-only sqlite URI and
parses data/felt_recall_shadow.jsonl. Prints a summary; writes the full result JSON to --out.

Method (docs/lab/felt_recall_control_read_J-2131_2026-10-28.md): for every fired shadow edge row with
a valence_lean, the current tuple is the nearest fragment_context row within 600 s of the row's ts; the
as-logged match is recomputed (trigger dim = value, or sounds LIKE '"key"'; valenced; non-census_world;
tuple_ts < ts - 86400; score 1 + other-coordinate matches over weather/fire/light_band/cat_at/place;
top 24 by (-score, -tuple_ts); score-weighted mean valence). CONTROL = the same with the trigger filter
removed. Effect = matched - control. Row bootstrap CI (4,000 resamples) as before; a tick-clustered
bootstrap is added (J-4550) because fires on one tick are not independent.

Usage: python scripts/felt_recall_control_read.py --root C:/Nascence --out <result.json>
       [--prior docs/lab/felt_recall_control_read_J-2131_2026-10-28.json]
"""
import argparse
import collections
import datetime
import json
import os
import re
import sqlite3
import sys
import time

import numpy as np

N_MATCH = 24
MIN_AGE_S = 86400.0
COORDS = ("weather", "fire", "light_band", "cat_at", "place")
NUDGE = 0.15
J2131_LAST_TS = 1792436917.7       # last shadow row the J-2131 read saw
LOG_UTC_OFFSET_H = 13               # nascence.log is NZDT local time (UTC+13 since 2026-09-27)
SEED = 4550
N_BOOT = 4000


def fp(path):
    st = os.stat(path)
    return [st.st_size, st.st_mtime]


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")


def load_store(db):
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT tuple_ts, source, weather, fire, light_band, cat_at, place, sounds, valence "
            "FROM fragment_context WHERE tuple_ts IS NOT NULL ORDER BY tuple_ts DESC").fetchall()
    finally:
        conn.close()
    return rows


def boots_from_log(path):
    """(start, end) epoch pairs from 'Nascence is awake' / 'shutting down'. An awake with no
    shutdown before the next awake is closed at the last timestamped line seen before it."""
    pat = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)")
    off = LOG_UTC_OFFSET_H * 3600
    def ep(s):
        return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=datetime.timezone.utc).timestamp() - off
    boots, start, last, unclean = [], None, None, 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = pat.match(line)
            if not m:
                continue
            if "Nascence is awake" in line:
                if start is not None and last is not None:
                    boots.append((start, ep(last)))
                    unclean += 1
                start = ep(m.group(1))
            elif "Nascence shutting down" in line and start is not None:
                boots.append((start, ep(m.group(1))))
                start = None
            last = m.group(1)
    if start is not None and last is not None:
        boots.append((start, ep(last)))        # still running: closed at the last line
    return boots, unclean


def live_days(boots, lo, hi):
    return sum(max(0.0, min(e, hi) - max(s, lo)) for s, e in boots) / 86400.0


def stats(d, m, c, logged, ticks, rng):
    d = np.asarray(d, float)
    n = len(d)
    if n == 0:
        return {"n": 0}
    out = {"n": n, "mean_diff": round(float(d.mean()), 4),
           "share_gt_p05": round(float((d > 0.05).mean()), 3),
           "share_lt_m05": round(float((d < -0.05).mean()), 3),
           "mean_matched": round(float(np.mean(m)), 4), "mean_control": round(float(np.mean(c)), 4),
           "repro_within_0.01": round(float((np.abs(np.asarray(m) - np.asarray(logged)) <= 0.01).mean()), 3)}
    if n >= 3:
        cc = np.corrcoef(m, c)[0, 1]
        out["corr_m_c"] = None if np.isnan(cc) else round(float(cc), 3)
        idx = rng.integers(0, n, size=(N_BOOT, n))
        bm = d[idx].mean(axis=1)
        out["ci95_row"] = [round(float(np.percentile(bm, 2.5)), 4), round(float(np.percentile(bm, 97.5)), 4)]
        # tick-clustered bootstrap: resample whole ticks
        t = np.asarray(ticks)
        uniq, inv = np.unique(t, return_inverse=True)
        k = len(uniq)
        out["n_ticks"] = int(k)
        if k >= 3 and k < n:
            sums = np.bincount(inv, weights=d, minlength=k)
            cnts = np.bincount(inv, minlength=k).astype(float)
            idx = rng.integers(0, k, size=(N_BOOT, k))
            bm = sums[idx].sum(axis=1) / cnts[idx].sum(axis=1)
            out["ci95_tick"] = [round(float(np.percentile(bm, 2.5)), 4), round(float(np.percentile(bm, 97.5)), 4)]
        else:
            out["ci95_tick"] = out["ci95_row"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="C:/Nascence")
    ap.add_argument("--out", required=True)
    ap.add_argument("--prior", default=None)
    a = ap.parse_args()
    t0 = time.time()
    db = os.path.join(a.root, "data", "memory", "nascence.db")
    shadow = os.path.join(a.root, "data", "felt_recall_shadow.jsonl")
    logp = os.path.join(a.root, "data", "nascence.log")
    fp_before = {"db": fp(db), "shadow": fp(shadow)}

    # ---- shadow log -----------------------------------------------------------------------------
    rows = []
    with open(shadow, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    edge = [r for r in rows if r.get("kind") != "tick"]
    tick = [r for r in rows if r.get("kind") == "tick"]
    fired = [r for r in edge if r.get("fired") and r.get("valence_lean") is not None]
    print(f"shadow rows {len(rows)} (edge {len(edge)}, tick {len(tick)}), fired-with-lean {len(fired)}; "
          f"{iso(rows[0]['ts'])} .. {iso(rows[-1]['ts'])} UTC")

    # ---- boots / uptime -------------------------------------------------------------------------
    boots, unclean = boots_from_log(logp)
    first_tick_ts = tick[0]["ts"] if tick else None
    post_boot = None
    if first_tick_ts:
        post_boot = max(s for s, e in boots if s <= first_tick_ts)
    t_lo, t_hi = rows[0]["ts"], rows[-1]["ts"]
    up = {"boots_total": len(boots), "unclean_closes": unclean,
          "live_days_all": round(live_days(boots, t_lo, t_hi), 2),
          "live_days_post_j2462": round(live_days(boots, post_boot, t_hi), 2) if post_boot else None,
          "live_days_since_j2131": round(live_days(boots, J2131_LAST_TS, t_hi), 2),
          "boots_post_j2462": sum(1 for s, e in boots if post_boot and s >= post_boot),
          "post_j2462_boot_ts": post_boot, "post_j2462_boot_utc": iso(post_boot) if post_boot else None,
          "first_tick_row_utc": iso(first_tick_ts) if first_tick_ts else None}
    print("uptime:", json.dumps(up))

    # ---- store ----------------------------------------------------------------------------------
    store = load_store(db)
    all_ts = np.array([r[0] for r in store], float)               # descending
    codebook = {c: {} for c in COORDS}
    def code(col, v):
        if v is None:
            return -1
        cb = codebook[col]
        if v not in cb:
            cb[v] = len(cb)
        return cb[v]
    all_codes = {c: np.array([code(c, r[2 + i]) for r in store], np.int32) for i, c in enumerate(COORDS)}
    cand = np.array([(r[8] is not None) and not (r[1] or "").startswith("census_world") for r in store])
    c_ts = all_ts[cand]
    c_val = np.array([r[8] for r, k in zip(store, cand) if k], float)
    c_codes = {c: all_codes[c][cand] for c in COORDS}
    c_sounds = [(r[7] or "").lower() for r, k in zip(store, cand) if k]
    print(f"fragment_context rows {len(store)}, valenced non-census {int(cand.sum())}, "
          f"store mean valence {c_val.mean():.4f}")
    asc_ts = all_ts[::-1]
    sound_masks = {}

    def tuple_at(ts):
        j = np.searchsorted(asc_ts, ts)
        best, bd = None, 601.0
        for jj in (j - 1, j):
            if 0 <= jj < len(asc_ts) and abs(asc_ts[jj] - ts) < bd:
                best, bd = len(asc_ts) - 1 - jj, abs(asc_ts[jj] - ts)
        if best is None or bd > 600.0:
            return None
        return {c: int(all_codes[c][best]) for c in COORDS}

    def lean(ts, dim, value, cur, with_trigger):
        start = int(np.searchsorted(-c_ts, -(ts - MIN_AGE_S), side="right"))   # tuple_ts < ts - age
        sl = slice(start, None)
        others = [c for c in COORDS if c != dim]
        score = np.ones(len(c_ts) - start, np.int32)
        for c in others:
            col = c_codes[c][sl]
            if c == "cat_at":
                score += ((col >= 0) == (cur[c] >= 0))
            elif cur[c] >= 0:
                score += (col == cur[c])
        val = c_val[sl]
        if with_trigger:
            if dim.startswith("sound:"):
                key = dim.split(":", 1)[1].lower()
                if key not in sound_masks:
                    needle = f'"{key}"'
                    sound_masks[key] = np.array([needle in s for s in c_sounds])
                tm = sound_masks[key][sl]
            elif value is None:
                tm = c_codes[dim][sl] < 0
            else:
                tm = c_codes[dim][sl] == codebook[dim].get(value, -99)
            score, val = score[tm], val[tm]
        if len(score) == 0:
            return None, 0
        top = np.argsort(-score, kind="stable")[:N_MATCH]
        s = score[top].astype(float)
        return float((s * val[top]).sum() / s.sum()), len(top)

    # ---- per fired row --------------------------------------------------------------------------
    recs, no_tuple, ctrl_cache = [], 0, {}
    for r in fired:
        ts, dim = r["ts"], r["dim"]
        cur = tuple_at(ts)
        if cur is None:
            no_tuple += 1
            continue
        m, n_m = lean(ts, dim, r.get("value"), cur, True)
        ck = (ts, dim if not dim.startswith("sound:") else "sound")
        if ck not in ctrl_cache:
            ctrl_cache[ck] = lean(ts, dim, r.get("value"), cur, False)
        c, n_c = ctrl_cache[ck]
        if m is None or c is None:
            continue
        recs.append({"ts": ts, "dim": dim, "group": "sound" if dim.startswith("sound:") else dim,
                     "value": r.get("value"), "logged": r["valence_lean"], "matched": m, "control": c,
                     "base": r.get("baseline_valence")})
    print(f"scored fired rows {len(recs)}; no tuple within 600 s: {no_tuple}; {time.time()-t0:.1f}s")

    # ---- validation against the J-2131 per-row dump ---------------------------------------------
    valid = None
    if a.prior and os.path.exists(a.prior):
        prior = json.load(open(a.prior))
        mine = {(x["ts"], x["dim"]): x for x in recs}
        dm, dc = [], []
        for p in prior.get("weather_fire_rows", []):
            x = mine.get((p["ts"], p["dim"]))
            if x:
                dm.append(abs(x["matched"] - p["matched"]))
                dc.append(abs(x["control"] - p["control"]))
        if dm:
            valid = {"rows_compared": len(dm),
                     "matched_within_0.001": round(float((np.array(dm) <= 0.001).mean()), 3),
                     "control_within_0.001": round(float((np.array(dc) <= 0.001).mean()), 3),
                     "matched_max_absdiff": round(float(max(dm)), 4),
                     "control_max_absdiff": round(float(max(dc)), 4)}
        print("validation vs J-2131 per-row dump:", json.dumps(valid))

    # ---- subsets --------------------------------------------------------------------------------
    rng = np.random.default_rng(SEED)
    subsets = {"all": lambda x: True,
               "pre_j2131_rows": lambda x: x["ts"] <= J2131_LAST_TS,
               "new_since_j2131": lambda x: x["ts"] > J2131_LAST_TS}
    if post_boot:
        subsets["post_j2462"] = lambda x: x["ts"] >= post_boot
    res = {}
    for sname, pred in subsets.items():
        sub = [x for x in recs if pred(x)]
        res[sname] = {}
        for g in ("weather", "fire", "light_band", "cat_at", "sound", "ALL"):
            gg = [x for x in sub if g == "ALL" or x["group"] == g]
            res[sname][g] = stats([x["matched"] - x["control"] for x in gg], [x["matched"] for x in gg],
                                  [x["control"] for x in gg], [x["logged"] for x in gg],
                                  [x["ts"] for x in gg], rng)
            # sec 8 (c): share of fires whose logged lean sits within +-0.05 of the logged baseline
            bb = [abs(x["logged"] - x["base"]) <= 0.05 for x in gg if x["base"] is not None]
            res[sname][g]["sec8c_within_0.05_of_baseline"] = round(float(np.mean(bb)), 3) if bb else None
    print("\nsubset        dim         n   diff     CI95(row)            CI95(tick)           corr  repro")
    for sname in res:
        for g, s in res[sname].items():
            if s["n"] == 0:
                print(f"{sname:13s} {g:10s}  0")
                continue
            print(f"{sname:13s} {g:10s} {s['n']:5d} {s['mean_diff']:+.3f}  {str(s.get('ci95_row')):20s} "
                  f"{str(s.get('ci95_tick')):20s} {s.get('corr_m_c')}  {s['repro_within_0.01']}")

    def per_key(pred, keyf, min_n):
        d = collections.defaultdict(list)
        for x in recs:
            if pred(x):
                d[keyf(x)].append(x)
        out = {}
        for k, gg in d.items():
            if len(gg) >= min_n:
                out[k] = stats([x["matched"] - x["control"] for x in gg], [x["matched"] for x in gg],
                               [x["control"] for x in gg], [x["logged"] for x in gg],
                               [x["ts"] for x in gg], rng)
        return out
    per_value = per_key(lambda x: x["group"] in ("weather", "fire", "light_band"),
                        lambda x: f"{x['group']}={x['value']}", 1)
    sound_dims = per_key(lambda x: x["group"] == "sound", lambda x: x["dim"], 100)
    print("\nper value (all-time):")
    for k in sorted(per_value):
        s = per_value[k]
        print(f"  {k:28s} n {s['n']:4d} diff {s['mean_diff']:+.3f} CI {s.get('ci95_row')}")
    pos = [k for k, s in sound_dims.items() if s.get("ci95_tick") and s["ci95_tick"][0] > 0]
    neg = [k for k, s in sound_dims.items() if s.get("ci95_tick") and s["ci95_tick"][1] < 0]
    print(f"sound dims with n>=100: {len(sound_dims)}; CI above zero: {sorted(pos)}; below zero: {sorted(neg)}")

    # per-boot sign stability (post-J-2462 boots, ALL dims)
    per_boot = []
    for s, e in boots:
        if post_boot and s >= post_boot:
            gg = [x["matched"] - x["control"] for x in recs if s <= x["ts"] <= e + 60]
            if len(gg) >= 30:
                per_boot.append({"boot_utc": iso(s), "n": len(gg), "mean_diff": round(float(np.mean(gg)), 4)})
    print("per-boot ALL diff (post-J-2462, n>=30):", [(b["boot_utc"], b["n"], b["mean_diff"]) for b in per_boot])

    # ---- fire counts and rate -------------------------------------------------------------------
    counts = {}
    for sname, pred in subsets.items():
        counts[sname] = dict(collections.Counter(x["group"] for x in recs if pred(x)))
    wvals = collections.Counter(r.get("value") for r in edge if r["dim"] == "weather")
    wvals_post = collections.Counter(r.get("value") for r in edge
                                     if r["dim"] == "weather" and post_boot and r["ts"] >= post_boot)
    thunder_edges = sum(v for k, v in wvals.items() if k and "thunder" in str(k).lower())
    thunder_sound = sum(1 for r in edge if r["dim"].startswith("sound:") and "thunder" in r["dim"])
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        th_all = conn.execute("SELECT COUNT(*), MAX(tuple_ts) FROM fragment_context "
                              "WHERE weather='thunderstorm'").fetchone()
        th_post = conn.execute("SELECT COUNT(*) FROM fragment_context WHERE weather='thunderstorm' "
                               "AND tuple_ts>=?", (post_boot or 0,)).fetchone()[0]
    finally:
        conn.close()
    thunder = {"weather_edges": thunder_edges, "sound_thunder_edges": thunder_sound,
               "store_rows_all": th_all[0], "store_last_utc": iso(th_all[1]) if th_all[1] else None,
               "store_rows_post_j2462": th_post, "weather_edge_values_all": dict(wvals),
               "weather_edge_values_post_j2462": dict(wvals_post)}
    print("\ncounts:", json.dumps(counts))
    print("thunderstorm:", json.dumps({k: thunder[k] for k in list(thunder)[:5]}))
    print("weather edge values all:", dict(wvals))

    # ---- tick coalescing in production (post-J-2462 rows) ----------------------------------------
    coalesce = None
    if post_boot:
        by_ts = collections.defaultdict(list)
        for r in edge:
            if r["ts"] >= post_boot and r.get("fired") and r.get("valence_lean") is not None:
                by_ts[r["ts"]].append(r)
        tick_by_ts = collections.defaultdict(list)
        for r in tick:
            tick_by_ts[r["ts"]].append(r)
        multi = {ts: g for ts, g in by_ts.items() if len(g) >= 2}
        sole = {ts: g for ts, g in by_ts.items() if len(g) == 1}
        missing = [ts for ts in multi if len(tick_by_ts.get(ts, [])) != 1]
        extra = [ts for ts in tick_by_ts if ts not in multi]
        bad_count = bad_dims = bad_val = bad_sim = 0
        max_val_err = max_sim_err = 0.0
        budgets_new, budgets_old = [], []
        def sim_of(r):
            return min(1.0, (r.get("n_match") or 0) / N_MATCH) * (r.get("match_fraction_mean") or 0.0)
        for ts, g in multi.items():
            old = sum(NUDGE * sim_of(r) for r in g)
            budgets_old.append(old)
            tr = tick_by_ts.get(ts)
            if not tr or len(tr) != 1:
                continue
            tr = tr[0]
            if tr.get("tick_fires") != len(g):
                bad_count += 1
            if tr.get("dims") != [r["dim"] for r in g]:
                bad_dims += 1
            sims = [sim_of(r) for r in g]
            w = sims if sum(sims) > 0 else [1.0] * len(g)
            v = sum(wi * r["valence_lean"] for wi, r in zip(w, g)) / sum(w)
            ev, es = abs(v - tr["valence_lean"]), abs(max(sims) - (tr.get("similarity") or 0))
            max_val_err, max_sim_err = max(max_val_err, ev), max(max_sim_err, es)
            bad_val += ev > 0.003
            bad_sim += es > 0.003
            budgets_new.append(NUDGE * (tr.get("similarity") or 0))
        for ts, g in sole.items():
            budgets_new.append(NUDGE * sim_of(g[0]))
            budgets_old.append(NUDGE * sim_of(g[0]))
        sizes = collections.Counter(len(g) for g in by_ts.values())
        bn, bo = np.array(budgets_new), np.array(budgets_old)
        coalesce = {
            "fired_ticks": len(by_ts), "sole_fire_ticks": len(sole), "multi_fire_ticks": len(multi),
            "tick_rows": len(tick), "multi_ticks_without_exactly_one_tick_row": len(missing),
            "tick_rows_without_a_multi_fire_tick": len(extra),
            "tick_fires_mismatch": bad_count, "dims_order_mismatch": bad_dims,
            "valence_recompute_off_by_gt_0.003": int(bad_val), "similarity_not_max_gt_0.003": int(bad_sim),
            "max_valence_recompute_err": round(max_val_err, 4), "max_similarity_err": round(max_sim_err, 4),
            "tick_rows_applied_true": sum(1 for r in tick if r.get("applied")),
            "edge_rows_applied_true_post": sum(1 for r in edge if r["ts"] >= post_boot and r.get("applied")),
            "tick_similarity_max": max((r.get("similarity") or 0) for r in tick) if tick else None,
            "per_tick_budget_coalesced": {"median": round(float(np.median(bn)), 3),
                                          "p95": round(float(np.percentile(bn, 95)), 3),
                                          "max": round(float(bn.max()), 3)},
            "per_tick_budget_old_summed": {"median": round(float(np.median(bo)), 3),
                                           "p95": round(float(np.percentile(bo, 95)), 3),
                                           "max": round(float(bo.max()), 3)},
            "fires_per_tick_hist": {str(k): v for k, v in sorted(sizes.items())},
            "gate_used_missing_post": sum(1 for r in rows if r["ts"] >= post_boot and not r.get("gate_used")),
        }
        # tick-level effect: the combined would-apply lean vs the similarity-weighted control
        td, tticks = [], []
        rec_ix = {(x["ts"], x["dim"]): x for x in recs}
        for ts, g in by_ts.items():
            xs = [(sim_of(r), rec_ix.get((ts, r["dim"]))) for r in g]
            xs = [(w_, x) for w_, x in xs if x is not None]
            if not xs:
                continue
            wsum = sum(w_ for w_, _ in xs) or float(len(xs))
            ws = [w_ if sum(w_ for w_, _ in xs) > 0 else 1.0 for w_, _ in xs]
            td.append(sum(w_ * (x["matched"] - x["control"]) for w_, (_, x) in zip(ws, xs)) / wsum)
            tticks.append(ts)
        tdv = np.array(td)
        idx = rng.integers(0, len(tdv), size=(N_BOOT, len(tdv)))
        bm = tdv[idx].mean(axis=1)
        coalesce["tick_level_effect"] = {"n_ticks": len(tdv), "mean_diff": round(float(tdv.mean()), 4),
                                         "ci95": [round(float(np.percentile(bm, 2.5)), 4),
                                                  round(float(np.percentile(bm, 97.5)), 4)]}
        print("\ncoalescing (post-J-2462):", json.dumps(coalesce, indent=1))

    fp_after = {"db": fp(db), "shadow": fp(shadow)}
    out = {"generated_utc": iso(time.time()), "shadow_rows": len(rows), "edge_rows": len(edge),
           "tick_rows": len(tick), "fired_with_lean": len(fired), "scored": len(recs), "no_tuple": no_tuple,
           "store_rows": len(store), "store_valenced_non_census": int(cand.sum()),
           "store_mean_valence": round(float(c_val.mean()), 4), "uptime": up, "validation": valid,
           "subsets": res, "per_value_all": per_value, "sound_dims_n100_all": sound_dims,
           "per_boot_post_j2462": per_boot, "counts": counts, "thunderstorm": thunder,
           "coalesce": coalesce, "fp_before": fp_before, "fp_after": fp_after,
           "shadow_first_ts": rows[0]["ts"], "shadow_last_ts": rows[-1]["ts"]}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"\nfingerprints before {fp_before}\n             after  {fp_after}  (Du is live: both files grow on their own)")
    print(f"wrote {a.out}; {time.time()-t0:.1f}s")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
