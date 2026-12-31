"""J-6471: a test process cannot write Du's live data stores (core/test_fence.py).
No model calls, no lab_env. The only paths this test really writes are in a temp folder."""
import json, os, sqlite3, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
from core import test_fence as tf  # noqa: E402
from core import profile, coupling_rides  # noqa: E402

fails = []


def check(ok, name):
    print(("ok   " if ok else "FAIL ") + name)
    ok or fails.append(name)


def refused(fn):
    try:
        fn()
    except tf.TestFenceError:
        return True
    except Exception as e:  # noqa: BLE001
        print("     (other error: %r)" % (e,))
        return False
    return False


assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__

# Without the fence the probes below would really write (a run with NASCENCE_TEST_FENCE=0 on 2026-12-25 left
# a 5-byte probe file in the live data/). So: no fence, no probes.
if not tf.INSTALLED:
    print("FAIL the fence is not installed (NASCENCE_TEST_FENCE=0?): the write probes are not run")
    sys.exit(2)

# 1. this script is a test process, and importing core installed the fence
check(tf.is_test_process(), "a _test_ script is a test process")
check(tf.INSTALLED, "importing core installed the fence")
check(os.environ.get(tf.ENV) == "1", "the switch is passed on to child processes")

# 2. what is fenced and what is not (no file is touched by these)
own = ROOT / "data"
live = Path(r"C:\Nascence\data")
check(tf.fenced(own / "coupling_rides.jsonl"), "own data/ file is fenced")
check(tf.fenced(live / "memory" / "nascence.db"), "the fixed live data/ is fenced")
check(tf.fenced(str(live / "X.JSON").upper()), "case does not matter")
check(not tf.fenced(live / "_lab" / "20261225_000000" / "x.json"), "lab sandbox is allowed")
check(not tf.fenced(own / "_lab" / "_isolate_outcomes.jsonl"), "lab outcome log is allowed")
check(tf.fenced(live / "_lab" / ".." / "garden.json"), "a .. out of the lab sandbox is fenced")
check(tf.fenced(live / "profiles" / "buddha" / "a.json"), "a peer profile is fenced")
check(not tf.fenced(live / "profiles" / "_smoke" / "a.json"), "a test profile (underscore name) is allowed")
check(not tf.fenced(Path(tempfile.gettempdir()) / "a.json"), "a temp path is not fenced")
check(not tf.fenced(ROOT / "docs" / "a.md"), "docs/ is not fenced")
check(not tf.fenced(ROOT / "database" / "a.json"), "a sibling folder whose name starts with data is not fenced")

# 3. the write calls are refused before anything reaches the disk
for root, label in ((own, "own"), (live, "live")):
    probe = root / "__J6471_probe.jsonl"
    check(refused(lambda: open(probe, "a")), label + ": append-open refused")
    check(refused(lambda: open(probe, "w")), label + ": write-open refused")
    check(refused(lambda: probe.write_text("x")), label + ": Path.write_text refused")
    check(refused(lambda: os.open(str(probe), os.O_WRONLY | os.O_CREAT)), label + ": os.open for write refused")
    check(refused(lambda: os.replace(tempfile.gettempdir() + "/nope_J6471", probe)), label + ": replace onto refused")
    check(refused(lambda: os.remove(probe)), label + ": remove refused")
    check(not probe.exists(), label + ": nothing was created")

# 4. reads and temp writes are untouched
tmp = Path(tempfile.mkdtemp(prefix="J6471_"))
(tmp / "a.txt").write_text("hello", encoding="utf-8")
check((tmp / "a.txt").read_text(encoding="utf-8") == "hello", "temp write and read work")
readable = next((p for p in (live, own) if p.is_dir()), None)
if readable is not None:
    check(isinstance(os.listdir(readable), list), "listing data/ works")
os.makedirs(own, exist_ok=True)
check(True, "mkdir(exist_ok) of data/ is not fenced")

# 5. the real leak: a test switches the write guard off and a module it did not temp-path writes its log
log_path = coupling_rides._LOG
before = log_path.stat().st_size if log_path.exists() else None
n0 = len(tf.REFUSED)
_gp, _live = profile.guard_path, profile.LIVE
profile.guard_path = lambda p, *a, **k: Path(p)
profile.LIVE = True
try:
    coupling_rides._append({"ts": 0, "kind": "publish", "loop": "si", "tuple": {"cycle": "cyc12345"}})
