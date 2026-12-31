"""J-4548: first outcome read of the LIVE Witness cup (idle thought seed) and bucket (climate tick).

Read-only. Streams the live logs under --data (default C:/Nascence/data) and prints summaries only.
Measures, null and verdict rule are pre-registered in
docs/lab/dosed_coupling_live_cup_read_J-4548_2026-11-20.md (Part A); do not change them here.

    python scripts/dosed_coupling_live_cup_read.py [--data C:/Nascence/data]
"""
from __future__ import annotations

import argparse
import bisect
import json
import random
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

T0 = datetime(2026, 10, 28, tzinfo=timezone.utc).timestamp()
CUP_PREFIX = "Something that seemed settled about the "
MID_PREFIX = "You are MID-THREAD"
DIMS = ["shadow_activation", "completion_tension", "identity_pressure", "integration_drive", "coherence_drive",
        "world_model_strain", "novelty_hunger", "autonomy_pressure", "belonging_pressure"]
STOP = set("this that with from have what when where which there their about into over than then them they "
           "were been being some such only very more most much many also just like your yours ours".split())
SEED = 4548


def rows(path):
    try:
        fh = open(path, "r", encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"  [missing] {path}: {e}")
        return
    with fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict):
                yield r


def fts(r):
    try:
        return float(r.get("ts"))
    except Exception:
        return None


def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%m-%d")


def pct(a, b):
    return f"{a}/{b} ({100.0 * a / b:.1f}%)" if b else f"{a}/0"


def wilson(k, n, z=1.96):
    if not n:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (c - h, c + h)


def spearman(x, y):
    def rank(v):
        idx = sorted(range(len(v)), key=lambda i: v[i])
        rk = [0.0] * len(v)
        i = 0
        while i < len(idx):
            j = i
            while j + 1 < len(idx) and v[idx[j + 1]] == v[idx[i]]:
                j += 1
            for k in range(i, j + 1):
                rk[idx[k]] = (i + j) / 2.0
            i = j + 1
        return rk
    if len(x) < 3:
        return float("nan")
    rx, ry = rank(x), rank(y)
    mx, my = st.mean(rx), st.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def matched_stat(sets, rng):
    """sets: list of (treated_value, [control_values]). Returns diff, CI, perm p, treated mean, control mean."""
    sets = [(t, c) for t, c in sets if t is not None and c]
    n = len(sets)
    if not n:
        return None
    diffs = [t - st.mean(c) for t, c in sets]
    d = st.mean(diffs)
    boots = sorted(st.mean(rng.choices(diffs, k=n)) for _ in range(2000))
    lo, hi = boots[49], boots[1949]
    ge = 0
    draws = 10000
    for _ in range(draws):
        tot = 0.0
        for t, c in sets:
            pool = c + [t]
            i = rng.randrange(len(pool))
            tot += pool[i] - (sum(pool) - pool[i]) / (len(pool) - 1)
        if abs(tot / n) >= abs(d) - 1e-12:
            ge += 1
    return {"n": n, "diff": d, "lo": lo, "hi": hi, "p": (ge + 1) / (draws + 1),
            "treated": st.mean(t for t, _ in sets), "control": st.mean(st.mean(c) for _, c in sets)}


