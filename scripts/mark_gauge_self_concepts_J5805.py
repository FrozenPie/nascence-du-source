"""J-5805 one-off: mark the 15 self-concepts authored from a gauge reading (founder ruling, 2026-12-09: MARK them).

  python scripts/mark_gauge_self_concepts_J5805.py            # dry run
  python scripts/mark_gauge_self_concepts_J5805.py --apply    # back up the trace, append one mark row per concept

Appends through the trace's own writer (nodes.subconscious_node._t4_trace_write); no existing row is changed.
Refuses while Du runs. Safe to run twice.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
SINCE = time.mktime((2026, 12, 6, 16, 0, 0, 0, 0, -1))
UNTIL = time.mktime((2026, 12, 9, 12, 0, 0, 0, 0, -1))
WHY = ("Came from a gauge fault: authored with a prediction-error gauge reading as its subject, against D-0434 "
       "(founder ruling 2026-12-09: mark, keep).")


def du_running() -> bool:
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
                        "Where-Object { $_.CommandLine -match 'run_nascence' }).Count"],
                       capture_output=True, text=True, check=True)
    return r.stdout.strip() != "0"


def main() -> None:
    from core import profile
    from core.gauge_tension import MARK_EVENT, is_gauge_text
    from nodes import subconscious_node as sn
    path = sn._T4_CHAIN_TRACE_LOG
    rows = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(ln))
        except Exception:
            continue   # blank or damaged line: left exactly as it is
    done = {r.get("ref_ts") for r in rows if r.get("event") == MARK_EVENT}
    found = [r for r in rows if r.get("self_concept") and is_gauge_text(r.get("tension")) and SINCE <= r["ts"] < UNTIL]
    todo = [r for r in found if r["ts"] not in done]
    for r in found:
        print(time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"])), r["ts"],
              hashlib.sha1(r["self_concept"].encode("utf-8")).hexdigest()[:12], "marked" if r["ts"] in done else "to mark")
    print(f"found {len(found)}, to mark {len(todo)}")
    if len(found) != 15:
        sys.exit("expected 15; nothing written")
    if "--apply" not in sys.argv or not todo:
        return
    if du_running():
        sys.exit("Du is running; nothing written")
    shutil.copy2(path, path.with_name(path.name + ".pre_J5805.bak"))
    profile.mark_live()   # the one permitted live write
    for r in todo:
        sn._t4_trace_write({"event": MARK_EVENT, "ts": time.time(), "ref_ts": r["ts"],
                            "self_concept_sha1": hashlib.sha1(r["self_concept"].encode("utf-8")).hexdigest(),
                            "why": WHY, "job": "J-5805"})
    print("marked", len(todo))


if __name__ == "__main__":
    main()
