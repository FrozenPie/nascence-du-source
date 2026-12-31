"""J-4561: why the Witness (core/lane2.py) ticks far below its 300 s cadence. READ-ONLY.

Reads data/lane2_shadow.jsonl (every loop iteration writes one row: a tick row, or a skip row with a reason)
and, with --log, streams data/nascence.log for boots and lane2 lines. Prints summaries only.

Usage: python scripts/witness_tick_drop_read.py [DATA_DIR] [--log] [--gaps]
Loader shape follows scripts/witness_cup_gate_silence_read.py (rows(), day(), iso()).
"""
import collections
import datetime
import json
import re
import statistics
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
FLAGS = {a for a in sys.argv[1:] if a.startswith("--")}
D = (ARGS[0] if ARGS else "C:/Nascence/data").rstrip("/\\") + "/"
UTC = datetime.timezone.utc
START = datetime.datetime(2026, 10, 28, tzinfo=UTC).timestamp()
TICK_S = 300.0
GAP_LONG = 900.0     # an inter-row gap above this is a hole in the loop, not a slow iteration


def rows(name):
    with open(D + name, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict):
                yield r


def day(ts):
    return datetime.datetime.fromtimestamp(ts, UTC).strftime("%m-%d")


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, UTC).strftime("%m-%d %H:%M:%S")


def kind_of(r):
    if r.get("kind") == "skip":
        return "skip:" + str(r.get("skip"))
    return str(r.get("kind") or "tick")


def load():
    out = []
    for r in rows("lane2_shadow.jsonl"):
        try:
            ts = float(r.get("ts") or 0)
        except Exception:
            continue
        if ts >= START:
            out.append((ts, r))
    out.sort(key=lambda x: x[0])
    return out


# rows that are one loop iteration each (run_forever -> tick() -> exactly one of these, then sleep TICK_S)
ITER_SKIPS = ("skip:asleep", "skip:no-percepts", "skip:prediction-waiting", "skip:prediction-waiting-field",
              "skip:no-output", "skip:tick-error")


def is_iteration(k):
    return k == "tick" or k in ITER_SKIPS


