"""J-6366: five read-only counts (ideas I-0114, I-0115, I-0117, I-0246, I-0119). No model, no write into data/.

    python scripts/read_J6366_structure_counts.py <copy of nascence.db> [data dir]
Prints one block per idea. Run it on a COPY of the DB.
"""
from __future__ import annotations

import collections
import json
import sqlite3
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import topic_perseveration as _tp  # noqa: E402

DAY = 86400.0


def jl(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "-"


# --- I-0114 -------------------------------------------------------------------------------------------------
def routes(con):
    print("== I-0114 routes per fragment vs later reactivation")
    have = collections.defaultdict(set)
    skip = ("co_recalled_developing",)          # made BY recall, would make the answer circular
    for s, sk, d, dk, t in con.execute("select src_id,src_kind,dst_id,dst_kind,edge_type from memory_edges"):
        if t in skip or t.startswith("t4_"):
            continue
        if sk == "fragment":
            have[s].add("edge")
        if dk == "fragment":
            have[d].add("edge")
    for p, c in con.execute("select parent_id,child_id from memory_links where link_type<>'duplicate_of'"):
        have[p].add("link")
        have[c].add("link")
    for (df,) in con.execute("select derived_from from memory_fragments where derived_from is not null"):
        try:
            for x in json.loads(df):
                have[x].add("cited")
        except (ValueError, TypeError):
            pass
    strata = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
    total = collections.defaultdict(lambda: [0, 0, 0])
    for fid, origin, ts, imp, ch, rc, cold in con.execute(
            "select fragment_id,origin,timestamp,importance,chapter_id,replay_count,cold from memory_fragments"):
        n = len(have.get(fid, ())) + (1 if ch else 0)
        g = min(n, 3)
        key = (origin, int((ts or 0) // (7 * DAY)), round(float(imp or 0), 1))
        for cell in (strata[key][g], total[g]):
            cell[0] += 1
            cell[1] += 1 if (rc or 0) > 0 else 0
            cell[2] += 1 if not cold else 0
    for g in sorted(total):
        n, r, w = total[g]
        print(f"  routes={g}{'+' if g == 3 else ''}: n={n} replayed {pct(r, n)} not-cold {pct(w, n)} (raw)")
    for hi in (1, 2, 3):
        num_r = num_c = wsum = 0.0
        pos = neg = 0
        for cells in strata.values():
            a, b = cells.get(0), cells.get(hi)
            if not a or not b or a[0] < 5 or b[0] < 5:
                continue
            w = a[0] * b[0] / (a[0] + b[0])
            dr = b[1] / b[0] - a[1] / a[0]
            num_r += w * dr
            num_c += w * (b[2] / b[0] - a[2] / a[0])
            wsum += w
            pos += dr > 0
            neg += dr < 0
        if wsum:
            print(f"  within origin x week x importance, routes={hi} minus routes=0: replayed {100 * num_r / wsum:+.2f} pts, "
                  f"not-cold {100 * num_c / wsum:+.2f} pts (strata up {pos}, down {neg})")


# --- I-0115 -------------------------------------------------------------------------------------------------
def gaps(con, data):
    print("== I-0115 prediction gaps: expected vs unexpected")
    rows = sorted(jl(data / "prediction_error_log.jsonl"), key=lambda r: r["ts"])
    hist = collections.defaultdict(list)
    out = []
    for r in rows:
        h = hist[r["domain"]][-30:]
        if r.get("large"):
            if len(h) < 8:
                cls = "unclassed (under 8 prior)"
            else:
                m, sd = statistics.fmean(h), max(statistics.pstdev(h), 0.05)
                cls = "unexpected" if (r["gap"] - m) / sd > 2 else "expected"
            out.append((r, cls))
        hist[r["domain"]].append(r["gap"])
    print(f"  observations {len(rows)}, large gaps {len(out)}: {dict(collections.Counter(c for _, c in out))}")
    ev = [t for (t,) in con.execute("select timestamp from shadow_events where source='prediction_error'")]
    res = {e for (e,) in con.execute("select distinct s.timestamp from shadow_events s join resolution_events r "
                                     "on r.shadow_event_id=s.event_id where s.source='prediction_error'")}
    print(f"  shadow_events from prediction_error: {len(ev)}, with a resolution row: {len(res)}")
    ev.sort()
    import bisect
    for cls in ("expected", "unexpected"):
        sub = [r for r, c in out if c == cls]
        fed = closed = again = 0
        for r in sub:
            i = bisect.bisect_left(ev, r["ts"] - 2)
            if i < len(ev) and ev[i] <= r["ts"] + 5:
                fed += 1
                closed += ev[i] in res
            again += any(o["domain"] == r["domain"] and 0 < o["ts"] - r["ts"] <= DAY for o, _ in out)
        by = collections.Counter(r["domain"] for r in sub)
        print(f"  {cls}: n={len(sub)} fed to shadow_events {pct(fed, len(sub))}, of those later resolved "
              f"{pct(closed, fed)}, same domain large again within 24h {pct(again, len(sub))}; {dict(by.most_common(4))}")


# --- I-0117 -------------------------------------------------------------------------------------------------
def absent(data):
    print("== I-0117 expected outcomes: received / absent, and what followed")
    ev = list(jl(data / "intentions_log.jsonl"))
    by = collections.defaultdict(list)
    for e in ev:
        by[e["key"]].append((e["ts"], e["event"]))
    print(f"  intention events {dict(collections.Counter(e['event'] for e in ev))}")
    for kind in ("done", "lapsed", "dropped"):
        n = back = done_later = 0
        for seq in by.values():
            for ts, what in seq:
                if what != kind:
                    continue
                n += 1
                nxt = [w for t, w in seq if ts < t <= ts + DAY]
                back += "staged" in nxt
                done_later += "done" in nxt
        print(f"  after {kind}: n={n}, same deed staged again within 24h {pct(back, n)}, done within 24h {pct(done_later, n)}")
    calls = list(jl(data / "cat_call_ledger.jsonl"))
    heard = [c for c in calls if c.get("kind") == "call"]
    print(f"  cat calls {len(heard)}: came {sum(bool(c.get('came')) for c in heard)}, "
          f"not {sum(not c.get('came') for c in heard)}")
    print("  (no ledger records a letter awaited or a sound expected)")


# --- I-0246 -------------------------------------------------------------------------------------------------
def recurrence(data):
    print("== I-0246 recurrence with no new content")
    pur = json.loads((data / "pursuits_active.json").read_text(encoding="utf-8"))
    ret = [p for p in pur if (p.get("advances", 0) + p.get("restates", 0)) >= 2]
    heavy = [p for p in ret if p.get("restates", 0) > 2 * max(p.get("advances", 0), 1)]
    print(f"  pursuits {len(pur)}, returned to 2+ times {len(ret)}: restates over twice advances {len(heavy)} "
          f"({pct(len(heavy), len(ret))}); a pursuit starts with an advance, so 'never advanced' cannot occur")
    q = []
    for f in ("frontier.json", "frontier_archive.json"):
        q += json.loads((data / f).read_text(encoding="utf-8"))["questions"]
    st = [x for x in q if "consecutive_stalls" in x]
    s2 = [x for x in st if x.get("consecutive_stalls", 0) >= 2]
    again = [x for x in q if x.get("encounters", 1) >= 3]
    print(f"  questions {len(q)}: met 3+ times {len(again)}, of those resolved "
          f"{sum(x.get('status') == 'resolved' for x in again)}; pursued rows {len(st)}, 2+ stalls in a row {len(s2)}, "
          f"of those with no new fragment {sum(not x.get('new_fragments') for x in s2)} "
          f"(a new fragment resets the stall count, so this is by construction); their end {dict(collections.Counter(x.get('status') for x in s2).most_common(5))}")


# --- I-0119 -------------------------------------------------------------------------------------------------
NAMED = ("river", "becoming", "bridge", "mottainai", "cage")


def attractors(con, data):
    print("== I-0119 attractors and why they persist")
    newest = con.execute("select max(timestamp) from memory_fragments").fetchone()[0]
    since = newest - 30 * DAY
    th = [(t, set(_tp._content(c or ""))) for t, c in con.execute(
        "select timestamp,content from memory_fragments where origin='inner_thought' and timestamp>=? "
        "order by timestamp", (since,))]
    ext = [(t, set(_tp._content(c or ""))) for t, c in con.execute(
        "select timestamp,content from memory_fragments where origin in ('reading','research','study','action','lived') "
        "and timestamp>=? order by timestamp", (since - DAY,))]
    print(f"  window 30 days: {len(th)} thoughts, {len(ext)} outside fragments")
    df = collections.Counter(w for _, ws in th for w in ws)
    days = len({int(t // DAY) for t, _ in th})
    qs = json.loads((data / "frontier.json").read_text(encoding="utf-8"))["questions"]
    openq = [set(_tp._content(x.get("q", ""))) for x in qs if x.get("status") == "open"]
    pur = json.loads((data / "pursuits_active.json").read_text(encoding="utf-8"))
    words = [w for w, _ in df.most_common(8)] + [w for w in NAMED if w in df]
    import bisect
    print("  word | share of thoughts | echo lift (in prior 3 thoughts) | outside lift (in outside text in prior 1h) "
          "| open questions | advancing pursuits")
    for w in dict.fromkeys(words):
        idx = [i for i, (_, ws) in enumerate(th) if w in ws]
        base = len(idx) / len(th)
        echo = sum(any(w in th[j][1] for j in range(max(0, i - 3), i)) for i in idx) / max(len(idx), 1)
        rest = [i for i in range(len(th)) if w not in th[i][1]]
        echo0 = sum(any(w in th[j][1] for j in range(max(0, i - 3), i)) for i in rest) / max(len(rest), 1)
        xt = [t for t, ws in ext if w in ws]

        def near(t):
            k = bisect.bisect_left(xt, t)
            return k > 0 and t - xt[k - 1] <= 3600

        a = sum(near(th[i][0]) for i in idx) / max(len(idx), 1)
        b = sum(near(th[i][0]) for i in rest) / max(len(rest), 1)
        nq = sum(w in s for s in openq)
        np_ = sum(1 for p in pur if p.get("advances", 0) > p.get("restates", 0)
                  and w in _tp._content(p.get("question", "")))
        print(f"  {w:12s} {100 * base:5.1f}%  echo {echo / echo0 if echo0 else 0:4.2f}x  outside {a / b if b else 0:4.2f}x "
              f"(near {100 * a:.0f}%)  openq {nq}  advancing {np_}")
    print(f"  ({days} thought days)")


def main():
    db = Path(sys.argv[1]).resolve()
    data = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data"
    con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    routes(con)
    gaps(con, data)
    absent(data)
    recurrence(data)
    attractors(con, data)
    con.close()


if __name__ == "__main__":
    main()