def show(name, s):
    if not s:
        print(f"  {name}: no scorable matched sets")
        return
    print(f"  {name}: n_sets={s['n']} cup={s['treated']:.3f} control={s['control']:.3f} "
          f"diff={s['diff']:+.3f} 95% [{s['lo']:+.3f}, {s['hi']:+.3f}] half-width={(s['hi'] - s['lo']) / 2:.3f} "
          f"perm p={s['p']:.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="C:/Nascence/data")
    a = ap.parse_args()
    D = a.data.rstrip("/\\") + "/"
    rng = random.Random(SEED)

    # ---------------------------------------------------------------- prompt assemblies
    asm = []          # (ts, is_cup, is_mid)
    for r in rows(D + "prompt_budget_shadow.jsonl"):
        t = fts(r)
        if t is None or t < T0 or r.get("kind") != "assembly" or r.get("source") != "inner_monologue.idle_thought":
            continue
        labs = [x for x in (r.get("labels") or []) if isinstance(x, str)]
        asm.append((t, any(x.startswith(CUP_PREFIX[:len(x)]) and len(x) >= 20 for x in labs),
                    any(x.startswith(MID_PREFIX) for x in labs)))
    asm.sort()
    asm_ts = [x[0] for x in asm]
    cups = [x for x in asm if x[1]]
    t_end = asm_ts[-1] if asm_ts else T0
    xc = {}
    for f in ("idle_prompt_samples.jsonl", "prompt_provenance.jsonl"):
        n = k = 0
        for r in rows(D + f):
            t = fts(r)
            if t is None or t < T0 or r.get("source") != "inner_monologue.idle_thought":
                continue
            n += 1
            if any(isinstance(x, str) and x.startswith(CUP_PREFIX[:len(x)]) and len(x) >= 20
                   for x in (r.get("labels") or [])):
                k += 1
        xc[f] = (k, n)

    # ---------------------------------------------------------------- coupling rides (one pass)
    attempts = []     # ts of cup read attempts
    delivered = []    # (ts, topic, horizon)
    cup_val_shapes = Counter()
    bucket = []       # (ts, br, base)
    clim = []         # (ts, dims dict, dissonance)
    other = Counter()
    wcn_nonnull = 0
    n_ride = 0
    for r in rows(D + "coupling_rides.jsonl"):
        t = fts(r)
        if t is None or t < T0:
            continue
        k = r.get("kind")
        if k == "ride":
            n_ride += 1
            if r.get("what_changed_next") is not None:
                wcn_nonnull += 1
            v = r.get("value") or {}
            key = (r.get("stop"), r.get("line"), r.get("dose"))
            if key == ("idle thought seed", "witness", "cup"):
                attempts.append(t)
                ok = bool(v.get("verdict") == "broke" and v.get("cup_would_ride") and v.get("topic"))
                cup_val_shapes[(v.get("verdict"), bool(v.get("cup_would_ride")), bool(v.get("topic")))] += 1
                if ok:
                    delivered.append((t, str(v.get("topic")), v.get("horizon")))
            elif key == ("climate tick", "witness", "bucket"):
                bucket.append((t, v.get("break_rate_24h"), v.get("trailing_baseline_24h")))
            else:
                other[key] += 1
        elif k == "publish" and r.get("loop") == "climate":
            tp = r.get("tuple") or {}
            if isinstance(tp.get("world_model_strain"), (int, float)):
                clim.append((t, {d: tp.get(d) for d in DIMS}, tp.get("dissonance")))
        elif k in ("cup_rejected",):
            other[(k, r.get("reason"))] += 1
    attempts.sort(); delivered.sort(); bucket.sort(); clim.sort()

    # ---------------------------------------------------------------- thoughts / trains / drive
    mono = []
    for r in rows(D + "monologue_log.jsonl"):
        t = fts(r)
        if t is None or t < T0 - 600:
            continue
        mono.append((t, r.get("train_id") or "", str(r.get("about") or ""), str(r.get("thought") or ""),
                     bool(r.get("unresolved")), bool(str(r.get("intention") or "").strip())))
    mono.sort()
    mono_ts = [m[0] for m in mono]
    train_rows = defaultdict(list)
    for i, m in enumerate(mono):
        if m[1]:
            train_rows[m[1]].append(i)
    close_reason = {}
    for r in rows(D + "trains_log.jsonl"):
        if r.get("event") == "close" and r.get("id"):
            close_reason[r["id"]] = r.get("reason")
    drive = []
    for r in rows(D + "stream_drive_shadow.jsonl"):
        t = fts(r)
        if t is None or t < T0 - 600:
            continue
        drive.append((t, r.get("drive_raw"), r.get("ignition"), r.get("redundancy")))
    drive.sort()
    drive_ts = [d[0] for d in drive]

    # ================================================================ Measure 1: reach
    print("=== MEASURE 1: reach (UTC days, window from 2026-10-28) ===")
    by = defaultdict(lambda: [0, 0, 0, 0, 0])   # assemblies, attempts, delivered, cup assemblies, thoughts
    for t, c, _ in asm:
        by[day(t)][0] += 1
        by[day(t)][3] += int(c)
    for t in attempts:
        by[day(t)][1] += 1
    for t, _, _ in delivered:
        by[day(t)][2] += 1
    for m in mono:
        if m[0] >= T0:
            by[day(m[0])][4] += 1
    live = sorted(d for d, v in by.items() if v[0] > 0)
    print("  day    idle_asm thoughts attempts delivered cup_asm")
    for d in sorted(by):
        v = by[d]
        print(f"  {d}  {v[0]:8d} {v[4]:8d} {v[1]:8d} {v[2]:9d} {v[3]:7d}")
    n_asm, n_cup = len(asm), len(cups)
    per_day = [by[d][3] for d in live]
    print(f"  live days={len(live)}  idle assemblies={n_asm}  monologue rows={sum(v[4] for v in by.values())}")
    print(f"  cup read attempts={len(attempts)}  delivered (gate passed)={len(delivered)}  cup assemblies={n_cup}")
    if live:
        print(f"  cup assemblies per live day: mean={st.mean(per_day):.2f} median={st.median(per_day)} "
              f"min={min(per_day)} max={max(per_day)} days_with_any={sum(1 for x in per_day if x)}")
    lo, hi = wilson(n_cup, n_asm)
    print(f"  cup share of idle assemblies: {pct(n_cup, n_asm)} 95% [{100 * lo:.2f}%, {100 * hi:.2f}%] "
          f"(cap 20%, kill 30%)")
    cup_ts = [c[0] for c in cups]
    reached = 0
    for t, _, _ in delivered:
        i = bisect.bisect_left(cup_ts, t - 5)
        if i < len(cup_ts) and cup_ts[i] <= t + 60:
            reached += 1
    print(f"  delivered cups with a cup assembly within 60 s: {pct(reached, len(delivered))}")
    print(f"  attempt value shapes (verdict, cup_would_ride, has_topic): {dict(cup_val_shapes.most_common(6))}")
    print(f"  cross-check cup label in other prompt logs (cup rows / idle rows): {xc}")
    print(f"  ride rows in window={n_ride}  what_changed_next non-null={wcn_nonnull}  other rides/rejects="
          f"{dict(other.most_common(6))}")

    # ================================================================ Measure 2: what follows
    print("\n=== MEASURE 2: cup assemblies vs matched no-cup assemblies ===")
    del_ts = [d[0] for d in delivered]

    def topic_for(t):
        i = bisect.bisect_right(del_ts, t + 5) - 1
        if i >= 0 and t - del_ts[i] <= 60:
            return delivered[i][1]
        return None

    def words(topic):
        return [w for w in re.findall(r"[a-z]{4,}", (topic or "").lower()) if w not in STOP]

    def outcome(t, tw):
        i = bisect.bisect_right(mono_ts, t)
        if i >= len(mono) or mono_ts[i] > t + 180:
            return {"thought": 0}
        m = mono[i]
        o = {"thought": 1, "unres": int(m[4]), "intent": int(m[5]), "qmark": int("?" in m[3])}
        if m[1]:
            later = [j for j in train_rows[m[1]] if j > i]
            o["builds"] = int(bool(later))
            o["later_steps"] = len(later)
            o["reason"] = close_reason.get(m[1])
        if tw:
            text = " ".join((mono[j][2] + " " + mono[j][3]).lower() for j in range(i, min(i + 4, len(mono))))
            o["uptake"] = int(any(re.search(r"\b" + re.escape(w), text) for w in tw))
            o["uptake_self"] = int(any(re.search(r"\b" + re.escape(w), (m[2] + " " + m[3]).lower()) for w in tw))
        j = bisect.bisect_left(drive_ts, m[0] - 1)
        if j < len(drive) and drive_ts[j] <= m[0] + 15:
            for nm, v in zip(("drive_raw", "ignition", "redundancy"), drive[j][1:]):
                if isinstance(v, (int, float)):
                    o[nm] = float(v)
        return o

    sets = []
    no_ctrl = no_topic = 0
    topics = Counter()
    for t, _, mid in cups:
        tw = words(topic_for(t))
        if not tw:
            no_topic += 1
        else:
            topics[topic_for(t)] += 1
        lo_i, hi_i = bisect.bisect_left(asm_ts, t - 10800), bisect.bisect_right(asm_ts, t + 10800)
        cand = []
        for k in range(lo_i, hi_i):
            ct, cc, cm = asm[k]
            if cc or cm != mid:
                continue
            p = bisect.bisect_right(cup_ts, ct) - 1
            if p >= 0 and ct - cup_ts[p] <= 1800:
                continue
            cand.append((abs(ct - t), ct))
        cand.sort()
        cand = cand[:40]
        if not cand:
            no_ctrl += 1
            continue
        sets.append((outcome(t, tw), [outcome(ct, tw) for _, ct in cand], mid))
    print(f"  cup assemblies={n_cup}  matched sets={len(sets)}  dropped (no control)={no_ctrl}  "
          f"cup with no topic found={no_topic}")
    if sets:
        print(f"  controls per set: median={st.median(len(c) for _, c, _ in sets)} "
              f"min={min(len(c) for _, c, _ in sets)}  mid-thread cup sets={sum(1 for s in sets if s[2])}")
    print(f"  distinct cup topics={len(topics)}  top={topics.most_common(5)}")

    def col(key):
        return [(tr.get(key), [c[key] for c in cs if key in c]) for tr, cs, _ in sets]

    res = {}
    print("  -- primary --")
    for key, name in (("builds", "P1 builds"), ("uptake", "P2 topic taken up (thought + next 3)")):
        res[key] = matched_stat(col(key), rng)
        show(name, res[key])
    k_b = sum(1 for tr, _, _ in sets if tr.get("builds") == 1)
    n_b = sum(1 for tr, _, _ in sets if "builds" in tr)
    k_u = sum(1 for tr, _, _ in sets if tr.get("uptake") == 1)
    n_u = sum(1 for tr, _, _ in sets if "uptake" in tr)
    wb, wu = wilson(k_b, n_b), wilson(k_u, n_u)
    print(f"  raw cup counts: builds {pct(k_b, n_b)} Wilson [{wb[0]:.2f}, {wb[1]:.2f}]; "
          f"uptake {pct(k_u, n_u)} Wilson [{wu[0]:.2f}, {wu[1]:.2f}]; "
          f"cup thoughts with no train_id={sum(1 for tr, _, _ in sets if tr.get('thought') and 'builds' not in tr)}")
    print("  -- secondary (descriptive) --")
    for key, name in (("thought", "thought produced"), ("later_steps", "later steps in train"),
                      ("uptake_self", "topic in the thought itself"), ("intent", "intention non-empty"),
                      ("unres", "unresolved true"), ("qmark", "question mark"), ("drive_raw", "drive_raw"),
                      ("ignition", "ignition"), ("redundancy", "redundancy")):
        show(name, matched_stat(col(key), rng))
    rc = Counter(tr.get("reason") for tr, _, _ in sets if "builds" in tr)
    rcc = Counter(c.get("reason") for _, cs, _ in sets for c in cs if "builds" in c)
    tot = sum(rcc.values()) or 1
    print(f"  train close reason, cup: {dict(rc.most_common(5))}")
    print(f"  train close reason, control share: { {k: round(v / tot, 3) for k, v in rcc.most_common(5)} }")

    # ================================================================ Measure 3: bucket
    print("\n=== MEASURE 3: bucket (climate tick, witness break_rate_24h -> world_model_strain) ===")
    adds = []
    for t, br, base in bucket:
        if isinstance(br, (int, float)) and isinstance(base, (int, float)):
            adds.append((t, round(0.15 * max(0.0, br - base), 4), br, base))
    print(f"  bucket rides={len(bucket)}  with both values={len(adds)}  climate publish rows={len(clim)}")
    b3_share = 0.0
    if adds:
        av = sorted(x[1] for x in adds)
        n = len(av)
        print(f"  B1 add>0: {pct(sum(1 for v in av if v > 0), n)}  >=0.01: {pct(sum(1 for v in av if v >= 0.01), n)}"
              f"  >=0.05: {pct(sum(1 for v in av if v >= 0.05), n)}")
        print(f"  B1 add median={st.median(av):.4f} p90={av[int(0.9 * (n - 1))]:.4f} max={av[-1]:.4f}; "
              f"break_rate_24h median={st.median(x[2] for x in adds):.3f} "
              f"min={min(x[2] for x in adds):.3f} max={max(x[2] for x in adds):.3f}")
        clim_ts = [c[0] for c in clim]
        xs, ys, yb = [], [], []
        scored = flip = press = 0
        strain_dom = 0
        diss_day = defaultdict(float)
        strain_all = []
        for idx, (t, add, _, _) in enumerate(adds):
            nxt = adds[idx + 1][0] if idx + 1 < len(adds) else t + 300
            end = min(t + 300, nxt)
            i, j = bisect.bisect_left(clim_ts, t), bisect.bisect_left(clim_ts, end)
            if j > i:
                s = st.mean(clim[k][1]["world_model_strain"] for k in range(i, j))
                xs.append(add); ys.append(s); yb.append(s - add)
                strain_all.append(s)
            diss_day[day(t)] += 0.0010 * add * max(0.0, min(300.0, nxt - t))
            if add <= 0:
                continue
            for k in range(i, j):
                dm = {d: v for d, v in clim[k][1].items() if isinstance(v, (int, float))}
                scored += 1
                dom = max(dm, key=dm.get)
                strain_dom += int(dom == "world_model_strain")
                cf = dict(dm)
                cf["world_model_strain"] = max(0.0, dm["world_model_strain"] - add)
                if max(cf, key=cf.get) != dom:
                    flip += 1
                p0 = max(dm.get("completion_tension", 0), dm["world_model_strain"], dm.get("shadow_activation", 0))
                p1 = max(cf.get("completion_tension", 0), cf["world_model_strain"], cf.get("shadow_activation", 0))
                if p0 - p1 >= 0.01:
                    press += 1
        print(f"  B2 rides paired with strain={len(xs)}  strain median={st.median(strain_all) if strain_all else float('nan'):.4f}"
              f"  Spearman(add, strain)={spearman(xs, ys):+.3f}  Spearman(add, strain-add)={spearman(xs, yb):+.3f}")
        both = scored and len({flip, press}) and (flip + press)
        b3_share = (max(flip, press) / scored) if scored else 0.0
        print(f"  B3 ticks scored (add>0)={scored}  strain is the largest dim={pct(strain_dom, scored)}  "
              f"largest dim flips without add={pct(flip, scored)}  pressure drops >=0.01 without add={pct(press, scored)}")
        dd = sorted(diss_day.values())
        if dd:
            print(f"  dissonance contribution of the add per day (scale 1.0): median={st.median(dd):.5f} max={dd[-1]:.5f}")

    # ================================================================ exploratory (NOT pre-registered)
    print("\n=== EXPLORATORY (not pre-registered; no verdict rests on this) ===")
    # The 4+ letter rule drops short topics (sea, cat). Re-score uptake with 3+ letters.
    ex = []
    all_topics = Counter()
    for t, _, mid in cups:
        tp = topic_for(t)
        all_topics[tp] += 1
        tw = [w for w in re.findall(r"[a-z]{3,}", (tp or "").lower()) if w not in STOP]
        if not tw:
            continue
        cs = []
        for k in range(bisect.bisect_left(asm_ts, t - 10800), bisect.bisect_right(asm_ts, t + 10800)):
            ct, cc, cm = asm[k]
            p = bisect.bisect_right(cup_ts, ct) - 1
            if cc or cm != mid or (p >= 0 and ct - cup_ts[p] <= 1800):
                continue
            cs.append((abs(ct - t), ct))
        cs = sorted(cs)[:40]
        ex.append((outcome(t, tw), [outcome(ct, tw) for _, ct in cs]))
    print(f"  cup topics as delivered: {dict(all_topics)}")
    for key, name in (("uptake", "topic taken up, 3+ letter words (thought + next 3)"),
                      ("uptake_self", "topic in the thought itself, 3+ letter words")):
        show(name, matched_stat([(tr.get(key), [c[key] for c in cs if key in c]) for tr, cs in ex], rng))
    if adds and strain_all:
        print(f"  bucket: mean add={st.mean(x[1] for x in adds):.5f}  mean strain={st.mean(strain_all):.4f}  "
              f"add as share of strain={st.mean(x[1] for x in adds) / st.mean(strain_all):.3f}")
    gaps = sorted(b - a for a, b in zip(cup_ts, cup_ts[1:]))
    if cup_ts:
        print(f"  last cup assembly day={day(cup_ts[-1])}  days since (to log end)={(t_end - cup_ts[-1]) / 86400:.1f}")

    # ================================================================ verdict
    print("\n=== VERDICT (pre-registered rule, Part A5) ===")
    alpha = 0.05 / 3
    holds = []
    for key in ("builds", "uptake"):
        s = res.get(key)
        if s and (s["lo"] > 0 or s["hi"] < 0) and s["p"] < alpha:
            holds.append(key)
    if b3_share >= 0.01:
        holds.append("B3")
    hw = [(res[k]["hi"] - res[k]["lo"]) / 2 for k in ("builds", "uptake") if res.get(k)]
    powered = len(sets) >= 30 and len(hw) == 2 and all(h <= 0.15 for h in hw)
    verdict = "HOLDS" if holds else ("FIRES" if powered else "UNDERPOWERED")
    print(f"  matched cup sets={len(sets)}  half-widths={[round(h, 3) for h in hw]}  B3 share={b3_share:.4f}  "
          f"holds-by={holds}  -> {verdict}")


if __name__ == "__main__":
    main()