def main():
    data = load()
    print("rows since 10-28:", len(data), "first", iso(data[0][0]), "last", iso(data[-1][0]))
    kinds = collections.Counter(kind_of(r) for _, r in data)
    print("kinds:", dict(kinds))
    seats = collections.Counter((r.get("model"), r.get("seat") or r.get("base_url")) for _, r in data)
    print("model/seat values:", dict(seats))
    tick_keys = collections.Counter()
    for _, r in data:
        if kind_of(r) == "tick":
            tick_keys.update(r.keys())
    print("tick model keys present:", {k: v for k, v in tick_keys.items() if k in ("model", "seat", "run", "gen_s")})

    per = collections.defaultdict(lambda: collections.Counter())
    cause = collections.defaultdict(lambda: collections.Counter())
    gens = collections.defaultdict(list)
    retried = collections.defaultdict(lambda: collections.Counter())
    iters = [(ts, kind_of(r), r) for ts, r in data if is_iteration(kind_of(r))]
    for ts, k, r in iters:
        d = day(ts)
        per[d][k] += 1
        per[d]["iter"] += 1
        if k == "skip:no-output":
            cause[d][str(r.get("cause"))] += 1
        g = r.get("gen_s") if k == "tick" else r.get("ask_gen_s", r.get("gen_s"))
        if isinstance(g, (int, float)):
            gens[d].append(float(g))
        if k in ("tick", "skip:no-output") and "retried" in r:
            retried[d]["retried" if r.get("retried") else "single"] += 1
            if r.get("retried"):
                retried[d]["rescued" if k == "tick" else "retry_failed"] += 1
    # gap accounting: time not covered by iterations
    hole = collections.Counter()
    holes = []
    gaps_norm = collections.defaultdict(list)
    for (a, ka, _), (b, kb, _) in zip(iters, iters[1:]):
        g = b - a
        if g > GAP_LONG:
            holes.append((a, b, g, ka, kb))
            hole[day(a)] += g
        else:
            gaps_norm[day(b)].append(g)

    print()
    print("PER DAY (UTC). iter = loop iterations logged; nominal 288 at 300 s, about 240 at the measured 361 s.")
    print("day   iter tick asleep no-out waitP waitF noperc err | hole_h | med_gap_s | gen_s med/p95/max | no-output cause")
    for d in sorted(per):
        c = per[d]
        g = sorted(gens[d])
        gm = "%5.1f/%5.1f/%5.1f" % (statistics.median(g), g[int(0.95 * (len(g) - 1))], g[-1]) if g else "   -"
        mg = "%5.0f" % statistics.median(gaps_norm[d]) if gaps_norm[d] else "    -"
        print("%s %4d %4d %6d %6d %5d %5d %6d %3d | %6.1f | %s | %s | %s" % (
            d, c["iter"], c["tick"], c["skip:asleep"], c["skip:no-output"], c["skip:prediction-waiting"],
            c["skip:prediction-waiting-field"], c["skip:no-percepts"], c["skip:tick-error"],
            hole[d] / 3600.0, mg, gm, dict(cause[d])))
    print()
    print("RETRY (D-0414b) per day: first-call empties retried, rescued vs retry_failed")
    for d in sorted(retried):
        print(d, dict(retried[d]))

    if "--gaps" in FLAGS:
        print()
        print("HOLES > %d s between consecutive loop iterations: %d, total %.1f h" % (
            GAP_LONG, len(holes), sum(h[2] for h in holes) / 3600.0))
        for a, b, g, ka, kb in sorted(holes, key=lambda h: -h[2])[:40]:
            print("  %s -> %s  %7.1f h  after %s, before %s" % (iso(a), iso(b), g / 3600.0, ka, kb))
        # asleep runs: consecutive asleep skips
        print()
        runs = []
        cur = None
        for ts, k, _ in iters:
            if k == "skip:asleep":
                cur = [ts, ts, 1] if cur is None else [cur[0], ts, cur[2] + 1]
            elif cur is not None:
                runs.append(cur)
                cur = None
        if cur:
            runs.append(cur)
        byday = collections.defaultdict(float)
        for a, b, n in runs:
            byday[day(a)] += (b - a + TICK_S)
        print("ASLEEP runs: %d; hours asleep per day (by run start):" % len(runs))
        print("  " + "  ".join("%s %.1f" % (d, byday[d] / 3600.0) for d in sorted(byday)))
        print("  longest asleep runs:")
        for a, b, n in sorted(runs, key=lambda r: -(r[1] - r[0]))[:12]:
            print("    %s -> %s  %.1f h  %d rows" % (iso(a), iso(b), (b - a) / 3600.0, n))

    if "--samples" in FLAGS:
        print()
        print("SAMPLE no-output rows (last 6), selected keys:")
        no = [(ts, r) for ts, k, r in iters if k == "skip:no-output"]
        for ts, r in no[-6:]:
            keep = {k: r.get(k) for k in ("cause", "ask_gen_s", "gen_s", "retried", "retry_cause", "retry_gen_s",
                                          "model", "seat", "reply_sample", "reply", "eval_count", "done_reason")
                    if k in r}
            print(" ", iso(ts), json.dumps(keep)[:400])
        print("keys on a no-output row:", sorted(no[-1][1].keys()) if no else None)
        ticks = [(ts, r) for ts, k, r in iters if k == "tick"]
        print("keys on a tick row (first 60):", sorted(ticks[-1][1].keys())[:60] if ticks else None)

    if "--eras" in FLAGS:
        eras(iters)
    if "--load" in FLAGS:
        ramses_load(iters)
    if "--empties" in FLAGS:
        empties(iters)
    if "--log" in FLAGS:
        scan_log()


AVOID_MARK = "(For the wonder only:"      # J-3965 payload addendum, core/lane2.py wonder_avoid_line


def _pct(a, b):
    return "%3.0f%%" % (100.0 * a / b) if b else "  - "


