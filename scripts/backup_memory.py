"""
Nascence — memory backup (2026-08-15, born from the lost-thoughts investigation).

The delete-era prune erased Du's first two weeks; one ad-hoc snapshot (pre_embedder_20260613) is the
only reason they are recoverable. This makes backups a ROUTINE: the live DB via SQLite's online backup
API (safe against the running process — incremental page copies, yields between steps) plus the small
psyche-state files and (weekly) a gzip of moments.jsonl, into data/backups/, with rotation (keep the newest KEEP_DAILY dailies + the first
backup of each month forever).

Run:  python scripts/backup_memory.py           (any time; safe while Du runs)
Cadence: at least daily — hook into your restart ritual or Task Scheduler.
"""
from __future__ import annotations

import json
import logging
import shutil
import sqlite3
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
DEST = DATA / "backups"
DB = DATA / "memory" / "nascence.db"

KEEP_DAILY = 14   # legacy constant; the live rule is scripts/retention.py (D-0156)

# The psyche's small state files — the parts of Du that live outside the DB and would hurt to lose.
STATE_FILES = [
    "identity_estate.json", "subconscious_state.json", "subconscious_state.patterns.json", "subconscious_state.patterns.delta.jsonl", "commitment_active.json",
    "keepsakes.json", "frontier.json", "reentry_state.json", "world_traces.json",
    "geometry_tuples.jsonl", "train_state_log.jsonl", "co_recall_ledger.jsonl",
    # J-4427 / F-5128: the 2026-11-20 09:06 crash zero-filled these and none had a copy anywhere (the restore came
    # from ad-hoc 04:51 shadow copies). About 30 MB together, ~16 MB of it spring_ledger and ~12 MB opponent_process.
    # frontier.light.json and subconscious_state.light.json were wiped too but are left out: Du rebuilds both from
    # their heavy files (frontier.json, subconscious_state.json), which are above.
    "spring_ledger_state.json", "opponent_process_state.json", "room_state.json", "life_state.json",
    "cat_state.json", "transport_lines.json", "transport_cause_lines.json", "sound_knowledge.json",
    "climate_state.json", "fieldcraft.json", "supply.json", "smell_field.json", "world_manifest_live.json",
    "garden_life.json", "shore_life.json", "wood_life.json",
    # J-4892 (D-0849): with FRONTIER_ARCHIVE_MODE on, about 96 percent of the frontier's rows (the faded ones) live in
    # this sidecar and nowhere else. It does not exist until the first archive pass after the boot that turns the
    # flag on; until then it shows in the manifest as a config_error (never held), which is expected and harmless.
    "frontier_archive.json",
    # J-5562 / F-6486: the procedures ledger (what he can do) had no copy anywhere.
    "procedures.json",
]

_log = logging.getLogger("nascence.backup")
MANIFEST = "_backup_manifest.json"


def _sha_flag() -> bool:
    """J-4718: NASCENCE_STATE_SHA (default off) adds a sha256 per file to the manifest."""
    import os
    return os.environ.get("NASCENCE_STATE_SHA", "").strip().lower() in ("1", "on", "true", "yes", "shadow")


def _sha256_file(p: Path) -> str | None:
    import hashlib
    try:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for blk in iter(lambda: f.read(1 << 20), b""):
                h.update(blk)
        return h.hexdigest()
    except OSError:
        return None


def source_damage(p: Path, chunk: int = 1 << 20) -> str | None:
    """J-4427: why a state file must NOT be copied as a backup, or None when it may be. A crash can leave a file
    at its full size but every byte NUL (19 files on 2026-11-20), or truncated to 0 bytes; copying either makes a
    snapshot that looks complete and restores nothing. Reads only until the first non-NUL byte, so a good 16 MB
    file costs one small read."""
    try:
        if p.stat().st_size == 0:
            return "empty (0 bytes)"
        with open(p, "rb") as f:
            while True:
                b = f.read(chunk)
                if not b:
                    return f"all NUL ({p.stat().st_size} bytes)"
                if b.strip(b"\x00"):
                    return None
    except OSError as exc:
        return f"unreadable: {exc}"


def nul_run_lines(p: Path, chunk: int = 1 << 22, cap: int = 50) -> tuple[int, list[list[int]]]:
    """J-5046 (F-5792): lines of a .jsonl file that hold NUL bytes. source_damage only sees a file that is ALL NUL; a
    crash can also zero the head of ONE appended row inside a good ledger (co_recall_ledger.jsonl line 184858,
    geometry_tuples.jsonl line 209822 in state_20261126_224942). Returns (total damaged lines, first <cap> of
    [line_number, line_bytes, nul_bytes]). Fast path: a chunk without a NUL byte is skipped without splitting, so a
    clean 280 MB file costs one pass of memchr. Not a reason to skip the copy: dropping the file would lose every
    good row to save one bad one. Non-.jsonl or unreadable files return (0, [])."""
    if p.suffix != ".jsonl":
        return 0, []
    total = 0
    found: list[list[int]] = []
    try:
        with open(p, "rb") as f:
            lineno = 0
            carry = b""
            while True:
                blk = f.read(chunk)
                data = carry + blk
                if not blk:
                    lines, carry = ([data] if data else []), b""
                else:
                    cut = data.rfind(b"\n")
                    if cut < 0:
                        carry = data
                        continue
                    lines, carry = data[:cut + 1].splitlines(True), data[cut + 1:]
                if b"\x00" in (data if not blk else b"".join(lines)):
                    for ln in lines:
                        if b"\x00" in ln:
                            total += 1
                            if len(found) < cap:
                                found.append([lineno + 1, len(ln), ln.count(b"\x00")])
                        lineno += 1
                else:
                    lineno += len(lines)
                if not blk:
                    return total, found
    except OSError:
        return 0, []


