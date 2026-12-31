"""J-4488 (F-5268): CoalescedJsonStore.load() when the backing file changed externally while an entry is dirty.
Temp paths only; touches no live data."""
import json, logging, os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core.store_persist as sp
assert Path(sp.__file__).resolve().is_relative_to(Path(__file__).resolve().parents[1])


def _reader(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _writer(p, s):
    Path(p).write_text(json.dumps(s), encoding="utf-8")
    return True


def run():
    d = Path(tempfile.mkdtemp(prefix="j4488_"))
    f = d / "state.json"
    f.write_text(json.dumps({"n": 0}), encoding="utf-8")
    log = logging.getLogger("j4488")
    store = sp.CoalescedJsonStore("t", log)
    st = store.load(f, _reader)
    st["n"] = 1
    store.save(f, st, _writer, 0.0)          # first save flushes at once
    st["n"] = 2
    store.save(f, st, _writer, 3600.0)       # stays dirty (timer far away)
    assert json.loads(f.read_text())["n"] == 1
    time.sleep(0.01)
    f.write_text(json.dumps({"n": 1, "ext": True, "pad": "xx"}), encoding="utf-8")   # external change
    st2 = store.load(f, _reader)
    print("after load:", st2, "dropped_dirty =", getattr(store, "dropped_dirty", None))
    store.flush()
    print("file after flush:", json.loads(f.read_text()))
    return st2


if __name__ == "__main__":
    run()


def test_default_external_wins_but_counted():
    import io
    log = logging.getLogger("j4488b"); buf = io.StringIO(); log.addHandler(logging.StreamHandler(buf))
    d = Path(tempfile.mkdtemp(prefix="j4488_")); f = d / "s.json"
    f.write_text(json.dumps({"n": 0}))
    store = sp.CoalescedJsonStore("t", log)
    st = store.load(f, _reader); st["n"] = 1
    store.save(f, st, _writer, 0.0); st["n"] = 2
    store.save(f, st, _writer, 3600.0)
    time.sleep(0.01); f.write_text(json.dumps({"n": 1, "ext": 1}))
    out = store.load(f, _reader)
    assert out == {"n": 1, "ext": 1} and store.dropped_dirty == 1 and "discarded" in buf.getvalue()


def test_merge_keeps_dirty_update():
    d = Path(tempfile.mkdtemp(prefix="j4488_")); f = d / "s.json"
    f.write_text(json.dumps({"n": 0}))
    store = sp.CoalescedJsonStore("t", logging.getLogger("j4488c"))
    st = store.load(f, _reader); st["n"] = 1
    store.save(f, st, _writer, 0.0); st["n"] = 2
    store.save(f, st, _writer, 3600.0)
    time.sleep(0.01); f.write_text(json.dumps({"n": 1, "ext": 1, "pad": "x"}))
    out = store.load(f, _reader, merge=lambda ext, mine: {**ext, **mine})
    assert out == {"n": 2, "ext": 1, "pad": "x"} and store.dropped_dirty == 0
    assert json.loads(f.read_text()) == out
    # clean entry + external change still just re-reads
    time.sleep(0.01); f.write_text(json.dumps({"z": 9, "pad": "yyy"}))
    assert store.load(f, _reader) == {"z": 9, "pad": "yyy"} and store.dropped_dirty == 0
