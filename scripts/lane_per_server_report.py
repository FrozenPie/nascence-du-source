"""J-6493: what would a per-server lane slot (hot = 1) do? Read-only, offline, from an llm_latency.jsonl file.

    python scripts/lane_per_server_report.py [PATH] [--days 7] [--port 11433] [--slots 1] [--max-wait 90]

A row's `ts` is when the call ended, `s` its whole time (lane wait + request), `wq` the lane wait. So the request was
posted at ts - s + wq and was inside the server until ts. The report gives, for one server: how many calls were posted
while others were already in flight there; the time inside requests that was neither prefill nor generation (the wait
inside the server); and a replay of the same arrivals through a queue of `slots`, first come first served, to compare
with what happened. Prints a summary only; writes nothing."""
import argparse
import heapq
import json
import sys
from pathlib import Path


def pct(xs, q):
    if not xs:
        return 0.0
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def load(path, since, port):
    hot, lane_other = [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"ts"' not in line:
                continue
            try:
                r = json.loads(line)
                ts, s = float(r["ts"]), float(r["s"])
            except Exception:
                continue
            if ts < since:
                continue
            wq = float(r.get("wq") or 0.0)
            raw = bool(r.get("h"))
            post, end = ts - s + wq, ts
            work = None
            if r.get("pe_s") is not None and r.get("ec_s") is not None:
                work = float(r["pe_s"]) + float(r["ec_s"])
            rec = {"req": ts - s, "post": post, "end": end, "wq": wq, "work": work, "raw": raw,
                   "by": r.get("by", ""), "cy": r.get("cy"), "sa": r.get("sa")}
            if str(r.get("node", "")) == port:
                hot.append(rec)
            elif not raw:
                lane_other.append(rec)
    return hot, lane_other


def ahead_counts(calls):
    """For each call, how many others were in flight on the server when it was posted."""
    out, ends = [], []
    for c in sorted(calls, key=lambda c: c["post"]):
        while ends and ends[0] <= c["post"]:
            heapq.heappop(ends)
        out.append(len(ends))
        heapq.heappush(ends, c["end"])
    return out


def replay(calls, slots):
    """Same arrivals, service = measured work (or the whole request when no timing), `slots` servers, first come first
    served. Returns the list of waits and the time the last call ends."""
    free = [0.0] * slots
    heapq.heapify(free)
    waits, last = [], 0.0
    for c in sorted(calls, key=lambda c: c["req"]):
        svc = c["work"] if c["work"] is not None else max(0.0, c["end"] - c["post"])
        t = heapq.heappop(free)
        start = max(t, c["req"])
        waits.append(start - c["req"])
        heapq.heappush(free, start + svc)
        last = max(last, start + svc)
    return waits, last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=str(Path(__file__).resolve().parent.parent / "data" / "llm_latency.jsonl"))
    ap.add_argument("--days", type=float, default=7.0)
    ap.add_argument("--port", default="11433")
    ap.add_argument("--slots", type=int, default=1)
    ap.add_argument("--max-wait", type=float, default=90.0)
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    last_ts = 0.0
    with open(a.path, "rb") as f:
        f.seek(max(0, Path(a.path).stat().st_size - 4096))
        for line in f.read().decode("utf-8", "replace").splitlines():
            try:
                last_ts = max(last_ts, float(json.loads(line)["ts"]))
            except Exception:
                pass
    since = last_ts - a.days * 86400
    hot, other = load(a.path, since, a.port)
    if not hot:
        print("no rows for port", a.port)
        return
    span_h = (max(c["end"] for c in hot) - min(c["post"] for c in hot)) / 3600
    busy = sum(c["end"] - c["post"] for c in hot)
    print(f"server :{a.port}, last {a.days:g} days: {len(hot)} calls over {span_h:.1f} h "
          f"({sum(1 for c in hot if c['raw'])} raw posts outside the lane)")
    ah = ahead_counts(hot)
    n = len(ah)
    for k, lab in ((0, "0"), (1, "1"), (2, "2")):
        print(f"  posted with {lab} already in flight: {sum(1 for x in ah if x == k)} ({100 * sum(1 for x in ah if x == k) / n:.1f}%)")
    print(f"  posted with 3 or more in flight: {sum(1 for x in ah if x >= 3)} ({100 * sum(1 for x in ah if x >= 3) / n:.1f}%)")
    timed = [c for c in hot if c["work"] is not None]
    inside = [max(0.0, (c["end"] - c["post"]) - c["work"]) for c in timed]
    work = sum(c["work"] for c in timed)
    print(f"  calls with server timings: {len(timed)}; work (prefill + generation) {work:.0f} s; "
          f"in-request time that was not work {sum(inside):.0f} s (p50 {pct(inside, .5):.2f}, p95 {pct(inside, .95):.2f}, "
          f"max {max(inside) if inside else 0:.1f})")
    print(f"  lane slot wait today on this server: {sum(c['wq'] for c in hot):.0f} s "
          f"(calls over 1 s: {sum(1 for c in hot if c['wq'] > 1)}, at the 20 s limit: {sum(1 for c in hot if c['wq'] >= 19.5)})")
    print(f"  request-seconds on the server {busy:.0f} s = {busy / (span_h * 3600):.2f} of the wall clock; "
          f"work alone = {work / (span_h * 3600):.2f}")
    waits, last = replay(hot, a.slots)
    seen_last = max(c["end"] for c in hot)
    print(f"replay with {a.slots} slot(s), first come first served, service = measured work:")
    print(f"  queue wait total {sum(waits):.0f} s (p50 {pct(waits, .5):.2f}, p95 {pct(waits, .95):.2f}, max {max(waits):.1f}); "
          f"waits over 20 s: {sum(1 for w in waits if w > 20)}, over {a.max_wait:g} s: {sum(1 for w in waits if w > a.max_wait)}")
    print(f"  observed wait (lane + inside the server, timed calls): {sum(c['wq'] for c in timed) + sum(inside):.0f} s")
    print(f"  last call ends {last - seen_last:+.0f} s against what happened (negative = the replay is ahead)")
    # lane slots held by calls that were only queued inside this server
    held_idle = sum(i for i in inside)
    ow = [c["wq"] for c in other]
    print(f"other servers through the lane: {len(other)} calls, lane wait {sum(ow):.0f} s, over 1 s: {sum(1 for w in ow if w > 1)}; "
          f"lane slot-seconds spent by :{a.port} calls not being worked on: {held_idle:.0f}")
    cy = sum(1 for c in hot if c["cy"])
    sa = sum(1 for c in hot if c["sa"] is not None)
    print(f"rows carrying a cycle id: {cy}; rows carrying the in-flight count: {sa}")


if __name__ == "__main__":
    main()