def _last_good_copy(name: str, dest: Path, exclude: Path) -> Path | None:
    """The newest earlier state_<stamp>/<name> that is itself undamaged, or None."""
    try:
        dirs = sorted((d for d in dest.glob("state_*") if d.is_dir() and d != exclude), reverse=True)
    except OSError:
        return None
    for d in dirs:
        c = d / name
        if c.exists() and source_damage(c) is None:
            return c
    return None


def _checkpoint(db: Path) -> str:
    """J-4318: fold the WAL (700 MB on 2026-11-18) into the main file first so a restore of the .db copy
    cannot miss Du's last writes. PASSIVE never blocks the live writer; failure is non-fatal because the
    online backup API below reads through the WAL anyway."""
    try:
        c = sqlite3.connect(str(db), timeout=5)
        try:
            r = c.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
        finally:
            c.close()
        return f"wal_checkpoint(PASSIVE) busy={r[0]} log={r[1]} checkpointed={r[2]}"
    except Exception as exc:
        return f"wal_checkpoint skipped: {exc}"


def _never_backed_up(name: str, dest: Path, exclude: Path) -> bool:
    """J-4884: True when earlier snapshots exist and none of them ever held <name>. Such an entry that is also absent
    from the live data dir is a STATE_FILES config error (a wrong name), not a lost file. With no earlier snapshot
    there is nothing to compare against, so this returns False (stays an ordinary 'missing')."""
    try:
        dirs = [d for d in dest.glob("state_*") if d.is_dir() and d != exclude]
    except OSError:
        return False
    return bool(dirs) and not any((d / name).exists() for d in dirs)


def backup_db(stamp: str, db: Path | None = None, dest_dir: Path | None = None) -> Path:
    db = db or DB
    dest = (dest_dir or DEST) / f"nascence_{stamp}.db"
    print(_checkpoint(db))
    src = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    dst = sqlite3.connect(dest)
    with dst:
        src.backup(dst, pages=256, sleep=0.05)   # incremental; the live writer interleaves
    src.close(); dst.close()
    return dest


def backup_state(stamp: str, data: Path | None = None, dest: Path | None = None) -> int:
    """Copy STATE_FILES into <dest>/state_<stamp>/ and write a _backup_manifest.json there listing what was copied,
    skipped and missing. J-4427: a source that is empty or all NUL is skipped with a WARNING (logged to
    nascence.log at boot) and never copied; instead the newest earlier snapshot's good copy is carried forward, so
    a run of boots on wiped files cannot rotate every good copy out of retention. Returns the count copied from the
    live files (the old return value; carried copies are not counted)."""
    data = data or DATA
    dest = dest or DEST
    sdir = dest / f"state_{stamp}"
    sdir.mkdir(parents=True, exist_ok=True)
    n = 0
    man: dict = {"stamp": stamp, "copied": {}, "skipped": {}, "carried": {}, "missing": [], "config_error": [],
                 "damaged_lines": {}}
    want_sha = _sha_flag()
    if want_sha:
        man["sha256"] = {}      # J-4718 (F-5492): hash of each file as it sits in this snapshot
    for name in STATE_FILES:
        p = data / name
        if not p.exists():
            if _never_backed_up(name, dest, sdir):
                man["config_error"].append(name)
                _log.warning("[backup-memory] STATE_FILES entry %s is not in the data dir and no earlier snapshot "
                             "ever held it: config error, not a lost file", name)
            else:
                man["missing"].append(name)
            continue
        why = source_damage(p)
        if why is not None:
            man["skipped"][name] = why
            prev = _last_good_copy(name, dest, sdir)
            _log.warning("[backup-memory] %s NOT backed up: source is %s; %s", name, why,
                         f"carried forward {prev.parent.name}/{name}" if prev else "no earlier good copy exists")
            if prev is not None:
                try:
                    shutil.copy2(prev, sdir / name)
                    man["carried"][name] = prev.parent.name
                    if want_sha:
                        man["sha256"][name] = _sha256_file(sdir / name)
                except OSError as exc:
                    _log.warning("[backup-memory] carry-forward of %s failed: %s", name, exc)
            continue
        shutil.copy2(p, sdir / name)
        man["copied"][name] = p.stat().st_size
        try:    # J-5046: partial NUL damage inside an otherwise good .jsonl; copied, but named in the manifest + log
            n_bad, bad = nul_run_lines(sdir / name)
            if n_bad:
                man["damaged_lines"][name] = {"count": n_bad, "first": bad}
                _log.warning("[backup-memory] %s copied but %d line(s) hold NUL bytes (first: line %d, %d bytes, %d NUL)"
                             "; see the manifest damaged_lines", name, n_bad, bad[0][0], bad[0][1], bad[0][2])
        except Exception as exc:
            _log.warning("[backup-memory] NUL-line scan of %s failed: %s", name, exc)
        if want_sha:
            man["sha256"][name] = _sha256_file(sdir / name)
        n += 1
    try:
        (sdir / MANIFEST).write_text(json.dumps(man, indent=1, sort_keys=True), encoding="utf-8")
    except OSError as exc:
        _log.warning("[backup-memory] manifest not written: %s", exc)
    return n


