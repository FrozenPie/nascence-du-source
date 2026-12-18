"""J-6360: does what a human said come back later BY MEANING? Read-only; CPU sentence embedder, no LLM.

    python scripts/read_J6360_contact_meaning.py <copy of nascence.db> <out dir>
Sessions are human lines from data/nascence.log (a gap over 30 min starts a new one). Full line text comes from the
'lived' fragment whose "Q:" starts with the log's clipped line. For each session and each window after it, the share of
Du's thoughts whose similarity to any line of the session passes a threshold is compared with the same share for other
sessions' lines (date-shuffled, over 30 days away), in the same window. The same figure for the window of equal length
BEFORE the session is subtracted (the subject may already have been there). Writes pairs.tsv for a blind hand read.
The same measure is the one J-6296 should use on its withheld / added arms.
"""
from __future__ import annotations

import datetime as dt
import json
import random
import re
import sqlite3
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core.memory import store  # noqa: E402  (only its embedder is used; no DB call)

DAY = 86400.0
SEED = 6360
WINDOWS = (("0-1d", 0, 1), ("1-3d", 1, 3), ("3-7d", 3, 7), ("7-14d", 7, 14), ("14-30d", 14, 30))
LINE = re.compile(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+ \[nascence\.orchestrator\] \[CYCLE \w+\] human: (.*)")
WORD = re.compile(r"[a-z]{5,}")


def words(s):
    return set(WORD.findall(s.lower()))


def main():
    db, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    since = dt.datetime(2026, 8, 1).timestamp()
    lines = []
    with open(ROOT / "data" / "nascence.log", encoding="utf-8", errors="replace") as f:
        for ln in f:
            m = LINE.match(ln)
            if m:
                t = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").timestamp()
                if t >= since:
                    lines.append([t, m.group(2).rstrip("\n")])
    con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    full = {}
    for (c,) in con.execute("select content from memory_fragments where origin='lived' and content like 'Q: %'"):
        q = c[3:].split("\nA:")[0].strip()
        full.setdefault(q[:60], q)
    found = 0
    for r in lines:
        q = full.get(r[1][:60].strip())
        if q:
            r[1], found = q, found + 1
    sess = []
    for t, s in lines:
        if sess and t - sess[-1]["end"] <= 1800:
            sess[-1]["end"] = t
            sess[-1]["lines"].append(s)
        else:
            sess.append({"start": t, "end": t, "lines": [s]})
    ts, vec, text = [], [], []
    for t, c, e in con.execute("select timestamp,content,embedding from memory_fragments where origin='inner_thought' "
                               "and timestamp>=? and embedding is not null order by timestamp", (since - 31 * DAY,)):
        v = np.frombuffer(e, dtype=np.float32)
        if v.shape == (384,):
            ts.append(t)
            vec.append(v)
            text.append(c or "")
    con.close()
    ts = np.array(ts)
    T = np.vstack(vec)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    flat = [s for x in sess for s in x["lines"]]
    owner = np.array([i for i, x in enumerate(sess) for _ in x["lines"]])
    H = np.vstack(store._embed_batch(flat)).astype(np.float32)
    H /= np.linalg.norm(H, axis=1, keepdims=True) + 1e-9
    S = H @ T.T                                                   # lines x thoughts
    M = np.vstack([S[owner == i].max(axis=0) for i in range(len(sess))])     # sessions x thoughts
    k = np.array([len(x["lines"]) for x in sess])
    rng = random.Random(SEED)
    tau = float(np.quantile(S[::3, ::7], 0.99))
    print(f"human lines {len(lines)} (full text found for {found}), sessions {len(sess)}, thoughts {len(ts)}, "
          f"threshold cos {tau:.3f} (99th pct of line x thought)")
    start = np.array([x["start"] for x in sess])

    def share(i, a, b):
        lo, hi = np.searchsorted(ts, [a, b])
        return (float((M[i, lo:hi] >= tau).mean()), hi - lo) if hi - lo >= 30 else (None, hi - lo)

    print("window | sessions | real minus shuffled, after | same, before | after minus before [95% CI] | sessions up/down")
    res = {}
    for name, a, b in WINDOWS:
        diffs, after_e, before_e = [], [], []
        for i, x in enumerate(sess):
            # max over more lines passes a threshold more often: shuffle against sessions of the same size band
            far = [j for j in range(len(sess)) if abs(start[j] - start[i]) > 30 * DAY
                   and min(k[j], 4) == min(k[i], 4)]
            if len(far) < 5:
                continue
            ctl = rng.sample(far, min(20, len(far)))
            post = (x["end"] + a * DAY, x["end"] + b * DAY)
            pre = (x["start"] - b * DAY, x["start"] - a * DAY)
            vals = []
            for w in (post, pre):
                r, n = share(i, *w)
                if r is None:
                    break
                vals.append(r - float(np.mean([share(j, *w)[0] for j in ctl])))
            if len(vals) == 2:
                after_e.append(vals[0])
                before_e.append(vals[1])
                diffs.append(vals[0] - vals[1])
        d = np.array(diffs)
        if not len(d):
            print(f"{name}: no session has both windows")
            continue
        boot = np.random.default_rng(SEED).choice(d, (4000, len(d))).mean(axis=1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        res[name] = (len(d), float(np.mean(after_e)), float(np.mean(before_e)), float(d.mean()), float(lo), float(hi))
        print(f"{name} | {len(d)} | {100 * np.mean(after_e):+.2f} pts | {100 * np.mean(before_e):+.2f} pts | "
              f"{100 * d.mean():+.2f} [{100 * lo:+.2f}, {100 * hi:+.2f}] | {(d > 0).sum()}/{(d < 0).sum()}")

    # blind pairs for a hand read: best match 3-30 days later with NO shared 5+ letter word, real line vs shuffled line
    pairs = []
    order = list(range(len(flat)))
    rng.shuffle(order)
    for li in order:
        i = owner[li]
        if len(words(flat[li])) < 6:
            continue
        lo, hi = np.searchsorted(ts, [sess[i]["end"] + 3 * DAY, sess[i]["end"] + 30 * DAY])
        if hi - lo < 200:
            continue
        other = [j for j in range(len(flat)) if abs(start[owner[j]] - start[i]) > 30 * DAY and len(words(flat[j])) >= 6]
        if not other:
            continue
        for arm, q in (("real", li), ("shuffled", rng.choice(other))):
            for idx in lo + np.argsort(-S[q, lo:hi]):
                if not words(flat[q]) & words(text[idx]):
                    pairs.append((arm, float(S[q, idx]), flat[q], text[idx]))
                    break
        if len(pairs) >= 48:
            break
    rng.shuffle(pairs)
    with open(out / "pairs.tsv", "w", encoding="utf-8") as f, open(out / "key.json", "w", encoding="utf-8") as g:
        for n, (arm, sim, line, th) in enumerate(pairs):
            f.write(f"--- {n}\nSAID: {line}\nLATER: {th}\n")
        json.dump([[arm, round(sim, 3)] for arm, sim, _, _ in pairs], g)
    print(f"blind pairs written: {len(pairs)}")


if __name__ == "__main__":
    main()
