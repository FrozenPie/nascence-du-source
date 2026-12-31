"""Regression runner (J-5328, docs/staged/test_coverage_characterisation.md Steps 1-2).

    python scripts/run_regression.py              # every script in the manifest
    python scripts/run_regression.py wake cons    # only listed scripts whose path contains a word
    python scripts/run_regression.py --list

Runs only what docs/regression_manifest.json lists, one process each, with a timeout and a throwaway
TEMP directory. Exit 0 only if every selected script passes.

Each child carries a guard (an audit hook) that refuses writes under a live data/ directory, writable
sqlite opens there, and connections to the local model ports (11000-11999) or off this machine. A
refusal is recorded, so a script that swallows the error still fails. The guard is a safety net for
Python-level access, not a sandbox: read a script before adding it to the manifest.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "regression_manifest.json"
LIVE_ROOT = Path(r"C:\Nascence")
DEFAULT_TIMEOUT = 180

GUARD = r'''
import os, sys

_DATA = [os.path.normcase(os.path.abspath(p)) for p in os.environ["REGRESSION_GUARD_DATA"].split(os.pathsep)]
_REPORT = os.environ["REGRESSION_GUARD_REPORT"]
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC


def _live(path):
    if isinstance(path, bytes):
        path = path.decode("utf-8", "replace")
    if not isinstance(path, (str, os.PathLike)):
        return False
    p = os.path.normcase(os.path.abspath(os.fspath(path)))
    return any(p == d or p.startswith(d + os.sep) for d in _DATA)


def _refuse(what):
    with open(_REPORT, "a", encoding="utf-8") as fh:
        fh.write(what.replace("\n", " ") + "\n")
    raise PermissionError("regression guard refused: " + what)


def _hook(event, args):
    if event == "open":
        path, mode, flags = args
        writing = any(c in mode for c in "wax+") if isinstance(mode, str) else bool((flags or 0) & _WRITE_FLAGS)
        if writing and _live(path):
            _refuse("write %s" % (path,))
    elif event in ("os.remove", "os.rmdir", "os.mkdir", "os.truncate"):
        # mkdir of a directory that already exists changes nothing
        if _live(args[0]) and not (event == "os.mkdir" and os.path.isdir(args[0])):
            _refuse("%s %s" % (event, args[0]))
    elif event == "os.rename":
        if _live(args[0]) or _live(args[1]):
            _refuse("rename %s -> %s" % (args[0], args[1]))
    elif event == "sqlite3.connect":
        db = os.fsdecode(args[0]) if isinstance(args[0], (bytes, os.PathLike)) else str(args[0])
        path = db
        if db.startswith("file:"):
            if "mode=ro" in db:
                return
            path = db[5:].split("?")[0].lstrip("/")
        if path != ":memory:" and _live(path):
            _refuse("sqlite %s" % db)
    elif event == "socket.connect":
        addr = args[1]
        if isinstance(addr, tuple):
            host, port = str(addr[0]), addr[1]
            if host not in ("127.0.0.1", "::1", "localhost") or 11000 <= port <= 11999:
                _refuse("connect %s:%s" % (host, port))


sys.addaudithook(_hook)
'''


def run_one(entry: dict, guard_dir: Path, work: Path) -> tuple[bool, str, float]:
    path = ROOT / entry["path"]
    if not path.is_file():
        return False, "missing file", 0.0
    tmp = Path(tempfile.mkdtemp(dir=work))
    report = tmp / "guard_refusals.txt"
    env = dict(os.environ)
    env.update(
        TEMP=str(tmp), TMP=str(tmp), TMPDIR=str(tmp),
        PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1",
        PYTHONPATH=os.pathsep.join([str(guard_dir), str(ROOT)]),
        REGRESSION_GUARD_DATA=os.pathsep.join(sorted({str(ROOT / "data"), str(LIVE_ROOT / "data")})),
        REGRESSION_GUARD_REPORT=str(report),
        # lab_env (job-queue skill) puts its lab dirs under NASCENCE_ROOT/data/_lab
        NASCENCE_ROOT=str(tmp / "nascence_root"),
        # lab_env refuses to run beside a live Du to protect the model lanes; the guard already refuses them
        LAB_ALLOW_CONTENTION="1",
        # an embedding model loads from the local cache, on the CPU: no download, nothing on Du's card
        HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", CUDA_VISIBLE_DEVICES="-1",
    )
    cmd = [sys.executable]
    if entry.get("runner") == "pytest":
        cmd += ["-m", "pytest", "-q", "-p", "no:cacheprovider", str(path)]
    else:
        cmd += [str(path)]
    start = time.time()
    try:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=entry.get("timeout", DEFAULT_TIMEOUT))
    except subprocess.TimeoutExpired:
        return False, "timeout", time.time() - start
    took = time.time() - start
    if report.exists():
        return False, "guard: " + report.read_text(encoding="utf-8").splitlines()[0], took
    if proc.returncode != 0:
        lines = (proc.stdout + "\n" + proc.stderr).strip().splitlines()
        return False, f"exit {proc.returncode}: {lines[-1] if lines else ''}", took
    return True, "", took


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))["scripts"]
    words = [a for a in argv if a != "--list"]
    if words:
        unmatched = [w for w in words if not any(w in e["path"] for e in entries)]
        if unmatched:
            print(f"not in {MANIFEST.name}, refused: {', '.join(unmatched)}")
            return 2
        entries = [e for e in entries if any(w in e["path"] for w in words)]
    if "--list" in argv:
        for e in entries:
            print(e["path"])
        return 0
    if not entries:
        print("manifest lists no scripts")
        return 2
    failed = 0
    with tempfile.TemporaryDirectory(prefix="regress_", ignore_cleanup_errors=True) as work:
        guard_dir = Path(work) / "guard"
        guard_dir.mkdir()
        (guard_dir / "sitecustomize.py").write_text(GUARD, encoding="utf-8")
        for e in entries:
            ok, why, took = run_one(e, guard_dir, Path(work))
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'} {took:6.1f}s {e['path']}" + (f"  [{why}]" if why else ""), flush=True)
    print(f"{len(entries) - failed}/{len(entries)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
