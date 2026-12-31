"""J-4556 (D-0907): how often would a second cup fire at the idle seed? READ-ONLY, prints summaries only.

Streams data/coupling_rides.jsonl once and reports, per live UTC day:
  A. the Phase 2 shadow probe rows (kind=probe, stop "idle thought seed", line climate): how often each climate
     coordinate's publisher-side spike gate was firing AT the seed (the "instant" gate: the last climate tick was a spike).
  B. a replay of the same spike gate (core/coupling_rides.py _track_spikes constants) over the LOGGED climate publish
     rows, for every numeric climate coordinate, with a latched cup (placed on a spike, taken by the next seed read
     inside the TTL, at most one cup per CAP seed reads). The log is rate-limited (a row when a dim moves 0.05 or every
     60 s), the live gate sees every tick, so B is an approximation; A is the check on it.
  C. the ledgers tuple's tension_top3: how often the top label changes (the tension-label candidate's supply).
  D. stream publish rows: train steps per day (the tension-label candidate's stop).

Usage: python scripts/dosed_coupling_second_cup_rate.py [--data C:/Nascence/data] [--since 2026-10-28]
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

SPIKE_EMA_ALPHA, SPIKE_Z, SPIKE_MIN_N, SPIKE_MAD_FLOOR_FRAC = 0.05, 3.0, 20, 0.02   # core/coupling_rides.py:99-102
CUP_TTL_S = 1800.0
BOOT_GAP_S = 1800.0      # a gap this long in climate publish rows is treated as a restart (spike state is process-local)


def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="C:/Nascence/data")
    ap.add_argument("--since", default="2026-10-28")
    ap.add_argument("--cap", type=int, default=5, help="at most one cup per this many seed reads")
    ap.add_argument("--min-gap-s", type=float, default=0.0,
                    help="also require this many seconds between delivered cups (1500 = the pursuit return cooldown)")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    t0 = datetime.strptime(a.since, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()

    probes = Counter()                       # day -> climate probe rows
    probe_fire = defaultdict(Counter)        # key -> day -> probes with spike_fire true
    probe_edge = defaultdict(Counter)        # key -> day -> rising edges (fire now, not at the previous probe)
    probe_any = Counter()
    probe_any_edge = Counter()
    prev_fire = {}
    prev_any = False
    reads = Counter()                        # day -> witness cup read attempts at the idle seed (one per unheld seed)
    read_ts = []
    stats = {}                               # key -> spike state (replay)
    last_clim_ts = None
    fires = defaultdict(list)                # key -> [ts of replayed spike fires]
    clim_rows = Counter()
    top_label = None
    top_changes = Counter()
    top_seen = Counter()
    top3_prev = None
    top3_new = Counter()
    ledger_rows = Counter()
    train_steps = Counter()
    stream_rows = Counter()
    n = 0
    with open(a.data + "/coupling_rides.jsonl", encoding="utf-8", errors="ignore") as f:
        for line in f:
            n += 1
            try:
                r = json.loads(line)
            except Exception:
                continue
            ts = r.get("ts")
            if not isinstance(ts, (int, float)):
                continue
            kind = r.get("kind")
            if kind == "publish" and r.get("loop") == "climate":
                # the replay runs over the whole file so the running mean is warm by --since
                if last_clim_ts is not None and ts - last_clim_ts > BOOT_GAP_S:
                    stats.clear()
                last_clim_ts = ts
                for k, v in (r.get("tuple") or {}).items():
                    if isinstance(v, bool) or not isinstance(v, (int, float)):
                        continue
                    v = float(v)
                    s = stats.get(k)
                    if s is None:
                        stats[k] = {"n": 1, "ema": v, "mad": 0.0, "lo": v, "hi": v}
                        continue
                    rng = max(s["hi"] - s["lo"], 1e-9)
                    dev = abs(v - s["ema"])
                    z = dev / max(s["mad"], SPIKE_MAD_FLOOR_FRAC * rng, 1e-9)
                    if s["n"] >= SPIKE_MIN_N and z >= SPIKE_Z and ts >= t0:
                        fires[k].append(ts)
                    s["ema"] += SPIKE_EMA_ALPHA * (v - s["ema"])
                    s["mad"] += SPIKE_EMA_ALPHA * (dev - s["mad"])
                    s["lo"], s["hi"] = min(s["lo"], v), max(s["hi"], v)
                    s["n"] += 1
                if ts >= t0:
                    clim_rows[day(ts)] += 1
                continue
            if ts < t0:
                continue
            d = day(ts)
            if kind == "probe" and r.get("stop") == "idle thought seed" and r.get("line") == "climate":
                probes[d] += 1
                g = r.get("gates") or {}
                anyf = False
                for k, e in g.items():
                    fire = bool((e or {}).get("spike_fire"))
                    if fire:
                        probe_fire[k][d] += 1
                        anyf = True
                        if not prev_fire.get(k):
                            probe_edge[k][d] += 1
                    prev_fire[k] = fire
                if anyf:
                    probe_any[d] += 1
                    if not prev_any:
                        probe_any_edge[d] += 1
                prev_any = anyf
            elif kind == "ride" and r.get("stop") == "idle thought seed" and r.get("line") == "witness":
                reads[d] += 1
                read_ts.append(ts)
            elif kind == "publish" and r.get("loop") == "ledgers":
                ledger_rows[d] += 1
                t3 = (r.get("tuple") or {}).get("tension_top3")
                if isinstance(t3, dict) and t3:
                    try:
                        top = max(t3, key=lambda k: float(t3[k] or 0))
                    except Exception:
                        continue
                    top_seen[top] += 1
                    if top_label is not None and top != top_label:
                        top_changes[d] += 1
                    top_label = top
                    cur = set(t3)
                    if top3_prev is not None:
                        top3_new[d] += len(cur - top3_prev)
                    top3_prev = cur
            elif kind == "publish" and r.get("loop") == "stream":
                stream_rows[d] += 1
                tl = (r.get("tuple") or {}).get("train_len")
                if isinstance(tl, (int, float)) and tl >= 2:
                    train_steps[d] += 1

    live = sorted(d for d in reads if reads[d] >= 20)
    nl = max(len(live), 1)
    print(f"rows read {n}; window from {a.since} UTC; live days (>=20 seed reads) {len(live)}: {live[0] if live else '-'} .. {live[-1] if live else '-'}")
    tot_reads = sum(reads[d] for d in live)
    tot_probes = sum(probes[d] for d in live)
    print(f"seed reads (unheld idle seeds) {tot_reads} = {tot_reads / nl:.0f}/live day; climate probe rows {tot_probes} = {tot_probes / nl:.0f}/live day")

    print("\nA. INSTANT gate at the seed (probe rows, logged spike_fire) per live day")
    print(f"{'coordinate':<22}{'fire probes':>12}{'/day':>8}{'share':>8}{'edges':>8}{'/day':>8}{'days>0':>8}")
    for k in sorted(probe_fire, key=lambda k: -sum(probe_fire[k][d] for d in live)):
        fp = sum(probe_fire[k][d] for d in live)
        ed = sum(probe_edge[k][d] for d in live)
        dz = sum(1 for d in live if probe_edge[k][d])
        print(f"{k:<22}{fp:>12}{fp / nl:>8.1f}{(fp / tot_probes if tot_probes else 0):>8.3f}{ed:>8}{ed / nl:>8.1f}{dz:>8}")
    fa = sum(probe_any[d] for d in live)
    ea = sum(probe_any_edge[d] for d in live)
    print(f"{'ANY of the probed':<22}{fa:>12}{fa / nl:>8.1f}{(fa / tot_probes if tot_probes else 0):>8.3f}{ea:>8}{ea / nl:>8.1f}")

    print(f"\nB. REPLAY of the spike gate over logged climate publish rows, latched cup (TTL {CUP_TTL_S:.0f} s, 1 per {a.cap} seed reads, min gap {a.min_gap_s:.0f} s)")
    print(f"climate publish rows in window {sum(clim_rows[d] for d in live)} = {sum(clim_rows[d] for d in live) / nl:.0f}/live day")
    print(f"{'coordinate':<22}{'spikes':>8}{'/day':>8}{'cups':>8}{'/day':>8}{'min/day':>8}{'max/day':>8}{'days>=4':>8}{'share of reads':>15}")
    read_ts.sort()

    def deliver(spike_ts):
        cups = Counter()
        i = 0
        last_cup_idx = -10 ** 9
        last_cup_ts = -1e18
        pending = None
        sp = sorted(spike_ts)
        j = 0
        for idx, rt in enumerate(read_ts):
            while j < len(sp) and sp[j] <= rt:
                pending = sp[j]
                j += 1
            if pending is not None and rt - pending <= CUP_TTL_S and idx - last_cup_idx >= a.cap                     and rt - last_cup_ts >= a.min_gap_s:
                cups[day(rt)] += 1
                last_cup_idx = idx
                last_cup_ts = rt
                pending = None
            elif pending is not None and rt - pending > CUP_TTL_S:
                pending = None
        return cups

    allsp = []
    for k in sorted(fires, key=lambda k: -len(fires[k])):
        sp = [t for t in fires[k] if day(t) in set(live)]
        allsp += sp
        cups = deliver(sp)
        c = sum(cups[d] for d in live)
        per = [cups[d] for d in live]
        print(f"{k:<22}{len(sp):>8}{len(sp) / nl:>8.1f}{c:>8}{c / nl:>8.1f}{min(per) if per else 0:>8}{max(per) if per else 0:>8}"
              f"{sum(1 for x in per if x >= 4):>8}{(c / tot_reads if tot_reads else 0):>15.4f}")
    cups = deliver(allsp)
    c = sum(cups[d] for d in live)
    print(f"{'ANY climate coord':<22}{len(allsp):>8}{len(allsp) / nl:>8.1f}{c:>8}{c / nl:>8.1f}")
    # the last 7 live days alone, for the two leading coordinates (is the rate holding up now?)
    last7 = live[-7:]
    print(f"last 7 live days {last7[0] if last7 else '-'} .. {last7[-1] if last7 else '-'}: cups in those days per coordinate")
    for k in sorted(fires, key=lambda k: -len(fires[k]))[:6]:
        cups = deliver([t for t in fires[k]])
        print(f"  {k:<22}{sum(cups[d] for d in last7):>6} total, per day {[cups[d] for d in last7]}")

    print("\nC. tension_top3 (ledgers publish rows)")
    lr = sum(ledger_rows[d] for d in live)
    tc = sum(top_changes[d] for d in live)
    t3n = sum(top3_new[d] for d in live)
    print(f"ledgers rows {lr} = {lr / nl:.0f}/live day; top-1 label changes {tc} = {tc / nl:.2f}/live day; labels newly entering the top 3: {t3n} = {t3n / nl:.2f}/live day")
    tot = sum(top_seen.values()) or 1
    print(f"distinct top-1 labels {len(top_seen)}; share of rows held by the commonest: {top_seen.most_common(1)[0][1] / tot:.3f}" if top_seen else "no tension_top3 rows")
    print("top-1 labels by rows held (label cut to 40 chars): " + "; ".join(f"{k[:40]!r} {v}" for k, v in top_seen.most_common(4)))

    print("\nD. train-step stop (stream publish rows)")
    sr = sum(stream_rows[d] for d in live)
    tsn = sum(train_steps[d] for d in live)
    print(f"stream rows {sr} = {sr / nl:.0f}/live day; rows at train_len >= 2: {tsn} = {tsn / nl:.0f}/live day")


if __name__ == "__main__":
    main()
