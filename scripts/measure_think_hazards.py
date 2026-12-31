"""Measure how often hazards 2 and 3 of InnerMonologueNode._think happened in life (read-only).

Hazard 2: a model-written thought stored with origin=system_note (the latch flag leaks into the retry).
Hazard 3: a tick that built a prompt (consume-once inputs taken) and then made no thought.

Reads (never writes) data/: memory/nascence.db (mode=ro, origin index, bounded columns),
monologue_log.jsonl, prompt_budget_shadow.jsonl, hands_trace.jsonl, logs/follow_line_shadow.jsonl,
nascence.log. All streamed line by line. Examples go to --out (a scratch path, never under data/).

Match rules
  H2: a system_note row is FIXED when it matches one of the system's own sentences (_FIXED). Any other
      system_note row is a suspect. A suspect is CONFIRMED when monologue_log.jsonl holds the same text
      (whitespace-normalised) within 10 s of the row's timestamp, i.e. it was this tick's kept idle thought.
  H3: a tick = one cycle id in prompt_budget_shadow.jsonl with source inner_monologue.idle_thought (one row
      per model call, so 2 rows = a retry). It PRODUCED when monologue_log.jsonl has a row between its first
      call and the next tick's first call (cap 900 s). A tick that did not produce is LOST. A lost tick is
      llm_failed when nascence.log has "[monologue] LLM call failed" inside its window, shutdown when a
      "Nascence shutting down" line is, process_stopped when no further tick opens for 15 min (a crash or kill mid-tick), otherwise
      empty_or_cancelled (the empty-thought return writes no log line, so this bucket is its upper bound).
"""
from __future__ import annotations

import argparse
import bisect
import json
import re
import sqlite3
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
_FIXED = re.compile(r"^(I chose '|I asked the library for |I finished a book|I have finished this book)")
_LOGTS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),(\d{3}) ")


def _rows(path: Path, t0: float):
    if not path.exists():
        return
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if float(r.get("ts", 0) or 0) >= t0:
                yield r


def _norm(s: str) -> str:
    return " ".join((s or "").split())


