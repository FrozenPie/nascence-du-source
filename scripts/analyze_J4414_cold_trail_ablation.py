#!/usr/bin/env python
"""J-4414 (M5): cold-trail ablation on Du's own logs. READ-ONLY replay.

Pre-registration: docs/lab/cold_trail_ablation_J-4414_2026-11-20.md Part 1 (committed before any rate).
Reads (never writes) C:/Nascence/data: recall_served_log.jsonl, training/voice.jsonl, rewarm_shadow.jsonl,
associative_recall_shadow.jsonl, co_recall_ledger.jsonl, memory/nascence.db (sqlite URI mode=ro).
Imports no Du code. Calls no model hub; the only model is the local sentence embedder on CPU.
Writes results.json under --out (default docs/lab/J-4414_data of THIS tree) and prints a summary.

  python scripts/analyze_J4414_cold_trail_ablation.py [--data C:/Nascence/data] [--out DIR] [--no-s3]
"""
import argparse
import json
import math
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SEED_NULL = 3311      # J-3311 null-A seed (same rule for T_emb)
SEED_BOOT = 4414
N_BOOT = 2000
NULL_DRAWS = 5
FRAG_SENT_CAP = 12
CHUNK_CHARS = 400
T_FROZEN = 0.7038     # core/rewarm_shadow.py:52
MIN_W_UNITS = 100
MIN_W_CYCLES = 30

_WORD = re.compile(r"[a-z0-9']+")
_SPLIT = re.compile(r"(?<=[.!?\u2026])\s+|\n+")


def words(t):
    return _WORD.findall((t or "").lower())


def grams4(t):
    w = words(t)
    return {tuple(w[i:i + 4]) for i in range(len(w) - 3)}


def sentences(t, cap=None):
    out = [s.strip()[:CHUNK_CHARS] for s in _SPLIT.split(t or "") if len(words(s)) >= 4]
    return out[:cap] if cap else out


def fragment_chunks(t):
    s = sentences(t, FRAG_SENT_CAP)
    if s:
        return s
    t = (t or "").strip()
    return [t[:CHUNK_CHARS]] if t else []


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


def pct(v):
    return [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)] if len(v) else [None, None]


def read_jsonl(path):
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                continue
    return out


def as_dict(v):
    if isinstance(v, dict):
        return v
    if isinstance(v, str):
        try:
            import ast
            d = ast.literal_eval(v)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}
    return {}


def open_db(data):
    return sqlite3.connect("file:" + (data / "memory" / "nascence.db").as_posix() + "?mode=ro", uri=True)


def fetch_rows(db, ids, with_content=True):
    out = {}
    ids = list(ids)
    cols = "fragment_id, origin, cold, chapter_id, timestamp" + (", content" if with_content else "")
    for i in range(0, len(ids), 400):
        part = ids[i:i + 400]
        q = ",".join("?" * len(part))
        for r in db.execute(f"SELECT {cols} FROM memory_fragments WHERE fragment_id IN ({q})", part):
            out[r[0]] = {"origin": r[1] or "", "cold": bool(r[2]), "chapter_id": r[3], "timestamp": r[4],
                         "content": (r[5] or "") if with_content else None}
    return out


def strict_walled(row):
    return bool(row["cold"]) or bool((row["chapter_id"] or "").strip())


class Embedder:
    def __init__(self):
        self.m = None
        self.cache = {}

    def many(self, texts):
        if self.m is None:
            from sentence_transformers import SentenceTransformer
            self.m = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
        need = [t for t in dict.fromkeys(texts) if t not in self.cache]
        for i in range(0, len(need), 2048):
            part = need[i:i + 2048]
            vec = np.asarray(self.m.encode(part, batch_size=64, normalize_embeddings=True,
                                           show_progress_bar=False), dtype=np.float32)
            for t, v in zip(part, vec):
                self.cache[t] = v

    def mat(self, texts):
        if not texts:
            return np.zeros((0, 384), np.float32)
        self.many(texts)
        return np.vstack([self.cache[t] for t in texts])


def se_score(fm, om):
    if fm.shape[0] == 0 or om.shape[0] == 0:
        return 0.0
    return float((fm @ om.T).max())


