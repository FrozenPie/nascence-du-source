"""J-5492 (I-0171): list the decide-ledger rulings whose evidence came through a judge seat, with seat 1 unavailability.

Read-only: reads docs/decisions.jsonl and data/judge_panel_log.jsonl, writes nothing. Re-run it to re-read the list.
    python docs/lab/J-5492_weak_judge_seat_rulings.py

The list of rulings and what each rests on is HAND-CURATED (RULINGS below), from reading each question text; it is not
derived from the ledger. "unavailable" = share of panel rows where seat 1 (v1) is null. The panel log only says what the
panel did: a ruling whose evidence was a replay or a separate judge lane gets the same-period rate as a PROXY.
D-0899 (founder, 2026-11-20): a ruling resting on a seat more than 25 percent unavailable is BLOCKED until it recovers.
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BAR = 25.0

# id: (panel keys (None = all), evidence window (from, to) or None = 7 days before the ruling, basis, what it rests on)
RULINGS = {
    # the five named by D-0899 / I-0171; windows as in F-5373
    "D-0815": (("bears",), ("11-07", "11-17"), "proxy", "second-look lane judge_mixtral (achieved-stand gate)"),
    "D-0530": (("resolves", "held", "bears", "genuine", "taken_up", "coherent"), ("08-28", "11-02"), "panel",
               "panel splits mixtral vs falcon3; constant-tiebreak table"),
    "D-0437": (("metaphor",), ("09-01", "10-15"), "panel", "lane2 metaphor replay"),
    "D-0424": (None, ("10-08", "10-15"), "proxy", "estate projections; its own judging is prospective shadow"),
    "D-0565": (("resolves",), ("10-05", "11-02"), "proxy", "arc resolution judge (not in the panel log)"),
    # others found by scanning the ledger for the same seat
    "D-0024": (("advances",), None, "panel", "pursuit advance ratio (seat 1 was gemma4 :11439 then)"),
    "D-0302": (("coherent",), None, "panel", "lane2 coherence reask reliability"),
    "D-0311": (("metaphor",), None, "panel", "metaphor splits decided by the tiebreak seat"),
    "D-0342": (("contradicts",), None, "panel", "lane2 notice judge, 34 judged rows"),
    "D-0519": (("attrib_supported",), None, "panel", "guidance attribution judge"),
    "D-0580": (("resolves",), None, "proxy", "dream resolution judge, one seat is mixtral"),
    "D-0596": (("cuts",), None, "panel", "follow-line cuts splits (mixtral no, falcon3 yes)"),
    "D-0599": (("contradicts", "coherent"), None, "panel", "lane2 notice and coherence near-constant voter"),
    "D-0624": (None, None, "proxy", "T4 solidify two-family judge"),
    "D-0740": (("metaphor",), None, "panel", "metaphor tiebreak accuracy (tiebreak seat, not seat 1)"),
    "D-0884": (None, None, "proxy", "rest_close certified 0 of 57, keeps D-0565 in shadow"),
    "D-0920": (("resolves",), None, "proxy", "offline replay of the dream resolution prompt on mixtral and granite"),
    "D-1014": (("held",), None, "panel", "30-item hand read of mixtral on lane2 prediction held"),
}


def _ts(mmdd: str, end: bool = False) -> float:
    d = dt.datetime.strptime("2026-" + mmdd, "%Y-%m-%d")
    return (d + dt.timedelta(days=1 if end else 0)).timestamp()


def _share(rows, keys, lo, hi):
    n = null = 0
    for t, key, v1null in rows:
        if lo <= t < hi and (keys is None or key in keys):
            n += 1
            null += v1null
    return n, (100.0 * null / n if n else None)


def _fmt(n, p):
    return "no rows" if p is None else f"{p:.1f}% (n={n})"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ledger = {}
    with open(ROOT / "docs" / "decisions.jsonl", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                ledger[d["id"]] = d
    rows, bad = [], 0
    with open(ROOT / "data" / "judge_panel_log.jsonl", encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
                rows.append((float(r["ts"]), r.get("key"), r.get("v1") is None))
            except Exception:
                bad += 1
    end = max(t for t, _, _ in rows) + 1
    print(f"panel rows {len(rows)} (unreadable {bad}), last {dt.datetime.fromtimestamp(end):%Y-%m-%d %H:%M}")
    print("| ruling | ruled | basis | evidence window | seat 1 null, its keys | seat 1 null, all keys | "
          "worst day, its keys | last 3 days, all keys | over 25% | rests on |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for did, (keys, win, basis, what) in RULINGS.items():
        d = ledger.get(did)
        if not d or not d.get("ruled"):
            print(f"| {did} | not ruled / missing |")
            continue
        ruled = dt.datetime.fromisoformat(d["ruled"].replace("Z", "+00:00"))
        if win:
            lo, hi = _ts(win[0]), _ts(win[1], end=True)
        else:
            hi = ruled.timestamp()
            lo = hi - 7 * 86400
        n, p = _share(rows, keys, lo, hi)
        na, pa = _share(rows, None, lo, hi)
        days = []
        t = lo
        while t < hi:
            dn, dp = _share(rows, keys, t, min(t + 86400, hi))
            if dn >= 20:
                days.append(dp)
            t += 86400
        worst = f"{max(days):.0f}%" if days else "-"
        now = _fmt(*_share(rows, None, end - 3 * 86400, end))
        flag = "no data" if p is None else ("YES" if p > BAR else "no")
        span = f"{dt.datetime.fromtimestamp(lo):%m-%d}..{dt.datetime.fromtimestamp(hi - 1):%m-%d}"
        print(f"| {did} | {d['ruled'][:10]} | {basis} | {span} | {_fmt(n, p)} | {_fmt(na, pa)} | {worst} | {now} "
              f"| {flag} | {what} |")


if __name__ == "__main__":
    main()
