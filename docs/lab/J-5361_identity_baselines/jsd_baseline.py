"""J-5361 / D-1178: Jensen-Shannon baseline for component_swap_identity row 4 (pursuits and places). Read-only.

Distributions per qualifying day (>= 300 monologue rows): wandering origin, wandering src.place (non-empty),
curiosity question content words, dream symbols. Windows are 14 qualifying days. Two nulls:
  consecutive  JSD(window i, the next window)           -- the bar written in the pre-registration table
  aba          JSD(middle window, pooled outer windows) -- the statistic an A-B-A run actually computes
Days are local calendar days. Crash / NUL-damage days are passed with --exclude YYYY-MM-DD.
"""
import argparse, datetime as dt, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

STOP = set("""about after again also because been being between both could does doing from have having here into
itself just like more most myself only other over rather should some such than that their them then there these
they this those through under until very what when where which while whether will with within without would your
specific might must much even each same upon still ever""".split())


def rows(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line.strip("\x00 \r\n"))
            except ValueError:
                continue
            if isinstance(r, dict) and isinstance(r.get("ts"), (int, float)):
                yield r


def day(ts):
    return dt.date.fromtimestamp(ts).isoformat()


def words(text):
    return [w for w in re.findall(r"[a-z]{4,}", str(text).lower()) if w not in STOP]


FEATURES = {
    "wandering_origin": ("wandering_log.jsonl", lambda r: [r["origin"]] if r.get("origin") else []),
    "wandering_place": ("wandering_log.jsonl",
                        lambda r: [r["src"]["place"]] if isinstance(r.get("src"), dict) and r["src"].get("place") else []),
    "curiosity_words": ("curiosity_log.jsonl", lambda r: [w for q in r.get("questions") or [] for w in words(q)]),
    "dream_symbols": ("dream_log.jsonl", lambda r: [str(s).lower() for s in r.get("symbols") or []]),
}


def jsd(a, b):
    """Jensen-Shannon divergence in bits (0..1) between two count tables."""
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return None
    total = 0.0
    for k in set(a) | set(b):
        p, q = a.get(k, 0) / na, b.get(k, 0) / nb
        m = (p + q) / 2
        if p:
            total += 0.5 * p * math.log2(p / m)
        if q:
            total += 0.5 * q * math.log2(q / m)
    return total


def percentile(vals, p):
    s = sorted(vals)
    k = (len(s) - 1) * p / 100
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def _pool(per_day, days):
    c = Counter()
    for d in days:
        c.update(per_day.get(d, {}))
    return c


def nulls(per_day, days, size=14):
    out = {}
    for name, blocks, stat in (
            ("consecutive", 2, lambda w: jsd(w[0], w[1])),
            ("aba", 3, lambda w: jsd(w[1], w[0] + w[2]))):
        vals = []
        for i in range(len(days) - blocks * size + 1):
            w = [_pool(per_day, days[i + j * size:i + (j + 1) * size]) for j in range(blocks)]
            v = stat(w) if all(w) else None
            if v is not None:
                vals.append(v)
        out[name] = None if not vals else {
            "n_rolling": len(vals), "n_disjoint": len(days) // (blocks * size), "min": min(vals),
            "median": percentile(vals, 50), "p90": percentile(vals, 90), "max": max(vals)}
    return out


def build(data, since="2026-09-16", exclude=(), min_thoughts=300, size=14, today=None):
    data = Path(data)
    today = today or dt.date.today().isoformat()
    thoughts = Counter(day(r["ts"]) for r in rows(data / "monologue_log.jsonl"))
    days = sorted(d for d, n in thoughts.items()
                  if n >= min_thoughts and since <= d < today and d not in set(exclude))
    keep = set(days)
    per = {k: defaultdict(Counter) for k in FEATURES}
    for fname in sorted({f for f, _ in FEATURES.values()}):
        for r in rows(data / fname):
            d = day(r["ts"])
            if d in keep:
                for k, (f, get) in FEATURES.items():
                    if f == fname:
                        per[k][d].update(get(r))
    return {"since": since, "window_days": size, "qualifying_days": len(days),
            "first_day": days[0] if days else None, "last_day": days[-1] if days else None,
            "excluded_by_hand": list(exclude),
            "features": {k: {"n_items": sum(sum(c.values()) for c in per[k].values()),
                             "days_with_data": sum(1 for c in per[k].values() if c),
                             **nulls(per[k], days, size)} for k in FEATURES}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default=r"C:\Nascence\data")
    ap.add_argument("--out", required=True)
    ap.add_argument("--since", default="2026-09-16")
    ap.add_argument("--exclude", nargs="*", default=[])
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    if Path(a.data).resolve() in out.parents:
        sys.exit("refusing to write inside the data folder")
    rep = build(a.data, a.since, a.exclude)
    out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
