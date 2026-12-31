"""deed_reading T8 (J-5375): counterfactual-silence lift per thought, with the shuffle control.

Read-only on data/hands_trace.jsonl and data/fieldcraft_ledger.jsonl. No model is called. No thought text
reaches any model: text is used only by local regexes (to say which act kind K a thought names) and is
written to the skim sheet for a person.

WHAT IS MEASURED
  slot      = one trace row (one stored thought, its time, its place).
  event K   = a real act of kind K: an entry in a row's `acted` list, or a fieldcraft ledger row.
  y_i(K,W)  = 1 if a K event falls in the window AFTER thought i.
                later : [ts of the next row, ts_i + W]   (the thought's own cycle is left out)
                incl  : [ts_i, ts_i + W]                 (the thought's own cycle is counted)
  matched   = other slots in the same stratum: 14-day block, hour of day, place, whether K happened in the
              W seconds before, and how many acts of any kind happened in the W seconds before (0, 1, 2+).
  lift_i    = y_i - mean(y over the other slots in the stratum). Needs at least MIN_STRATUM-1 others.
  group     = the thoughts whose TEXT says K, three ways:
                reader : the trace's own act_kind field equals K (the live keyword reader's reading)
                mention: a K word-stem appears in the stored thought or intention
                will   : "I will / I'll / I want to / I must / I need to / let me ..." then a K stem
  real      = mean lift over the group.
  shuffle   = the control named in the plan: thought text is shuffled among slots inside the same time
              bucket, which moves the group flags and leaves every slot's lift where it is.
                hour   bucket: same calendar date and clock hour (tight: same bout of activity)
                day    bucket: same calendar date
              N_SHUFFLE draws; report the mean and the 99th percentile of the shuffled group mean.

PASS LINES, FIXED BEFORE THE FIRST RUN (hour-bucket shuffle, later window, W=600 s):
  SEPARATES : real mean lift > 0, real above the shuffle's 99th percentile, and shuffle mean < 25% of real.
  RHYTHM    : real above the shuffle's 99th percentile but shuffle mean >= 50% of real
              (most of the lift belongs to the hour, not to the thought).
  PARTIAL   : real above the 99th percentile, shuffle mean between 25% and 50% of real.
  NO LIFT   : real not above the shuffle's 99th percentile.
  TOO FEW   : fewer than MIN_GROUP group thoughts with a usable stratum.
The plan's second pass line (30 thoughts a person skims as clearly intending K rank above the median) needs a
person; this script writes the sheet for it and does not judge it.

Run:  python docs/lab/deed_reading/t8_silence_lift.py
"""
import bisect
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TRACE = os.path.join(ROOT, "data", "hands_trace.jsonl")
LEDGER = os.path.join(ROOT, "data", "fieldcraft_ledger.jsonl")

WINDOWS = [120, 600, 1800]
MAIN_W = 600
MIN_STRATUM = 6
MIN_GROUP = 30
N_SHUFFLE = 500
SEED = 5375

# K -> (acted names that count as a real K act, reader act_kind names, regex stem for the text)
KINDS = {
    "write":     ({"write", "note"}, {"write"}, r"\b(?:write|writing|jot|scribbl\w*|note (?:this|that|it) down|record (?:this|that|it))\b"),
    "move":      ({"move"}, {"move"}, r"\b(?:walk\w*|go (?:to|down|back|out|up|into)|head (?:to|down|back|out|up|for)|step (?:out|into|toward\w*|onto)|return to|wander\w*)\b"),
    "look":      ({"look", "observe"}, {"observe"}, r"\b(?:look\w*|watch\w*|observ\w*|gaz\w+|peer\w*|examin\w*)\b"),
    "search":    ({"search"}, {"search"}, r"\b(?:search\w*|look (?:up|for)|find out)\b"),
    "recall":    ({"recall"}, {"recall"}, r"\b(?:recall\w*|remember\w*)\b"),
    "harvest":   ({"harvest"}, {"harvest"}, r"\b(?:harvest\w*|pick (?:the|some|a few))\b"),
    "gather":    ({"gather"}, {"gather"}, r"\b(?:gather\w*|collect\w*)\b"),
    "beachcomb": ({"beachcomb"}, {"comb"}, r"\b(?:comb\w*|tideline|driftwood)\b"),
    "water":     ({"water"}, {"water"}, r"\b(?:water(?:ing)? (?:the|my)|watering can)\b"),
    "sow":       ({"sow"}, {"plant"}, r"\b(?:sow\w*|plant(?:ing)? (?:the|a|some|seeds?))\b"),
    "mow":       ({"mow"}, set(), r"\b(?:mow\w*|scythe\w*)\b"),
    "weed":      ({"weed"}, set(), r"\b(?:weed(?:ing|s)?)\b"),
    "fire":      ({"fire", "grate"}, {"light", "strike"}, r"\b(?:light (?:the|a|my)|kindl\w*|fire|hearth|grate)\b"),
    "lamp":      ({"lamp"}, set(), r"\blamp\b"),
    "cat":       ({"cat"}, {"feed"}, r"\bcat\b"),
    "door":      ({"door"}, {"open"}, r"\bdoor\b"),
    "whittle":   ({"woodwork"}, {"whittle", "saw"}, r"\b(?:whittl\w*|carv\w*)\b"),
}
WILL = r"\b(?:i will|i'll|i want to|i must|i need to|i should|i am going to|i'm going to|let me|i intend to|i mean to)\b[^.!?;]{0,80}?"


