"""State guardian: rolling, VALIDATED snapshots of every file that is Du's mind, taken while he runs.

Why (F-5638, 2026-11-25): the boot-time backups (backup_memory.py / backup_identity.py) only fire at launch, so a
crash after hours of uptime lost the whole uptime (subconscious_state.json zero-filled 11-24 18:15; the newest good
copy was a Windows shadow copy 9 h older). This module runs on a timer inside the supervisor (a separate process,
so it keeps going when Du dies) and writes a snapshot every INTERVAL_S.

Each snapshot is data/_state_ring/<YYYYmmdd_HHMMSS>/<file>. A file is copied only if it is not empty / all-NUL
(backup_memory.source_damage) and, for .json, parses. A bad file is SKIPPED and named in the log, never copied, so
the ring can never be poisoned by a wiped file. A file identical to its copy in the previous snapshot is hard
linked (no extra bytes). Retention: every snapshot for 6 h, then one per hour to 48 h, then one per day to 14 d.

  python scripts/state_guardian.py once            take one snapshot now
  python scripts/state_guardian.py list            snapshots and how many files each holds
  python scripts/state_guardian.py latest NAME     newest VALID copy of NAME (prints its path)
"""
import hashlib, json, os, shutil, sys, threading, time
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
RING = DATA / "_state_ring"
INTERVAL_S = 20 * 60
KEEP_ALL_S = 6 * 3600
KEEP_HOURLY_S = 48 * 3600
KEEP_DAILY_S = 14 * 86400

sys.path.insert(0, str(Path(__file__).parent))
try:
    from backup_memory import STATE_FILES, source_damage
except Exception:                                    # keep working even if backup_memory cannot import
    STATE_FILES = ["subconscious_state.json", "subconscious_state.patterns.json",
                   "subconscious_state.patterns.delta.jsonl", "identity.json", "identity_estate.json"]

    def source_damage(p, chunk=1 << 20):
        try:
            if p.stat().st_size == 0:
                return "empty (0 bytes)"
            with open(p, "rb") as f:
                while True:
                    b = f.read(chunk)
                    if not b:
                        return "all NUL"
                    if b.strip(b"\x00"):
                        return None
        except OSError as exc:
            return f"unreadable: {exc}"

# Files outside STATE_FILES that are also Du: the identity axiom and reading state (backup_identity's targets).
EXTRA = ["identity/axiom.json", "reading_state.json", "frontier.json", "guidance_beliefs.json"]


AUTO_MAX_BYTES = 2 * 1024 * 1024


def _auto_files() -> list:
    """2026-11-25 crash: garden.json, thermal_ledger.json, boredom_state.json, moment_state.json and
    satisfaction_state.json were NUL-filled and had no copy anywhere, because the lists above are hand-kept.
    Any top-level data/*.json under 2 MB not already listed is snapshotted too, so a new state file is covered
    the day it appears. Append-only .jsonl logs and quarantine/temp names are left out."""
    try:
        listed = set(STATE_FILES) | set(EXTRA)
        skip = (".corrupt.", ".tmp", ".prev", ".bak", ".light.")
        return sorted(p.name for p in DATA.glob("*.json")
                      if p.name not in listed and not any(k in p.name for k in skip)
                      and 0 < p.stat().st_size <= AUTO_MAX_BYTES)
    except OSError:
        return []


def _log(msg):
    line = f"[state_guardian] {msg}"
    try:
        print(line, flush=True)
    except Exception:
        pass


def _sha(p: Path) -> str:
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _bad(p: Path) -> str | None:
    why = source_damage(p)
    if why:
        return why
    if p.suffix == ".json":
        try:
            json.loads(p.read_bytes().decode("utf-8"))
        except Exception as exc:
            return f"does not parse ({exc.__class__.__name__})"
    return None


def _snaps():
    if not RING.exists():
        return []
    return sorted(d for d in RING.iterdir() if d.is_dir() and len(d.name) == 15)