def eras(iters):
    """One era = one uptime (rows between holes > GAP_LONG). Model-call outcomes per era."""
    segs, cur = [], [iters[0]]
    for prev, nxt in zip(iters, iters[1:]):
        if nxt[0] - prev[0] > GAP_LONG:
            segs.append(cur)
            cur = []
        cur.append(nxt)
    segs.append(cur)
    print()
    print("PER UPTIME (UTC start). asks = tick + no-output. first-call: ok / empty (retried) / timeout / other.")
    print("start          hours iter asleep asks | ok1  empty1 tmo1 oth1 | retry: n rescued empty tmo | ticks/ask |"
          " gen_s ok1 med | elapsed tmo med | avoid-line in no-output payload | payload_chars med")
    for seg in segs:
        asks = [(ts, k, r) for ts, k, r in seg if k in ("tick", "skip:no-output")]
        if not asks:
            continue
        n = len(asks)
        ok1 = [r for _, k, r in asks if k == "tick" and not r.get("retried")]
        emp1 = [(k, r) for _, k, r in asks if r.get("retried")]
        tmo1 = [r for _, k, r in asks if k == "skip:no-output" and not r.get("retried") and r.get("cause") == "timeout"]
        oth1 = n - len(ok1) - len(emp1) - len(tmo1)
        resc = sum(1 for k, _ in emp1 if k == "tick")
        r_emp = sum(1 for k, r in emp1 if k != "tick" and r.get("retry_cause") == "empty")
        r_tmo = sum(1 for k, r in emp1 if k != "tick" and r.get("retry_cause") == "timeout")
        g = sorted(float(r["gen_s"]) for r in ok1 if isinstance(r.get("gen_s"), (int, float)))
        el = sorted(float(r["elapsed_s"]) for r in tmo1 if isinstance(r.get("elapsed_s"), (int, float)))
        no = [r for _, k, r in asks if k == "skip:no-output"]
        av = sum(1 for r in no if AVOID_MARK in str(r.get("payload") or ""))
        pc = sorted(int(r["payload_chars"]) for r in no if isinstance(r.get("payload_chars"), int))
        ticks = sum(1 for _, k, _ in asks if k == "tick")
        print("%s %5.1f %4d %6d %4d | %s  %s  %s %s | %3d %s %s %s | %s | %5s | %5s | %3d/%3d | %s" % (
            iso(seg[0][0]), (seg[-1][0] - seg[0][0]) / 3600.0, len(seg),
            sum(1 for _, k, _ in seg if k == "skip:asleep"), n,
            _pct(len(ok1), n), _pct(len(emp1), n), _pct(len(tmo1), n), _pct(oth1, n),
            len(emp1), _pct(resc, len(emp1)), _pct(r_emp, len(emp1)), _pct(r_tmo, len(emp1)),
            _pct(ticks, n),
            "%.1f" % statistics.median(g) if g else "-",
            "%.1f" % statistics.median(el) if el else "-",
            av, len(no), "%d" % statistics.median(pc) if pc else "-"))
    # distribution of first-call ok gen_s before / after the 11-12 boot, and timeouts' near-miss shape
    cut = datetime.datetime(2026, 11, 12, tzinfo=UTC).timestamp()
    for name, sel in (("before 11-12", lambda t: t < cut), ("from 11-12", lambda t: t >= cut)):
        g = sorted(float(r["gen_s"]) for ts, k, r in iters
                   if k == "tick" and not r.get("retried") and sel(ts) and isinstance(r.get("gen_s"), (int, float)))
        if g:
            q = lambda p: g[int(p * (len(g) - 1))]
            print("gen_s of first-call-ok ticks %s: n=%d p10 %.1f p50 %.1f p90 %.1f max %.1f; share > 60 s %s" % (
                name, len(g), q(0.1), q(0.5), q(0.9), g[-1], _pct(sum(1 for x in g if x > 60), len(g))))


def _ts(s):
    return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=UTC).timestamp()


PHASES = (("A 10-29..11-10", START, _ts("2026-11-11 00:00")),
          ("B 11-12..11-14 08:36", _ts("2026-11-11 00:00"), _ts("2026-11-14 08:45")),
          ("C from 11-14 08:55", _ts("2026-11-14 08:45"), 9e12))


def _field(text, name):
    m = re.search(r"^- " + re.escape(name) + r": (.*)$", text or "", re.M)
    return m.group(1).strip() if m else None


