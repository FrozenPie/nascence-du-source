"""Phase 0 rows-per-unit census over every shadow/evidence log named in a job gate (J-5268, D-0902, I-0176).

Read-only on data/. Writes only docs/reviews/rows_per_unit_census.md (or --out). Never runs a model.

Scope: every gate.file in docs/job_queue.jsonl whose job is open / in_progress, or done within --days (default 14).
Per log: rows, unit used (cycle id if the rows carry one, else local day), rows per unit (mean/median/p95/max),
share of rows in the largest single unit, share of rows in the busiest --window seconds (default 300), rows per boot
(boots = 'Identity loaded' lines of data/nascence.log), share of rows written before the latest boot, and share of
rows on days that contain a boot.

Burst log = busiest-window share >= --burst-share (default 0.25) with >=20 rows, OR p95 rows per cycle id >= 5.
"""
import argparse, bisect, collections, datetime as dt, json, os, re, statistics, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN_FILES = {  # file gates of the eight known burst reads (J-3337, J-3663, J-3936, J-4001, J-2222, J-3938)
    "data/grounding_injection_shadow.jsonl", "data/recall_served_log.jsonl", "data/symbolic_reading_log.jsonl",
    "data/judge_inputs_log.jsonl", "data/guidance_classify_log.jsonl", "data/logs/wager_curiosity_shadow.jsonl"}
CYCLE_KEYS = ("cycle", "cycle_id", "cid", "cycle_n", "cycle_num", "cycle_idx")
TS_KEYS = ("ts", "timestamp", "time", "t", "created", "at", "wall_ts")
SKIP = {"data/nascence.log", "docs/job_queue.jsonl"}

try:
    import orjson
    _loads = orjson.loads
except Exception:
    _loads = json.loads