def snapshot() -> dict:
    """One snapshot. Never raises. Returns {'dir', 'copied', 'linked', 'skipped': [(name, why)], 'missing'}."""
    out = {"dir": None, "copied": 0, "linked": 0, "skipped": [], "missing": 0}
    try:
        prev = (_snaps() or [None])[-1]
        dest = RING / time.strftime("%Y%m%d_%H%M%S")
        dest.mkdir(parents=True, exist_ok=True)
        out["dir"] = str(dest)
        for name in list(STATE_FILES) + EXTRA + _auto_files():
            src = DATA / name
            if not src.exists():
                out["missing"] += 1
                continue
            try:
                why = _bad(src)
                if why:
                    out["skipped"].append((name, why))
                    continue
                dst = dest / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                old = (prev / name) if prev else None
                if old is not None and old.exists() and old.stat().st_size == src.stat().st_size and _sha(old) == _sha(src):
                    try:
                        os.link(old, dst)
                        out["linked"] += 1
                        continue
                    except OSError:
                        pass
                tmp = dst.with_name(dst.name + ".tmp")
                shutil.copyfile(src, tmp)
                with open(tmp, "rb+") as f:
                    os.fsync(f.fileno())
                os.replace(tmp, dst)
                out["copied"] += 1
            except Exception as exc:
                out["skipped"].append((name, f"copy failed: {exc.__class__.__name__}: {exc}"))
        if not any(dest.iterdir()):
            dest.rmdir()
    except Exception as exc:
        _log(f"snapshot failed: {exc.__class__.__name__}: {exc}")
    return out


def prune(now: float | None = None) -> int:
    now = now or time.time()
    keep, seen_h, seen_d, gone = set(), set(), set(), 0
    for d in reversed(_snaps()):
        try:
            t = time.mktime(time.strptime(d.name, "%Y%m%d_%H%M%S"))
        except ValueError:
            continue
        age = now - t
        if age <= KEEP_ALL_S:
            keep.add(d)
        elif age <= KEEP_HOURLY_S:
            k = d.name[:11]
            if k not in seen_h:
                seen_h.add(k); keep.add(d)
        elif age <= KEEP_DAILY_S:
            k = d.name[:8]
            if k not in seen_d:
                seen_d.add(k); keep.add(d)
    for d in _snaps():
        if d not in keep:
            shutil.rmtree(d, ignore_errors=True)
            gone += 1
    return gone


def tick():
    r = snapshot()
    gone = prune()
    msg = f"snapshot {Path(r['dir']).name if r['dir'] else '-'}: {r['copied']} copied, {r['linked']} unchanged"
    if r["skipped"]:
        msg += f", SKIPPED {len(r['skipped'])} DAMAGED: " + "; ".join(f"{n} ({w})" for n, w in r["skipped"])
    _log(msg + (f", pruned {gone}" if gone else ""))
    return r


def _loop(first_delay, interval):
    time.sleep(first_delay)
    while True:
        try:
            tick()
        except Exception as exc:
            _log(f"unexpected failure ({exc.__class__.__name__}: {exc})")
        time.sleep(interval)


def start_guardian_thread(first_delay: float = 60.0, interval: float = INTERVAL_S):
    """Daemon thread; returns it, or None if it could not start. Call once from the supervisor."""
    try:
        t = threading.Thread(target=_loop, args=(first_delay, interval), name="state-guardian", daemon=True)
        t.start()
        _log(f"scheduled: first in {first_delay:.0f} s, then every {interval/60:.0f} min -> {RING}")
        return t
    except Exception as exc:
        _log(f"could not start ({exc.__class__.__name__}: {exc})")
        return None


def latest(name: str):
    for d in reversed(_snaps()):
        p = d / name
        if p.exists() and not _bad(p):
            return p
    return None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "once"
    if cmd == "once":
        tick()
    elif cmd == "list":
        for d in _snaps():
            print(d.name, sum(1 for _ in d.rglob("*") if _.is_file()), "files")
    elif cmd == "latest" and len(sys.argv) > 2:
        print(latest(sys.argv[2]) or "none")
    else:
        print(__doc__)
