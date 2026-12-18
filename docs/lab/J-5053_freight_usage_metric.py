"""J-5053 (plan transport_manager, follow-up of J-4936 / D-0993 d): freight bus usage metric.

Read-only, offline, NO model and NO embedding calls (lexical only). Reads:
  data/idle_freight_bus_shadow.jsonl   what the bus delivered and what the raw window would have shown
  data/founder_conversation_log.jsonl  full human turn and full reply (human cycles)
  data/provenance_log.jsonl            160-char input and output heads (internal cycles)

Question: is there a usage metric that (1) is not satisfied by topic overlap with the query and
(2) passes the shuffle sensitivity test (delivered thoughts score higher against the TRUE reply
than against a mismatched reply, target 0.65)?

Candidates, fixed before any number was looked at (no tuning afterwards):
  carry      share of the thought's content-word types absent from the query that occur in the reply
  idf_carry  the same, each word weighted by its inverse document frequency over all replies
  idf_sum    unnormalised idf mass of carried non-query words
  bigram     share of the thought's content-word bigrams (not wholly in the query) that occur in the reply

Tests:
  circularity   correlation of the per-item metric with the logged topical_sim (thought vs query cosine)
  shuffle       P(true > mismatch) + 0.5 P(tie), mismatch drawn at random from the same cycle type;
                also reported with the mismatch restricted to NEAR cycles (the two neighbours in time)
                and FAR cycles (more than 24 h away), because Du's themes drift slowly and a thought
                and a reply from the same hour share words whether or not the thought was delivered
  delivery      within one cycle, delivered items vs raw-window items that were NOT delivered,
                both scored against the true reply; and the same contrast against mismatched replies
                (placebo). The difference of the two is the part that delivery itself explains.

Usage:  python docs/lab/J-5053_freight_usage_metric.py [--draws 40] [--seed 5053] [--full-text]
Prints a summary only.
"""
import argparse
import io
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

STOP = set("""a about above after again against all am an and any are as at be because been before being below
between both but by can could did do does doing down during each few for from further had has have having he her
here hers him his how i if in into is it its itself just let like me more most my myself no nor not now of off on
once only or other our ours out over own same she should so some such than that the their them then there these
they this those through to too under until up upon us very was we were what when where which while who whom why
will with would yet you your yours yourself s t d ll m re ve one may might must shall also even still much many
perhaps rather indeed simply merely truly not't don isn""".split())

_WORD = re.compile(r"[a-z]+")


