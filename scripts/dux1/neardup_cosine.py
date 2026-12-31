"""Near-duplicate thoughts by cosine of the stored embedding (lab test, founder-approved 2026-12-02). Lab only.

The exact half exists: SAME_IN/1 between thoughts with identical normalised text (phase0b_batch1.same_text_records).
This module measures the other half: do two of Du's inner thoughts whose STORED embeddings are close say the same
thing? A similarity score is a proposal. It enters the format only as a candidate MAY_BE_SAME/1 assessment by rater
`script:neardup-cosine`, method named, confidence in words. Nothing is merged and nothing is called certain.

Ruled since (D-1550 B, 2026-12-15): no near-duplicate claims; the `write` step in neardup_steps.py refuses. The exact
rule now also ignores punctuation; the pair samples of 12-02 and 12-14 were drawn under the rule before that.

  sample(db, n)        about n inner_thought rows spread over the whole rowid range, read-only, embeddings from the
                       database column (F-6103: not the cached matrix), in rowid batches, named columns only.
  all_pairs(mat, lo)   every pair with cosine >= lo, by blocked matrix product.
  null_ceiling(mat)    cosine of random pairs: the quantiles that say where chance ends.
  band_of(sim)         the similarity band a pair falls in.
  claims(pairs, ...)   MAY_BE_SAME/1 records (assessment + ALIAS + CANONICAL links) for pairs in a passing band.
  write_volume(...)    a small lab folder: schema, the sampled thoughts as THOUGHT/1 blocks, the claims.

No model call, no embedder, no core import. Steps are run from the command line: sample, analyse, pick, verdict, write.
"""
import json
import os
import sqlite3
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

REPO = os.path.dirname(os.path.dirname(HERE))
LIVE_DB = os.path.join(REPO, "data", "memory", "nascence.db")
OUT = os.path.join(REPO, "docs", "lab", "dux1_neardup_data")
ORIGIN = "inner_thought"
DIM = 384
EMBEDDER = "paraphrase-multilingual-MiniLM-L12-v2 (384 float32, normalised; memory_fragments.embedding)"
RATER = "script:neardup-cosine"
VIA = "neardup_cosine/1"
RESPECT = "thought_text"
BANDS = ((0.95, 1.0001, "0.95-1.00"), (0.90, 0.95, "0.90-0.95"), (0.85, 0.90, "0.85-0.90"), (0.80, 0.85, "0.80-0.85"))
LABELS = ("same thought restated", "same topic, different thought", "different")
BAR = 0.80                                  # pre-set: a band is usable when at least this share is "same thought restated"
CONF_WORDS = {"0.95-1.00": "medium", "0.90-0.95": "low", "0.85-0.90": "low", "0.80-0.85": "low"}
CONF_EXACT = "high"                         # the two texts are also equal under the exact rule (SAME_IN covers them)
CONF_NOT_EXACT = "low"                      # texts differ: on reading, under half of these were the same thought
SCHEMA, THOUGHTS, REVIEW = "schema", "neardup_thoughts", "neardup_review"


def blob_to_vec(blob):
    """The store's encoding (core/memory/store.py _vec_to_blob): little-endian float32, DIM values."""
    if blob is None or len(blob) != DIM * 4:
        return None
    return np.frombuffer(blob, dtype="<f4").astype(np.float32)


def vec_to_blob(vec):
    return struct.pack("<%df" % len(vec), *[float(x) for x in vec])


def open_ro(path=LIVE_DB):
    return sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)


def sample(db_path=LIVE_DB, n=5000, seed=20261202, origin=ORIGIN, batch=400):
    """-> (rows, mat). rows: dicts rowid, fragment_id, timestamp, content. One random rowid from each of n equal
    strata of the origin's rowid list (index-only read), then the rows by rowid, in batches."""
    rng = np.random.default_rng(seed)
    con = open_ro(db_path)
    try:
        ids = [r[0] for r in con.execute("SELECT rowid FROM memory_fragments INDEXED BY idx_origin WHERE origin=?",
                                         (origin,))]
        ids.sort()
        if len(ids) <= n:
            pick = ids
        else:
            edges = np.linspace(0, len(ids), n + 1).astype(int)
            pick = [ids[int(rng.integers(a, b))] for a, b in zip(edges[:-1], edges[1:]) if b > a]
        rows, vecs, skipped = [], [], 0
        for i in range(0, len(pick), batch):
            chunk = pick[i:i + batch]
            q = ("SELECT rowid, fragment_id, timestamp, content, embedding FROM memory_fragments WHERE rowid IN (%s)"
                 % ",".join("?" * len(chunk)))
            for rid, fid, ts, content, emb in con.execute(q, chunk):
                v = blob_to_vec(emb)
                if v is None or not (content or "").strip():
                    skipped += 1
                    continue
                rows.append({"rowid": rid, "fragment_id": fid, "timestamp": float(ts), "content": content})
                vecs.append(v)
    finally:
        con.close()
    order = sorted(range(len(rows)), key=lambda i: rows[i]["rowid"])
    rows = [rows[i] for i in order]
    mat = np.vstack([vecs[i] for i in order]) if rows else np.zeros((0, DIM), np.float32)
    return rows, mat, {"origin_rows": len(ids), "picked": len(pick), "kept": len(rows), "skipped": skipped}


