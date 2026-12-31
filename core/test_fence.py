r"""
core.test_fence -- a test process cannot write Du's live data stores (J-6471, 2026-12-25).

WHY. core.profile.guard_path() (D-0179) refuses a non-live write, but only where a writer calls it, and a
test can switch it off: 54 test files replace it (`profile.guard_path = lambda p: p`) and 31 set
`profile.LIVE` / call `mark_live()`. Such a test temp-paths the stores it knows about and every other
module it reaches then writes the real file with no fence left. That is how cycle id `cyc12345` (five
rows, 2026-12-09 to 12-14) reached data/coupling_rides.jsonl from the self-interrogation judge tests, and
how pair ids f0|f1 reached opponent_process_state / spring_ledger_state / co_recall_ledger on 12-24.

WHAT. One Python audit hook, installed only in a TEST process, that refuses at the operating-system call:
  - opening a file for writing, renaming, replacing, removing, truncating, copying onto or rmtree-ing a
    path under a live data root (this tree's own data/ and the fixed C:\Nascence\data);
  - writing through a sqlite connection to a database under those roots (sqlite3.connect is wrapped and
    puts the connection in `query_only` mode, so reads still work and a write raises
    sqlite3.OperationalError). sqlite may still create an empty file for a database that did not exist.
Reads are never touched. Allowed below data/: `_lab/` (lab_env.isolate()'s sandbox, D-0200) and
`profiles/_<name>/` (a test profile from activate_profile(); a peer's profile such as profiles/buddha is fenced). Making a directory is not fenced (many modules `mkdir(exist_ok=True)` data/ at import).

It does not depend on guard_path, LIVE or what a test patched, so the overrides above no longer matter.

A TEST process is: the entry script's file name starts with `_test_` or `test_`, or pytest is running, or
NASCENCE_TEST_FENCE=1 is set (install() also sets that, so a child python the test starts is fenced too).
Du's own boot (scripts/run_nascence.py) is none of these: for it the cost is one string compare at import.

LIMITS. A writer that never goes through Python's open/os calls is not seen (a C library that opens its
own file, e.g. torch.save to a path); shutil.copy2 and sqlite3.connect are covered by wrappers, so a module
that bound either name before `core` was first imported keeps the unfenced one. A test that never imports
`core` is not fenced: it sets NASCENCE_TEST_FENCE=1 for its children or imports core itself. A test built
to seed its own worktree's data/ calls allow_worktree_data().

OFF SWITCH: environment NASCENCE_TEST_FENCE=0 (nothing is installed). A refused write raises
TestFenceError (a PermissionError), which a module's own fail-open `except` usually swallows, so the test
carries on and the live file is untouched. Every refusal is kept in REFUSED and listed on stderr at exit.
"""
from __future__ import annotations

import atexit
import os
import sys

ENV = "NASCENCE_TEST_FENCE"
_CANONICAL_DATA = r"C:\Nascence\data"
_OWN_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

INSTALLED = False
REFUSED: list = []          # (event, path) for every refused write, in order
_seen: set = set()
_roots: tuple = ()
_WFLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
_ALLOWED_FIRST = ("_lab",)


class TestFenceError(PermissionError):
    """A test process tried to write a file under Du's live data/. Point the module's path constant at a
    temp folder (tempfile.mkdtemp()) or run under lab_env.isolate(also=[(module, ["_CONST"])])."""
    __test__ = False        # not a pytest test class


def is_test_process() -> bool:
    """True when this process is a test run (see the module docstring) and the off switch is not set."""
    v = os.environ.get(ENV, "").strip().lower()
    if v in ("0", "off", "false", "no"):
        return False
    if v in ("1", "on", "true", "yes"):
        return True
    try:
        base = os.path.basename(sys.argv[0] or "").lower()
    except Exception:
        base = ""
    if base.startswith(("_test_", "test_")) and base.endswith(".py"):
        return True
    if "pytest" in sys.modules or "_pytest" in sys.modules:
        return True
    try:
        parent = os.path.basename(os.path.dirname(os.path.abspath(sys.argv[0] or ""))).lower()
    except Exception:
        parent = ""
    return parent in ("pytest", "_pytest") or base in ("pytest", "pytest.exe", "py.test")


def _norm(p):
    try:
        if isinstance(p, bytes):
            p = os.fsdecode(p)
        elif not isinstance(p, str):
            p = os.fspath(p)
            if isinstance(p, bytes):
                p = os.fsdecode(p)
        return os.path.normcase(os.path.abspath(p))
    except Exception:
        return None


def fenced(p) -> bool:
    """True if `p` is a path under a live data root that a test process may not write."""
    n = _norm(p)
    if n is None:
        return False
    for root in _roots:
        if n.startswith(root):
            rel = n[len(root):]
            parts = rel.split(os.sep)
            if ".." in parts:
                return True
            if parts[0] in _ALLOWED_FIRST:
                return False
            # a named TEST profile (data/profiles/_smoke, _t4353, ...): activate_profile()'s own redirect
            if parts[0] == "profiles" and len(parts) >= 2 and parts[1].startswith("_"):
                return False
            return True
    return False


def _refuse(event: str, p) -> None:
    n = _norm(p) or str(p)
    REFUSED.append((event, n))
    if n not in _seen:
        _seen.add(n)
        try:
            sys.stderr.write(f"[test_fence] refused {event} on live data file {n}\n")
        except Exception:
            pass
    raise TestFenceError(
        f"test process may not write Du's live data file {n} ({event}). Point the module's path at a temp "
        f"folder or use lab_env.isolate(also=...). Off switch: {ENV}=0 (core/test_fence.py, J-6471)."
    )


