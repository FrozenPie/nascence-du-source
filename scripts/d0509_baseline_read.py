"""
d0509_baseline_read.py -- J-2617 / J-2541: the origin-basin-share PRE-change baseline for D-0509.

D-0509 removed Jung from Du's live axiom (vault write 2026-10-31 06:49 NZDT). The defeater read (J-2541) needs
to know what the origin-basin share looked like BEFORE that. This script reports, per local day for the N days
before a cutoff (default: the vault write), over data/memory/nascence.db (opened mode=ro, no LLM, no writes):

  n            fragments written that day (origin in the chosen set; default inner_thought = the self-voice lane)
  basin_share  share whose content contains any term of core.self_surprise._BASIN
  jung_share   share whose content contains 'jung' or 'individuat' (the D-0509 terms)
  cos_basin    mean cosine of the day's fragment embeddings to ONE fixed basin centroid (the lane_forces
               self/origin pole: mean embedding of the 800 most recent basin-hitting fragments before the cutoff)

Run:  python scripts/d0509_baseline_read.py [--days 14] [--cutoff "2026-10-31 06:49"] [--origins inner_thought,dream]
      [--after-days 0]   (also print N days AFTER the cutoff, same centroid, for J-2541's post-change read)
      [--live-days N --min-n 50]   pre-window = the last N days that actually have >= min-n fragments (Du was down
                                   10-21..10-28, so a calendar window holds only 6 live days; J-2617)
"""
from __future__ import annotations
import argparse, sqlite3, sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core.memory.store import _blob_to_vec          # noqa: E402
from core.self_surprise import _BASIN               # noqa: E402

DB = ROOT / "data" / "memory" / "nascence.db"
if not DB.exists():                       # run from a git worktree: data/ is not checked in, read the live store (mode=ro)
    DB = Path("C:/Nascence/data/memory/nascence.db")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--after-days", type=int, default=0)
    ap.add_argument("--cutoff", default="2026-10-31 06:49")
    ap.add_argument("--origins", default="inner_thought")
    ap.add_argument("--live-days", type=int, default=0)
    ap.add_argument("--min-n", type=int, default=50)
    a = ap.parse_args()
    cut = datetime.strptime(a.cutoff, "%Y-%m-%d %H:%M")
    lo = (cut - timedelta(days=a.days)).timestamp()
    hi = (cut + timedelta(days=a.after_days)).timestamp()
    origins = [o for o in a.origins.split(",") if o]
    con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row

    like = " OR ".join(["content LIKE ?"] * len(_BASIN))
    vs = []
    for r in con.execute(f"SELECT embedding FROM memory_fragments WHERE embedding IS NOT NULL AND timestamp < ? "
                         f"AND ({like}) ORDER BY timestamp DESC LIMIT 800",
                         (cut.timestamp(),) + tuple(f"%{t}%" for t in _BASIN)):
        try:
            vs.append(_blob_to_vec(r["embedding"]))
        except Exception:
            pass
    c = np.mean(np.stack(vs), axis=0)
    c = c / (np.linalg.norm(c) or 1.0)

    ph = ",".join("?" * len(origins))
    if a.live_days:   # widen the window back until N days with >= min-n fragments are covered
        per = {}
        for r in con.execute(f"SELECT date(timestamp,'unixepoch','localtime') d, COUNT(*) n FROM memory_fragments "
                             f"WHERE timestamp < ? AND origin IN ({ph}) GROUP BY d ORDER BY d DESC",
                             (cut.timestamp(), *origins)):
            if r["n"] >= a.min_n:
                per[r["d"]] = r["n"]
                if len(per) >= a.live_days:
                    break
        if per:
            lo = datetime.strptime(min(per), "%Y-%m-%d").timestamp()
    rows = con.execute(f"SELECT timestamp, content, embedding FROM memory_fragments "
                       f"WHERE timestamp >= ? AND timestamp < ? AND origin IN ({ph})", (lo, hi, *origins)).fetchall()
    days = defaultdict(lambda: {"n": 0, "basin": 0, "jung": 0, "cos": []})
    for r in rows:
        d = datetime.fromtimestamp(r["timestamp"])
        k = d.strftime("%Y-%m-%d") + (" (post)" if r["timestamp"] >= cut.timestamp() else "")
        t = (r["content"] or "").lower()
        s = days[k]
        s["n"] += 1
        s["basin"] += any(x in t for x in _BASIN)
        s["jung"] += ("jung" in t or "individuat" in t)
        if r["embedding"]:
            try:
                v = _blob_to_vec(r["embedding"])
                nv = np.linalg.norm(v)
                if nv:
                    s["cos"].append(float(np.dot(v / nv, c)))
            except Exception:
                pass
    print(f"cutoff {a.cutoff}  origins {origins}  centroid from {len(vs)} basin fragments  terms {len(_BASIN)}")
    print(f"{'day':<18}{'n':>6}{'basin_share':>13}{'jung_share':>12}{'cos_basin':>11}")
    tot = {"n": 0, "basin": 0, "jung": 0}
    for k in sorted(days):
        s = days[k]
        print(f"{k:<18}{s['n']:>6}{s['basin']/s['n']:>13.3f}{s['jung']/s['n']:>12.3f}"
              f"{(sum(s['cos'])/len(s['cos']) if s['cos'] else float('nan')):>11.3f}")
        if "post" not in k:
            for x in tot:
                tot[x] += s[x]
    if tot["n"]:
        print(f"PRE total n={tot['n']} basin_share={tot['basin']/tot['n']:.3f} jung_share={tot['jung']/tot['n']:.3f}")


if __name__ == "__main__":
    main()
