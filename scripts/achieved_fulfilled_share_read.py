"""J-4703 / D-0921: the re-based D-0815/D-0888 flip-criterion read. Read-only.
Judge fulfilled share, measured (a) on ALL overlap-proposed rows (the old denominator, dominated by false proposals, F-5350)
and (b) only on rows that still pass the tightened overlap rule (>=2 content words, or a marker origin with >=1) or whose deed
is action-origin. The 20 percent line applies to (b). Rows without a verdict are counted separately and left out of the share.
Usage: python scripts/achieved_fulfilled_share_read.py [--log PATH] [--since ISO_OR_EPOCH]"""
import argparse, json, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core.commitment_ledger as cl   # noqa: E402

def _ts(v):
    try:
        return float(v)
    except Exception:
        from datetime import datetime
        return datetime.fromisoformat(str(v)).timestamp()

def passes(r):
    if r.get("deed_origin") == "action":
        return True
    ov = {w for w in (r.get("overlap_words") or [])}
    want = {r.get("deed_origin")} if r.get("by_marker") else set()
    return cl._overlap_proposes(r.get("deed_origin"), want, ov)

def share(rows):
    c = collections.Counter(r.get("judge_verdict") or "none" for r in rows)
    judged = c["fulfilled"] + c["not_fulfilled"] + c["unclear"]
    return c, (c["fulfilled"] / judged if judged else None)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--log", default=str(cl._ACHIEVED_SHADOW_LOG)); ap.add_argument("--since")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.log, encoding="utf-8") if l.strip()]
    if a.since:
        t0 = _ts(a.since); rows = [r for r in rows if _ts(r.get("ts", 0)) >= t0]
    keep = [r for r in rows if passes(r)]
    for name, rs in (("ALL overlap proposals (old denominator)", rows), ("CONTENT-OVERLAP or action-origin (re-based)", keep)):
        c, sh = share(rs)
        print(f"{name}: n={len(rs)} fulfilled={c['fulfilled']} not_fulfilled={c['not_fulfilled']} unclear={c['unclear']} no_verdict={c['none']} "
              f"fulfilled_share={'n/a' if sh is None else f'{sh:.1%}'}")
    _, sh = share(keep)
    print("20% line (re-based):", "n/a" if sh is None else ("BELOW 20% - defeater tripped, hand-read before acting" if sh < 0.2 else "met"))

if __name__ == "__main__":
    main()