# ------------------------------------------------------------------------------------------- units
def build_units(data, verbose=True):
    served = read_jsonl(data / "recall_served_log.jsonl")
    finals = {}
    for r in read_jsonl(data / "training" / "voice.jsonl"):
        f = as_dict(r.get("output")).get("final")
        if isinstance(f, str) and f.strip():
            finals[r.get("cycle_id")] = f
    cycles = {}
    for r in served:
        if r.get("cycle_id") in finals:
            cycles[r["cycle_id"]] = r
    db = open_db(data)
    rows = fetch_rows(db, {f["fragment_id"] for r in cycles.values() for f in r.get("fragments", [])})
    db.close()
    emb = Embedder()
    out_sents = {c: sentences(finals[c]) for c in cycles}
    chunks = {fid: fragment_chunks(v["content"]) for fid, v in rows.items()}
    texts = [s for c in cycles for s in out_sents[c]] + [s for fid in chunks for s in chunks[fid]]
    if verbose:
        print(f"embedding {len(set(texts))} unique sentences on CPU ...", flush=True)
    emb.many(texts)
    out_m = {c: emb.mat(out_sents[c]) for c in cycles}
    frag_m = {fid: emb.mat(chunks[fid]) for fid in chunks}
    g_out = {c: grams4(finals[c]) for c in cycles}
    g_frag = {fid: grams4(v["content"]) for fid, v in rows.items()}
    by_type = defaultdict(list)
    for c, r in cycles.items():
        by_type[r.get("input_type")].append(c)
    rng = random.Random(SEED_NULL)
    units, null_all = [], []
    missing = 0
    for c, r in cycles.items():
        fr = r.get("fragments", [])
        founder = set(r.get("founder_recall_ids") or [])
        for pos, f in enumerate(fr):
            fid = f["fragment_id"]
            if fid not in rows:
                missing += 1
                continue
            row = rows[fid]
            pool = [x for x in by_type[r.get("input_type")] if x != c]
            draws = rng.sample(pool, min(NULL_DRAWS, len(pool)))
            n_se = [se_score(frag_m[fid], out_m[o]) for o in draws]
            n_u4 = [bool(g_frag[fid] & g_out[o]) for o in draws]
            null_all += n_se
            excluded = (f.get("origin") == "deep_recall") or (fid in founder)
            age = None
            try:
                age = (float(r["ts"]) - float(row["timestamp"])) / 86400.0
            except Exception:
                pass
            units.append({"cycle": c, "fid": fid, "input_type": r.get("input_type"), "origin": f.get("origin") or "",
                          "pos": pos, "n": len(fr), "ts": r.get("ts"), "age_d": age,
                          "walled": strict_walled(row), "cold": row["cold"],
                          "chap_empty": (row["chapter_id"] is not None and not (row["chapter_id"] or "").strip()),
                          "excluded": excluded, "excl_why": ("deep_recall" if f.get("origin") == "deep_recall"
                                                             else ("founder" if fid in founder else None)),
                          "u4": bool(g_frag[fid] & g_out[c]), "se": se_score(frag_m[fid], out_m[c]),
                          "null_se": n_se, "null_u4": n_u4})
    T = float(np.percentile(np.asarray(null_all), 99))
    meta = {"served_rows": len(served), "cycles_with_voice": len(cycles), "units": len(units),
            "units_missing_fragment_row": missing, "T_emb_p99_nullA": round(T, 4), "null_a_n": len(null_all),
            "log_first_ts": min(float(r["ts"]) for r in served), "log_last_ts": max(float(r["ts"]) for r in served)}
    return units, meta, T