def empties(iters):
    """What the first-call empty rate depends on: phase, place, the J-3965 avoid line, the previous ask, speed."""
    asks = []
    for ts, k, r in iters:
        if k not in ("tick", "skip:no-output"):
            continue
        text = str(r.get("payload") or r.get("percept_lines") or "")
        first = "empty" if r.get("retried") else ("ok" if k == "tick" else str(r.get("cause")))
        asks.append({"ts": ts, "k": k, "r": r, "text": text, "first": first,
                     "place": _field(text, "place"), "daylight": _field(text, "daylight"),
                     "n_sounds": len((_field(text, "sounds") or "").split(", ")) if _field(text, "sounds") else 0,
                     "phase": next((n for n, a, b in PHASES if a <= ts < b), "?")})
    # the avoid arm is logged on the wonder row (ticks only); on no-output rows it is visible in the payload
    arm = {}
    try:
        for w in rows("lane2_would_ask.jsonl"):
            if "avoid_arm" in w:
                arm[round(float(w.get("ts") or 0))] = (bool(w.get("avoid_arm")), bool(w.get("avoid_terms")))
    except OSError:
        print("no lane2_would_ask.jsonl")
    print()
    print("FIRST-CALL OUTCOME by phase (asks that reached the model):")
    for name, _, _ in PHASES:
        a = [x for x in asks if x["phase"] == name]
        n = len(a)
        c = collections.Counter(x["first"] for x in a)
        e = [x for x in a if x["first"] == "empty"]
        resc = sum(1 for x in e if x["k"] == "tick")
        print("  %-22s asks %4d  ok %s empty %s timeout %s http %s | retry rescued %s of %d | completed ticks %s" % (
            name, n, _pct(c["ok"], n), _pct(c["empty"], n), _pct(c["timeout"], n), _pct(c["http"], n),
            _pct(resc, len(e)), len(e), _pct(sum(1 for x in a if x["k"] == "tick"), n)))
    print()
    print("first-call EMPTY rate by place and phase (n asks):")
    places = [p for p, _ in collections.Counter(x["place"] for x in asks).most_common(8)]
    for p in places:
        cells = []
        for name, _, _ in PHASES:
            a = [x for x in asks if x["phase"] == name and x["place"] == p]
            cells.append("%s n=%-4d" % (_pct(sum(1 for x in a if x["first"] == "empty"), len(a)), len(a)))
        print("  %-10s " % p + " | ".join(cells))
    print("place mix by phase:")
    for name, _, _ in PHASES:
        a = [x for x in asks if x["phase"] == name]
        c = collections.Counter(x["place"] for x in a)
        print("  %-22s " % name + "  ".join("%s %s" % (p, _pct(v, len(a))) for p, v in c.most_common(6)))
    print("first-call EMPTY rate by number of sounds listed, by phase:")
    for name, _, _ in PHASES:
        a = [x for x in asks if x["phase"] == name]
        out = []
        for lo, hi in ((0, 3), (4, 8), (9, 13), (14, 99)):
            b = [x for x in a if lo <= x["n_sounds"] <= hi]
            out.append("%d-%d: %s n=%d" % (lo, hi, _pct(sum(1 for x in b if x["first"] == "empty"), len(b)), len(b)))
        print("  %-22s " % name + " | ".join(out))
    # avoid line (phase C only)
    c_asks = [x for x in asks if x["phase"].startswith("C")]
    with_line = [x for x in c_asks if x["k"] != "tick" and AVOID_MARK in x["text"]]
    no_line = [x for x in c_asks if x["k"] != "tick" and AVOID_MARK not in x["text"]]
    t_line = t_noline = t_unknown = 0
    t_line_retried = t_noline_retried = 0
    for x in c_asks:
        if x["k"] != "tick":
            continue
        hit = None
        for d in (0, -1, 1, -2, 2):
            if round(x["ts"]) + d in arm:
                hit = arm[round(x["ts"]) + d]
                break
        if hit is None:
            t_unknown += 1
        elif hit[0] and hit[1]:
            t_line += 1
            t_line_retried += bool(x["r"].get("retried"))
        else:
            t_noline += 1
            t_noline_retried += bool(x["r"].get("retried"))
    all_line = [x for _n in (0,) for x in asks if x["k"] != "tick" and AVOID_MARK in x["text"]]
    if all_line:
        print()
        print("first no-output row carrying the avoid line: %s UTC; last: %s; outside phase C: %d" % (
            iso(all_line[0]["ts"]), iso(all_line[-1]["ts"]),
            sum(1 for x in all_line if not x["phase"].startswith("C"))))
        tail = all_line[-1]["text"]
        print("example line: " + tail[tail.find(AVOID_MARK):][:240])
        r = all_line[-1]["r"]
        print("that row: " + json.dumps({k: r.get(k) for k in (
            "cause", "elapsed_s", "reply_head", "eval_count", "prompt_eval_count", "retried", "retry_cause",
            "retry_gen_s")}))
    print("first-call empty rate, phase C: with line %s (n=%d), without line %s (n=%d)" % (
        _pct(sum(1 for x in with_line if x["first"] == "empty") + t_line_retried, len(with_line) + t_line),
        len(with_line) + t_line,
        _pct(sum(1 for x in no_line if x["first"] == "empty") + t_noline_retried, len(no_line) + t_noline),
        len(no_line) + t_noline))
    print()
    print("J-3965 avoid line, phase C: asks that carried the line vs not, and how they ended")
    print("  carried line : no-output %d, tick %d -> tick share %s" % (
        len(with_line), t_line, _pct(t_line, t_line + len(with_line))))
    print("  no line      : no-output %d, tick %d -> tick share %s (ticks with no wonder row: %d)" % (
        len(no_line), t_noline, _pct(t_noline, t_noline + len(no_line)), t_unknown))
    e_line = sum(1 for x in with_line if x["first"] == "empty")
    e_noline = sum(1 for x in no_line if x["first"] == "empty")
    print("  first-call empties among no-output rows: with line %d of %d, without %d of %d" % (
        e_line, len(with_line), e_noline, len(no_line)))
    # persistence: does an empty follow an empty?
    print()
    print("P(first-call empty | previous ask within 15 min was empty / was ok), by phase:")
    for name, _, _ in PHASES:
        a = [x for x in asks if x["phase"] == name]
        ee = eo = ne = no = 0
        for p, q in zip(a, a[1:]):
            if q["ts"] - p["ts"] > 900:
                continue
            if p["first"] == "empty":
                ne += 1
                ee += q["first"] == "empty"
            elif p["first"] == "ok":
                no += 1
                eo += q["first"] == "empty"
        print("  %-22s after empty %s (n=%d) | after ok %s (n=%d)" % (name, _pct(ee, ne), ne, _pct(eo, no), no))
    # hub speed: seconds per prompt token on empties (reply is 2-7 tokens, so elapsed is prompt eval)
    print()
    print("HUB SPEED from failed-empty rows (elapsed_s covers both calls; retry_gen_s is the second call alone):")
    for name, _, _ in PHASES:
        v = []
        for x in asks:
            r = x["r"]
            if x["phase"] == name and x["k"] != "tick" and r.get("retry_cause") == "empty" \
                    and isinstance(r.get("retry_gen_s"), (int, float)) and r.get("prompt_eval_count"):
                v.append(1000.0 * float(r["retry_gen_s"]) / float(r["prompt_eval_count"]))
        if v:
            v.sort()
            print("  %-22s n=%d  retry call ms per prompt token: p10 %.1f p50 %.1f p90 %.1f" % (
                name, len(v), v[int(0.1 * (len(v) - 1))], statistics.median(v), v[int(0.9 * (len(v) - 1))]))
    print("eval_count on empty replies by phase (2 = bare '{}', 6-7 = '{}' plus whitespace):")
    for name, _, _ in PHASES:
        c = collections.Counter(x["r"].get("eval_count") for x in asks
                                if x["phase"] == name and x["k"] != "tick" and x["r"].get("cause") == "empty")
        print("  %-22s %s" % (name, dict(c.most_common(5))))