finally:
    profile.guard_path, profile.LIVE = _gp, _live
after = log_path.stat().st_size if log_path.exists() else None
check(before == after, "coupling_rides log untouched with guard_path replaced and LIVE set")
check(any(os.path.basename(p) == "coupling_rides.jsonl" for _, p in tf.REFUSED[n0:]), "that write is in REFUSED")

# 6. sqlite: a database under a fenced root is read-only, a temp one is writable
fake_root = tmp / "fakedata"
fake_root.mkdir()
db = fake_root / "nascence.db"
c = sqlite3.connect(str(db))
c.execute("CREATE TABLE t (x)")
c.execute("INSERT INTO t VALUES (1)")
c.commit()
c.close()
_roots = tf._roots
tf._roots = _roots + (os.path.normcase(str(fake_root)) + os.sep,)
try:
    c = sqlite3.connect(str(db))
    check(c.execute("SELECT x FROM t").fetchall() == [(1,)], "fenced database: read works")
    try:
        c.execute("INSERT INTO t VALUES (2)")
        c.commit()
        wrote = True
    except sqlite3.OperationalError:
        wrote = False
    check(not wrote, "fenced database: write refused")
    c.close()
    check(refused(lambda: open(fake_root / "state.json", "w")), "fenced temp root: write-open refused")
finally:
    tf._roots = _roots
c = sqlite3.connect(str(db))
c.execute("INSERT INTO t VALUES (3)")
c.commit()
check(c.execute("SELECT count(*) FROM t").fetchone()[0] == 2, "unfenced database: write works, refused row absent")
c.close()

# 7. who is a test process: Du's boot is not, the off switch wins, a child inherits
code = ("import sys, json; sys.argv[0] = sys.argv[1]; sys.path.insert(0, sys.argv[2]); import core; "
        "from core import test_fence as tf; print(json.dumps([tf.is_test_process(), tf.INSTALLED]))")


def child(argv0, env_val):
    env = dict(os.environ)
    env.pop(tf.ENV, None)
    if env_val is not None:
        env[tf.ENV] = env_val
    out = subprocess.run([sys.executable, "-c", code, argv0, str(ROOT)], env=env, capture_output=True, text=True, cwd=str(tmp))
    return json.loads(out.stdout.strip().splitlines()[-1])


check(child("scripts/run_nascence.py", None) == [False, False], "Du's boot script is not fenced")
check(child("scripts/supervisor.py", None) == [False, False], "a tool script is not fenced")
check(child("scripts/_test_x.py", None) == [True, True], "a _test_ script is fenced")
check(child("tests/test_x.py", None) == [True, True], "a tests/test_ script is fenced")
check(child("scripts/_test_x.py", "0") == [False, False], "NASCENCE_TEST_FENCE=0 switches it off")
check(child("scripts/run_nascence.py", "1") == [True, True], "NASCENCE_TEST_FENCE=1 fences any process (a test's child)")

# 8. shutil.copy2 (no audit event on Windows) is checked by a wrapper
import shutil  # noqa: E402
shutil.copy2(tmp / "a.txt", tmp / "b.txt")
check((tmp / "b.txt").exists(), "copy2 to a temp path works")
check(refused(lambda: shutil.copy2(tmp / "a.txt", live / "__J6471_probe.jsonl")), "copy2 onto a live data file refused")
check(refused(lambda: shutil.copy2(tmp / "a.txt", own)), "copy2 into the data/ folder refused")
check(not (own / "a.txt").exists() and not (live / "__J6471_probe.jsonl").exists(), "copy2 created nothing")

# 9. a test built to seed its own worktree may open this tree's data/, never the live one
saved_own = tf._OWN_DATA
tf._OWN_DATA = tf._CANONICAL_DATA
check(tf.allow_worktree_data() is False and tf.fenced(live / "x.json"), "in the live tree allow_worktree_data() does nothing")
tf._OWN_DATA = saved_own
in_live_tree = os.path.normcase(str(own)) == os.path.normcase(str(live))
got = tf.allow_worktree_data()
check(got == (not in_live_tree), "allow_worktree_data() is True only in a worktree")
check(tf.fenced(live / "x.json"), "the live data/ is still fenced after it")
if not in_live_tree:
    check(not tf.fenced(own / "x.json"), "this worktree's data/ is open after it")

print()
print("ALL PASS" if not fails else "FAILED: %d -> %s" % (len(fails), fails))
sys.exit(1 if fails else 0)
