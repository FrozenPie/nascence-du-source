"""Saved inputs of switched-off judges that nobody has judged yet (core/unread_judges.py).

  python scripts/unread_judge_queue.py                    counts per judge
  python scripts/unread_judge_queue.py list [JUDGE] [-n N]  item ids, oldest first
  python scripts/unread_judge_queue.py show ITEM          the whole prompt and input
  python scripts/unread_judge_queue.py done ITEM --verdict "..." --by NAME
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "data" / "judge_pending"


def _rows(path: Path) -> list:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


def awaiting(d: Path = DIR) -> list:
    """One row per distinct item not yet marked done, oldest first."""
    done = {r.get("item") for r in _rows(d / "judged.jsonl")}
    seen = {}
    for r in _rows(d / "pending.jsonl"):
        if r.get("item") not in done:
            seen.setdefault(r.get("item"), r)
    return list(seen.values())


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="count", choices=["count", "list", "show", "done"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("-n", type=int, default=20)
    ap.add_argument("--verdict")
    ap.add_argument("--by")
    a = ap.parse_args()
    items = awaiting()
    if a.cmd == "count":
        counts = {}
        for r in items:
            counts[r["judge"]] = counts.get(r["judge"], 0) + 1
        print(f"awaiting judgement: {len(items)} " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    elif a.cmd == "list":
        for r in [r for r in items if not a.arg or r["judge"] == a.arg][:a.n]:
            print(r["item"], r["judge"], time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"])))
    elif a.cmd == "show":
        for r in items:
            if r["item"] == a.arg:
                for key, system in r["systems"].items():
                    print(f"--- system [{key}]\n{system}")
                print(f"--- input\n{r['user']}\n--- meta\n{json.dumps(r['meta'], ensure_ascii=False, indent=1)}")
                return 0
        print("no such item awaiting")
        return 1
    else:
        if not (a.arg and a.verdict and a.by) or a.arg not in {r["item"] for r in items}:
            print("done needs an awaiting ITEM, --verdict and --by")
            return 1
        with open(DIR / "judged.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), "item": a.arg, "verdict": a.verdict, "by": a.by},
                               ensure_ascii=False) + "\n")
        print("recorded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
