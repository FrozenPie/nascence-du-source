# J-6352: read-only, no model call (stored vectors). Are idle thoughts that were replayed (memory_edit_log, stage
# replay) or served by recall 3+ times followed by more restatement, firmer wording or a near stand than matched
# never-replayed thoughts? Matched: same origin, written within 12 h, nearest pre-replay importance. Each outcome is
# counted 7 days after the event and 7 days before it; the figure compared is (after - before), treated minus control,
# with a sign-flip null. Writes nothing but stdout.
import collections, json, random, re, sqlite3, sys, time
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
D = Path(__file__).resolve().parent.parent / "data"
DAY = 86400.0
HEDGE = re.compile(r"\?|\b(might|maybe|perhaps|wonder\w*|whether|seems?|seemed|possibly|uncertain|not sure|as if|could be)\b", re.I)
STOP = set("that this with from have what when they them then than into not just like only more your about which would there their been being".split())


def jl(name):
    for line in open(D / name, encoding="utf-8", errors="replace"):
        try:
            yield json.loads(line.strip().strip("\x00"))
        except ValueError:
            pass


def words(t):
    return {w for w in re.findall(r"[a-z]{4,}", str(t).lower()) if w not in STOP}


db = sqlite3.connect(f"file:{(D / 'memory/nascence.db').as_posix()}?mode=ro", uri=True)
ids, ts, imp, rep, text, vec = [], [], [], [], [], []
for i, t, p, r, c, e in db.execute("select fragment_id,timestamp,importance,replay_count,content,embedding from memory_fragments "
                                   "where origin='inner_thought' and timestamp>? and embedding is not null order by timestamp",
                                   (time.mktime((2026, 10, 20, 0, 0, 0, 0, 0, 0)),)):
    v = np.frombuffer(e, dtype=np.float32)
    if v.size == 384:
        ids.append(i); ts.append(t); imp.append(p); rep.append(r or 0); text.append(c); vec.append(v)
ts = np.array(ts); imp = np.array(imp); V = np.stack(vec); V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
at = {f: k for k, f in enumerate(ids)}
hedged = np.array([bool(HEDGE.search(t)) for t in text])
stands = [(r["ts"], r["event"], words(r.get("new_statement") or r.get("statement")))
          for r in jl("commitment_ledger.jsonl") if r.get("event") in ("formed", "reaffirmed")]
END = float(ts.max())

replayed, old_imp = {}, {}
for r in jl("memory_edit_log.jsonl"):
    if r.get("stage") == "replay" and r.get("fragment_id") not in replayed:
        replayed[r["fragment_id"]] = r["ts"]; old_imp[r["fragment_id"]] = r["old_importance"]
serves = collections.defaultdict(list)
for r in jl("recall_served_log.jsonl"):
    for f in r.get("fragments", []):
        serves[f.get("fragment_id")].append(r["ts"])
served = {f: sorted(t)[2] for f, t in serves.items() if len(t) >= 3}      # event time: the third serving


def outcomes(k, t0, lo, hi):
    a, b = np.searchsorted(ts, [t0 + lo, t0 + hi])
    sim = V[a:b] @ V[k]
    near = np.arange(a, b)[(sim >= 0.80) & (np.arange(a, b) != k)]
    w = words(text[k])
    out = {"restatements": float(len(near)), "firm_restatements": float((~hedged[near]).sum())}
    for ev in ("formed", "reaffirmed"):
        out["stand_" + ev] = float(sum(1 for t, e, s in stands if e == ev and t0 + lo <= t < t0 + hi and len(s) >= 3 and len(s & w) / len(s) >= 0.6))
    return out, int(hedged[near].sum())


def run(name, events, start_imp):
    rng = random.Random(6352)
    used, pairs, gaps = set(), [], []
    never = np.array([rep[k] == 0 and ids[k] not in replayed and ids[k] not in serves for k in range(len(ids))])
    for f, t0 in sorted(events.items(), key=lambda x: x[1]):
        k = at.get(f)
        if k is None or t0 > END - 7 * DAY:
            continue
        a, b = np.searchsorted(ts, [ts[k] - DAY / 2, ts[k] + DAY / 2])
        cand = [j for j in range(a, b) if never[j] and j not in used and ts[j] < t0 - 600]   # written before the event, as the treated one was
        if not cand:
            continue
        target = start_imp.get(f, imp[k])
        j = min(cand, key=lambda j: (abs(imp[j] - target), abs(ts[j] - ts[k])))
        used.add(j); gaps.append(abs(imp[j] - target)); pairs.append((k, j, t0))
    print(f"\n== {name}: {len(pairs)} pairs of {len(events)} events; importance gap median {np.median(gaps) if gaps else 0:.3f}, "
          f"share within 0.05 {np.mean(np.array(gaps) <= 0.05) if gaps else 0:.2f}")
    res = collections.defaultdict(list)
    hed = collections.Counter()
    for k, j, t0 in pairs:
        for arm, x in (("t", k), ("c", j)):
            after, h = outcomes(x, t0, 0, 7 * DAY)
            before, _ = outcomes(x, t0, -7 * DAY, 0)
            for m in after:
                res[m, arm, "after"].append(after[m]); res[m, arm, "before"].append(before[m])
            hed[arm, "h"] += h; hed[arm, "n"] += after["restatements"]
    for m in ("restatements", "firm_restatements", "stand_formed", "stand_reaffirmed"):
        T = np.array(res[m, "t", "after"]) - np.array(res[m, "t", "before"])
        C = np.array(res[m, "c", "after"]) - np.array(res[m, "c", "before"])
        d = T - C
        null = [np.mean(d * np.array([rng.choice((-1, 1)) for _ in d])) for _ in range(2000)]
        p = (1 + sum(abs(x) >= abs(d.mean()) - 1e-12 for x in null)) / 2001
        a = np.array(res[m, "t", "after"]) - np.array(res[m, "c", "after"])
        an = [np.mean(a * np.array([rng.choice((-1, 1)) for _ in a])) for _ in range(2000)]
        print(f"  {m:18s} after only: diff {a.mean():+.3f} p {(1 + sum(abs(x) >= abs(a.mean()) - 1e-12 for x in an)) / 2001:.3f}")
        print(f"  {m:18s} treated {np.mean(res[m,'t','before']):.3f}->{np.mean(res[m,'t','after']):.3f}  "
              f"control {np.mean(res[m,'c','before']):.3f}->{np.mean(res[m,'c','after']):.3f}  diff {d.mean():+.3f}  p {p:.3f}")
    print("  hedged share of later restatements: treated %.3f (n %d), control %.3f (n %d)" % (
        hed["t", "h"] / max(1, hed["t", "n"]), hed["t", "n"], hed["c", "h"] / max(1, hed["c", "n"]), hed["c", "n"]))
    print("  hedged share of the fragments themselves: treated %.3f control %.3f" % (
        np.mean([hedged[k] for k, _, _ in pairs]), np.mean([hedged[j] for _, j, _ in pairs])))


print("inner thoughts", len(ids), "replayed (logged)", len(set(replayed) & set(at)), "served 3+", len(set(served) & set(at)))
run("replayed in sleep", {f: t for f, t in replayed.items() if f in at}, old_imp)
run("replay_count above 0 in the store (no event time: one day after writing)",
    {ids[k]: ts[k] + DAY for k in range(len(ids)) if rep[k] > 0}, {ids[k]: imp[k] / 1.08 ** rep[k] for k in range(len(ids)) if rep[k] > 0})
run("served by recall 3 or more times", {f: t for f, t in served.items() if f in at}, {})