def _unsettled_returns(rides, mono_ts, downs, fails, capstones):
    """J-5427 (F-6362): every delivered follow-line return with no settle row for its q_id before that q_id's next
    delivery (no time cap: a yes verdict's row is written after its gate, seen 40 min later), with what happened between the delivery and the next idle thought. Joined on q_id, so it
    also sees ticks that stopped before the model call. 'other' holds any in-process cancel."""
    by_q: dict = {}
    for ts, q, name in sorted(rides):
        by_q.setdefault(q, []).append((ts, name))
    total, out = 0, []
    for q, evs in by_q.items():
        for i, (d, name) in enumerate(evs):
            if name != "delivered":
                continue
            total += 1
            end = next((t for t, n in evs[i + 1:] if n == "delivered"), float("inf"))
            after = {n for t, n in evs[i + 1:] if t <= end}
            if "settle" in after:
                continue
            j = bisect.bisect_left(mono_ts, d)
            nxt = mono_ts[j] if j < len(mono_ts) else d + 86400
            hi = min(nxt, d + 900)

            def hit(xs, pad=0, lo=d, top=hi):
                return bisect.bisect_right(xs, top + pad) > bisect.bisect_left(xs, lo)

            cause = ("given_back" if "given_back" in after else "shutdown" if hit(downs, 120)
                     else "llm_failed" if hit(fails) else "capstone" if hit(capstones)
                     else "process_stopped" if nxt - d > 900 else "other")
            out.append((d, q, cause))
    return total, out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=30.0)
    ap.add_argument("--out", default=str(Path(tempfile.gettempdir()) / "think_hazards_examples.txt"))
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    out = Path(a.out).resolve()
    if DATA.resolve() in out.parents:
        print("refused: --out must not be under data/")
        return 2

    # window end = the last idle thought Du logged
    mono_all = []
    with open(DATA / "monologue_log.jsonl", "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
                mono_all.append((float(r["ts"]), _norm(r.get("thought", ""))))
            except Exception:
                continue
    t_end = mono_all[-1][0]
    t0 = t_end - a.days * 86400
    mono = [m for m in mono_all if m[0] >= t0]
    mono_ts = [m[0] for m in mono]
    days_run = len({int(t // 86400) for t in mono_ts})
    print(f"window: {time.strftime('%Y-%m-%d', time.localtime(t0))} .. {time.strftime('%Y-%m-%d %H:%M', time.localtime(t_end))}"
          f"  idle thoughts logged: {len(mono)}  days with thoughts: {days_run}")

    ex = []

    # ---------------- hazard 2 ----------------
    con = sqlite3.connect(f"file:{(DATA / 'memory' / 'nascence.db').as_posix()}?mode=ro", uri=True)
    rows = con.execute("SELECT fragment_id, timestamp, substr(content,1,600) FROM memory_fragments "
                       "WHERE origin = 'system_note' AND timestamp >= ? LIMIT 20000", (t0,)).fetchall()
    n_inner = con.execute("SELECT count(*) FROM memory_fragments WHERE origin = 'inner_thought' AND timestamp >= ? ",
                          (t0,)).fetchone()[0]
    con.close()
    fixed = [r for r in rows if _FIXED.match(r[2] or "")]
    suspects = [r for r in rows if not _FIXED.match(r[2] or "")]
    confirmed = []
    for fid, ts, content in suspects:
        i = bisect.bisect_left(mono_ts, ts - 10)
        while i < len(mono) and mono[i][0] <= ts + 10:
            if mono[i][1][:600] == _norm(content)[:600] or _norm(content)[:200] == mono[i][1][:200]:
                confirmed.append((fid, ts, content))
                break
            i += 1
    print("\nHAZARD 2 (thought stored as system_note)")
    print(f"  system_note rows in window: {len(rows)}  fixed system sentences: {len(fixed)}  not a fixed sentence: {len(suspects)}")
    print(f"  of those, same text logged as the tick's idle thought within 10 s: {len(confirmed)}")
    print(f"  inner_thought rows in window (denominator): {n_inner}")
    ex.append("== HAZARD 2: system_note rows that are not a fixed system sentence ==")
    for fid, ts, content in (confirmed or suspects)[:5]:
        ex.append(f"{fid}  {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ts))}  {content[:300]}")

    # ---------------- hazard 3 ----------------
    # one row per model call; state.cycle_id is shared by many idle ticks, so ticks are rebuilt by time below
    calls = sorted(((float(r["ts"]), r.get("labels") or []) for r in _rows(DATA / "prompt_budget_shadow.jsonl", t0)
                    if r.get("source") == "inner_monologue.idle_thought"), key=lambda c: c[0])

    fails, downs, capstones, bcasts, similar = [], [], [], [], []
    with open(DATA / "nascence.log", "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if ("LLM call failed" not in line and "shutting down" not in line and "[essay] capstone on" not in line
                    and "broadcast consumed" not in line and "thought too similar" not in line):
                continue
            m = _LOGTS.match(line)
            if not m:
                continue
            ts = time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")) + int(m.group(2)) / 1000.0
            if ts < t0:
                continue
            if "[monologue] LLM call failed" in line:
                fails.append(ts)
            elif "Nascence shutting down" in line:
                downs.append(ts)
            elif "[essay] capstone on" in line:
                capstones.append(ts)
            elif "[monologue] broadcast consumed" in line:
                bcasts.append(ts)
            elif "[monologue] thought too similar" in line:
                similar.append(ts)

    fl_deliv = sorted(float(r["ts"]) for r in _rows(DATA / "logs" / "follow_line_shadow.jsonl", t0)
                      if r.get("kind") == "ride" and (r.get("value") or {}).get("stop_name") == "delivered")
    deeds = sorted(((float(r["ts"]), ",".join(str(x) for x in (r.get("acted") or r.get("hands") or ["dispatch"])))
                    for r in _rows(DATA / "hands_trace.jsonl", t0) if r.get("acted") or r.get("hands") or r.get("dispatch")),
                   key=lambda d: d[0])
    deed_ts = [d[0] for d in deeds]

    def _between(xs, lo, hi):
        return bisect.bisect_right(xs, hi) - bisect.bisect_left(xs, lo)

    # a call is a RETRY call when a "thought too similar" line sits between the previous call and it, with no
    # idle thought logged in between; every other call opens a tick
    order = []
    for i, (ts, labs) in enumerate(calls):
        prev = calls[i - 1][0] if i else None
        if (prev is not None and order and ts - prev < 600 and _between(similar, prev, ts + 0.5)   # the call row's ts is rounded to 0.1 s
                and not _between(mono_ts, prev, ts)):
            order[-1][1]["ts"].append(ts)
        else:
            order.append((f"tick@{ts:.1f}", {"ts": [ts], "labels": labs}))
    firsts = [v["ts"][0] for _, v in order]

    lost, cause, took = [], Counter(), Counter()
    retry_ticks = lost_retry = lost_after_deed = 0
    for i, (cyc, v) in enumerate(order):
        lo = v["ts"][0]
        hi = min(firsts[i + 1] if i + 1 < len(firsts) else lo + 900, lo + 900)
        if len(v["ts"]) > 1:
            retry_ticks += 1
        if _between(mono_ts, lo, hi):
            continue
        nxt = firsts[i + 1] if i + 1 < len(firsts) else None
        c = ("llm_failed" if _between(fails, lo, hi) else "shutdown" if _between(downs, lo, hi + 120)
             else "process_stopped" if (nxt is None or nxt - lo > 900)   # no tick for 15 min: Du died or was stopped mid-tick
             else "empty_or_cancelled")
        cause[c] += 1
        labs = v["labels"]
        got = []
        if _between(fl_deliv, (firsts[i - 1] if i else lo - 180), lo + 0.5):   # delivered since the previous tick opened
            got.append("follow_line_return")
        if any(l.startswith("Right now: ") for l in labs):
            got.append("companion_event")
        if any(l.startswith("Still with you from earlier") for l in labs) or _between(bcasts, lo - 180, lo):
            got.append("broadcast_echo")
        if any(l.startswith(("You gave her a name", "You took a stand")) for l in labs):
            got.append("trial_line")
        for g in got:
            took[g] += 1
        j = bisect.bisect_left(deed_ts, lo)
        d = [deeds[k][1] for k in range(j, min(len(deeds), j + 3)) if deeds[k][0] < hi]
        if len(v["ts"]) > 1:
            lost_retry += 1
        if d:
            lost_after_deed += 1
        lost.append((lo, cyc, c, len(v["ts"]), got, d))

    print("\nHAZARD 3 (prompt built, inputs taken, no thought)")
    print(f"  ticks that reached the model call: {len(order)}  with a retry (2 calls): {retry_ticks}")
    print(f"  LOST ticks (no idle thought logged): {len(lost)}  by cause: {dict(cause)}")
    print(f"  '[monologue] LLM call failed' lines in window: {len(fails)}")
    live = [l for l in lost if l[2] in ("llm_failed", "empty_or_cancelled")]
    print(f"  lost while Du kept running (the hazard): {len(live)}  of those with a consume-once input taken: "
          f"{sum(1 for l in live if l[4])}  with a deed row inside the tick: {sum(1 for l in live if l[5])}")
    print(f"  all lost ticks that had taken a consume-once input: {sum(1 for l in lost if l[4])}  by input: {dict(took)}")
    print(f"  lost on the retry (attempt 1): {lost_retry}  lost ticks with a deed row in hands_trace inside the tick: {lost_after_deed}")
    cap_fl = sum(1 for c in capstones if _between(fl_deliv, c - 240, c))
    print(f"  capstone essay ticks (return at the capstone): {len(capstones)}  with a follow-line return delivered "
          f"in the 240 s before: {cap_fl} (upper bound, the essay call itself takes time)")
    rides = [(float(r["ts"]), v.get("q_id"), v.get("stop_name"))
             for r in _rows(DATA / "logs" / "follow_line_shadow.jsonl", t0) if r.get("kind") == "ride"
             for v in [r.get("value") or {}] if v.get("stop_name") in ("delivered", "settle", "given_back")]
    n_deliv, unsettled = _unsettled_returns(rides, mono_ts, downs, fails, capstones)
    print(f"  follow-line returns delivered: {n_deliv}  never settled: {len(unsettled)}  "
          f"by cause: {dict(Counter(u[2] for u in unsettled))}")
    for d, q, c in unsettled:
        if c == "other":
            print(f"    other: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(d))}  {q}")
    ex.append("\n== HAZARD 3: lost ticks that had taken a consume-once input (first 5), then lost-after-deed (first 5) ==")
    for lo, cyc, c, n, got, d in [l for l in lost if l[4] and l[2] in ('llm_failed', 'empty_or_cancelled')][:5]:
        ex.append(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(lo))}  {cyc}  cause={c} calls={n} took={got}")
    for lo, cyc, c, n, got, d in [l for l in lost if l[2] in ('llm_failed', 'empty_or_cancelled')][:12]:
        ex.append(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(lo))}  {cyc}  cause={c} calls={n} took={got} deeds={d}")
    out.write_text("\n".join(ex), encoding="utf-8")
    print(f"\nexamples written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
