"""J-5497 / I-0174: weekly churn-vs-last-read list. Read-only: git log + docs/job_queue.jsonl.

A "read" = a DONE job of category analysis or test whose title or briefing names the file (full repo path, or
the basename when only one tracked .py file has it). It is a proxy: naming a file is not proof it was read,
and a review that never names it is missed. A file is listed when it has >= --min commits in --days and its
newest read is older than --stale days (or there is none).

usage: python docs/lab/J-5497_churn_vs_read.py [--days 30] [--min 4] [--stale 14] [--top 0]
J-5565: scripts/du_pulse.py prints the top 5 on every pulse. It only nominates; no job is raised from it.
"""
import argparse
import collections
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--min", type=int, default=4)
    ap.add_argument("--stale", type=int, default=14)
    ap.add_argument("--top", type=int, default=0, help="print only the N most-churned (0 = all)")
    a = ap.parse_args()

    # Nascence dates run on the project clock, so the window is anchored to the newest commit.
    now = dt.date.fromisoformat(git("log", "-1", "--format=%cs").strip())
    since = (now - dt.timedelta(days=a.days)).isoformat()
    churn = collections.Counter()
    for line in git("log", "--no-merges", f"--since={since}", "--name-only", "--format=").splitlines():
        if line.endswith(".py") and line.startswith(("core/", "nodes/", "hud/")) and (ROOT / line).exists():
            churn[line] += 1

    names = collections.Counter(p.rsplit("/", 1)[-1] for p in git("ls-files", "*.py").splitlines())
    jobs = []
    for line in (ROOT / "docs" / "job_queue.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        j = json.loads(line)
        if j.get("status") == "done" and j.get("category") in ("analysis", "test"):
            jobs.append((str(j.get("done_at") or "")[:10], j["id"],
                         f"{j.get('title', '')} {j.get('briefing', '')}".replace("\\", "/")))

    rows = []
    for path, n in churn.items():
        if n < a.min:
            continue
        base = path.rsplit("/", 1)[-1]
        pat = re.escape(path) if names[base] > 1 else rf"(?:{re.escape(path)}|(?<![\w.]){re.escape(base)})"
        reads = [(d, i) for d, i, text in jobs if d and re.search(pat, text)]
        last = max(reads) if reads else None
        age = (now - dt.date.fromisoformat(last[0])).days if last else None
        if age is None or age > a.stale:
            rows.append((n, path, f"{last[0]} {last[1]}" if last else "never"))

    print(f"as of {now}: >={a.min} commits in {a.days}d, no read job in {a.stale}d "
          f"(note: archived/cold jobs are not scanned)")
    for n, path, last in sorted(rows, key=lambda r: (-r[0], r[1]))[:a.top or None]:
        print(f"{n:4d}  {path}  last read: {last}")
    print(f"{len(rows)} file(s)")


if __name__ == "__main__":
    main()