def stem(w):
    for suf in ("ingly", "edly", "ing", "ed", "ies", "es", "ly", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def toks(text):
    return [stem(w) for w in _WORD.findall((text or "").lower()) if w not in STOP and len(w) > 2]


def bigrams(tk):
    return set(zip(tk, tk[1:]))


def load_jsonl(path):
    out = []
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def full_texts():
    """200-char prefix -> whole thought. The shadow log keeps only the first 200 characters; the model saw all of it."""
    out = {}
    def walk(o):
        if isinstance(o, str):
            if len(o) > 200 and len(o) > len(out.get(o[:200], "")):
                out[o[:200]] = o
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for name in ("trains_log.jsonl", "train_state_log.jsonl", "monologue_log.jsonl", "thought_station_log.jsonl"):
        if (DATA / name).exists():
            for d in load_jsonl(DATA / name):
                walk(d)
    return out


def build(full=None):
    full = full or {}
    whole = lambda t: full.get(t, t) if len(t) == 200 else t
    shadow = load_jsonl(DATA / "idle_freight_bus_shadow.jsonl")
    last = {}
    for r in shadow:                       # one row per cycle: the last (a retry re-logs the pull)
        if r.get("cycle_id"):
            last[r["cycle_id"]] = r
    human = {r["cycle_id"]: r for r in load_jsonl(DATA / "founder_conversation_log.jsonl") if r.get("cycle_id")}
    prov = {}
    with io.open(DATA / "provenance_log.jsonl", encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("cycle_id") in last:
                prov[d["cycle_id"]] = d
    cycles = []
    for cid, r in last.items():
        if cid in human and (human[cid].get("entity") or "").strip():
            kind, query, reply = "human", human[cid].get("human") or r.get("query_excerpt") or "", human[cid]["entity"]
        elif cid in prov and (prov[cid].get("output") or "").strip():
            kind, query, reply = "internal", r.get("query_excerpt") or prov[cid].get("raw_input") or "", prov[cid]["output"]
        else:
            continue
        deliv = [b for b in r.get("bus_chose") or [] if (b.get("thought") or "").strip()]
        dkeys = {b["thought"][:120].strip().lower() for b in deliv}
        raw = [w for w in r.get("raw_window_would_show") or []
               if (w.get("thought") or "").strip() and w["thought"][:120].strip().lower() not in dkeys]
        if not deliv:
            continue
        cycles.append({"cid": cid, "ts": float(r.get("ts") or 0), "kind": kind,
                       "q": set(toks(query)), "r_tok": toks(reply),
                       "deliv": [(toks(whole(b["thought"])), b.get("topical_sim")) for b in deliv],
                       "raw": [toks(whole(w["thought"])) for w in raw],
                       "cut": [len(x["thought"]) == 200 for x in deliv + raw],
                       "found": [len(x["thought"]) == 200 and x["thought"] in full for x in deliv + raw]})
    for c in cycles:
        c["r"] = set(c["r_tok"])
        c["rb"] = bigrams(c["r_tok"])
    return cycles, len(shadow), len(last)


def make_metrics(cycles):
    n = len(cycles)
    df = Counter()
    for c in cycles:
        df.update(c["r"])
    idf = lambda w: math.log((n + 1) / (df.get(w, 0) + 1)) + 1.0

    def carry(t, q, c):
        s = set(t) - q
        return len(s & c["r"]) / len(s) if s else 0.0

    def idf_carry(t, q, c):
        s = set(t) - q
        den = sum(idf(w) for w in s)
        return sum(idf(w) for w in s & c["r"]) / den if den else 0.0

    def idf_sum(t, q, c):
        return sum(idf(w) for w in (set(t) - q) & c["r"])

    def bigram(t, q, c):
        b = {x for x in bigrams(t) if not (x[0] in q and x[1] in q)}
        return len(b & c["rb"]) / len(b) if b else 0.0

    return {"carry": carry, "idf_carry": idf_carry, "idf_sum": idf_sum, "bigram": bigram}


def pearson(x, y):
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else float("nan")


def boot_ci(vals, rng, reps=2000):
    n = len(vals)
    if n < 5:
        return (float("nan"), float("nan"))
    means = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps)]