def unit(mat):
    n = np.linalg.norm(mat, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return (mat / n).astype(np.float32)


def all_pairs(mat, lo, block=1000):
    """Every (i, j, cosine) with i < j and cosine >= lo. mat rows are made unit length first."""
    u = unit(mat)
    out = []
    for a in range(0, len(u), block):
        s = u[a:a + block] @ u.T
        ii, jj = np.nonzero(s >= lo)
        for i, j in zip(ii.tolist(), jj.tolist()):
            if a + i < j:
                out.append((a + i, j, float(s[i, j])))
    return out


def null_ceiling(mat, pairs=1000000, seed=7):
    """Cosine of random pairs of different rows. -> dict of quantiles and the max."""
    u = unit(mat)
    rng = np.random.default_rng(seed)
    i = rng.integers(0, len(u), pairs)
    j = rng.integers(0, len(u), pairs)
    keep = i != j
    s = np.einsum("ij,ij->i", u[i[keep]], u[j[keep]])
    qs = (0.5, 0.9, 0.99, 0.999, 0.9999)
    out = {"pairs": int(keep.sum()), "mean": float(s.mean()), "max": float(s.max())}
    out.update({"q%g" % (q * 100): float(np.quantile(s, q)) for q in qs})
    return out


def band_of(sim, bands=BANDS):
    for lo, hi, name in bands:
        if lo <= sim < hi:
            return name
    return None


def exact_same(a, b):
    import phase0b_batch1 as B
    return B.normal_text(a) == B.normal_text(b)


def precision(labelled):
    """labelled: [(band, label)]. -> {band: {n, same, share, by_label}}."""
    out = {}
    for band, label in labelled:
        d = out.setdefault(band, {"n": 0, "same": 0, "by_label": {}})
        d["n"] += 1
        d["same"] += int(label == LABELS[0])
        d["by_label"][label] = d["by_label"].get(label, 0) + 1
    for d in out.values():
        d["share"] = d["same"] / d["n"]
    return out


def passing_bands(prec, missed_by_exact, bar=BAR):
    """The pre-set bar: a band passes when its share of 'same thought restated' is at least `bar` AND it holds at
    least one pair the exact-text rule does not catch. missed_by_exact: {band: count}."""
    return sorted(b for b, d in prec.items() if b in CONF_WORDS and d["share"] >= bar and missed_by_exact.get(b, 0) > 0)


def thought_id(fragment_id):
    return "frag:%s" % fragment_id


def claims(pairs, rows, bands_ok, threshold_note=None):
    """pairs: (i, j, sim) with i < j in row order (rowid order, so i is the earlier thought). -> records.
    The later thought is the spelling (ALIAS), the earlier one the CANONICAL. One claim per later thought: its
    closest earlier partner, so no spelling is claimed twice. Pairs outside `bands_ok` make nothing."""
    best = {}
    for i, j, sim in pairs:
        band = band_of(sim)
        if band in bands_ok and (j not in best or sim > best[j][1]):
            best[j] = (i, sim, band)
    out = []
    for j in sorted(best):
        i, sim, band = best[j]
        alias, canon = thought_id(rows[j]["fragment_id"]), thought_id(rows[i]["fragment_id"])
        method = "cosine>=%s of %s" % (band.split("-")[0], EMBEDDER)
        aid = "same:neardup-cosine:%s" % alias
        exact = exact_same(rows[i]["content"], rows[j]["content"])
        conf = CONF_EXACT if exact else CONF_NOT_EXACT
        body = {"target": alias, "same_as": canon, "respect": RESPECT, "rater": RATER, "method": method,
                "outcome": "may_be_same", "confidence": conf, "number_kind": "categorical",
                "calibrated": False, "cosine": round(sim, 4), "band": band, "exact_text_equal": exact,
                "gap_s": round(abs(rows[j]["timestamp"] - rows[i]["timestamp"]), 1),
                "reason": threshold_note or "stored embeddings are close; a proposal, nothing merged"}
        ev = "%s by %s (%s): cosine %.4f" % (method, RATER, conf, sim)
        out.append({"k": "assess", "id": aid, "t": "MAY_BE_SAME/1", "by": "script", "via": VIA, "visibility": "lab",
                    "status": "candidate", "origin": "inferred", "body": body})
        for t, to in (("ALIAS", alias), ("CANONICAL", canon)):
            out.append({"k": "rel", "id": "%s:%s>%s" % (t.lower(), aid, to), "t": t + "/1", "by": "script", "via": VIA,
                        "visibility": "lab", "status": "candidate", "origin": "inferred", "tier": "asserted",
                        "from": aid, "to": to, "to_vol": THOUGHTS, "evidence": ev, "body": {}})
    return out


def thought_blocks(rows, used):
    """THOUGHT/1 blocks for the sampled rows a claim names. The text is carried whole. Lab visibility: this is a
    lab copy for the claims to point at, not a volume Du reads."""
    out = []
    for r in rows:
        rid = thought_id(r["fragment_id"])
        if rid in used:
            out.append({"k": "block", "id": rid, "t": "THOUGHT/1", "by": "du", "via": VIA, "visibility": "lab",
                        "status": "candidate", "origin": "imported", "times": {"experienced": r["timestamp"]},
                        "src": {"store": "data/memory/nascence.db", "table": "memory_fragments", "rowid": r["rowid"]},
                        "body": {"thought": r["content"], "origin": ORIGIN}})
    return out


def schema_blocks():
    owners = {"PAYLOAD_TYPE": SCHEMA, "KIND_OWNER": SCHEMA, "REL_TYPE": SCHEMA, "THOUGHT": THOUGHTS,
              "MAY_BE_SAME": REVIEW, "ALIAS": REVIEW, "CANONICAL": REVIEW}

    def blk(rid, t, body):
        return {"k": "block", "id": rid, "t": t + "/1", "by": "script", "via": VIA, "visibility": "lab",
                "status": "established", "origin": "generated", "body": body}
    out = [blk("type:" + n, "PAYLOAD_TYPE", {"name": n, "versions": [1]}) for n in sorted(owners) if n != "PAYLOAD_TYPE"]
    out += [blk("owner:" + n, "KIND_OWNER", {"kind": n, "volume": v}) for n, v in sorted(owners.items())]
    out += [blk("reltype:" + n, "REL_TYPE", {"name": n, "inverse": inv, "chains": False, "tier_ceiling": "asserted",
                                              "basis": "the two links of a MAY_BE_SAME/1 assessment (door.py)"})
            for n, inv in (("ALIAS", "ALIAS_OF"), ("CANONICAL", "CANONICAL_OF"))]
    return out


def write_volume(folder, rows, claim_recs, run="neardup-1"):
    """Write schema, thoughts and review volumes into `folder` (rebuilt whole), validate, build the projection.
    -> info dict. Refuses to write under data/."""
    import journal as J
    import projection as P
    import validate as V
    if os.path.abspath(folder).replace("\\", "/").lower().startswith(os.path.join(REPO, "data").replace("\\", "/").lower() + "/"):
        raise ValueError("lab volumes are never written under data/")
    for n in ("THOUGHT", "MAY_BE_SAME", "ALIAS", "CANONICAL", "KIND_OWNER"):
        J.register_type(n, 1)
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):
        if name.endswith((J.EXT, ".sqlite")) or name in (J.MANIFEST, J.INPROGRESS):
            os.remove(os.path.join(folder, name))
    used = {r["body"][k] for r in claim_recs if r["k"] == "assess" for k in ("target", "same_as")}
    vols = ((SCHEMA, schema_blocks()), (THOUGHTS, thought_blocks(rows, used)), (REVIEW, claim_recs))
    for i, (vol, recs) in enumerate(vols):
        J.run_conversion(folder, "%s-%s" % (run, vol), {vol: recs},
                         {vol: {"store": "scripts/dux1/neardup_cosine.py (live db read-only)"}}, [vol],
                         stats={"rater": RATER} if vol == REVIEW else None)
    rep = V.validate_dir(folder)
    proj = P.build(folder) if rep.ok else None
    return {"validator_ok": rep.ok, "errors": rep.rules(), "unresolved": len(rep.unresolved),
            "thoughts": len(vols[1][1]), "claims": sum(1 for r in claim_recs if r["k"] == "assess"), "projection": proj}


