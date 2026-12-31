"""J-4551: why has the Witness cup's habituation gate passed nothing since 2026-11-08?

Read-only on the live data directory (default C:/Nascence/data). Prints summaries only.
Usage: python scripts/witness_cup_gate_silence_read.py [DATA_DIR]
"""
import ast
import collections
import datetime
import json
import math
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

D = (sys.argv[1] if len(sys.argv) > 1 else "C:/Nascence/data").rstrip("/\\") + "/"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = datetime.datetime(2026, 10, 28, tzinfo=datetime.timezone.utc).timestamp()
CUP_PREFIX = "Something that seemed settled about the "

# gate constants, copied from core/lane2_break_habituation.py:96-100
GROWTH_STEP, CEILING, TAU, FLOOR, SUPPRESS_AT = 0.25, 0.95, 3 * 3600.0, 0.03, 0.5


def topic_canon():
    src = open(os.path.join(HERE, "core", "lane2.py"), encoding="utf-8").read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "_TOPIC_CANON":
            return ast.literal_eval(node.value)
    raise SystemExit("no _TOPIC_CANON")


CANON = topic_canon()


def topic_of(text):
    toks = set(re.findall(r"[a-z]+", (text or "").lower()))
    t = {CANON[x] for x in toks if x in CANON}
    return sorted(t)[0] if t else None


def rows(name, needle=None):
    try:
        f = open(D + name, encoding="utf-8", errors="replace")
    except OSError:
        print("MISSING", name)
        return
    with f:
        for line in f:
            if needle and needle not in line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict):
                yield r


