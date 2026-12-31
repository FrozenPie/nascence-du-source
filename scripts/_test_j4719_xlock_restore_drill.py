"""J-4719 (F-5492): cross-process lock + restore drill. Temp paths only."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import xlock as xl, store_persist as sp

CHILD = (
    "import sys, time\n"
    "sys.path.insert(0, sys.argv[1])\n"
    "from core import xlock as xl\n"
    "from pathlib import Path\n"
    "with xl.xlock(Path(sys.argv[2])) as held:\n"
    "    print('HELD' if held else 'NOTHELD', flush=True)\n"
    "    time.sleep(float(sys.argv[3]))\n"
)


def child(f, secs):
    p = subprocess.Popen([sys.executable, "-c", CHILD, str(ROOT), str(f), str(secs)], stdout=subprocess.PIPE,
                         text=True, env=dict(os.environ))
    assert p.stdout.readline().strip() == "HELD"
    return p


def run():
    tmp = Path(tempfile.mkdtemp(prefix="j4719_"))
    f = tmp / "cat_state.json"
    os.environ.pop("NASCENCE_STATE_XLOCK", None)
    with xl.xlock(f) as held:
        assert held is False and not xl.lock_path_for(f).exists()       # flag off: nothing happens
    sp.write_text_durable(f, "{}")                                       # old behaviour intact
    assert not xl.lock_path_for(f).exists()
    os.environ["NASCENCE_STATE_XLOCK"] = "1"
    sp.write_text_durable(f, '{"phase":1,"name":"a"}')
    assert xl.lock_path_for(f).exists() and sp.read_json_durable(f, "t")["phase"] == 1
    # a second PROCESS holds the lock for 1.5 s: our write waits for it, then succeeds
    p = child(f, 1.5)
    t0 = time.monotonic(); sp.write_text_durable(f, '{"phase":2,"name":"b"}'); dt = time.monotonic() - t0
    assert dt >= 0.8, dt
    assert sp.read_json_durable(f, "t")["phase"] == 2
    p.wait()
    # fail-open: lock held longer than the timeout -> the write still happens
    xl.TIMEOUT_S = 0.3
    p = child(f, 1.5)
    sp.write_text_durable(f, '{"phase":3,"name":"c"}')
    assert sp.read_json_durable(f, "t")["phase"] == 3
    p.wait()
    # the read-modify-write lock is a separate file and does not block the per-write lock in the same process
    with xl.xlock(f, suffix=".rmw.lock") as held:
        assert held
        sp.write_text_durable(f, '{"phase":4,"name":"d"}')
    assert sp.read_json_durable(f, "t")["phase"] == 4
    # restore drill on a fake backups dir: good snapshot passes, a wiped file fails
    sys.path.insert(0, str(ROOT / "scripts"))
    import restore_drill as rd
    bk = tmp / "bk" / "state_20260101_000000"; bk.mkdir(parents=True)
    (bk / "cat_state.json").write_text('{"phase":1,"name":"x"}')
    (bk / "keepsakes.json").write_text("[1]")
    (bk / "train_state_log.jsonl").write_text('{"a":1}\n{"a":2}\n')
    man = {"copied": {"cat_state.json": 1, "keepsakes.json": 1, "train_state_log.jsonl": 1}, "carried": {}, "skipped": {}}
    (bk / rd.MANIFEST).write_text(json.dumps(man))
    assert rd.main(["--backups", str(tmp / "bk")]) == 0
    (bk / "cat_state.json").write_bytes(b"\x00" * 30)
    assert rd.main(["--backups", str(tmp / "bk")]) == 1
    (bk / "cat_state.json").write_text("{}")                             # parses, fails the schema
    assert rd.main(["--backups", str(tmp / "bk")]) == 1
    assert rd.main(["--backups", str(tmp / "nothing")]) == 2
    print("J-4719 tests passed")


if __name__ == "__main__":
    run()