def door_list(folder, limit=5):
    """What the door says: how many claims, and same_as() for the first few canonical records."""
    import door as D
    d = D.Door(folder, "lab")
    try:
        n = d.db.execute("SELECT COUNT(*) FROM rec WHERE t='MAY_BE_SAME/1' AND current=1").fetchone()[0]
        canon = [r[0] for r in d.db.execute("SELECT DISTINCT dst FROM edge WHERE t='CANONICAL' ORDER BY 1 LIMIT ?",
                                            (limit,))]
        return {"claims": n, "same_as": [[x["id"] for x in d.same_as(c)["items"]] for c in canon]}
    finally:
        d.close()


# ---------------------------------------------------------------- command-line steps (files under OUT)
def _load(out=OUT):
    rows = [json.loads(l) for l in open(os.path.join(out, "sample.jsonl"), encoding="utf-8")]
    return rows, np.load(os.path.join(out, "sample_embeddings.npy"))


def step_sample(out=OUT, n=5000):
    os.makedirs(out, exist_ok=True)
    rows, mat, info = sample(n=n)
    with open(os.path.join(out, "sample.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    np.save(os.path.join(out, "sample_embeddings.npy"), mat)
    norms = np.linalg.norm(mat, axis=1)
    info.update(dim=int(mat.shape[1]), norm_min=float(norms.min()), norm_max=float(norms.max()),
                t_first=rows[0]["timestamp"], t_last=rows[-1]["timestamp"])
    return info


def step_analyse(out=OUT, lo=0.60):
    rows, mat = _load(out)
    null = null_ceiling(mat)
    pairs = all_pairs(mat, lo)
    ts = np.array([r["timestamp"] for r in rows])
    total = len(rows) * (len(rows) - 1) // 2
    edges = [lo, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.0001]
    hist = []
    for a, b in zip(edges[:-1], edges[1:]):
        sel = [(i, j, s) for i, j, s in pairs if a <= s < b]
        gaps = np.array([abs(ts[j] - ts[i]) for i, j, _s in sel]) if sel else np.array([0.0])
        hist.append({"band": "%.2f-%.2f" % (a, min(b, 1.0)), "pairs": len(sel),
                     "exact": sum(exact_same(rows[i]["content"], rows[j]["content"]) for i, j, _s in sel),
                     "gap_median_h": float(np.median(gaps) / 3600), "gap_under_1h": float((gaps < 3600).mean()),
                     "gap_under_1d": float((gaps < 86400).mean()), "gap_over_30d": float((gaps > 30 * 86400).mean())})
    # era check: mean vector of each tenth of the sample against the whole, and cosine of neighbours in time
    u = unit(mat)
    tenths = np.array_split(np.arange(len(u)), 10)
    cent = unit(np.vstack([u[t].mean(axis=0) for t in tenths]))
    era = {"tenth_centroid_cos_to_first": [round(float(c @ cent[0]), 3) for c in cent],
           "within_tenth_mean_cos": [round(float((u[t] @ u[t].T).mean()), 3) for t in tenths]}
    rng = np.random.default_rng(3)
    rg = np.abs(ts[rng.integers(0, len(ts), 200000)] - ts[rng.integers(0, len(ts), 200000)])
    res = {"n": len(rows), "all_pairs": total, "null": null, "kept_lo": lo, "hist": hist, "era": era,
           "random_gap_median_h": float(np.median(rg) / 3600), "random_gap_under_1d": float((rg < 86400).mean())}
    json.dump(res, open(os.path.join(out, "analysis.json"), "w"), indent=1)
    with open(os.path.join(out, "pairs_ge_%.2f.tsv" % lo), "w", encoding="utf-8") as f:
        f.write("i\tj\tcosine\n")
        for i, j, s in pairs:
            f.write("%d\t%d\t%.5f\n" % (i, j, s))
    return res


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "sample":
        print(json.dumps(step_sample(), indent=1))
    elif step == "analyse":
        r = step_analyse()
        print(json.dumps({k: r[k] for k in ("n", "all_pairs", "null", "era", "random_gap_median_h",
                                            "random_gap_under_1d")}, indent=1))
        for h in r["hist"]:
            print(h)
    else:
        print("steps: sample | analyse")