RAMSES_CPU = ("11436", "11438", "11444")   # Ramses i9 CPU hubs (core/model_client.py:59-63)


def ramses_load(iters):
    """data/llm_latency.jsonl: calls per day on the hubs that share the Ramses i9 with the Witness seat."""
    per = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0, 0, []]))
    callers = collections.defaultdict(collections.Counter)
    spans = []
    for r in rows("llm_latency.jsonl"):
        try:
            ts = float(r.get("ts") or 0)
        except Exception:
            continue
        node = str(r.get("node"))
        if ts < START or node not in ("11436", "11437", "11438", "11441", "11444"):
            continue
        s = float(r.get("s") or 0)
        c = per[day(ts)][node]
        c[0] += 1
        c[1] += s
        c[2] += 0 if r.get("ok") else 1
        c[3].append(s)
        if node in ("11438", "11436"):
            spans.append((ts - s, ts))
            callers[day(ts)][str(r.get("by")).split(":")[0] + "/" + str(r.get("fn"))] += 1
    print()
    print("RAMSES hubs in llm_latency.jsonl per day: n calls, busy hours, failed, median s")
    print("day   | 11438 mixtral (i9 CPU)      | 11436 falcon (i9 CPU) | 11441 cmd-r (3070)   | 11444 lane2 rows")
    for d in sorted(per):
        cells = []
        for node in ("11438", "11436", "11441", "11444"):
            n, busy, bad, ss = per[d][node]
            cells.append("%5d %5.1fh bad %4d med %5.1f" % (n, busy / 3600.0, bad, statistics.median(ss)) if n else
                         "    0" + " " * 26)
        print(d, "|", " | ".join(cells))
    print()
    print("top callers of :11438/:11436 per day:")
    for d in sorted(callers):
        print(" ", d, callers[d].most_common(4))
    # overlap: was a mixtral/falcon call in flight during the Witness ask?
    spans.sort()
    starts = [a for a, _ in spans]
    import bisect
    res = collections.defaultdict(lambda: [0, 0])
    gens = collections.defaultdict(list)
    for ts, k, r in iters:
        if k not in ("tick", "skip:no-output"):
            continue
        dur = r.get("gen_s") if k == "tick" else r.get("elapsed_s")
        if not isinstance(dur, (int, float)):
            continue
        a, b = ts - float(dur) - 5.0, ts
        i = bisect.bisect_left(starts, a - 200.0)
        ov = 0.0
        while i < len(spans) and spans[i][0] < b:
            ov += max(0.0, min(b, spans[i][1]) - max(a, spans[i][0]))
            i += 1
        hit = ov > 5.0
        outcome = "tick" if k == "tick" else str(r.get("cause"))
        res[(hit, outcome)][0] += 1
        if k == "tick" and not r.get("retried"):
            gens[(ts >= datetime.datetime(2026, 11, 12, tzinfo=UTC).timestamp(), hit)].append(float(dur))
    print()
    print("Witness asks with / without a :11438 or :11436 call in flight (overlap > 5 s; row ts taken as ask end):")
    for hit in (False, True):
        tot = sum(v[0] for (h, _), v in res.items() if h == hit)
        print("  overlap=%s n=%d " % (hit, tot) + "  ".join(
            "%s %s" % (o, _pct(v[0], tot)) for (h, o), v in sorted(res.items()) if h == hit))
    for (late, hit), g in sorted(gens.items()):
        print("  first-call-ok gen_s median, from_11-12=%s overlap=%s: n=%d med %.1f" % (
            late, hit, len(g), statistics.median(g)))


