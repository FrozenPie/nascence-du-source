"""J-5837: the DuX1 journal is safe to write from more than one process. No model calls, temp folders only."""
import os
import subprocess
import sys
import threading

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUX = os.path.join(HERE, "scripts", "dux1")
sys.path.insert(0, DUX)
import journal as J      # noqa: E402
import validate as V     # noqa: E402


def rec(i, text="x"):
    return {"k": "block", "id": i, "t": "OBJECT/1", "by": "script", "via": "t/1", "visibility": "lab",
            "status": "established", "origin": "generated", "body": {"text": text}}


def child(code, *args):
    return subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import journal as J, os\n"
                             "rec=lambda i: dict(%r, id=i)\n" % (DUX, rec("?")) + code, *args])


def start(folder):
    J.append_committed(folder, "v", [rec("seed")])
    return J.volume_path(folder, "v")


def test_two_concurrent_writers(tmp_path):
    folder = str(tmp_path)
    start(folder)
    code = "for n in range(60): J.append_committed(sys.argv[1], 'v', [rec('%s-%d' % (sys.argv[2], n))])"
    procs = [child(code, folder, who) for who in ("a", "b")]
    assert [p.wait(120) for p in procs] == [0, 0]
    view = J.load_view(folder)
    assert len(view.current) == 121 and not view.issues
    assert [x[0] for x in view.lines["v"]] == list(range(1, 122))
    assert V.validate_dir(folder).ok


def test_second_process_is_locked_out_and_a_dead_one_is_not(tmp_path):
    folder = str(tmp_path)
    start(folder)
    code = "try:\n J.lock_folder(sys.argv[1], 0.2)\nexcept J.LockTimeout:\n os._exit(7)\nos._exit(0)"
    with J.folder_lock(folder):
        assert child(code, folder).wait(60) == 7
    assert child(code, folder).wait(60) == 0      # exits holding it
    with J.folder_lock(folder, 1):
        pass


def test_threads_wait_their_turn(tmp_path):
    folder = str(tmp_path)
    start(folder)
    ts = [threading.Thread(target=lambda w=w: [J.append_committed(folder, "v", [rec("%s%d" % (w, n))])
                                               for n in range(20)]) for w in "ab"]
    [t.start() for t in ts]
    [t.join(60) for t in ts]
    assert len(J.load_view(folder).current) == 41 and V.validate_dir(folder).ok


def test_kill_mid_write(tmp_path):
    folder = str(tmp_path)
    path = start(folder)
    # a whole record on disk and half of the next, then the process dies before the commit
    code = ("w = J.VolumeWriter(sys.argv[1], 'v', resume=True)\n"
            "w.append(rec('lost-whole'))\n"
            "line = J.encode_line(dict(rec('lost-half'), seq=3))\n"
            "w.f.write(line[:len(line)//2]); w.f.flush(); os._exit(9)")
    assert child(code, folder).wait(60) == 9
    assert set(J.load_view(folder).current) == {"seed"}
    J.append_committed(folder, "v", [rec("after")])
    assert set(J.load_view(folder).current) == {"seed", "after"}
    assert b"lost-half"[:4] in open(path, "rb").read()        # still in the journal
    assert [d["err"] for d in J.damaged_lines(folder, "v")][0] == "truncated"


def test_kill_after_sync_before_commit(tmp_path):
    folder = str(tmp_path)
    start(folder)
    code = ("J.FAULT = lambda point: os._exit(9)\nJ.append_committed(sys.argv[1], 'v', [rec('uncommitted')])")
    assert child(code, folder).wait(60) == 9
    J.append_committed(folder, "v", [rec("after")])
    assert set(J.load_view(folder).current) == {"seed", "after"} and V.validate_dir(folder).ok


@pytest.mark.parametrize("which", [1, 3])        # a middle record, and the last committed one
def test_corrupted_line_is_set_aside_not_blocking(tmp_path, which):
    folder = str(tmp_path)
    path = start(folder)
    for n in ("two", "three"):
        J.append_committed(folder, "v", [rec(n)])
    lines = open(path, "rb").read().split(b"\n")
    lines[which] = lines[which].replace(b'"text":"x"', b'"text":"y"')
    open(path, "wb").write(b"\n".join(lines))
    first, _ = J.append_committed(folder, "v", [rec("four")])
    w = J.VolumeWriter(folder, "v")              # the full-scan writer does not refuse either
    w.close()
    assert first == 4                            # a committed number is never given out twice
    view = J.load_view(folder)
    assert "four" in view.current and len(view.current) == 3
    assert any(i["rule"] == "V03" for i in view.issues)
    kept = J.damaged_lines(folder, "v")
    assert len(kept) == 1 and kept[0]["err"] == "bad_checksum"
    assert "V03" in V.validate_dir(folder).rules()


def test_live_commit_hashes_nothing_and_seal_does(tmp_path, monkeypatch):
    folder = str(tmp_path)
    start(folder)
    J.append_committed(folder, "other", [rec("o1")])
    real = J.file_digest
    hashed = []
    monkeypatch.setattr(J, "file_digest", lambda p, upto=None: (hashed.append(os.path.basename(p)), real(p, upto))[1])
    J.append_committed(folder, "v", [rec("two")])
    assert hashed == [] and "two" in J.load_view(folder).current
    J.seal(folder)
    assert hashed == ["v.dux1"] and V.validate_dir(folder).ok
    # a batch run on top keeps the live records
    J.append_committed(folder, "v", [rec("three")])
    J.run_conversion(folder, "batch", {"other": [rec("o2")]}, {}, ["other"])
    assert {"two", "three", "o1", "o2"} <= set(J.load_view(folder).current)


def test_backup_and_restore(tmp_path):
    folder, dest = str(tmp_path / "live"), str(tmp_path / "bak")
    path = start(folder)
    J.append_committed(folder, "v", [rec("two")])
    J.backup(folder, dest)
    open(path, "wb").write(b"garbage\n")
    with pytest.raises(IOError):
        J.append_committed(folder, "v", [rec("no")])       # a damaged header needs a restore
    aside = J.restore(dest, folder)
    assert set(J.load_view(folder).current) == {"seed", "two"} and V.validate_dir(folder).ok
    assert open(os.path.join(aside, "v.dux1"), "rb").read() == b"garbage\n"
    open(os.path.join(dest, "v.dux1"), "ab").write(b"x")
    with pytest.raises(IOError):
        J.restore(dest, folder)
    assert set(J.load_view(folder).current) == {"seed", "two"}
