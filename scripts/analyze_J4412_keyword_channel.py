#!/usr/bin/env python
"""J-4412 Part A: offline replay of a keyword (BM25) channel beside vector retrieval.

READ-ONLY on live data (recall_served_log labels from docs/lab/J-3311_data/labels.jsonl, data/training/voice.jsonl,
data/training/perception.jsonl, data/memory/nascence.db opened mode=ro). Writes only docs/lab/J-4412_data/results.json
in THIS tree. Measure, null and decision rule are fixed in docs/lab/keyword_channel_J-4412_2026-11-20.md, committed
before this script was run on the data. No model hub calls: the only model is the local sentence embedder on CPU.

Env: J3311_DATA (default C:\\Nascence\\data) points the loaders at another data dir.
"""
import json
import random
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_J3311_used_label as j  # noqa: E402  (text helpers, Embedder, auc, wilson: the J-3311 definitions)
from core.memory.keyword_shadow import KeywordIndex  # noqa: E402

OUT = ROOT / "docs" / "lab" / "J-4412_data"
LABELS = ROOT / "docs" / "lab" / "J-3311_data" / "labels.jsonl"
META = ROOT / "docs" / "lab" / "J-3311_data" / "labels_meta.json"
SEED = 4412
K = 8
N_BOOT = 2000
T_ALT = 0.7038          # F-4273's first-run threshold, sensitivity only
POOL_WHERE = ("FROM memory_fragments WHERE cold = 0 AND temp != 'hidden' AND origin != 'system_note' "
              "AND layer != 'dormant' AND (chapter_id IS NULL OR chapter_id = '')")


def boot_rate(per_cycle, rng):
    """per_cycle: list of (k, n). Returns (rate, lo, hi) with a cycle bootstrap."""
    a = np.asarray(per_cycle, float)
    tot = a.sum(axis=0)
    rate = tot[0] / tot[1] if tot[1] else float("nan")
    idx = rng.integers(0, len(a), size=(N_BOOT, len(a)))
    s = a[idx].sum(axis=1)
    v = s[:, 0] / np.maximum(s[:, 1], 1)
    return round(float(rate), 4), round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)


def boot_diff(pc_a, pc_b, rng):
    a = np.asarray(pc_a, float)
    b = np.asarray(pc_b, float)
    d = a[:, 0].sum() / a[:, 1].sum() - b[:, 0].sum() / b[:, 1].sum()
    idx = rng.integers(0, len(a), size=(N_BOOT, len(a)))
    sa = a[idx].sum(axis=1)
    sb = b[idx].sum(axis=1)
    v = sa[:, 0] / np.maximum(sa[:, 1], 1) - sb[:, 0] / np.maximum(sb[:, 1], 1)
    return round(float(d), 4), round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)


def within_rank(scores, clusters):
    """Percentile rank of each score inside its own cycle (ties averaged)."""
    from scipy.stats import rankdata
    s = np.asarray(scores, float)
    cl = np.asarray(clusters)
    out = np.zeros(len(s))
    for c in np.unique(cl):
        m = cl == c
        out[m] = rankdata(s[m]) / m.sum()
    return out


