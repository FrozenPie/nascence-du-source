"""Restore the reading history lost when data/reading_state.json was wiped (11-24 crash; 400 books -> 35).

Merges the best daily snapshot with the current file. Per book:
  * position (offset, pct, sitting, _pass_complete, last_read_ts) comes from the record read most recently;
  * completed_passes and rereads are history: the larger of the two is kept (not summed, so never inflated);
  * books only in one side are kept as they are. _current_book stays the current file's.

Dry run by default. --apply backs the current file up beside it, writes atomically, and refuses while Du runs.

  python scripts/restore_reading_state.py [--snapshot PATH] [--apply]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LIVE = DATA / "reading_state.json"
HISTORY = ("completed_passes", "rereads")


def du_is_running() -> bool:
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "$ErrorActionPreference='Stop'; Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
             "ForEach-Object { if ($_.CommandLine) { $_.CommandLine } else { 'UNREADABLE' } }"],
            capture_output=True, text=True, timeout=30, check=True).stdout
        # an elevated or other-user python has no readable command line: it could be Du, so refuse
        return "run_nascence" in out or "UNREADABLE" in out
    except Exception:
        return True   # can't tell -> refuse


def read(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        raise ValueError(f"{path}: not a JSON object")
    return d


def books(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_") and isinstance(v, dict)}


def completed(d: dict) -> int:
    return sum(1 for v in books(d).values() if int(v.get("completed_passes", 0) or 0) > 0)


def best_snapshot() -> Path:
    """Most books, then most completed, then latest. An unreadable snapshot is skipped."""
    ranked = []
    for p in sorted((DATA / "_snapshots" / "daily").glob("*/reading_state.json")):
        try:
            d = read(p)
        except Exception as exc:
            print(f"skipped unreadable snapshot {p}: {type(exc).__name__}")
            continue
        ranked.append((len(books(d)), completed(d), p.parent.name, p))
    if not ranked:
        raise SystemExit("no readable snapshot under data/_snapshots/daily")
    return max(ranked)[3]


def merge(snap: dict, live: dict) -> dict:
    out = dict(snap)
    for key, cur in live.items():
        old = snap.get(key)
        if key.startswith("_") or not isinstance(cur, dict) or not isinstance(old, dict):
            out[key] = cur
            continue
        newer = cur if float(cur.get("last_read_ts", 0) or 0) >= float(old.get("last_read_ts", 0) or 0) else old
        rec = dict(newer)
        for f in HISTORY:
            top = max(int(old.get(f, 0) or 0), int(cur.get(f, 0) or 0))
            if top:
                rec[f] = top
        out[key] = rec
    return out


def report(snap_path: Path, snap: dict, live: dict, merged: dict) -> None:
    s, l, m = books(snap), books(live), books(merged)
    both = s.keys() & l.keys()
    back = [k for k in both if float(m[k].get("pct", 0) or 0) < float(s[k].get("pct", 0) or 0)]
    raised = [k for k in both if int(m[k].get("completed_passes", 0) or 0) > int(l[k].get("completed_passes", 0) or 0)]
    print(f"snapshot : {snap_path}")
    print(f"books    : current {len(l)}, snapshot {len(s)}, merged {len(m)}")
    print(f"completed: current {completed(live)}, snapshot {completed(snap)}, merged {completed(merged)}")
    print(f"restored : {len(s.keys() - l.keys())} books absent from the current file")
    print(f"only in current (kept): {len(l.keys() - s.keys())}")
    print(f"in both  : {len(both)}; {len(raised)} regain completed passes; "
          f"{len(back)} keep a newer position that is earlier than the snapshot's (reread since the loss)")
    for k in sorted(back):
        print(f"    {Path(k).stem}: snapshot {s[k].get('pct')}% -> kept {m[k].get('pct')}%")
    print(f"_current_book (unchanged): {Path(str(live.get('_current_book', ''))).stem}")


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--snapshot", type=Path, help="snapshot file (default: the one with the most books)")
    ap.add_argument("--apply", action="store_true", help="write the merge (Du must be stopped)")
    a = ap.parse_args(argv)
    if a.apply and du_is_running():
        print("REFUSED: Du is running (or the process list could not be read). Nothing written.")
        return 2
    snap_path = a.snapshot or best_snapshot()
    snap, live = read(snap_path), read(LIVE)   # an unreadable current file raises: never merge over it blind
    merged = merge(snap, live)
    report(snap_path, snap, live, merged)
    if not a.apply:
        print("DRY RUN: nothing written. Re-run with --apply while Du is stopped.")
        return 0
    backup = LIVE.with_name(f"reading_state.pre_restore_{time.strftime('%Y%m%d_%H%M%S')}.json")
    shutil.copy2(LIVE, backup)
    tmp = LIVE.with_name("reading_state.restore.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(merged, fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, LIVE)
    print(f"written: {LIVE}\nbackup : {backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
