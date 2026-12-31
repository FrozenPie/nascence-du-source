#!/usr/bin/env python
"""J-6450: offline replay of BM25 as a re-rank of the vector path's own candidates.

READ-ONLY on live data (recall_served_log, voice, perception, nascence.db mode=ro). Writes only
docs/lab/J-6450_data/results.json in this tree. Measures and decision rule are fixed in
docs/lab/bm25_rerank_J-6450_2026-12-27.md, committed before the first run. No model hub calls.
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_J3311_used_label as j  # noqa: E402
from core.memory.keyword_shadow import KeywordIndex  # noqa: E402

OUT = ROOT / "docs" / "lab" / "J-6450_data"
T = 0.6775
CUT = dt.datetime(2026, 11, 17, tzinfo=dt.timezone(dt.timedelta(hours=13))).timestamp()
SEED, N_BOOT, TOP = 6450, 2000, 8
# post hoc (added after the first run): keep only served rows that carry a logged relevance above 0
RELPOS = os.environ.get("J6450_RELPOS") == "1"
LABELS = ("ue_noecho", "ue", "u4")
POOL_WHERE = ("FROM memory_fragments WHERE cold = 0 AND temp != 'hidden' AND origin != 'system_note' "
              "AND layer != 'dormant' AND (chapter_id IS NULL OR chapter_id = '')")


def pr(x):
    return rankdata(x) / len(x)


def mean_ci(vals, rng):
    a = np.asarray([v for v in vals if v is not None], float)
    if not len(a):
        return None
    boot = a[rng.integers(0, len(a), size=(N_BOOT, len(a)))].mean(axis=1)
    return {"mean": round(float(a.mean()), 4), "lo": round(float(np.percentile(boot, 2.5)), 4),
            "hi": round(float(np.percentile(boot, 97.5)), 4), "n_cycles": int(len(a))}


def main():
    t0 = time.time()
    served_log = j.read_jsonl(j.DATA / "recall_served_log.jsonl")
    finals = j.load_voice_finals()
    perc = j.load_perception()
    cycles, skipped = {}, 0
    for r in served_log:
        cid = r.get("cycle_id")
        p = perc.get(cid) or {}
        q = f"{p.get('raw_input', '')} {p.get('summary', '')}".strip()
        fr = r.get("fragments") or []
        if RELPOS:
            fr = [f for f in fr if float(f.get("relevance") or 0.0) > 0]
        if cid in finals and q and fr:
            cycles[cid] = {"ts": float(r["ts"]), "q": q, "fr": fr}
        else:
            skipped += 1
    cids = sorted(cycles, key=lambda c: cycles[c]["ts"])

    db = j.sqlite3.connect(f"file:{(j.DATA / 'memory' / 'nascence.db').as_posix()}?mode=ro", uri=True)
    cols = "fragment_id, content, timestamp, embedding"
    rows = db.execute(f"SELECT {cols} " + POOL_WHERE).fetchall()
    pool_ids = {r[0] for r in rows}
    served_ids = {f["fragment_id"] for c in cycles.values() for f in c["fr"]}
    miss = sorted(served_ids - pool_ids)
    extra = []
    for i in range(0, len(miss), 400):
        part = miss[i:i + 400]
        extra += db.execute(f"SELECT {cols} FROM memory_fragments WHERE fragment_id IN "
                            f"({','.join('?' * len(part))})", part).fetchall()
    db.close()

    index = KeywordIndex()
    content, ts_list, emb_list = {}, [], []
    for fid, c, ts, e in rows + extra:
        index.add(fid, c or "")
        content[fid] = c or ""
        ts_list.append(float(ts or 0.0))
        emb_list.append(np.frombuffer(e, np.float32) if e is not None and len(e) == 1536
                        else np.zeros(384, np.float32))
    for fid, *_ in extra:
        index.set_active(fid, False)
    ts_arr = np.asarray(ts_list)
    E = np.vstack(emb_list)
    E /= np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-9)
    in_pool = np.zeros(len(index), bool)
    in_pool[:len(rows)] = True
    print(f"cycles {len(cids)} (skipped {skipped}), pool {len(rows)}, served ids {len(served_ids)}, "
          f"outside pool {len(miss)} (found {len(extra)}), {time.time() - t0:.0f}s", flush=True)

    emb = j.Embedder()
    qv = emb.mat([cycles[c]["q"] for c in cids])
    for n, cid in enumerate(cids):
        cy = cycles[cid]
        sc, _ = index.scores(cy["q"])
        sv, rel = [], []
        for f in cy["fr"]:
            if f["fragment_id"] in content:
                sv.append(f["fragment_id"])
                rel.append(float(f.get("relevance") or 0.0))
        sv_i = np.asarray([index.idx[f] for f in sv], np.int64)
        cos = E @ qv[n]
        mask = in_pool & (ts_arr < cy["ts"])
        top44 = np.flatnonzero(mask)
        top44 = top44[np.argsort(-cos[top44], kind="stable")[:44]]
        un = mask.copy()
        un[sv_i] = False
        pl = np.flatnonzero(un)
        pl = pl[np.argsort(-cos[pl], kind="stable")[:len(sv)]]
        cy.update(sv=sv, rel=np.asarray(rel), bm=np.asarray(sc)[sv_i], cos=cos[sv_i],
                  pl=[index.ids[i] for i in pl.tolist()], pl_bm=np.asarray(sc)[pl], pl_cos=cos[pl])
        if len(top44) == 44:
            fused = 0.5 * pr(cos[top44]) + 0.5 * pr(np.asarray(sc)[top44])
            keep = set(np.argsort(-fused, kind="stable")[:22].tolist())
            cy["churn22"] = 22 - len(keep & set(range(22)))
    print(f"ranked, {time.time() - t0:.0f}s", flush=True)

    need = {f for c in cycles.values() for f in c["sv"] + c["pl"]}
    chunks = {f: j.fragment_chunks(content[f]) for f in need}
    out_sents = {c: j.sentences(finals[c]) for c in cids}
    texts = [s for c in cids for s in out_sents[c]] + [s for f in need for s in chunks[f]]
    print(f"embedding {len(set(texts))} unique sentences on CPU", flush=True)
    emb.many(texts)
    frag_mat = {f: emb.mat(chunks[f]) for f in need}
    g_frag = {f: j.grams4(content[f]) for f in need}
    print(f"embedded, {time.time() - t0:.0f}s", flush=True)

    for cid in cids:
        cy = cycles[cid]
        om, go = emb.mat(out_sents[cid]), j.grams4(finals[cid])
        for key, ids in (("y", cy["sv"]), ("py", cy["pl"])):
            u4 = np.asarray([bool(g_frag[f] & go) for f in ids], bool)
            ue = np.asarray([j.se_score(frag_mat[f], om) >= T for f in ids], bool)
            cy[key] = {"u4": u4, "ue": ue, "ue_noecho": ue & ~u4}

    rng = np.random.default_rng(SEED)

    def analyse(sel):
        res = {"n_cycles": len(sel), "n_units": sum(len(cycles[c]["sv"]) for c in sel)}
        for lab in LABELS:
            m = {k: [] for k in ("gain", "gain_w25", "gain_w75", "auc_rel", "auc_fused_rel", "auc_bm25", "auc_cos",
                                 "gain_cos_served", "gain_placebo", "did", "top8_rel", "top8_fused")}
            pos = pos_pl = 0
            for c in sel:
                cy = cycles[c]
                y, py = cy["y"][lab], cy["py"][lab]
                pos += int(y.sum())
                pos_pl += int(py.sum())
                r, b = pr(cy["rel"]), pr(cy["bm"])
                gs = gp = None
                if j.auc(r, y) is not None:
                    a_rel = j.auc(r, y)
                    a_f = j.auc(0.5 * r + 0.5 * b, y)
                    m["auc_rel"].append(a_rel)
                    m["auc_fused_rel"].append(a_f)
                    m["auc_bm25"].append(j.auc(b, y))
                    m["gain"].append(a_f - a_rel)
                    m["gain_w25"].append(j.auc(0.75 * r + 0.25 * b, y) - a_rel)
                    m["gain_w75"].append(j.auc(0.25 * r + 0.75 * b, y) - a_rel)
                    cs = pr(cy["cos"])
                    a_cos = j.auc(cs, y)
                    m["auc_cos"].append(a_cos)
                    gs = j.auc(0.5 * cs + 0.5 * b, y) - a_cos
                    m["gain_cos_served"].append(gs)
                    for name, s in (("top8_rel", r), ("top8_fused", 0.5 * r + 0.5 * b)):
                        m[name].append(float(y[np.argsort(-s, kind="stable")[:TOP]].sum()))
                if len(py) and j.auc(cy["pl_cos"], py) is not None:
                    pc, pb = pr(cy["pl_cos"]), pr(cy["pl_bm"])
                    gp = j.auc(0.5 * pc + 0.5 * pb, py) - j.auc(pc, py)
                    m["gain_placebo"].append(gp)
                if gs is not None and gp is not None:
                    m["did"].append(gs - gp)
            out = {k: mean_ci(v, rng) for k, v in m.items()}
            out["top8_diff"] = mean_ci([f - r for f, r in zip(m["top8_fused"], m["top8_rel"])], rng)
            out["n_used_served"], out["n_match_placebo"] = pos, pos_pl
            res[lab] = out
        ch = []
        for c in sel:
            cy = cycles[c]
            r, b = pr(cy["rel"]), pr(cy["bm"])
            a = set(np.argsort(-r, kind="stable")[:TOP].tolist())
            f = set(np.argsort(-(0.5 * r + 0.5 * b), kind="stable")[:TOP].tolist())
            ch.append(len(a) - len(a & f))
        res["top8_rows_changed_mean"] = round(float(np.mean(ch)), 2)
        res["vector_top22_rows_changed_mean"] = round(float(np.mean(
            [cycles[c]["churn22"] for c in sel if "churn22" in cycles[c]])), 2)
        return res

    hold = [c for c in cids if cycles[c]["ts"] >= CUT]
    disc = [c for c in cids if cycles[c]["ts"] < CUT]
    res = {"meta": {"T": T, "cut_ts": CUT, "seed": SEED, "cycles": len(cids), "skipped": skipped,
                    "pool_rows": len(rows), "served_ids": len(served_ids), "served_ids_outside_pool": len(miss)},
           "holdout": analyse(hold), "discovery": analyse(disc)}
    h = res["holdout"]["ue_noecho"]
    if not (h["gain"] and h["gain"]["lo"] > 0):
        res["verdict"] = "NULL"
    elif h["did"] and h["did"]["lo"] > 0:
        res["verdict"] = "SUPPORTED"
    else:
        res["verdict"] = "RESEMBLANCE_NOT_EXCLUDED"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ("results_posthoc_relpos.json" if RELPOS else "results.json")).write_text(json.dumps(res, indent=1), encoding="utf-8")

    def s(d):
        return "-" if not d else f"{d['mean']} [{d['lo']}, {d['hi']}] n={d['n_cycles']}"

    print("verdict", res["verdict"])
    for part in ("holdout", "discovery"):
        p = res[part]
        print(f"== {part}: cycles {p['n_cycles']} units {p['n_units']} top8 changed {p['top8_rows_changed_mean']} "
              f"vec top22 changed {p['vector_top22_rows_changed_mean']}")
        for lab in LABELS:
            d = p[lab]
            print(f"  {lab}: used {d['n_used_served']} placebo matches {d['n_match_placebo']}")
            for k in ("auc_rel", "auc_fused_rel", "auc_bm25", "auc_cos", "gain", "gain_w25", "gain_w75",
                      "gain_cos_served", "gain_placebo", "did", "top8_rel", "top8_fused", "top8_diff"):
                print(f"    {k} {s(d[k])}")
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