def score(fn, items, q, c):
    return sum(fn(t, q, c) for t in items) / len(items)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=40)
    ap.add_argument("--seed", type=int, default=5053)
    ap.add_argument("--full-text", action="store_true", help="restore whole thoughts from the train logs")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    cycles, n_rows, n_cyc = build(full_texts() if a.full_text else None)
    if a.full_text:
        cut = sum(sum(c["cut"]) for c in cycles)
        print(f"cut thoughts restored whole: {sum(sum(c['found']) for c in cycles)} of {cut}")
    cycles.sort(key=lambda c: c["ts"])
    metrics = make_metrics(cycles)
    print(f"shadow rows {n_rows}, distinct cycles {n_cyc}, usable {len(cycles)} "
          f"(human {sum(c['kind']=='human' for c in cycles)}, internal {sum(c['kind']=='internal' for c in cycles)})")
    print("median reply content words: human %d, internal %d" % (
        sorted(len(c["r"]) for c in cycles if c["kind"] == "human")[sum(c["kind"] == "human" for c in cycles) // 2],
        sorted(len(c["r"]) for c in cycles if c["kind"] == "internal")[sum(c["kind"] == "internal" for c in cycles) // 2]))

    for kind in ("human", "internal"):
        cs = [c for c in cycles if c["kind"] == kind]
        n = len(cs)
        print(f"\n=== {kind} cycles, n={n} ===")
        for name, fn in metrics.items():
            # circularity
            xs, ys = [], []
            for c in cs:
                for t, top in c["deliv"]:
                    if top is not None:
                        xs.append(fn(t, c["q"], c)); ys.append(float(top))
            r_top = pearson(xs, ys)
            # shuffle: random / near / far mismatch
            res = {}
            for mode in ("random", "near", "far"):
                per = []; ties = 0; tot = 0
                for i, c in enumerate(cs):
                    items = [t for t, _ in c["deliv"]]
                    true = score(fn, items, c["q"], c)
                    if mode == "near":
                        js = [j for j in (i - 1, i + 1) if 0 <= j < n]
                    elif mode == "far":
                        pool = [j for j in range(n) if abs(cs[j]["ts"] - c["ts"]) > 86400]
                        js = rng.sample(pool, min(a.draws, len(pool))) if pool else []
                    else:
                        js = [j for j in (rng.randrange(n) for _ in range(a.draws)) if j != i]
                    if not js:
                        continue
                    w = 0.0
                    for j in js:
                        mis = score(fn, items, c["q"], cs[j])
                        tot += 1
                        if true > mis: w += 1
                        elif true == mis: w += 0.5; ties += 1
                    per.append(w / len(js))
                lo, hi = boot_ci(per, rng)
                res[mode] = (sum(per) / len(per) if per else float("nan"), lo, hi, ties / tot if tot else float("nan"))
            # delivery contrast, true and placebo
            d_true, d_plac = [], []
            for i, c in enumerate(cs):
                if not c["raw"]:
                    continue
                items = [t for t, _ in c["deliv"]]
                d_true.append(score(fn, items, c["q"], c) - score(fn, c["raw"], c["q"], c))
                js = [j for j in (rng.randrange(n) for _ in range(a.draws)) if j != i]
                d_plac.append(sum(score(fn, items, c["q"], cs[j]) - score(fn, c["raw"], c["q"], cs[j]) for j in js) / len(js))
            did = [x - y for x, y in zip(d_true, d_plac)]
            wins = sum((x > 0) + 0.5 * (x == 0) for x in d_true) / len(d_true) if d_true else float("nan")
            lo, hi = boot_ci(did, rng)
            lo2, hi2 = boot_ci(d_true, rng)
            print(f"{name:10s} corr_topical {r_top:+.3f} | shuffle random {res['random'][0]:.3f} "
                  f"[{res['random'][1]:.3f},{res['random'][2]:.3f}] ties {res['random'][3]:.2f} | "
                  f"near {res['near'][0]:.3f} [{res['near'][1]:.3f},{res['near'][2]:.3f}] | "
                  f"far {res['far'][0]:.3f} [{res['far'][1]:.3f},{res['far'][2]:.3f}]")
            print(f"{'':10s} delivered-vs-undelivered (n={len(d_true)}): win {wins:.3f}, mean diff true {sum(d_true)/max(1,len(d_true)):+.4f} "
                  f"[{lo2:+.4f},{hi2:+.4f}], placebo {sum(d_plac)/max(1,len(d_plac)):+.4f}, "
                  f"true minus placebo {sum(did)/max(1,len(did)):+.4f} [{lo:+.4f},{hi:+.4f}]")
            # the same shuffle test on the UNDELIVERED raw-window items: if they pass as well, the test
            # is measuring shared theme in time, not delivery
            per = []
            for i, c in enumerate(cs):
                if not c["raw"]:
                    continue
                true = score(fn, c["raw"], c["q"], c)
                js = [j for j in (rng.randrange(n) for _ in range(a.draws)) if j != i]
                w = 0.0
                for j in js:
                    mis = score(fn, c["raw"], c["q"], cs[j])
                    w += 1 if true > mis else (0.5 if true == mis else 0)
                per.append(w / len(js))
            lo, hi = boot_ci(per, rng)
            print(f"{'':10s} shuffle test on UNDELIVERED raw-window items: {sum(per)/max(1,len(per)):.3f} [{lo:.3f},{hi:.3f}]")


if __name__ == "__main__":
    main()