def load():
    rows = []
    bad = 0
    with open(TRACE, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except Exception:
                bad += 1
    ledger = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    return rows, ledger, bad


def main():
    rows, ledger, bad = load()
    n = len(rows)
    ts = np.array([r["ts"] for r in rows], dtype=float)
    assert np.all(np.diff(ts) >= 0), "trace not time-sorted"
    nxt = np.append(ts[1:], np.inf)
    loc = [r.get("location") or "<none>" for r in rows]
    hour = ((ts // 3600) % 24).astype(int)
    era = ((ts - ts[0]) // (14 * 86400)).astype(int)
    datehour = (ts // 3600).astype(np.int64)
    date = (ts // 86400).astype(np.int64)
    texts = [((r.get("thought") or "") + " || " + (r.get("intention") or "")).lower() for r in rows]
    cut200 = sum(1 for r in rows if len(r.get("thought") or "") >= 200)

    # all-act event times, for the recent-history match
    any_ts = np.array(sorted(r["ts"] for r in rows for _ in r["acted"]), dtype=float)

    # fieldcraft ledger whittle events
    whittle_led = sorted(x["ts"] for x in ledger if x.get("deed") == "whittle" or x.get("craft") == "whittling")

    rng = np.random.default_rng(SEED)
    # rows are time-sorted, so bucket ids are already grouped; lexsort on (random, bucket) permutes inside buckets
    perms = {}
    for bname, bucket in (("hour", datehour), ("day", date)):
        perms[bname] = np.stack([np.lexsort((rng.random(n), bucket)).astype(np.int32) for _ in range(N_SHUFFLE)])
    results = []
    per_thought = []
    skim = []

    def count_in(ev, lo, hi, right_closed=True):
        a = np.searchsorted(ev, lo, side="left")
        b = np.searchsorted(ev, hi, side="right" if right_closed else "left")
        return b - a

    for K, (acted_names, reader_names, stem) in KINDS.items():
        ev = [r["ts"] for r in rows for a in r["acted"] if a in acted_names]
        if K == "whittle":
            ev = ev + whittle_led
        ev = np.array(sorted(ev), dtype=float)
        rx_m = re.compile(stem)
        rx_w = re.compile(WILL + stem)
        g_reader = np.array([r["act_kind"] in reader_names for r in rows])
        g_mention = np.array([bool(rx_m.search(t)) for t in texts])
        g_will = np.array([bool(rx_w.search(t)) for t in texts])
        groups = {"reader": g_reader, "mention": g_mention, "will": g_will}
        gp_cache = {}

        for W in WINDOWS:
            y_later = (count_in(ev, nxt, ts + W) > 0) & (nxt <= ts + W)
            y_incl = count_in(ev, ts, ts + W) > 0
            priorK = count_in(ev, ts - W, ts, right_closed=False) > 0
            prior_any = np.minimum(count_in(any_ts, ts - W, ts, right_closed=False), 2)
            key = defaultdict(list)
            for i in range(n):
                key[(era[i], hour[i], loc[i], bool(priorK[i]), int(prior_any[i]))].append(i)
            lift = {"later": np.full(n, np.nan), "incl": np.full(n, np.nan)}
            for idx in key.values():
                if len(idx) < MIN_STRATUM:
                    continue
                idx = np.array(idx)
                for name, y in (("later", y_later), ("incl", y_incl)):
                    yy = y[idx].astype(float)
                    lift[name][idx] = yy - (yy.sum() - yy) / (len(idx) - 1)
            usable = ~np.isnan(lift["later"])

            ev_row = np.searchsorted(ts, ev, side="right") - 1      # the row (cycle) each K event belongs to
            for gname, g in groups.items():
                # later_clean (ADDED AFTER THE FIRST RUN, see README): the later window, but K events that
                # came out of a group thought's own cycle are removed from the event stream. Without this a
                # shuffled slot next to a group thought counts that thought's own dispatched act while the
                # thought itself does not, which tilts the plain later window against the real order.
                evc = ev[~g[np.clip(ev_row, 0, n - 1)]]
                y_clean = (count_in(evc, nxt, ts + W) > 0) & (nxt <= ts + W)
                Lc = np.full(n, np.nan)
                for idx in key.values():
                    if len(idx) < MIN_STRATUM:
                        continue
                    idx = np.array(idx)
                    yy = y_clean[idx].astype(float)
                    Lc[idx] = yy - (yy.sum() - yy) / (len(idx) - 1)
                lift["later_clean"] = Lc
                ymap = {"later": y_later, "incl": y_incl, "later_clean": y_clean}
                for wname in ("later", "incl", "later_clean"):
                    L = lift[wname]
                    sel = g & usable
                    k = int(sel.sum())
                    row = dict(K=K, group=gname, window=W, kind=wname, n_events=int(len(ev)),
                               n_group=int(g.sum()), n_usable=k, base_rate=float(np.nanmean(
                                   ymap[wname][usable])) if usable.any() else None)
                    if k < MIN_GROUP:
                        row.update(verdict="TOO FEW")
                        results.append(row)
                        continue
                    real = float(L[sel].mean())
                    Lz = np.where(usable, L, 0.0)
                    gu = sel.astype(float)
                    out = {}
                    for bname, bucket in (("hour", datehour), ("day", date)):
                        # perms[bname][s] maps slot -> the slot whose text it receives (same draws for every K)
                        ck = (gname, bname)
                        if ck not in gp_cache:
                            gp_cache[ck] = g[perms[bname]].astype(np.float32)   # (N_SHUFFLE, n) shuffled flags
                        gp = gp_cache[ck]
                        num = gp @ Lz.astype(np.float32)
                        den = gp @ usable.astype(np.float32)
                        sh = np.where(den > 0, num / np.maximum(den, 1), 0.0)
                        out[bname] = (float(sh.mean()), float(sh.std()), float(np.percentile(sh, 99)),
                                      float((sh >= real).mean()))
                    hm, hs, h99, hp = out["hour"]
                    dm, ds, d99, dp_ = out["day"]
                    if real <= h99 or real <= 0:
                        verdict = "NO LIFT"
                    elif hm < 0.25 * real:
                        verdict = "SEPARATES"
                    elif hm >= 0.5 * real:
                        verdict = "RHYTHM"
                    else:
                        verdict = "PARTIAL"
                    q = np.percentile(L[sel], [10, 25, 50, 75, 90])
                    med_all = float(np.nanmedian(L))
                    row.update(real=real, hit_rate=float(ymap[wname][sel].mean()),
                               shuf_hour_mean=hm, shuf_hour_sd=hs, shuf_hour_p99=h99, p_hour=hp,
                               shuf_day_mean=dm, shuf_day_sd=ds, shuf_day_p99=d99, p_day=dp_,
                               lift_q10=float(q[0]), lift_q25=float(q[1]), lift_q50=float(q[2]),
                               lift_q75=float(q[3]), lift_q90=float(q[4]),
                               frac_above_median=float((L[sel] > med_all).mean()), verdict=verdict)
                    results.append(row)

            if W == MAIN_W:
                L = lift["later"]
                Li = lift["incl"]
                flagged = np.where((g_reader | g_mention | g_will) & usable)[0]
                for i in flagged:
                    per_thought.append(dict(ts=float(ts[i]), cycle=rows[i].get("cycle"), K=K,
                                            reader=bool(g_reader[i]), mention=bool(g_mention[i]), will=bool(g_will[i]),
                                            lift_later=round(float(L[i]), 4), lift_incl=round(float(Li[i]), 4)))
                # skim sheet: will-form thoughts for K, up to 60, spread over the lift order
                wi = np.where(g_will & usable)[0]
                if len(wi) >= MIN_GROUP:
                    pick = wi[rng.permutation(len(wi))[:60]]
                    med = float(np.nanmedian(L))
                    for i in pick:
                        skim.append(dict(K=K, ts=float(ts[i]), cycle=rows[i].get("cycle"),
                                         thought=rows[i].get("thought") or "", intention=rows[i].get("intention") or "",
                                         cut_at_200=len(rows[i].get("thought") or "") >= 200,
                                         lift_later=round(float(L[i]), 4), above_median=bool(L[i] > med)))
        print("done", K, "events", len(ev), "groups", {k: int(v.sum()) for k, v in groups.items()})

    with open(os.path.join(HERE, "T8_results.json"), "w", encoding="utf-8") as f:
        json.dump(dict(trace_rows=n, unparsed_lines=bad, thoughts_cut_at_200=cut200, ledger_rows=len(ledger),
                       whittle_ledger_events=len(whittle_led), windows=WINDOWS, min_stratum=MIN_STRATUM,
                       n_shuffle=N_SHUFFLE, seed=SEED, results=results), f, indent=1)
    with open(os.path.join(HERE, "T8_lift_per_thought.jsonl"), "w", encoding="utf-8") as f:
        for r in per_thought:
            f.write(json.dumps(r) + "\n")
    order = rng.permutation(len(skim))
    with open(os.path.join(HERE, "T8_skim_sheet.csv"), "w", encoding="utf-8-sig", newline="") as f, \
            open(os.path.join(HERE, "T8_skim_key.jsonl"), "w", encoding="utf-8") as kf:
        w = csv.writer(f)
        w.writerow(["row_id", "K", "thought (stored text; the trace cut it at 200 chars where cut_at_200 is TRUE)",
                    "intention", "cut_at_200", "clearly_intends_K (Y / N / ?)"])
        for j, o in enumerate(order, 1):
            s = skim[o]
            w.writerow([j, s["K"], s["thought"], s["intention"], s["cut_at_200"], ""])
            kf.write(json.dumps(dict(row_id=j, K=s["K"], ts=s["ts"], cycle=s["cycle"],
                                     lift_later=s["lift_later"], above_median=s["above_median"])) + "\n")

    # short table: main window
    print("\nMAIN: later window, W=%d s, hour-bucket shuffle (%d draws)" % (MAIN_W, N_SHUFFLE))
    print("%-10s %-8s %6s %6s %7s %8s %8s %8s %6s %s" % ("K", "group", "n", "base", "hit", "real", "shufMean", "shufP99", "p", "verdict"))
    for r in results:
        if r["window"] == MAIN_W and r["kind"] == "later":
            if r["verdict"] == "TOO FEW":
                print("%-10s %-8s %6d %s" % (r["K"], r["group"], r["n_usable"], "TOO FEW"))
            else:
                print("%-10s %-8s %6d %6.3f %7.3f %8.4f %8.4f %8.4f %6.3f %s" % (
                    r["K"], r["group"], r["n_usable"], r["base_rate"], r["hit_rate"], r["real"],
                    r["shuf_hour_mean"], r["shuf_hour_p99"], r["p_hour"], r["verdict"]))
    print()
    print("ADDED: later_clean window, W=%d s, hour-bucket shuffle" % MAIN_W)
    for r in results:
        if r["window"] == MAIN_W and r["kind"] == "later_clean" and r["verdict"] != "TOO FEW":
            print("%-10s %-8s %6d %6.3f %7.3f %8.4f %8.4f %8.4f %6.3f %s" % (
                r["K"], r["group"], r["n_usable"], r["base_rate"], r["hit_rate"], r["real"],
                r["shuf_hour_mean"], r["shuf_hour_p99"], r["p_hour"], r["verdict"]))
    c = Counter((r["window"], r["kind"], r["group"], r["verdict"]) for r in results)
    print("\nverdict counts (window, kind, group, verdict):")
    for k in sorted(c):
        print(" ", k, c[k])
    print("per-thought rows", len(per_thought), "skim rows", len(skim))


if __name__ == "__main__":
    main()