def day(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%m-%d")


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%m-%d %H:%M:%S")


def sim_gate(events, tau=TAU, step=GROWTH_STEP, thresh=SUPPRESS_AT, breaks_only=False, global_key=False):
    """Replay the gate. events: (ts, topic, is_break). Returns list of (ts, topic, b_before, pass)."""
    st, out = {}, []
    for ts, topic, is_break in events:
        if breaks_only and not is_break:
            continue
        k = "*" if global_key else topic
        b, last = st.get(k, (0.0, ts))
        b0 = b * math.exp(-max(0.0, ts - last) / tau)
        if is_break:
            out.append((ts, topic, b0, max(FLOOR, 1.0 - b0) >= thresh))
        st[k] = (min(CEILING, b0 + step), ts)
    return out


def main():
    C = collections.defaultdict(collections.Counter)

    # ---- 1. Witness ticks and verdicts (lane2_shadow.jsonl)
    events = []            # (ts, topic, is_break) every state-growing call
    tick_ts = []
    broke_rows = []
    for r in rows("lane2_shadow.jsonl", '"kind": "tick"'):
        ts = r.get("ts") or 0
        if r.get("kind") != "tick":
            continue
        tick_ts.append(ts)
        if ts < START:
            # state before the window still matters for the replay
            if r.get("prior_verdict") == "broke":
                t = topic_of(r.get("judged_expect") or "")
                if t:
                    events.append((ts, t, True))
            continue
        d = day(ts)
        C[d]["ticks"] += 1
        v = r.get("prior_verdict")
        C[d]["v_" + str(v)] += 1
        if v == "broke":
            t = topic_of(r.get("judged_expect") or "")
            broke_rows.append((ts, t, r.get("judged_horizon")))
            if t:
                C[d]["broke_topic"] += 1
                events.append((ts, t, True))

    # ---- 2. wonders (each topic-matched wonder grows the SAME state: observe_wonder)
    for r in rows("lane2_would_ask.jsonl"):
        ts, t = r.get("ts") or 0, r.get("topic")
        if t:
            events.append((ts, t, False))
            if ts >= START:
                C[day(ts)]["wonder_topic"] += 1
    events.sort()

    # ---- 3. would-ride shadow log
    wr = []
    last_wr = 0
    for r in rows("lane2_would_ride.jsonl"):
        ts = r.get("ts") or 0
        last_wr = max(last_wr, ts)
        if ts < START:
            continue
        d = day(ts)
        if r.get("kind") == "cup_consumed_would":
            C[d]["consumed_log"] += 1
        else:
            C[d]["wr_rows"] += 1
            C[d]["wr_true"] += 1 if r.get("would_ride") else 0
            wr.append(r)

    # ---- 4. coupling_rides.jsonl: publishes, cup attempts, deliveries, rejections
    delivered, pub_true = [], []
    for r in rows("coupling_rides.jsonl", "witness"):
        ts = r.get("ts") or 0
        if ts < START:
            continue
        d, k = day(ts), r.get("kind")
        if k == "publish" and r.get("loop") == "witness":
            tup = r.get("tuple") or {}
            C[d]["pub"] += 1
            if tup.get("verdict") == "broke":
                C[d]["pub_broke"] += 1
                if tup.get("topic"):
                    C[d]["pub_broke_topic"] += 1
            if tup.get("cup_would_ride"):
                C[d]["pub_ride_true"] += 1
                pub_true.append((ts, tup.get("topic")))
        elif k == "ride" and r.get("dose") == "cup" and r.get("line") == "witness":
            C[d]["attempts"] += 1
            v = r.get("value") or {}
            if v.get("topic"):
                C[d]["delivered"] += 1
                delivered.append((ts, v.get("topic")))
    for r in rows("coupling_rides.jsonl", "cup_rejected"):
        if (r.get("ts") or 0) >= START and r.get("kind") == "cup_rejected":
            C[day(r["ts"])]["rejected"] += 1

    # ---- 5. cup assemblies in the prompt log
    cup_asm, idle = [], collections.Counter()
    for r in rows("prompt_budget_shadow.jsonl", "inner_monologue.idle_thought"):
        ts = r.get("ts") or 0
        if ts < START or r.get("kind") != "assembly":
            continue
        idle[day(ts)] += 1
        if any(isinstance(x, str) and x.startswith(CUP_PREFIX) for x in (r.get("labels") or [])):
            cup_asm.append((ts, r.get("cycle"), [x for x in r["labels"] if isinstance(x, str) and x.startswith(CUP_PREFIX)][0]))
            C[day(ts)]["cup_asm"] += 1

    # ---- per-day table
    cols = ["ticks", "v_broke", "v_held", "v_cannot_tell", "broke_topic", "wr_rows", "wr_true",
            "pub_ride_true", "rejected", "attempts", "delivered", "cup_asm", "wonder_topic"]
    print("PER UTC DAY (placed = pub_ride_true - rejected; expired = placed - delivered)")
    print("day    idle " + " ".join(c[:9].rjust(9) for c in cols))
    tot = collections.Counter()
    for d in sorted(set(C) | set(idle)):
        print(d, str(idle[d]).rjust(6), " ".join(str(C[d][c]).rjust(9) for c in cols))
        for c in cols:
            tot[c] += C[d][c]
    print("TOTAL", str(sum(idle.values())).rjust(6), " ".join(str(tot[c]).rjust(9) for c in cols))
    other = collections.Counter()
    for d in C:
        for k, n in C[d].items():
            if k.startswith("v_") and k not in ("v_broke", "v_held", "v_cannot_tell"):
                other[k] += n
    print("other verdict values:", dict(other))

    # ---- tick gaps (restarts / downtime)
    tick_ts.sort()
    gaps = [(a, b) for a, b in zip(tick_ts, tick_ts[1:]) if b - a > 1500 and b >= START]
    print("\nWITNESS TICK GAPS > 25 min since 10-28:", len(gaps))
    for a, b in gaps[-12:]:
        print("  ", iso(a), "->", iso(b), "%.1f h" % ((b - a) / 3600))
    print("last would_ride log row:", iso(last_wr) if last_wr else None,
          "| last tick:", iso(tick_ts[-1]) if tick_ts else None)

    # ---- judged breaks before and after the last would_ride row
    for name, lo, hi in (("10-28..11-08", START, START + 12 * 86400),
                         ("11-09..last would_ride row", START + 12 * 86400, last_wr + 1),
                         ("after last would_ride row", last_wr + 1, 9e12)):
        b = [x for x in broke_rows if lo <= x[0] < hi]
        tc = collections.Counter(x[1] for x in b)
        print("breaks %-28s n=%d with topic=%d top=%s" % (name, len(b), sum(1 for x in b if x[1]),
                                                          tc.most_common(6)))

    # ---- gate inputs on logged rows: passes vs fails
    print("\nGATE INPUTS from lane2_would_ride.jsonl since 10-28 (w_topic_before = decayed b)")
    for flag in (True, False):
        g = [r for r in wr if bool(r.get("would_ride")) == flag]
        bs = sorted(r.get("w_topic_before") or 0.0 for r in g)
        tc = collections.Counter(r.get("topic") for r in g)
        if bs:
            print("  would_ride=%s n=%d b_before min/med/max %.3f/%.3f/%.3f topics=%s" % (
                flag, len(g), bs[0], bs[len(bs) // 2], bs[-1], tc.most_common(6)))
    print("  logged passes by day:", dict(collections.Counter(day(r["ts"]) for r in wr if r.get("would_ride"))))

    # ---- replay: what the gate should have said for every judged break with a topic
    print("\nREPLAY of the gate over all judged breaks with a topic since 10-28")
    ev_w = [e for e in events]
    for label, kw in (("as built (breaks + wonders grow b)", {}),
                      ("breaks only (wonders do not grow b)", {"breaks_only": True})):
        out = [o for o in sim_gate(ev_w, **kw) if o[0] >= START]
        p = [o for o in out if o[3]]
        post = [o for o in out if o[0] > last_wr]
        print("  %-38s breaks=%d pass=%d (%.1f%%) | after last log row: breaks=%d pass=%d" % (
            label, len(out), len(p), 100.0 * len(p) / max(1, len(out)), len(post), sum(1 for o in post if o[3])))
        byday = collections.Counter(day(o[0]) for o in p)
        print("     passes by day:", dict(sorted(byday.items())))
    # agreement of the replay with the log
    # (the tick row's ts is the tick start; the gate row is written after the judge call, so match within 300 s)
    rep = [o for o in sim_gate(ev_w) if o[0] >= START]
    matched = agree = 0
    for r in wr:
        near = [o for o in rep if o[1] == r.get("topic") and 0 <= r["ts"] - o[0] <= 300]
        if near:
            matched += 1
            agree += 1 if near[-1][3] == bool(r.get("would_ride")) else 0
    print("  replay vs log: logged rows=%d matched=%d same verdict=%d | replay breaks=%d" % (
        len(wr), matched, agree, len(rep)))

    # ---- delivery chain
    print("\nCHAIN since 10-28: logged gate passes=%d, publish rows with cup_would_ride=%d, rejected=%d, "
          "delivered to a seed read=%d, cup assemblies=%d" % (
              tot["wr_true"], tot["pub_ride_true"], tot["rejected"], tot["delivered"], len(cup_asm)))
    und = []
    for ts, t in pub_true:
        nxt = [x for x in delivered if 0 <= x[0] - ts <= 1800]
        if not nxt:
            und.append((ts, t))
    print("  gate passes with no delivery inside the 1800 s TTL:", len(und), [(iso(a), b) for a, b in und][:8])

    # ---- the cup assembly with no ride row
    print("\nCUP ASSEMBLIES and nearest delivered ride before each")
    for ts, cyc, lab in cup_asm:
        prev = [x for x in delivered if x[0] <= ts]
        dt = ts - prev[-1][0] if prev else None
        same = [x for x in cup_asm if x[1] == cyc]
        flag = "" if (dt is not None and dt <= 60) else "  <-- NO RIDE WITHIN 60 s"
        print("  %s cycle=%s asm_in_cycle=%d dt_from_ride=%s label=%r%s" % (
            iso(ts), str(cyc)[:8], len(same), None if dt is None else round(dt, 1), lab[40:60], flag))

    # ---- the 11-14 pass that was never delivered, and the doubled 10-29 assembly
    att = [r.get("ts") or 0 for r in rows("coupling_rides.jsonl", '"dose": "cup"')
           if r.get("kind") == "ride" and r.get("line") == "witness"]
    att.sort()
    for ts, t in und:
        after = [a for a in att if a > ts]
        tk = [x for x in tick_ts if x > ts]
        print("  undelivered pass %s (%s): next cup read attempt +%s s, attempts inside TTL=%d, next witness tick +%s s" % (
            iso(ts), t, round(after[0] - ts) if after else None,
            sum(1 for a in after if a - ts <= 1800), round(tk[0] - ts) if tk else None))
    for (ts, cyc, lab) in cup_asm:
        twin = [x for x in cup_asm if x[1] == cyc and 0 < ts - x[0] <= 60]
        if twin:
            n = sum(1 for a in att if twin[0][0] - 2 <= a <= ts + 2)
            print("  doubled assembly %s, %0.1f s after its twin, same cycle: cup read attempts across the pair=%d" % (
                iso(ts), ts - twin[0][0], n))

    # ---- full-history supply: is the Witness still producing breaks at all?
    print("\nWITNESS SUPPLY, whole log, by ISO week (replay passes use the as-built gate)")
    wk = collections.defaultdict(collections.Counter)
    ev_all = []
    for r in rows("lane2_shadow.jsonl", '"kind": "tick"'):
        if r.get("kind") != "tick":
            continue
        ts = r.get("ts") or 0
        w = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%G-W%V")
        wk[w]["ticks"] += 1
        wk[w]["days_" + day(ts)] = 1
        v = r.get("prior_verdict")
        wk[w]["broke" if v == "broke" else "held" if v == "held" else "notjudged"] += 1
        if v == "broke":
            wk[w]["how_" + str(r.get("prior_judged_how"))] += 1
            t = topic_of(r.get("judged_expect") or "")
            if t:
                ev_all.append((ts, t, True))
    for e in events:
        if not e[2]:
            ev_all.append(e)
    ev_all.sort()
    for o in sim_gate(ev_all):
        w = datetime.datetime.fromtimestamp(o[0], datetime.timezone.utc).strftime("%G-W%V")
        wk[w]["topic_breaks"] += 1
        wk[w]["pass"] += 1 if o[3] else 0
    print("  week      days ticks/day  held  broke  notjudged  break_share  topic_breaks  gate_pass  pass/day  how(broke)")
    for w in sorted(wk):
        c = wk[w]
        nd = sum(1 for k in c if k.startswith("days_"))
        j = c["held"] + c["broke"]
        how = {k[4:]: n for k, n in c.items() if k.startswith("how_")}
        print("  %s %4d %9.0f %5d %6d %10d %12s %13d %10d %9.1f  %s" % (
            w, nd, c["ticks"] / max(1, nd), c["held"], c["broke"], c["notjudged"],
            ("%.2f" % (c["broke"] / j)) if j else "-", c["topic_breaks"], c["pass"], c["pass"] / max(1, nd), how))

    # ---- persisted state now
    print("\nPERSISTED GATE STATE NOW (lane2_break_habituation_state.json)")
    try:
        st = json.load(open(D + "lane2_break_habituation_state.json", encoding="utf-8"))
        mt = os.path.getmtime(D + "lane2_break_habituation_state.json")
        now = max(tick_ts[-1] if tick_ts else mt, mt)
        print("  file mtime", iso(mt), "| read against", iso(now), "| topics", len(st))
        for t, v in sorted(st.items(), key=lambda kv: -kv[1].get("last_update_ts", 0)):
            age = now - v.get("last_update_ts", now)
            b = v.get("b", 0.0) * math.exp(-max(0.0, age) / TAU)
            print("   %-8s stored b=%.3f age=%6.1f h decayed b=%.3f would_ride_now=%s" % (
                t, v.get("b", 0.0), age / 3600, b, max(FLOOR, 1 - b) >= SUPPRESS_AT))
    except Exception as e:
        print("  unreadable:", e)

    # ---- rate sweep: what gate would give 1 cup per 20-50 idle thoughts
    days = max(1, len([d for d in idle if idle[d] > 0]))
    idle_per_day = sum(idle.values()) / days
    print("\nRATE SWEEP (replay; passes per live day; idle thoughts per live day = %.0f; target 20-50/day)" % idle_per_day)
    nb = len([e for e in events if e[2] and e[0] >= START])
    nball = len([x for x in broke_rows])
    print("  ceiling: judged breaks with a topic = %.1f/day; all judged breaks = %.1f/day; ticks = %.1f/day" % (
        nb / days, nball / days, tot["ticks"] / days))
    for label, kw in (("as built", {}),
                      ("breaks only", {"breaks_only": True}),
                      ("breaks only, tau 1 h", {"breaks_only": True, "tau": 3600.0}),
                      ("breaks only, tau 30 min", {"breaks_only": True, "tau": 1800.0}),
                      ("breaks only, tau 30 min, step 0.15", {"breaks_only": True, "tau": 1800.0, "step": 0.15}),
                      ("breaks only, tau 15 min", {"breaks_only": True, "tau": 900.0}),
                      ("no topic gate (every topic break)", {"breaks_only": True, "tau": 1.0})):
        out = [o for o in sim_gate(events, **kw) if o[0] >= START]
        p = [o for o in out if o[3]]
        # rate cap 4 per hour, as _place_cup
        placed, win = 0, collections.deque()
        for o in p:
            while win and o[0] - win[0] > 3600:
                win.popleft()
            if len(win) < 4:
                win.append(o[0])
                placed += 1
        recent = [o for o in p if o[0] > last_wr]
        rd = max(1e-9, ((tick_ts[-1] if tick_ts else last_wr) - last_wr) / 86400)
        print("  %-36s pass/day=%6.1f placed/day (4/h cap)=%6.1f | since 11-14 boot pass/day=%6.1f" % (
            label, len(p) / days, placed / days, len(recent) / rd))


    # ---- wider supply events: what if the cup keyed on more than a 'broke' verdict?
    print("\nWIDER SUPPLY (window since 10-28; own state per variant, wonders do not grow b; 4/h cap applied)")
    tick_ev = []
    skips = collections.Counter()
    for r in rows("lane2_shadow.jsonl"):
        ts = r.get("ts") or 0
        if ts < START:
            continue
        if r.get("kind") == "skip":
            skips[("since 11-14 " if ts > last_wr else "10-28..11-13 ") + str(r.get("why") or r.get("skip") or r.get("cause"))] += 1
        elif r.get("kind") == "tick":
            tick_ev.append((ts, r.get("prior_verdict"), topic_of(r.get("judged_expect") or ""),
                            topic_of(r.get("notice") or "")))
    for label, vs, use_notice in (("broke", {"broke"}, False),
                                  ("broke + unsettled", {"broke", "unsettled"}, False),
                                  ("broke + unsettled + held (every judged)", {"broke", "unsettled", "held"}, False),
                                  ("every tick, topic of its notice", None, True)):
        ev = [(ts, (nt if use_notice else jt), True) for ts, v, jt, nt in tick_ev
              if (vs is None or v in vs) and (nt if use_notice else jt)]
        for tau in (TAU, 1800.0):
            p = [o for o in sim_gate(ev, tau=tau) if o[3]]
            placed, win = [], collections.deque()
            for o in p:
                while win and o[0] - win[0] > 3600:
                    win.popleft()
                if len(win) < 4:
                    win.append(o[0])
                    placed.append(o[0])
            rd = max(1e-9, ((tick_ts[-1] if tick_ts else last_wr) - last_wr) / 86400)
            print("  %-42s tau=%5.0f s events/day=%5.1f placed/day=%5.1f | since 11-14: %5.1f/day" % (
                label, tau, len(ev) / days, len(placed) / days, sum(1 for x in placed if x > last_wr) / rd))
    print("  skip reasons:", dict(skips.most_common(10)))


if __name__ == "__main__":
    main()