def main():
    t_start = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    units = j.read_jsonl(LABELS)
    T = json.loads(META.read_text(encoding="utf-8"))["T_emb_p99_nullA"]
    finals = j.load_voice_finals()
    perc = j.load_perception()
    cyc_ts, cyc_served = {}, {}
    for u in units:
        cyc_ts[u["cycle_id"]] = float(u["ts"])
        cyc_served.setdefault(u["cycle_id"], []).append(u)
    queries = {}
    for cid in cyc_ts:
        p = perc.get(cid) or {}
        q = f"{p.get('raw_input', '')} {p.get('summary', '')}".strip()
        if q and cid in finals:
            queries[cid] = q
    cids = sorted(queries, key=lambda c: cyc_ts[c])
    print(f"cycles with labels {len(cyc_ts)}, with query+final {len(cids)}", flush=True)

    # ---- pool (eligible now) + every served row, one short read
    p = (j.DATA / "memory" / "nascence.db").as_posix()
    db = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    rows = db.execute("SELECT fragment_id, content, origin, layer, timestamp, embedding " + POOL_WHERE).fetchall()
    served_ids = {u["fragment_id"] for u in units}
    pool_ids = {r[0] for r in rows}
    extra = []
    miss = list(served_ids - pool_ids)
    for i in range(0, len(miss), 400):
        part = miss[i:i + 400]
        extra += db.execute("SELECT fragment_id, content, origin, layer, timestamp, embedding FROM memory_fragments "
                            f"WHERE fragment_id IN ({','.join('?' * len(part))})", part).fetchall()
    db.close()
    print(f"pool rows {len(rows)}, served ids {len(served_ids)}, served now outside the pool {len(miss)} "
          f"(found {len(extra)})", flush=True)

    index = KeywordIndex()
    content, ts_list, emb_list, origin = {}, [], [], {}
    for fid, c, o, _l, ts, e in rows + extra:
        index.add(fid, c or "")
        content[fid] = c or ""
        origin[fid] = o
        ts_list.append(float(ts or 0.0))
        v = np.frombuffer(e, dtype=np.float32) if e is not None and len(e) == 1536 else np.zeros(384, np.float32)
        emb_list.append(v)
    for fid, *_ in extra:
        index.set_active(fid, False)           # not in today's pool: never a candidate, only scored when served
    n_docs = len(index)
    ts_arr = np.asarray(ts_list)
    E = np.vstack(emb_list)
    E /= np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-9)
    in_pool = np.zeros(n_docs, bool)
    in_pool[:len(rows)] = True
    print(f"indexed {n_docs} docs, vocab {len(index.post_d)}, postings "
          f"{sum(len(a) for a in index.post_d.values())}, {time.time() - t_start:.0f}s", flush=True)

    emb = j.Embedder()
    qvecs = emb.mat([queries[c] for c in cids])
    rng = random.Random(SEED)
    arms = {"kw": {}, "vec": {}, "rand": {}}
    served_bm25 = {}
    overlap_kw_served, overlap_kw_vec, score_ms = [], [], []
    for n, cid in enumerate(cids):
        q = queries[cid]
        sv = [u["fragment_id"] for u in cyc_served[cid]]
        svset = set(sv)
        mask = in_pool & (ts_arr < cyc_ts[cid])
        t0 = time.perf_counter()
        sc, _ = index.scores(q)
        score_ms.append((time.perf_counter() - t0) * 1000.0)
        for fid in sv:
            served_bm25[(cid, fid)] = float(sc[index.idx[fid]]) if fid in index.idx else 0.0
        sv_idx = np.asarray([index.idx[f] for f in sv if f in index.idx], dtype=np.int64)
        # keyword top-K before exclusion (overlap with what was served), then the added rows
        cand = mask & (sc > 0)
        order = np.flatnonzero(cand)
        order = order[np.lexsort((order, -sc[order]))]
        topk_any = [index.ids[i] for i in order[:K].tolist()]
        overlap_kw_served.append(sum(1 for f in topk_any if f in svset))
        kw = [index.ids[i] for i in order.tolist()[:K + len(sv)] if index.ids[i] not in svset][:K]
        # vector runner-ups: best raw cosine among unserved pool rows
        m2 = mask.copy()
        m2[sv_idx] = False
        cos = E @ qvecs[n]
        cos[~m2] = -2.0
        vi = np.argpartition(-cos, K)[:K]
        vec = [index.ids[i] for i in vi[np.argsort(-cos[vi])].tolist() if cos[i] > -2.0]
        elig = np.flatnonzero(m2)
        rnd = [index.ids[i] for i in rng.sample(elig.tolist(), min(K, len(elig)))]
        arms["kw"][cid], arms["vec"][cid], arms["rand"][cid] = kw, vec, rnd
        overlap_kw_vec.append(len(set(kw) & set(vec)))
    print(f"selected rows per arm: kw {sum(map(len, arms['kw'].values()))}, vec "
          f"{sum(map(len, arms['vec'].values()))}, rand {sum(map(len, arms['rand'].values()))}; "
          f"median BM25 score time {np.median(score_ms):.1f} ms", flush=True)

    # ---- labels for the never-served rows (same definitions as J-3311)
    out_sents = {c: j.sentences(finals[c]) for c in cids}
    need = {f for a in arms.values() for fs in a.values() for f in fs}
    chunks = {f: j.fragment_chunks(content[f]) for f in need}
    texts = [s for c in cids for s in out_sents[c]] + [s for f in need for s in chunks[f]]
    print(f"embedding {len(set(texts))} unique sentences on CPU ...", flush=True)
    emb.many(texts)
    out_mats = {c: emb.mat(out_sents[c]) for c in cids}
    g_out = {c: j.grams4(finals[c]) for c in cids}
    frag_mats = {f: emb.mat(chunks[f]) for f in need}
    g_frag = {f: j.grams4(content[f]) for f in need}

    brng = np.random.default_rng(SEED)
    res = {"meta": {"n_cycles": len(cids), "pool_rows": len(rows), "served_ids": len(served_ids),
                    "served_ids_outside_pool_now": len(miss), "T": T, "T_alt": T_ALT, "k": K, "seed": SEED,
                    "vocab": len(index.post_d), "median_score_ms": round(float(np.median(score_ms)), 2),
                    "p95_score_ms": round(float(np.percentile(score_ms, 95)), 2)}}

    def per_cycle(label_fn, sel):
        return [(sum(1 for f in sel[c] if label_fn(c, f)), len(sel[c])) for c in cids]

    lab = {
        "u4": lambda c, f: bool(g_frag[f] & g_out[c]),
        "ue": lambda c, f: j.se_score(frag_mats[f], out_mats[c]) >= T,
        "ue_noecho": lambda c, f: (j.se_score(frag_mats[f], out_mats[c]) >= T) and not (g_frag[f] & g_out[c]),
        "ue_alt": lambda c, f: j.se_score(frag_mats[f], out_mats[c]) >= T_ALT,
    }
    served_lab = {
        "u4": lambda u: bool(u["u4"]), "ue": lambda u: bool(u["ue"]),
        "ue_noecho": lambda u: bool(u["ue"]) and not u["u4"], "ue_alt": lambda u: u["se"] >= T_ALT,
    }
    res["h2"] = {}
    for name, fn in lab.items():
        pc = {a: per_cycle(fn, arms[a]) for a in arms}
        pc["served"] = [(sum(1 for u in cyc_served[c] if served_lab[name](u)), len(cyc_served[c])) for c in cids]
        res["h2"][name] = {
            "rate": {a: boot_rate(pc[a], brng) for a in pc},
            "kw_minus_vec": boot_diff(pc["kw"], pc["vec"], brng),
            "kw_minus_rand": boot_diff(pc["kw"], pc["rand"], brng),
            "kw_minus_served": boot_diff(pc["kw"], pc["served"], brng),
            "vec_minus_served": boot_diff(pc["vec"], pc["served"], brng),
        }

    # ---- H1: among rows that WERE served, does BM25 predict the use labels?
    su = [u for u in units if u["cycle_id"] in queries]
    bm = [served_bm25[(u["cycle_id"], u["fragment_id"])] for u in su]
    rel = [float(u.get("relevance") or 0.0) for u in su]
    cl = [u["cycle_id"] for u in su]
    bm_w, rel_w = within_rank(bm, cl), within_rank(rel, cl)
    from scipy.stats import spearmanr
    res["h1"] = {"n_units": len(su), "spearman_bm25_vs_logged_relevance": round(float(spearmanr(bm, rel)[0]), 4)}
    for name in ("u4", "ue", "ue_noecho"):
        y = [served_lab[name](u) for u in su]
        res["h1"][name] = {
            "n_pos": int(sum(y)),
            "auc_bm25": [round(j.auc(bm, y), 4), *j.auc_cluster_boot(bm, y, cl, N_BOOT, SEED)],
            "auc_bm25_within_cycle": [round(j.auc(bm_w, y), 4), *j.auc_cluster_boot(bm_w, y, cl, N_BOOT, SEED)],
            "auc_logged_relevance": [round(j.auc(rel, y), 4), *j.auc_cluster_boot(rel, y, cl, N_BOOT, SEED)],
            "auc_logged_relevance_within_cycle": [round(j.auc(rel_w, y), 4),
                                                  *j.auc_cluster_boot(rel_w, y, cl, N_BOOT, SEED)],
        }
        top = bm_w >= 0.75
        pc_t = {c: [0, 0] for c in cids}
        pc_r = {c: [0, 0] for c in cids}
        for u, yy, tt in zip(su, y, top):
            d = pc_t if tt else pc_r
            d[u["cycle_id"]][0] += int(yy)
            d[u["cycle_id"]][1] += 1
        res["h1"][name]["rate_bm25_top_quartile"] = boot_rate(list(pc_t.values()), brng)
        res["h1"][name]["rate_rest"] = boot_rate(list(pc_r.values()), brng)
        res["h1"][name]["top_minus_rest"] = boot_diff(list(pc_t.values()), list(pc_r.values()), brng)

    res["descriptive"] = {
        "mean_kw_top8_already_served": round(float(np.mean(overlap_kw_served)), 3),
        "mean_kw_added_also_vec_runner_up": round(float(np.mean(overlap_kw_vec)), 3),
        "kw_added_origin_top": sorted(((o, c) for o, c in _count(origin[f] for fs in arms["kw"].values()
                                                                 for f in fs).items()), key=lambda p: -p[1])[:8],
        "vec_added_origin_top": sorted(((o, c) for o, c in _count(origin[f] for fs in arms["vec"].values()
                                                                  for f in fs).items()), key=lambda p: -p[1])[:8],
        "kw_added_distinct_fragments": len({f for fs in arms["kw"].values() for f in fs}),
        "kw_added_total": sum(map(len, arms["kw"].values())),
    }
    (OUT / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    print("\n== H1 (served rows; AUC [point, lo, hi]) ==")
    for name in ("ue", "u4", "ue_noecho"):
        h = res["h1"][name]
        print(f"  {name}: n_pos {h['n_pos']}  bm25 {h['auc_bm25']}  bm25 within {h['auc_bm25_within_cycle']}  "
              f"logged-rel {h['auc_logged_relevance']}  top-quartile minus rest {h['top_minus_rest']}")
    print("  spearman bm25 vs logged relevance", res["h1"]["spearman_bm25_vs_logged_relevance"])
    print("== H2 (rate [point, lo, hi]) ==")
    for name in ("ue", "u4", "ue_noecho", "ue_alt"):
        h = res["h2"][name]
        print(f"  {name}: " + "  ".join(f"{a} {h['rate'][a]}" for a in ("served", "kw", "vec", "rand")))
        print(f"       kw-vec {h['kw_minus_vec']}  kw-rand {h['kw_minus_rand']}  kw-served {h['kw_minus_served']}")
    print("== descriptive ==", json.dumps(res["descriptive"]))
    print("meta", json.dumps(res["meta"]))
    print(f"done in {time.time() - t_start:.0f}s -> {OUT / 'results.json'}")


def _count(it):
    d = {}
    for x in it:
        d[x] = d.get(x, 0) + 1
    return d


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
