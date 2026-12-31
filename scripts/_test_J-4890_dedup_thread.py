"""J-4890: dedup_reading_fragments runs off the event loop; same rows filed; concurrent writer does not deadlock."""
import asyncio, sqlite3, tempfile, threading, time
from pathlib import Path
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
import core.memory.store as st
assert "wt_J-4890" in core.__file__, core.__file__


def _mk(path):
    c = sqlite3.connect(path)
    c.execute("CREATE TABLE memory_fragments (fragment_id TEXT PRIMARY KEY, content TEXT, origin TEXT, chapter_id TEXT,"
              " replay_count INT, importance REAL, timestamp REAL)")
    rows = []
    for i in range(300):
        body = f"passage {i % 100} " + "x" * 2000
        rows.append((f"f{i}", f"[From 'B']{' ' if i%2 else ''}{body}", "reading", None, 0, 0.5, float(i)))
    c.executemany("INSERT INTO memory_fragments VALUES (?,?,?,?,?,?,?)", rows)
    c.commit(); c.close()


def _run(use_thread, tmp):
    p = Path(tmp) / ("t.db" if use_thread else "i.db")
    _mk(str(p))
    st.DB_PATH = p
    st._connect = lambda: (lambda c: (setattr(c, "row_factory", sqlite3.Row), c)[1])(
        sqlite3.connect(str(p), check_same_thread=False, timeout=30.0))
    async def go():
        if use_thread:
            stop = threading.Event()
            def writer():
                w = sqlite3.connect(str(p), timeout=30.0)
                n = 0
                while not stop.is_set():
                    w.execute("CREATE TABLE IF NOT EXISTS side(x)"); w.execute("INSERT INTO side VALUES (1)"); w.commit(); n += 1
                w.close()
            t = threading.Thread(target=writer); t.start()
            n = await asyncio.wait_for(asyncio.to_thread(st.dedup_reading_fragments), 60)
            stop.set(); t.join()
        else:
            n = st.dedup_reading_fragments()
        return n
    n = asyncio.run(go())
    c = sqlite3.connect(str(p))
    filed = sorted(r[0] for r in c.execute("SELECT fragment_id FROM memory_fragments WHERE chapter_id IS NOT NULL"))
    return n, filed


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    a = _run(False, d); b = _run(True, d)
    assert a == b and a[0] == 200, (a[0], b[0])
src = open(st.__file__, encoding="utf-8").read()
assert "asyncio.to_thread(dedup_reading_fragments)" in src, "store_cap_worker must use to_thread"
print("OK J-4890", a[0])