def to_epoch(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if v > 1e8 else None
    if isinstance(v, str) and len(v) >= 10:
        try:
            d = dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
            return d.timestamp()
        except Exception:
            return None
    return None


def boots():
    out = []
    pat = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+ .*Identity loaded")
    with open(os.path.join(ROOT, "data/nascence.log"), encoding="utf-8", errors="replace") as f:
        for line in f:
            if "Identity loaded" in line:
                m = pat.match(line)
                if m:
                    out.append(time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")))
    return sorted(out)


def gate_files(days):
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).isoformat()
    files = collections.defaultdict(set)
    for line in open(os.path.join(ROOT, "docs/job_queue.jsonl"), encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        g = r.get("gate") or {}
        f = g.get("file")
        if not f:
            continue
        f = os.path.normpath(f).replace("\\", "/")
        if f.startswith("docs/../"):
            f = f[8:]
        if r["status"] in ("open", "in_progress") or (r["status"] == "done" and (r.get("done_at") or "") >= cutoff):
            files[f].add(r["id"])
    return files


def analyse(path, boot_list, window):
    stamps, cyc, n = [], collections.Counter(), 0
    with open(path, "rb") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = _loads(raw)
            except Exception:
                continue
            if not isinstance(row, dict):
                continue
            n += 1
            ts = None
            for k in TS_KEYS:
                if k in row:
                    ts = to_epoch(row[k])
                    if ts:
                        break
            if ts:
                stamps.append(ts)
            for k in CYCLE_KEYS:
                if k in row and row[k] not in (None, ""):
                    cyc[str(row[k])] += 1
                    break
    res = {"rows": n, "with_ts": len(stamps)}
    if not n:
        return res
    stamps.sort()
    days = collections.Counter(time.strftime("%Y-%m-%d", time.localtime(s)) for s in stamps)
    if sum(cyc.values()) >= 0.5 * n and len(cyc) >= 3:
        unit, counts = "cycle", cyc
    elif stamps:
        unit, counts = "day", days
    else:
        unit, counts = "none", collections.Counter()
    res["unit"] = unit
    if counts:
        vals = sorted(counts.values())
        res["units"] = len(vals)
        res["mean_per_unit"] = round(sum(vals) / len(vals), 2)
        res["median_per_unit"] = statistics.median(vals)
        res["p95_per_unit"] = vals[min(len(vals) - 1, int(0.95 * len(vals)))]
        res["max_per_unit"] = vals[-1]
        res["largest_unit_share"] = round(vals[-1] / sum(vals), 3)
    if stamps:
        res["first"] = time.strftime("%m-%d %H:%M", time.localtime(stamps[0]))
        res["last"] = time.strftime("%m-%d %H:%M", time.localtime(stamps[-1]))
        best, j = 0, 0
        for i, s in enumerate(stamps):
            while s - stamps[j] > window:
                j += 1
            best = max(best, i - j + 1)
        res["window_share"] = round(best / len(stamps), 3)
        res["window_rows"] = best
        per_boot = collections.Counter(bisect.bisect_right(boot_list, s) for s in stamps)
        res["boots_spanned"] = len(per_boot)
        res["top_boot_share"] = round(max(per_boot.values()) / len(stamps), 3)
        lb = boot_list[-1]
        res["rows_since_latest_boot"] = sum(1 for s in stamps if s >= lb)
        res["pre_latest_boot_share"] = round(sum(1 for s in stamps if s < lb) / len(stamps), 3)
        bdays = {time.strftime("%Y-%m-%d", time.localtime(b)) for b in boot_list}
        res["restart_day_share"] = round(sum(c for d, c in days.items() if d in bdays) / len(stamps), 3)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--window", type=int, default=300)
    ap.add_argument("--burst-share", type=float, default=0.25)
    ap.add_argument("--out", default=os.path.join(ROOT, "docs/reviews/rows_per_unit_census.md"))
    a = ap.parse_args()
    bl = boots()
    gf = gate_files(a.days)
    results = []
    for f in sorted(gf):
        if f in SKIP:
            continue
        p = os.path.join(ROOT, f)
        if not os.path.isfile(p) or not f.endswith(".jsonl"):
            results.append((f, sorted(gf[f]), None))
            continue
        results.append((f, sorted(gf[f]), analyse(p, bl, a.window)))
    bursts = []
    for f, jobs, r in results:
        if not r or r.get("rows", 0) < 20:
            continue
        w = r.get("window_share", 0) >= a.burst_share
        m = r.get("unit") == "cycle" and r.get("p95_per_unit", 0) >= 5
        sk = (r.get("max_per_unit", 0) >= 50 and r.get("max_per_unit", 0) >= 10 * max(1, r.get("median_per_unit", 1))
              and r.get("largest_unit_share", 0) >= 0.10)
        r["burst"] = w or m or sk
        r["why"] = "+".join(x for x, c in (("window", w), ("multi-row-cycle", m), ("skewed-unit", sk)) if c)
        if r["burst"]:
            bursts.append((f, jobs, r))
    further = [b for b in bursts if b[0] not in KNOWN_FILES]
    L = ["# Rows-per-unit census (J-5268, D-0902 Phase 0)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')} by scripts/rows_per_unit_census.py. Read-only on data/. "
         f"Scope: {len(results)} gate files from open/in_progress jobs or jobs done in the last {a.days} days. "
         f"Boots read from nascence.log 'Identity loaded' lines: {len(bl)}; latest {time.strftime('%m-%d %H:%M', time.localtime(bl[-1]))}.", "",
         f"Burst log = busiest {a.window}s window holds >= {a.burst_share:.0%} of rows (>=20 rows), or p95 rows per cycle id >= 5 (cycle unit needs >=3 distinct ids), or one unit holds >=10% of rows and >=10x the median unit (max >=50).", "",
         f"## Burst logs ({len(bursts)}; {len(further)} beyond the six file-gated known reads)", "",
         "| log | jobs | rows | unit | median/unit | max/unit | busiest-window share | why | known |", "|---|---|---|---|---|---|---|---|---|"]
    for f, jobs, r in sorted(bursts, key=lambda b: -b[2].get("window_share", 0)):
        L.append(f"| {f} | {','.join(jobs)} | {r['rows']} | {r.get('unit')} | {r.get('median_per_unit')} | {r.get('max_per_unit')} | {r.get('window_share')} | {r['why']} | {'known' if f in KNOWN_FILES else 'NEW'} |")
    L += ["", "## All gate logs", "",
          "| log | jobs | rows | unit | units | mean | p95 | max | largest-unit share | window share | boots | pre-latest-boot share | rows since latest boot | restart-day share | span |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for f, jobs, r in results:
        if r is None:
            L.append(f"| {f} | {','.join(jobs)} | missing or not jsonl | | | | | | | | | | | |")
            continue
        L.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            f, ",".join(jobs), r["rows"], r.get("unit", ""), r.get("units", ""), r.get("mean_per_unit", ""),
            r.get("p95_per_unit", ""), r.get("max_per_unit", ""), r.get("largest_unit_share", ""), r.get("window_share", ""),
            r.get("boots_spanned", ""), r.get("pre_latest_boot_share", ""), r.get("rows_since_latest_boot", ""), r.get("restart_day_share", ""),
            f"{r.get('first','')}..{r.get('last','')}"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"gate files {len(results)}, burst logs {len(bursts)}, further beyond known {len(further)}; wrote {a.out}")
    for f, jobs, r in further:
        print("NEW", f, r.get("window_share"), r["why"])


if __name__ == "__main__":
    main()
