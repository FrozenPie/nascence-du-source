"""J-4716 / F-5492: crash-injection tests for write_text_durable. A child process runs the writer and hard-exits
(os._exit, no cleanup, like a kill) at chosen points; the parent then checks read_json_durable never returns
blank/garbage: it returns the old or the new content (or .prev). Temp dirs only; never touches data/.

Run: python scripts/_test_J-4716_crash_injection.py        (child mode is internal: --child POINT PATH)"""
import os
import sys
import json
import shutil
import random
import tempfile
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OLD = {"v": "old", "pad": "x" * 5000}
NEW = {"v": "new", "pad": "y" * 5000}
POINTS = ["tmp_torn", "tmp_written", "after_rotate", "pre_replace", "post_replace", "none"]


def child(point: str, path: str) -> None:
    import core.store_persist as sp
    p = Path(path)
    real_fsync, real_replace = os.fsync, sp._replace_retry

    def fsync(fd):
        real_fsync(fd)
        if point == "tmp_torn":  # tmp half written, then killed
            with open(p.with_name(p.name + ".tmp"), "r+b") as tf:
                tf.truncate(2500)
            os._exit(9)
        if point == "tmp_written":
            os._exit(9)
    sp.os.fsync = fsync  # same os module; only the writer calls fsync in this process

    def replace(src, dst, *a, **k):
        is_main = Path(dst) == p
        if is_main and point == "pre_replace":
            os._exit(9)
        r = real_replace(src, dst, *a, **k)
        if not is_main and point == "after_rotate":
            os._exit(9)
        if is_main and point == "post_replace":
            os._exit(9)
        return r
    sp._replace_retry = replace
    sp.write_text_durable(p, json.dumps(NEW))
    os._exit(0)


def run_child(point, path):
    return subprocess.run([sys.executable, __file__, "--child", point, str(path)], cwd=str(ROOT), timeout=60).returncode


def classify(d):
    return d["v"]


def main():
    import core
    assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
    import core.store_persist as sp
    tmp = Path(tempfile.mkdtemp(prefix="J4716_"))
    fails = []
    try:
        for point in POINTS:
            for scenario in ("with_prev", "no_prev"):
                d = tmp / f"{point}_{scenario}"
                d.mkdir()
                f = d / "state.json"
                sp.write_text_durable(f, json.dumps(OLD), keep_prev=False)
                if scenario == "with_prev":
                    sp.write_text_durable(f, json.dumps(OLD))  # rotates, .prev = OLD
                rc = run_child(point, f)
                try:
                    got = sp.read_json_durable(f, "J4716")
                    v = classify(got)
                    ok = v in ("old", "new") and (got["pad"] in ("x" * 5000, "y" * 5000))
                except Exception as exc:
                    v, ok = f"EXC {exc!r}", False
                # new content only legal when the replace had happened
                if point in ("tmp_torn", "tmp_written", "after_rotate", "pre_replace") and v == "new":
                    ok = False
                if point in ("post_replace", "none") and v != "new":
                    ok = False
                print(f"{point:13s} {scenario:9s} child_rc={rc} read={v} {'OK' if ok else 'FAIL'}")
                if not ok:
                    fails.append((point, scenario, v))
        # random-timing hard-kill stress: kill a looping writer with Popen.kill(); never blank
        f = tmp / "stress.json"
        sp.write_text_durable(f, json.dumps(OLD))
        loop = ("import sys,json;sys.path.insert(0,%r);from pathlib import Path;import core.store_persist as sp;"
                "p=Path(%r);i=0\nwhile True:\n i+=1;sp.write_text_durable(p,json.dumps({'v':'new','pad':'y'*5000,'i':i}))"
                % (str(ROOT), str(f)))
        rnd = random.Random(4716)
        bad = 0
        for i in range(20):
            pr = subprocess.Popen([sys.executable, "-c", loop], cwd=str(ROOT))
            try:
                pr.wait(timeout=rnd.uniform(0.8, 2.0))
            except subprocess.TimeoutExpired:
                pass
            pr.kill()
            pr.wait()
            try:
                got = sp.read_json_durable(f, "J4716")
                if got.get("v") not in ("old", "new"):
                    bad += 1
            except Exception as exc:
                bad += 1
                print("stress read failure:", repr(exc))
        print(f"stress kills=20 bad_reads={bad}")
        if bad:
            fails.append(("stress", "", bad))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("RESULT:", "FAIL " + str(fails) if fails else "PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--child":
        child(sys.argv[2], sys.argv[3])
    else:
        sys.exit(main())
