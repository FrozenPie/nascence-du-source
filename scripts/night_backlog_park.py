"""D-1754 / J-6429 one-off: move the night-judge backlog into held/. Dry run unless --apply. Deletes nothing.

follow-line: every unjudged item is parked. commitment (C1): the newest 5 unjudged per stand stay, the rest are parked.
Run only while Du is down (--apply refuses if a run_nascence process is found)."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import night_intake, night_queue  # noqa: E402

KEEP_PER_STAND = 5


def follow_excess(folder) -> list:
    return night_queue.files(folder, "wait")


def commitment_excess(folder) -> list:
    """Unjudged items beyond the newest KEEP_PER_STAND of their stand. An unreadable file is left where it is."""
    seen: dict = {}
    out = []
    for path in reversed(night_queue.files(folder, "wait")):
        try:
            sid = json.loads(path.read_text(encoding="utf-8"))["row"]["stand_id"]
        except Exception:
            continue
        seen[sid] = seen.get(sid, 0) + 1
        if seen[sid] > KEEP_PER_STAND:
            out.append(path)
    return out


def run(follow_dir, commitment_dir, apply: bool) -> dict:
    report = {}
    for name, folder, pick in (("follow_line", follow_dir, follow_excess),
                               ("commitment", commitment_dir, commitment_excess)):
        waiting = len(night_queue.files(folder, "wait"))
        excess = pick(folder)
        if apply:
            for path in excess:
                night_intake.park(path)
        report[name] = {"waiting": waiting, "move": len(excess), "keep": waiting - len(excess),
                        "waiting_now": len(night_queue.files(folder, "wait"))}
    return report


def du_running() -> bool:
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\").CommandLine"],
                         capture_output=True, text=True, check=True).stdout
    return "run_nascence" in out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    if args.apply and du_running():
        sys.exit("Du is running: nothing moved.")
    data = ROOT / "data"
    print("APPLIED" if args.apply else "DRY RUN",
          json.dumps(run(data / "follow_line_night", data / "commitment_night", args.apply)))
