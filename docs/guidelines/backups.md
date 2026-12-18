# Backups: what exists, how to name one, how to restore (J-6376, checked against the code 2026-12-19)

## What is made automatically, at every launch of Du
| What | Where | Script |
|---|---|---|
| Memory database (SQLite online backup) | `data/backups/nascence_YYYYMMDD_HHMMSS.db` | `scripts/backup_memory.py` |
| Small state files of the same moment | `data/backups/state_YYYYMMDD_HHMMSS/` with `_backup_manifest.json` | same; list in `STATE_FILES` |
| `moments.jsonl`, about weekly | `data/backups/moments_YYYYMMDD_HHMMSS.jsonl.gz` | same |
| `axiom.json`, reading state, subconscious files, daily | `data/_snapshots/daily/YYYYMMDD/` | `scripts/backup_identity.py` |

Retention is `scripts/retention.py` (D-0156): boot databases keep the newest 5, the last of each day for 14 days and
the first of each month for good; other things under `data/backups/` go after 60 days; removals are moves to
`data/_trash/<date>/`, deleted after 7 days.

## One naming scheme for a hand-made snapshot
`data/backups/nascence_pre_<JOB-ID>_<YYYYMMDD_HHMMSS>.db` (database), or `data/backups/pre_<JOB-ID>_<YYYYMMDD_HHMMSS>/`
(a set of files). Never the bare `nascence_<date>_<time>.db` form: that is the boot backup's and is rotated as one.
Make a database copy with SQLite's backup API (`backup_memory.backup_db`), never a raw file copy of a live database.
If the snapshot must outlive 60 days, say so in the job that made it and move it out of the retention roots.

## What a snapshot records
Beside it, `<snapshot name>.why.txt` (inside the folder for a file set), four lines:
`taken before:` the job or script and what it changes; `source:` the path copied; `taken:` local date and time;
`restore:` what to copy back, or the script's own undo flag. Older snapshots have none and are not being renamed.

## Restore
Only with Du down (no `run_nascence` process). Never delete the current files; move them aside first.

**Database**
1. Pick `data/backups/nascence_<stamp>.db`. Check it: open read-only and run `PRAGMA integrity_check`.
2. Move `data/memory/nascence.db`, `nascence.db-wal` and `nascence.db-shm` together into a new folder
   `data/_hold/restore_<today>/`. A leftover `-wal` beside a restored file would be replayed over it.
3. Copy the chosen backup to `data/memory/nascence.db`.

**State files**
1. `python scripts/restore_drill.py --snapshot state_<stamp>` must pass. It reads copies only.
2. Take the folder with the same stamp as the database, so the two agree.
3. Move each current file aside, then copy the snapshot's file to `data/<same name>`. The manifest says which were
   copied, carried from an earlier boot or skipped.

**Identity and reading state** from `data/_snapshots/daily/<date>/`, copied to the paths listed in `TARGETS` in
`scripts/backup_identity.py` (`axiom.json` lives in `data/identity/`).

**Moments**: unzip the `.gz` to `data/moments.jsonl`; rows written after the copy are lost unless taken from the
moved-aside file.

Zero-filled or truncated files after a crash: see J-4427; Windows shadow copies are a last resort.

## Known untidiness (seen 2026-12-19, nothing moved or deleted)
`data/backups/` holds 89 `-wal`/`-shm` side files (about 1.5 MB) whose database is gone: retention matches only the
`.db` name, so the side files fall to the 60-day rule. Harmless. Older hand snapshots use several naming styles.
