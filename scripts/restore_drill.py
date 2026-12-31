"""
Restore drill for the backed-up state files (J-4719, F-5492, Phase 1d).

  python scripts/restore_drill.py                    latest data/backups/state_<stamp>/, report only
  python scripts/restore_drill.py --snapshot NAME    a specific state_<stamp> directory name
  python scripts/restore_drill.py --backups DIR      a different backups directory (tests)
  python scripts/restore_drill.py --keep             keep the temp dir (default: removed)

Copies the snapshot into a FRESH temp directory, then loads every file the way Du's loaders do
(core.store_persist.read_json_durable for .json, line-by-line parse for .jsonl), checks each against its
core.state_validate schema, and, when the snapshot's _backup_manifest.json carries sha256 (NASCENCE_STATE_SHA on
at backup time), checks the hashes too. Prints PASS/FAIL per file and exits 0 only when every file the manifest
says was copied or carried passes (1 = a file failed, 2 = no snapshot / refused). NEVER writes data/ (it refuses a
temp dir inside it); read-only on the backups.

Limit, stated plainly: this uses the shared durable reader, not each node's own private loader, so it proves a
snapshot is whole, parseable and shaped right, not that every node would accept every field.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MANIFEST = "_backup_manifest.json"


def latest_snapshot(backups: Path) -> Path | None:
    dirs = sorted((d for d in backups.glob("state_*") if d.is_dir()), reverse=True)
    for d in dirs:
        if (d / MANIFEST).exists():
            return d
    return dirs[0] if dirs else None


def load_one(p: Path):
    """(ok, detail) for one restored file."""
    from core import store_persist as sp, state_validate as sv
    try:
        if p.suffix == ".jsonl":
            n = 0
            dmg: list = []     # J-5046: lines that fail to parse AND hold NUL bytes = crash damage, a WARN not a FAIL
            for i, line in enumerate(p.read_bytes().decode("utf-8").splitlines(), 1):
                if line.strip():
                    try:
                        json.loads(line)
                        n += 1
                    except ValueError:
                        if "\x00" not in line:
                            raise
                        dmg.append(i)
            if dmg:
                return True, (f"{n} lines, WARN: {len(dmg)} NUL-damaged line(s) skipped (first at line {dmg[0]}); "
                              "the rows themselves are lost, the rest of the file loads")
            return True, f"{n} lines"
        val = sp.read_json_durable(p, "restore_drill")
        probs = sv.check_value(p.name, val, p.stat().st_size, None)
        if probs:
            return False, "; ".join(probs)
        return True, f"{p.stat().st_size} bytes"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {str(exc)[:160]}"


def drill(snap: Path, work: Path) -> list:
    from core import state_validate as sv
    man = {}
    try:
        man = json.loads((snap / MANIFEST).read_text(encoding="utf-8"))
    except Exception:
        pass
    rows: list = []
    for name, d in sorted((man.get("damaged_lines") or {}).items()):   # J-5046: recorded at backup time
        print(f"  NOTE  {name}  manifest records {d.get('count')} NUL-damaged line(s), first at line "
              f"{(d.get('first') or [[None]])[0][0]}")
    names = sorted(set(man.get("copied", {})) | set(man.get("carried", {}))) or \
        sorted(p.name for p in snap.iterdir() if p.is_file() and p.name != MANIFEST)
    for name, why in sorted(man.get("skipped", {}).items()):
        if name not in man.get("carried", {}):
            rows.append((name, False, f"source was skipped at backup time ({why}) and nothing carried forward"))
    for name in names:
        src = snap / name
        if not src.exists():
            rows.append((name, False, "listed in the manifest but missing from the snapshot"))
            continue
        dst = work / name
        shutil.copy2(src, dst)
        want = (man.get("sha256") or {}).get(name)
        if want and sv.digest(dst.read_bytes()) != want:
            rows.append((name, False, "sha256 differs from the manifest"))
            continue
        ok, detail = load_one(dst)
        rows.append((name, ok, detail + (" (sha256 ok)" if want else "")))
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="restore the latest state snapshot into a temp dir and load every file")
    ap.add_argument("--backups", default=str(ROOT / "data" / "backups"))
    ap.add_argument("--snapshot", default=None)
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args(argv)
    backups = Path(a.backups)
    snap = (backups / a.snapshot) if a.snapshot else (latest_snapshot(backups) if backups.is_dir() else None)
    if snap is None or not snap.is_dir():
        print(f"FAIL: no state_* snapshot under {backups}")
        return 2
    work = Path(tempfile.mkdtemp(prefix="restore_drill_"))
    live = (ROOT / "data").resolve()
    if live in work.resolve().parents or work.resolve() == live:
        print("REFUSING: temp dir is inside data/")
        return 2
    try:
        rows = drill(snap, work)
    finally:
        if not a.keep:
            shutil.rmtree(work, ignore_errors=True)
    bad = [r for r in rows if not r[1]]
    for name, ok, detail in rows:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print(f"restore drill: snapshot {snap.name}: {len(rows) - len(bad)} pass, {len(bad)} fail")
    return 1 if bad or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
