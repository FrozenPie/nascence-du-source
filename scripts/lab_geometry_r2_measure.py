"""R2 measure (pre-registered, docs/lab/geometry_retests_2026-12-02/PREREGISTRATION.md). Run only after labels exist.
Read-only on data/. Stored embeddings from memory_fragments.embedding."""
import json, sqlite3, sys, glob
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "memory" / "nascence.db"
OUT = ROOT / "docs" / "lab" / "geometry_retests_2026-12-02"
rng = np.random.default_rng(42)
CLS = ["ruminating", "moving", "unclear"]


def load_labels(reader):
    lab = {}
    for p in sorted(glob.glob(str(OUT / f"R2_labels_{reader}_batch_*.jsonl"))):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                r = json.loads(line)
                lab[r["id"]] = r["label"].strip().lower()
    return lab


def auc(scores, y):
    s, y = np.asarray(scores, float), np.asarray(y, int)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(gt / (len(pos) * len(neg)))


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in CLS)
    return (po - pe) / (1 - pe)


wins = [json.loads(l) for l in open(OUT / "R2_windows_key.jsonl", encoding="utf-8")]
wins.sort(key=lambda w: w["ts_first"])
A, B = load_labels("A"), load_labels("B")
ids = [w["id"] for w in wins]
missing = [i for i in ids if i not in A or i not in B]
bad = [i for i in ids if A.get(i) not in CLS or B.get(i) not in CLS]
la, lb = [A[i] for i in ids], [B[i] for i in ids]
conf = {a: {b: sum(1 for x, y in zip(la, lb) if x == a and y == b) for b in CLS} for a in CLS}

conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
feats = []
for w in wins:
    X = []
    for fid in w["fragment_ids"]:
        blob = conn.execute("SELECT embedding FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()[0]
        v = np.frombuffer(blob, dtype="float32").astype(np.float64)
        X.append(v / (np.linalg.norm(v) + 1e-12))
    X = np.array(X)
    d = np.diff(X, axis=0)
    norms = np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    t = d / norms
    cs = np.sum(t[:-1] * t[1:], axis=1)
    T = float(np.mean((1 - cs) / 2))
    grad = float(min(1.0, np.linalg.norm(X[-1] - X[0]) / (norms.sum() + 1e-12)))
    curl = float(min(1.0 - grad, max(0.0, T)))
    throttle = int(curl > 0.60 or grad < 0.15)
    S = X @ X.T
    b1 = float(np.mean(np.diag(S, 1)))
    b2 = float(S[np.triu_indices(10, 1)].mean())
    feats.append({"T": T, "curl_capped": curl, "neg_gradient": -grad, "throttle": throttle, "B1": b1, "B2": b2})
conn.close()

n = len(wins)
n_train = int(round(0.7 * n))
res = {"n_windows": n, "missing_labels": missing, "bad_labels": bad, "confusion_A_rows_B_cols": conf,
       "kappa_3class": round(kappa(la, lb), 4),
       "raw_agreement": round(sum(x == y for x, y in zip(la, lb)) / n, 4),
       "label_counts": {"A": {c: la.count(c) for c in CLS}, "B": {c: lb.count(c) for c in CLS}}}
# kappa on the two decided classes only, where both readers decided
dec = [(x, y) for x, y in zip(la, lb) if x != "unclear" and y != "unclear"]
n2 = len(dec)
po = sum(x == y for x, y in dec) / n2
pe = sum(([x for x, _ in dec].count(c) / n2) * ([y for _, y in dec].count(c) / n2) for c in CLS[:2])
res["kappa_2class_both_decided"] = {"n": n2, "kappa": round((po - pe) / (1 - pe), 4)}


def evaluate(name, labels):
    idx = [i for i, l in enumerate(labels) if l in ("ruminating", "moving")]
    y = np.array([1 if labels[i] == "ruminating" else 0 for i in idx])
    tr = [k for k, i in enumerate(idx) if i < n_train]
    te = [k for k, i in enumerate(idx) if i >= n_train]
    out = {"n_scored": len(idx), "n_train": len(tr), "n_test": len(te),
           "test_pos": int(y[te].sum()), "test_neg": int(len(te) - y[te].sum()),
           "train_pos": int(y[tr].sum()), "train_neg": int(len(tr) - y[tr].sum())}
    for m in ["T", "curl_capped", "neg_gradient", "B1", "B2"]:
        s = np.array([feats[i][m] for i in idx])
        a_te, a_tr, a_all = auc(s[te], y[te]), auc(s[tr], y[tr]), auc(s, y)
        perm = [auc(s[te], rng.permutation(y[te])) for _ in range(2000)]
        p = float(np.mean(np.array(perm) >= a_te))
        boots = []
        te_arr = np.array(te)
        for _ in range(2000):
            bi = rng.choice(te_arr, len(te_arr))
            boots.append(auc(s[bi], y[bi]))
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])
        out[m] = {"auc_test": round(a_te, 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
                  "perm_p_one_sided": round(p, 4), "auc_train": round(a_tr, 4), "auc_all": round(a_all, 4),
                  "auc_test_direction_from_train": round(a_te if a_tr >= 0.5 else 1 - a_te, 4)}
    sT = np.array([feats[i]["T"] for i in idx]); sB = np.array([feats[i]["B1"] for i in idx])
    te_arr = np.array(te); gaps = []
    for _ in range(2000):
        bi = rng.choice(te_arr, len(te_arr))
        gaps.append(auc(sT[bi], y[bi]) - auc(sB[bi], y[bi]))
    lo, hi = np.nanpercentile(gaps, [2.5, 97.5])
    out["gap_T_minus_B1_test"] = {"gap": round(out["T"]["auc_test"] - out["B1"]["auc_test"], 4),
                                  "ci95": [round(float(lo), 4), round(float(hi), 4)]}
    out["gap_T_minus_best_baseline_test"] = round(out["T"]["auc_test"] - max(out["B1"]["auc_test"], out["B2"]["auc_test"]), 4)
    # Youden threshold on train for T, accuracy on test
    best = None
    for th in np.unique(sT[tr]):
        pred = (sT[tr] >= th).astype(int)
        tpr = (pred[y[tr] == 1]).mean() if (y[tr] == 1).any() else 0
        fpr = (pred[y[tr] == 0]).mean() if (y[tr] == 0).any() else 0
        if best is None or tpr - fpr > best[0]:
            best = (tpr - fpr, th)
    pred = (sT[te] >= best[1]).astype(int)
    out["T_youden_threshold_train"] = round(float(best[1]), 4)
    out["T_test_accuracy_at_threshold"] = round(float((pred == y[te]).mean()), 4)
    out["test_majority_rate"] = round(float(max(y[te].mean(), 1 - y[te].mean())), 4)
    thr = np.array([feats[i]["throttle"] for i in idx])
    out["governor_throttle_rate"] = round(float(thr.mean()), 4)
    out["governor_decision_accuracy_all"] = round(float((thr == y).mean()), 4)
    out["means_by_class_all"] = {m: {"ruminating": round(float(np.mean([feats[i][m] for k, i in enumerate(idx) if y[k] == 1])), 4),
                                     "moving": round(float(np.mean([feats[i][m] for k, i in enumerate(idx) if y[k] == 0])), 4)}
                                 for m in ["T", "B1", "B2", "neg_gradient"]}
    res[name] = out


agree = [x if x == y else "unclear" for x, y in zip(la, lb)]
evaluate("primary_both_agree", agree)
evaluate("reader_A_alone", la)
evaluate("reader_B_alone", lb)
# rumination share over time (thirds), agreed labels
third = n // 3
res["agreed_ruminating_share_by_time_third"] = [
    round(sum(1 for l in agree[k * third:(k + 1) * third] if l == "ruminating") /
          max(1, sum(1 for l in agree[k * third:(k + 1) * third] if l != "unclear")), 3) for k in range(3)]
with open(OUT / "R2_result.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
with open(OUT / "R2_labelled_windows.jsonl", "w", encoding="utf-8") as f:
    for i, w in enumerate(wins):
        f.write(json.dumps({"id": w["id"], "ts_first": w["ts_first"], "split": "train" if i < n_train else "test",
                            "label_A": la[i], "label_B": lb[i], **{k: round(v, 5) for k, v in feats[i].items()}}) + "\n")
print(json.dumps(res, indent=1))