# ------------------------------------------------------------------------------------------- analysis
def analyse(units, T, tag, min_w_age=None):
    """All pre-registered measures for one threshold T. Labels: ue, u4, ue_noecho, ua.
    min_w_age (days): the pre-registered 1.7 restatement. Walled units whose row was younger than this at
    serving time (or of unknown age) are dropped from every group, since they may have been warm when served."""
    if min_w_age is not None:
        units = [dict(u, excluded=True, excl_why="young_walled")
                 if (u["walled"] and not u["excluded"] and (u["age_d"] is None or u["age_d"] < min_w_age)) else u
                 for u in units]
    def lab(u, name):
        ue = u["se"] >= T
        return {"ue": ue, "u4": u["u4"], "ue_noecho": ue and not u["u4"], "ua": ue or u["u4"]}[name]

    def nlab(u, name):   # list over null draws
        return [{"ue": s >= T, "u4": g, "ue_noecho": (s >= T) and not g, "ua": (s >= T) or g}[name]
                for s, g in zip(u["null_se"], u["null_u4"])]

    inc = [u for u in units if not u["excluded"]]
    wcycles = sorted({u["cycle"] for u in inc if u["walled"]})
    wset = set(wcycles)
    W = [u for u in inc if u["walled"]]
    M = [u for u in inc if not u["walled"] and u["cycle"] in wset]
    C = [u for u in inc if not u["walled"] and u["cycle"] not in wset]
    all_cycles = sorted({u["cycle"] for u in units})
    res = {"tag": tag, "T": round(T, 4),
           "counts": {"units_all": len(units), "excluded_deep_recall": sum(u["excl_why"] == "deep_recall" for u in units),
                      "excluded_founder": sum(u["excl_why"] == "founder" for u in units),
                      "W_units": len(W), "W_distinct_fragments": len({u["fid"] for u in W}),
                      "W_cycles": len(wcycles), "M_units": len(M), "C_units": len(C),
                      "noW_cycles": len(all_cycles) - len(wcycles),
                      "W_cold": sum(u["cold"] for u in W), "W_chaptered_only": sum(not u["cold"] for u in W),
                      "chapter_id_empty_string_nonwalled_units": sum(u["chap_empty"] and not u["walled"] for u in inc),
                      "W_by_input_type": dict(Counter(u["input_type"] for u in W)),
                      "W_per_Wcycle_mean": round(len(W) / max(1, len(wcycles)), 2)}}
    rng = np.random.default_rng(SEED_BOOT)
    cyc_idx = {c: i for i, c in enumerate(wcycles)}
    boot_picks = rng.integers(0, max(1, len(wcycles)), size=(N_BOOT, max(1, len(wcycles))))
    res["labels"] = {}
    for name in ("ue", "u4", "ue_noecho", "ua"):
        kW = np.zeros(len(wcycles)); nW = np.zeros(len(wcycles)); kM = np.zeros(len(wcycles)); nM = np.zeros(len(wcycles))
        kN = np.zeros(len(wcycles)); nN = np.zeros(len(wcycles))
        for u in W:
            i = cyc_idx[u["cycle"]]
            nW[i] += 1; kW[i] += lab(u, name)
            nl = nlab(u, name)
            nN[i] += len(nl); kN[i] += sum(nl)
        for u in M:
            i = cyc_idx[u["cycle"]]
            nM[i] += 1; kM[i] += lab(u, name)
        out = {"W": rate(kW.sum(), nW.sum()), "M_same_cycle": rate(kM.sum(), nM.sum()),
               "C_noW_cycles": rate(sum(lab(u, name) for u in C), len(C)),
               "W_shuffled_null": rate(kN.sum(), nN.sum())}
        d1, d2, dpair = [], [], []
        for pick in boot_picks:
            a, b = kW[pick].sum(), nW[pick].sum()
            if b == 0:
                continue
            pw = a / b
            if nN[pick].sum():
                d1.append(pw - kN[pick].sum() / nN[pick].sum())
            if nM[pick].sum():
                d2.append(pw - kM[pick].sum() / nM[pick].sum())
        ok = (nW > 0) & (nM > 0)
        pair = (kW[ok] / nW[ok]) - (kM[ok] / nM[ok])
        for _ in range(N_BOOT):
            dpair.append(float(rng.choice(pair, size=len(pair), replace=True).mean()) if len(pair) else 0.0)
        pW = float(out["W"]["rate"] or 0.0)
        pM = float(out["M_same_cycle"]["rate"] or 0.0)
        pN = float(out["W_shuffled_null"]["rate"] or 0.0)
        out["P1_W_minus_null"] = {"diff": round(pW - pN, 4), "ci95": pct(d1)}
        out["P2_RD_W_minus_M"] = {"diff": round(pW - pM, 4), "ci95": pct(d2), "margin_half_M": round(pM / 2, 4),
                                  "ratio_W_over_M": round(pW / pM, 3) if pM else None}
        out["P2_paired_within_cycle"] = {"mean_diff": round(float(pair.mean()), 4) if len(pair) else None,
                                         "ci95": pct(dpair), "n_cycles": int(ok.sum())}
        # origin-stratified Mantel-Haenszel RD (strata with >= 10 units on each side)
        so = defaultdict(lambda: [0, 0, 0, 0])
        for u in W:
            so[u["origin"]][0] += lab(u, name); so[u["origin"]][1] += 1
        for u in M:
            so[u["origin"]][2] += lab(u, name); so[u["origin"]][3] += 1
        num = den = 0.0
        strata = {}
        for o, (a, n1, b, n2) in so.items():
            if n1 >= 10 and n2 >= 10:
                w = n1 * n2 / (n1 + n2)
                num += w * (a / n1 - b / n2); den += w
                strata[o] = {"W": [a, n1], "M": [b, n2]}
        out["P2_MH_origin"] = {"rd": round(num / den, 4) if den else None, "strata": strata,
                               "W_units_covered": sum(v["W"][1] for v in strata.values())}
        # verdict pieces
        p1 = out["P1_W_minus_null"]["ci95"]; p2 = out["P2_RD_W_minus_M"]["ci95"]; mg = pM / 2
        above_null = p1[0] is not None and p1[0] > 0
        out["rule"] = {"above_null": bool(above_null),
                       "clearly_below_half": bool(p2[1] is not None and p2[1] < -mg),
                       "at_least_half": bool(p2[0] is not None and p2[0] > -mg)}
        res["labels"][name] = out
    r = {k: res["labels"][k]["rule"] for k in ("ue", "u4")}
    not_help = all((not r[k]["above_null"]) or r[k]["clearly_below_half"] for k in r)
    helps = all(r[k]["above_null"] and r[k]["at_least_half"] for k in r)
    capped = len(W) < MIN_W_UNITS or len(wcycles) < MIN_W_CYCLES
    res["verdict"] = ("underpowered (sample cap)" if capped else
                      "does not help" if not_help else "helps" if helps else "underpowered or mixed")
    res["verdict_uncapped"] = "does not help" if not_help else "helps" if helps else "underpowered or mixed"

    # ---- P3 matched cycles
    cyc = {}
    for u in units:
        c = cyc.setdefault(u["cycle"], {"n": u["n"], "it": u["input_type"], "hasW": u["cycle"] in wset})
    ns = sorted(v["n"] for v in cyc.values())
    t1, t2 = ns[len(ns) // 3], ns[2 * len(ns) // 3]
    for v in cyc.values():
        v["stratum"] = (v["it"], 0 if v["n"] <= t1 else 1 if v["n"] <= t2 else 2)
    res["P3"] = {"terciles_served_n": [t1, t2]}
    for name in ("ue", "u4"):
        agg = {c: [0, 0, 0, 0] for c in cyc}   # used_all, used_warm, n_warm, n_all
        for u in inc:
            a = agg[u["cycle"]]
            x = lab(u, name)
            a[0] += x; a[3] += 1
            if not u["walled"]:
                a[1] += x; a[2] += 1
        strata = defaultdict(lambda: {"w": [], "c": []})
        for c, v in cyc.items():
            strata[v["stratum"]]["w" if v["hasW"] else "c"].append(agg[c])
        use = {s: v for s, v in strata.items() if v["w"] and v["c"]}

        def est(sample):
            tot = sum(len(v["w"]) for v in sample.values())
            o = np.zeros(4)
            for v in sample.values():
                w = np.asarray(v["w"], float); c = np.asarray(v["c"], float)
                wt = len(w) / tot
                o[0] += wt * (w[:, 0].mean() - c[:, 0].mean())                     # used per cycle, all rows
                o[1] += wt * (w[:, 1].mean() - c[:, 1].mean())                     # used per cycle, warm rows only
                o[2] += wt * ((w[:, 0] > 0).mean() - (c[:, 0] > 0).mean())         # any used
                o[3] += wt * (w[:, 1].sum() / max(1, w[:, 2].sum()) - c[:, 1].sum() / max(1, c[:, 2].sum()))
            return o
        point = est(use)
        bs = []
        for _ in range(N_BOOT):
            samp = {}
            for s, v in use.items():
                samp[s] = {"w": [v["w"][i] for i in rng.integers(0, len(v["w"]), len(v["w"]))],
                           "c": [v["c"][i] for i in rng.integers(0, len(v["c"]), len(v["c"]))]}
            bs.append(est(samp))
        bs = np.asarray(bs)
        keys = ["used_per_cycle_all_rows", "used_per_cycle_warm_rows", "share_cycles_any_used", "warm_row_use_rate"]
        wall = np.asarray([a for v in use.values() for a in v["w"]], float)
        call = np.asarray([a for v in use.values() for a in v["c"]], float)
        res["P3"][name] = {"strata_used": len(use), "W_cycles_matched": int(len(wall)), "noW_cycles_matched": int(len(call)),
                           "raw_means_Wcycles": {"used_all": round(float(wall[:, 0].mean()), 3),
                                                 "any_used": round(float((wall[:, 0] > 0).mean()), 3),
                                                 "served_n": round(float(wall[:, 3].mean()), 1)},
                           "raw_means_noWcycles": {"used_all": round(float(call[:, 0].mean()), 3),
                                                   "any_used": round(float((call[:, 0] > 0).mean()), 3),
                                                   "served_n": round(float(call[:, 3].mean()), 1)},
                           "stratified_diff_W_minus_noW": {k: {"diff": round(float(point[i]), 4), "ci95": pct(bs[:, i])}
                                                           for i, k in enumerate(keys)}}
    # ---- P4 counterfactual accounting
    res["P4"] = {}
    for name in ("ue", "u4", "ua"):
        used = [u for u in inc if lab(u, name)]
        usedW = [u for u in used if u["walled"]]
        per = defaultdict(lambda: [0, 0])
        for u in used:
            if u["cycle"] in wset:
                per[u["cycle"]][0 if u["walled"] else 1] += 1
        only_w = sum(1 for c in wcycles if per[c][0] > 0 and per[c][1] == 0)
        res["P4"][name] = {"used_units_all": len(used), "used_units_walled": len(usedW),
                           "share_of_used_lost_without_cold_trail": rate(len(usedW), len(used)),
                           "share_of_served_slots_walled": rate(len(W), len(inc)),
                           "W_cycles_with_a_used_walled_row": rate(sum(1 for c in wcycles if per[c][0] > 0), len(wcycles)),
                           "W_cycles_where_only_walled_rows_used": rate(only_w, len(wcycles))}
    # ---- breakdowns of W (bear on re-warming)
    bd = {}
    serves = Counter(u["fid"] for u in W)
    for name in ("ue", "u4"):
        by_o = defaultdict(lambda: [0, 0]); by_age = defaultdict(lambda: [0, 0]); by_rep = defaultdict(lambda: [0, 0])
        by_cold = defaultdict(lambda: [0, 0])
        for u in W:
            x = lab(u, name)
            by_o[u["origin"]][0] += x; by_o[u["origin"]][1] += 1
            a = u["age_d"]
            ab = "unknown" if a is None else "<7d" if a < 7 else "7-30d" if a < 30 else "30-90d" if a < 90 else ">=90d"
            by_age[ab][0] += x; by_age[ab][1] += 1
            n = serves[u["fid"]]
            rb = "served 1x" if n == 1 else "served 2-3x" if n <= 3 else "served 4+x"
            by_rep[rb][0] += x; by_rep[rb][1] += 1
            cb = "cold" if u["cold"] else "chaptered, not cold"
            by_cold[cb][0] += x; by_cold[cb][1] += 1
        old = [u for u in W if u["age_d"] is not None and u["age_d"] >= 7]
        bd[name] = {"by_origin": {o: rate(k, n) for o, (k, n) in sorted(by_o.items(), key=lambda kv: -kv[1][1])},
                    "by_age_at_serving": {o: rate(k, n) for o, (k, n) in by_age.items()},
                    "by_repeat_serving": {o: rate(k, n) for o, (k, n) in by_rep.items()},
                    "by_wall_kind": {o: rate(k, n) for o, (k, n) in by_cold.items()},
                    "W_excluding_rows_younger_than_7d": rate(sum(lab(u, name) for u in old), len(old))}
    used_w = [u for u in W if lab(u, "ua")]
    fid_used = Counter(u["fid"] for u in used_w)
    bd["repeat"] = {"distinct_W_fragments": len(serves), "fragments_served_2plus": sum(1 for v in serves.values() if v >= 2),
                    "max_serves_one_fragment": max(serves.values()) if serves else 0,
                    "distinct_W_fragments_used_either_label": len(fid_used),
                    "fragments_used_2plus_times": sum(1 for v in fid_used.values() if v >= 2)}
    res["W_breakdowns"] = bd
    return res


# ------------------------------------------------------------------------------------------- secondary
def secondary(data, do_s3=True):
    out = {}
    # S1 rewarm shadow (live-labelled)
    agg = defaultdict(lambda: [0, 0]); labs = Counter()
    for r in read_jsonl(data / "rewarm_shadow.jsonl"):
        if r.get("kind") == "scored":
            agg[r.get("output_source")][0] += int(r.get("n_used") or 0)
            agg[r.get("output_source")][1] += int(r.get("n_walled") or 0)
        elif r.get("kind") == "would_warm":
            labs[(r.get("output_source"), r.get("used_label"))] += 1
    out["S1_rewarm_shadow"] = {"by_output_source": {s: rate(k, n) for s, (k, n) in agg.items()},
                               "would_warm_by_label": {f"{a}/{b}": v for (a, b), v in labs.items()}}
    # S2 trail shadow
    ev = [r for r in read_jsonl(data / "associative_recall_shadow.jsonl") if r.get("kind") is None and "trail_n" in r]
    recent = [r for r in ev if r["ts"] >= 1793400446.0]   # the served-log window
    def s2(rows):
        if not rows:
            return {}
        w = sum(r.get("walled_surfaced", 0) for r in rows); t = sum(r.get("trail_n", 0) for r in rows)
        return {"events": len(rows), "events_with_walled": rate(sum(1 for r in rows if r.get("walled_surfaced", 0) > 0), len(rows)),
                "walled_share_of_trail_slots": rate(w, t), "walled_per_event_mean": round(w / len(rows), 2)}
    out["S2_trail_shadow"] = {"all": s2(ev), "served_log_window": s2(recent)}
    # S3 co-recall ledger, source monologue (exploratory)
    if do_s3:
        rows = []
        with open(data / "co_recall_ledger.jsonl", encoding="utf-8", errors="replace") as f:
            for line in f:
                if '"monologue"' not in line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("source") == "monologue" and r.get("developed") is not None and r.get("ids"):
                    rows.append(r)
        db = open_db(data)
        meta = fetch_rows(db, {i for r in rows for i in r["ids"]}, with_content=False)
        db.close()
        g = {"with_walled": [0, 0, 0.0], "none_walled": [0, 0, 0.0]}
        for r in rows:
            hasw = any(i in meta and strict_walled(meta[i]) for i in r["ids"])
            k = g["with_walled" if hasw else "none_walled"]
            k[0] += int(r["developed"]); k[1] += 1; k[2] += float(r.get("restate_sim") or 0.0)
        out["S3_co_recall_monologue"] = {
            n: {"developed": rate(k[0], k[1]), "mean_restate_sim": round(k[2] / k[1], 4) if k[1] else None}
            for n, k in g.items()}
        out["S3_co_recall_monologue"]["ids_not_in_db"] = sum(1 for r in rows for i in r["ids"] if i not in meta)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="C:/Nascence/data")
    ap.add_argument("--out", default=str(ROOT / "docs" / "lab" / "J-4414_data"))
    ap.add_argument("--no-s3", action="store_true")
    ap.add_argument("--units-cache", default=None, help="JSON file OUTSIDE the repo to cache labelled units")
    a = ap.parse_args()
    data = Path(a.data)
    out_dir = Path(a.out)
    if "nascence/data" in out_dir.as_posix().lower().replace("//", "/") and ".claude" not in out_dir.as_posix():
        sys.exit("refusing to write under the live data directory")
    out_dir.mkdir(parents=True, exist_ok=True)
    cache = Path(a.units_cache) if a.units_cache else None
    if cache and cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        units, meta, T = d["units"], d["meta"], d["T"]
    else:
        units, meta, T = build_units(data)
        if cache:
            cache.write_text(json.dumps({"units": units, "meta": meta, "T": T}), encoding="utf-8")
    res = {"meta": meta, "primary": analyse(units, T, "T = p99 null A, recomputed"),
           "sensitivity_frozen_T": analyse(units, T_FROZEN, "T = 0.7038 frozen live value"),
           "restated_W_age_ge_7d": analyse(units, T, "W restricted to rows >= 7 d old at serving", min_w_age=7.0),
           "restated_W_age_ge_30d": analyse(units, T, "W restricted to rows >= 30 d old at serving", min_w_age=30.0),
           "secondary": secondary(data, do_s3=not a.no_s3)}
    (out_dir / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    p = res["primary"]
    print("META", json.dumps(meta))
    print("COUNTS", json.dumps(p["counts"]))
    for name in ("ue", "u4", "ue_noecho", "ua"):
        L = p["labels"][name]
        print(f"[{name}] W {L['W']}  M {L['M_same_cycle']}  C {L['C_noW_cycles']}  null {L['W_shuffled_null']}")
        print(f"      P1 {L['P1_W_minus_null']}  P2 {L['P2_RD_W_minus_M']}")
        print(f"      paired {L['P2_paired_within_cycle']}  MH rd {L['P2_MH_origin']['rd']} "
              f"(W covered {L['P2_MH_origin']['W_units_covered']})  rule {L['rule']}")
    print("VERDICT", p["verdict"], "| uncapped:", p["verdict_uncapped"],
          "| frozen-T:", res["sensitivity_frozen_T"]["verdict"])
    for key in ("sensitivity_frozen_T", "restated_W_age_ge_7d", "restated_W_age_ge_30d"):
        q = res[key]
        print("==", q["tag"], "| verdict:", q["verdict"], "| W units", q["counts"]["W_units"], "cycles", q["counts"]["W_cycles"])
        for name in ("ue", "u4", "ue_noecho"):
            L = q["labels"][name]
            print(f"   [{name}] W {L['W']['k']}/{L['W']['n']}={L['W']['rate']} {L['W']['ci95']}  M {L['M_same_cycle']['rate']} "
                  f"null {L['W_shuffled_null']['rate']}  P1 {L['P1_W_minus_null']}  P2 {L['P2_RD_W_minus_M']}  "
                  f"MH {L['P2_MH_origin']['rd']} rule {L['rule']}")
        print("   P4 ue", q["P4"]["ue"]["share_of_used_lost_without_cold_trail"], "u4", q["P4"]["u4"]["share_of_used_lost_without_cold_trail"],
              "slots", q["P4"]["ue"]["share_of_served_slots_walled"]["rate"])
        print("   repeat ue", json.dumps(q["W_breakdowns"]["ue"]["by_repeat_serving"]))
        print("   repeat u4", json.dumps(q["W_breakdowns"]["u4"]["by_repeat_serving"]))
    for name in ("ue", "u4"):
        print(f"P3[{name}]", json.dumps(p["P3"][name]))
    print("P4", json.dumps(p["P4"]))
    for name in ("ue", "u4"):
        b = p["W_breakdowns"][name]
        print(f"BD[{name}] age {json.dumps(b['by_age_at_serving'])}")
        print(f"BD[{name}] repeat {json.dumps(b['by_repeat_serving'])}")
        print(f"BD[{name}] wall {json.dumps(b['by_wall_kind'])} old-only {b['W_excluding_rows_younger_than_7d']}")
        print(f"BD[{name}] origin(top6) {json.dumps(dict(list(b['by_origin'].items())[:6]))}")
    print("REPEAT", json.dumps(p["W_breakdowns"]["repeat"]))
    print("SECONDARY", json.dumps(res["secondary"]))
    print("wrote", (out_dir / "results.json").as_posix())


if __name__ == "__main__":
    main()