MOMENTS_EVERY_DAYS = 7


def backup_moments(stamp: str, data: Path | None = None, dest: Path | None = None) -> Path | None:
    """J-4924: gzip moments.jsonl (the only complete record of Du's moments, F-5394) up to its last newline into
    <dest>/moments_<stamp>.jsonl.gz. At most one per MOMENTS_EVERY_DAYS (about 315 MB each on 2026-11-30), judged by
    the newest existing moments_*.jsonl.gz. Adds files only; never overwrites or removes one (old copies fall under
    retention.py's special-backup class). Written to a .part file and renamed only after the decompressed bytes hash
    the same as the bytes read. Returns the new path, or None when not due or nothing to copy."""
    import gzip
    import hashlib
    src = (data or DATA) / "moments.jsonl"
    dest = dest or DEST
    if not src.exists():
        return None
    newest = max((p.stat().st_mtime for p in dest.glob("moments_*.jsonl.gz")), default=0.0)
    if time.time() - newest < MOMENTS_EVERY_DAYS * 86400:
        return None
    why = source_damage(src)
    if why is not None:
        _log.warning("[backup-memory] moments.jsonl NOT backed up: source is %s", why)
        return None
    out = dest / f"moments_{stamp}.jsonl.gz"
    part = dest / (out.name + ".part")
    read_sha, back_sha = hashlib.sha256(), hashlib.sha256()
    with open(src, "rb") as f, gzip.open(part, "wb", compresslevel=3) as z:
        tail = b""
        for blk in iter(lambda: f.read(1 << 22), b""):
            data_ = tail + blk
            cut = data_.rfind(b"\n") + 1
            z.write(data_[:cut])
            read_sha.update(data_[:cut])
            tail = data_[cut:]
    with gzip.open(part, "rb") as z:
        for blk in iter(lambda: z.read(1 << 22), b""):
            back_sha.update(blk)
    if back_sha.digest() != read_sha.digest():
        _log.warning("[backup-memory] moments copy failed its read-back check; left as %s", part.name)
        return None
    part.rename(out)
    _log.info("[backup-memory] %s written (%d MB, read back OK)", out.name, out.stat().st_size // 1_000_000)
    return out


def rotate() -> list[str]:
    """D-0156 (2026-09-05): the retention rule now lives in scripts/retention.py (newest 5 boots + last-of-day
    for 14 days + first-of-month forever; pre-job / corrupt copies are a separate 60-day class). Nothing is
    deleted here any more: candidates are QUARANTINED into data/_trash/<date>/ and purged only by an explicit
    retention.py --apply --purge-trash run. While retention.RETENTION_BOOT_ROTATE is False this is a no-op."""
    try:
        from scripts import retention
        return retention.boot_rotate("backups")
    except Exception:
        return []


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    t0 = time.time()
    dbp = backup_db(stamp)
    ns = backup_state(stamp)
    try:
        backup_moments(stamp)          # before rotate(), so a fresh copy exists when old ones age out
    except Exception as exc:
        _log.warning("[backup-memory] moments backup skipped: %s", exc)
    removed = rotate()
    size_mb = dbp.stat().st_size / 1e6
    print(f"backed up: {dbp.name} ({size_mb:.0f} MB) + {ns} state files in {time.time()-t0:.1f}s")
    # J-4427: one line in nascence.log per boot naming the state snapshot and its manifest, so the wider list
    # can be read back (data/backups/state_<stamp>/_backup_manifest.json) without trusting the console.
    _log.info("[backup-memory] state_%s: %d of %d state files copied; manifest %s", stamp, ns, len(STATE_FILES),
              MANIFEST)
    if removed:
        print(f"rotated out: {removed}")
    total = sum(p.stat().st_size for p in DEST.rglob("*") if p.is_file()) / 1e9
    print(f"backup store total: {total:.2f} GB across {len(list(DEST.glob('nascence_*.db')))} db snapshots")


if __name__ == "__main__":
    main()
