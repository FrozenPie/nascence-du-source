"""Near-duplicate test, the later steps (see neardup_cosine.py). Lab only; reads files under docs/lab/dux1_neardup_data.

  dense     a supplement: 5 windows of 1,000 CONSECUTIVE inner thoughts (at 10/30/50/70/90% of his history). The
            spread sample takes 1 thought in 17, so pairs close in time are thin in it; the windows show them.
  pick      choose the pairs to label: every spread-sample pair at 0.85 and over, 32 at 0.80-0.85, 20 at 0.75-0.80
            (just under), then window pairs to fill the two thin bands. Writes to_label.tsv (texts whole).
  verdict   read labelled_pairs.tsv, print precision per band against the pre-set bar.
  write     refuses: ruled D-1550 (B), no near-duplicate claims. The exact rule (SAME_IN/1) is the only sameness.
"""
import csv
import json
import os
import sys

import numpy as np

import neardup_cosine as N

OUT = N.OUT
WINDOWS = (0.1, 0.3, 0.5, 0.7, 0.9)
WSIZE = 1000


def step_dense(out=OUT, batch=400):
    con = N.open_ro()
    rows, vecs = [], []
    try:
        ids = sorted(r[0] for r in con.execute(
            "SELECT rowid FROM memory_fragments INDEXED BY idx_origin WHERE origin=?", (N.ORIGIN,)))
        for w, frac in enumerate(WINDOWS):
            a = int(len(ids) * frac)
            pick = ids[a:a + WSIZE]
            for i in range(0, len(pick), batch):
                chunk = pick[i:i + batch]
                q = ("SELECT rowid, fragment_id, timestamp, content, embedding FROM memory_fragments "
                     "WHERE rowid IN (%s)" % ",".join("?" * len(chunk)))
                for rid, fid, ts, content, emb in con.execute(q, chunk):
                    v = N.blob_to_vec(emb)
                    if v is not None and (content or "").strip():
                        rows.append({"rowid": rid, "fragment_id": fid, "timestamp": float(ts), "content": content,
                                     "window": w})
                        vecs.append(v)
    finally:
        con.close()
    order = sorted(range(len(rows)), key=lambda i: rows[i]["rowid"])
    rows = [rows[i] for i in order]
    mat = np.vstack([vecs[i] for i in order])
    pairs, null = [], []
    for w in range(len(WINDOWS)):
        idx = [i for i, r in enumerate(rows) if r["window"] == w]
        null.append(N.null_ceiling(mat[idx], pairs=200000)["q99.99"])
        pairs += [(idx[i], idx[j], s) for i, j, s in N.all_pairs(mat[idx], 0.75)]
    with open(os.path.join(out, "dense.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(out, "dense_pairs_ge_0.75.tsv"), "w", encoding="utf-8") as f:
        f.write("i\tj\tcosine\n")
        for i, j, s in pairs:
            f.write("%d\t%d\t%.5f\n" % (i, j, s))
    hist = {}
    for i, j, s in pairs:
        b = N.band_of(s) or "0.75-0.80"
        h = hist.setdefault(b, {"pairs": 0, "exact": 0, "gap_under_1h": 0})
        h["pairs"] += 1
        h["exact"] += int(N.exact_same(rows[i]["content"], rows[j]["content"]))
        h["gap_under_1h"] += int(abs(rows[j]["timestamp"] - rows[i]["timestamp"]) < 3600)
    res = {"rows": len(rows), "pairs_within_windows": sum(WSIZE * (WSIZE - 1) // 2 for _ in WINDOWS),
           "null_q99.99_per_window": [round(x, 3) for x in null], "hist": hist}
    json.dump(res, open(os.path.join(out, "dense_analysis.json"), "w"), indent=1)
    return res


def _pairs(path):
    with open(path, encoding="utf-8") as f:
        next(f)
        return [(int(a), int(b), float(c)) for a, b, c in (l.split("\t") for l in f)]


def _rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def step_pick(out=OUT, seed=11):
    rng = np.random.default_rng(seed)
    rows, drows = _rows(os.path.join(out, "sample.jsonl")), _rows(os.path.join(out, "dense.jsonl"))
    sp, dp = _pairs(os.path.join(out, "pairs_ge_0.60.tsv")), _pairs(os.path.join(out, "dense_pairs_ge_0.75.tsv"))

    def take(pairs, lo, hi, n):
        sel = [p for p in pairs if lo <= p[2] < hi]
        if len(sel) > n:
            sel = [sel[k] for k in sorted(rng.choice(len(sel), n, replace=False).tolist())]
        return sel
    chosen = []
    for lo, hi, n in ((0.95, 1.01, 99), (0.90, 0.95, 99), (0.85, 0.90, 99), (0.80, 0.85, 32), (0.75, 0.80, 20)):
        chosen += [("spread", rows, p) for p in take(sp, lo, hi, n)]
    for lo, hi, n in ((0.95, 1.01, 10), (0.90, 0.95, 25), (0.85, 0.90, 10)):
        chosen += [("window", drows, p) for p in take(dp, lo, hi, n)]
    path = os.path.join(out, "to_label.tsv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["n", "sample", "id_a", "id_b", "cosine", "band", "gap_h", "exact", "text_a", "text_b"])
        for k, (name, rr, (i, j, s)) in enumerate(chosen, 1):
            a, b = rr[i], rr[j]
            w.writerow([k, name, a["fragment_id"], b["fragment_id"], "%.4f" % s, N.band_of(s) or "0.75-0.80",
                        "%.2f" % (abs(b["timestamp"] - a["timestamp"]) / 3600),
                        int(N.exact_same(a["content"], b["content"])),
                        " ".join(a["content"].split()), " ".join(b["content"].split())])
    return {"to_label": len(chosen), "path": path}


def step_label(out=OUT):
    """to_label.tsv + the 30 extra non-exact window pairs + neardup_labels -> labelled_pairs.tsv (texts whole)."""
    import neardup_labels as L
    todo = read_labelled(os.path.join(out, "to_label.tsv"))
    drows = _rows(os.path.join(out, "dense.jsonl"))
    for k, (i, j, s) in enumerate(json.load(open(os.path.join(out, "extra_095_pick.json"))), len(todo) + 1):
        a, b = drows[i], drows[j]
        todo.append({"n": str(k), "sample": "window_nonexact", "id_a": a["fragment_id"], "id_b": b["fragment_id"],
                     "cosine": "%.4f" % s, "band": N.band_of(s), "exact": "0",
                     "gap_h": "%.2f" % (abs(b["timestamp"] - a["timestamp"]) / 3600),
                     "text_a": " ".join(a["content"].split()), "text_b": " ".join(b["content"].split())})
    cols = ["n", "sample", "id_a", "id_b", "cosine", "band", "gap_h", "exact", "label", "lenient_same", "why",
            "text_a", "text_b"]
    with open(os.path.join(out, "labelled_pairs.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="	")
        w.writerow(cols)
        for r in todo:
            r["label"], r["lenient_same"], r["why"] = L.label(int(r["n"]))
            w.writerow([r[c] for c in cols])
    return {"labelled": len(todo)}


def read_labelled(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="	"))


def _prec(sel):
    prec = N.precision([(r["band"], r["label"]) for r in sel])
    for b, d in prec.items():
        rows = [r for r in sel if r["band"] == b]
        inexact = [r for r in rows if r["exact"] == "0"]
        uniq = {}
        for r in inexact:
            uniq.setdefault(tuple(sorted((r["text_a"].casefold(), r["text_b"].casefold()))), r)
        d["share"] = round(d["share"], 3)
        d["lenient_share"] = round(sum(int(r["lenient_same"]) for r in rows) / len(rows), 3)
        d["not_exact"] = len(inexact)
        d["same_not_exact"] = sum(r["label"] == N.LABELS[0] for r in inexact)
        d["not_exact_unique_texts"] = len(uniq)
        d["same_not_exact_unique_texts"] = sum(r["label"] == N.LABELS[0] for r in uniq.values())
    return dict(sorted(prec.items(), reverse=True))


def step_verdict(out=OUT):
    """Precision per band. `both` (spread + window, the pairs drawn without regard to the exact rule) is what the
    pre-set bar is read against. `window_nonexact` was drawn only from pairs the exact rule misses, so it is
    reported apart and never mixed into a band's share."""
    lab = read_labelled(os.path.join(out, "labelled_pairs.tsv"))
    res = {name: _prec([r for r in lab if r["sample"] in names]) for name, names in (
        ("spread", ("spread",)), ("window", ("window",)), ("both", ("spread", "window")),
        ("window_nonexact", ("window_nonexact",)), ("all_not_exact_pooled", ()))}
    res["all_not_exact_pooled"] = _prec([r for r in lab if r["exact"] == "0"])
    res["passing_bands"] = N.passing_bands(res["both"], {b: d["not_exact"] for b, d in res["both"].items()})
    res["labels_are"] = "one agent's reading, not ground truth"
    json.dump(res, open(os.path.join(out, "verdict.json"), "w"), indent=1)
    return res


def step_write(out=OUT):
    """Writes nothing. The volume already under `out` from 12-02 is left as it was."""
    return {"claims": 0, "why": "D-1550 (B), founder 2026-12-15: exact rule only, no near-duplicate claims"}


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"dense": step_dense, "pick": step_pick, "label": step_label, "verdict": step_verdict, "write": step_write}.get(step)
    print(json.dumps(fn(), indent=1, default=str) if fn else "steps: dense | pick | label | verdict | write")
