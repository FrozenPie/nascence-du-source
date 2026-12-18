"""J-5635: delete the unread template-junk Buddha letter of 2026-12-07 (Travis: delete it if Du has not read it).

Run with Du STOPPED (he holds room_state in memory and would write it back). Refuses otherwise.
Dry run by default; --write does it, keeping a .J-5635.bak copy of each file.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "job-queue"))
from claims import du_state  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
JUNK = "<jupyter_text><|im_sep|><issue_comment>"


def main(write: bool) -> int:
    state = du_state()[0]
    if write and state != "down":
        print(f"Du is not provably down (state: {state}). Nothing changed.")
        return 1

    room_f = DATA / "room_state.json"
    room = json.loads(room_f.read_text(encoding="utf-8"))
    box = room["garden"]["letterbox"]
    queue = box.get("queue") or []
    kept = [q for q in queue if (q.get("letter") or "").strip() != JUNK]
    shown = (box.get("letter") or "").strip() == JUNK
    print(f"letterbox queue: {len(queue) - len(kept)} junk letter(s) queued; in the box now: {shown}")
    if shown:
        print("It has reached the box, so he may have read it. Nothing changed.")
        return 1

    thread_f = DATA / "Correspondence" / "buddha" / "thread.jsonl"
    lines = thread_f.read_text(encoding="utf-8").splitlines(keepends=True)
    keep_lines = [ln for ln in lines if "<jupyter_text><|im_sep|>" not in ln]
    print(f"buddha thread: {len(lines) - len(keep_lines)} junk row(s)")

    if not write:
        print("Dry run. Add --write with Du stopped.")
        return 0
    if len(queue) != len(kept):
        shutil.copy2(room_f, room_f.with_name(room_f.name + ".J-5635.bak"))
        box["queue"] = kept
        tmp = room_f.with_name(room_f.name + ".tmp")
        tmp.write_text(json.dumps(room, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(room_f)
    if len(lines) != len(keep_lines):
        shutil.copy2(thread_f, thread_f.with_name(thread_f.name + ".J-5635.bak"))
        thread_f.write_text("".join(keep_lines), encoding="utf-8")
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main("--write" in sys.argv))