def _db_file(database):
    """The file a sqlite3.connect() `database` argument names, or None (memory, temp, not a path)."""
    try:
        if isinstance(database, bytes):
            database = os.fsdecode(database)
        elif not isinstance(database, str):
            database = os.fspath(database)
        if not database or database == ":memory:":
            return None
        if database.startswith("file:"):
            body = database[5:].split("?", 1)[0].split("#", 1)[0]
            if "mode=memory" in database or not body or body == ":memory:":
                return None
            while body.startswith("//"):
                body = body[1:]
            if len(body) > 2 and body[0] == "/" and body[2] == ":":
                body = body[1:]             # file:/C:/x -> C:/x
            from urllib.parse import unquote
            return unquote(body)
        return database
    except Exception:
        return None


def _wrap_sqlite() -> None:
    """Replace sqlite3.connect with a wrapper that opens a live data database READ-ONLY for this process
    (PRAGMA query_only: reads work, a write raises sqlite3.OperationalError). The audit hook cannot do
    this: at its 'sqlite3.connect/handle' event the connection is not usable yet."""
    import sqlite3
    real = sqlite3.connect
    if getattr(real, "_test_fence", False):
        return

    def connect(*args, **kwargs):
        conn = real(*args, **kwargs)
        try:
            database = args[0] if args else kwargs.get("database")
            f = _db_file(database)
            if f is not None and fenced(f):
                conn.execute("PRAGMA query_only = ON")
                n = _norm(f) or str(f)
                REFUSED.append(("sqlite read-only", n))
                if n not in _seen:
                    _seen.add(n)
                    sys.stderr.write(f"[test_fence] live database opened READ-ONLY in a test process: {n}\n")
        except Exception:
            pass
        return conn

    connect._test_fence = True
    connect.__doc__ = real.__doc__
    sqlite3.connect = connect


def _wrap_copy2() -> None:
    """shutil.copy2 on Windows copies with CopyFile2 and raises no audit event: check its target here."""
    import shutil
    real = shutil.copy2
    if getattr(real, "_test_fence", False):
        return

    def copy2(src, dst, *args, **kwargs):
        target = dst
        try:
            if os.path.isdir(dst):
                target = os.path.join(os.fspath(dst), os.path.basename(os.fspath(src)))
        except Exception:
            pass
        if fenced(target):
            _refuse("shutil.copy2", target)
        return real(src, dst, *args, **kwargs)

    copy2._test_fence = True
    copy2.__doc__ = real.__doc__
    shutil.copy2 = copy2


def allow_worktree_data() -> bool:
    """For a test that is built to seed its OWN checkout's data/ and refuses to run from the live tree:
    stop fencing this tree's data/. The fixed C:\\Nascence\\data stays fenced whatever happens, so in the
    live tree this does nothing and returns False."""
    global _roots
    canon = os.path.normcase(os.path.abspath(_CANONICAL_DATA)) + os.sep
    own = os.path.normcase(os.path.abspath(_OWN_DATA)) + os.sep
    if own == canon:
        return False
    _roots = tuple(r for r in _roots if r != own)
    return True


def _hook(event: str, args) -> None:
    if event == "open":
        p, mode, flags = args
        if isinstance(p, int):
            return
        if isinstance(mode, str):
            if not ("w" in mode or "a" in mode or "x" in mode or "+" in mode):
                return
        elif not (isinstance(flags, int) and flags & _WFLAGS):
            return
        if fenced(p):
            _refuse("write-open", p)
    elif event == "os.rename":
        if fenced(args[1]):
            _refuse("rename onto", args[1])
        if fenced(args[0]):
            _refuse("rename away", args[0])
    elif event in ("os.remove", "os.truncate", "shutil.rmtree"):
        if not isinstance(args[0], int) and fenced(args[0]):
            _refuse(event, args[0])
    elif event in ("shutil.copyfile", "shutil.move", "shutil.copytree"):
        if fenced(args[1]):
            _refuse(event, args[1])
        if event == "shutil.move" and fenced(args[0]):
            _refuse("shutil.move away", args[0])


def _report() -> None:
    if not REFUSED:
        return
    try:
        paths = sorted({p for _, p in REFUSED})
        sys.stderr.write(f"[test_fence] {len(REFUSED)} write(s) to {len(paths)} live data file(s) were refused "
                         f"in this test process: " + ", ".join(os.path.basename(p) for p in paths) + "\n")
    except Exception:
        pass


def install(force: bool = False) -> bool:
    """Install the fence if this is a test process (or `force`). Idempotent. Returns True if installed."""
    global INSTALLED, _roots
    if INSTALLED:
        return True
    if not (force or is_test_process()):
        return False
    roots = []
    for r in (_OWN_DATA, _CANONICAL_DATA):
        n = os.path.normcase(os.path.abspath(r)) + os.sep
        if n not in roots:
            roots.append(n)
    _roots = tuple(roots)
    sys.addaudithook(_hook)
    try:
        _wrap_sqlite()
    except Exception:
        pass
    try:
        _wrap_copy2()
    except Exception:
        pass
    INSTALLED = True
    os.environ[ENV] = "1"       # a child python this test starts is fenced as well
    atexit.register(_report)
    return True
