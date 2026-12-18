"""J-6318: the named copy list for test 2's world copy. DRY RUN by default: prints what would be copied and its size.
With --dest DIR (a throwaway git worktree's root) and --copy, fills DIR/data: the memory store through the sqlite
backup call, the named folders, and the top-level state files and logs. Never writes under the live tree. No model.

  python scripts/lab_J-6318_world.py [--dest <worktree> --copy]
"""
from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = "memory/nascence.db"
FOLDERS = ("identity", "Journal", "Study", "Correspondence", "letters", "letter_store", "peers", "memory", "art")
MAX_FILE = 200 * 1024 * 1024
SKIP_NAME = ("shadow", ".bak", ".pre_", ".prev")   # record-only logs and old copies: nothing reads them to answer


def copy_list(data: Path) -> list[Path]:
    """Files to copy besides the database (which goes through the backup call)."""
    out = [p for p in data.iterdir() if p.is_file() and p.stat().st_size <= MAX_FILE
           and not any(s in p.name for s in SKIP_NAME) and p.name != "nascence.log"]
    for name in FOLDERS:
        base = data / name
        if base.is_dir():
            out += [p for p in base.rglob("*") if p.is_file() and not any(s in p.name for s in SKIP_NAME)
                    and not p.name.startswith("nascence.db") and p.stat().st_size <= MAX_FILE]
    return sorted(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest")
    ap.add_argument("--copy", action="store_true")
    a = ap.parse_args()
    files = copy_list(DATA)
    size = sum(p.stat().st_size for p in files)
    db = DATA / DB
    print(f"{len(files)} files, {size / 1e9:.2f} GB, plus {DB} {db.stat().st_size / 1e9:.2f} GB through sqlite backup")
    if not a.copy:
        print("dry run: nothing written")
        return 0
    if not a.dest:
        sys.exit("--copy needs --dest")
    dest = Path(a.dest).resolve()
    if dest == ROOT.resolve() or ROOT.resolve() in dest.parents:
        sys.exit("refused: the destination is inside the live tree")
    for p in files:
        t = dest / "data" / p.relative_to(DATA)
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, t)
    target = dest / "data" / DB
    target.parent.mkdir(parents=True, exist_ok=True)
    src = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    out = sqlite3.connect(target)
    with out:
        src.backup(out)
    out.close()
    src.close()
    print(f"copied into {dest / 'data'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