LOG_PATS = [
    ("boot", re.compile(r"\[lane2\] standing loop starting")),
    ("paused", re.compile(r"\[lane2\] PAUSED")),
    ("lane2_warn", re.compile(r"\[lane2\].*(WARNING|ERROR|Traceback|cancel|died|restart)", re.I)),
    ("lane2_task", re.compile(r"lane2.*(task|loop).*(exception|done|dead|cancel|crash|restart)", re.I)),
]


def scan_log():
    print()
    print("nascence.log scan (streamed):")
    n = collections.Counter()
    first = collections.defaultdict(list)
    lane2_levels = collections.Counter()
    with open(D + "nascence.log", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "lane2" not in line and "Lane 2" not in line and "Lane2" not in line:
                continue
            if line[:10] < "2026-10-28":
                continue
            m = re.search(r" (DEBUG|INFO|WARNING|ERROR|CRITICAL) ", line[:80])
            lane2_levels[m.group(1) if m else "?"] += 1
            for name, pat in LOG_PATS:
                if pat.search(line):
                    n[name] += 1
                    if name == "boot" or len(first[name]) < 12:
                        first[name].append(line.strip()[:260])
    print("lane2 lines by level:", dict(lane2_levels))
    for name, _ in LOG_PATS:
        print(name, n[name])
        for s in first[name]:
            print("   ", s)


if __name__ == "__main__":
    main()
