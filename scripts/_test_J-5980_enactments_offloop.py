"""J-5980: the deed read runs off the loop when the switch is on, inline when off; same rows. Temp stores only."""
import asyncio, os, sqlite3, sys, tempfile, threading
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
from core import commitment_ledger as cl, flow_switch, enactments_offloop
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__

tmp = Path(tempfile.mkdtemp(prefix="J-5980_"))
(tmp / "memory").mkdir()
con = sqlite3.connect(str(tmp / "memory" / "nascence.db"))
con.execute("CREATE TABLE memory_fragments (content TEXT, origin TEXT, timestamp REAL)")
con.executemany("INSERT INTO memory_fragments VALUES (?,?,?)", [(f"letter {i}", "letter", 100.0 + i) for i in range(50)])
con.commit(); con.close()
cl._DIR = tmp
flow_switch._SWITCH_F = tmp / "flow_switches.json"

seen = {}
real = cl._recent_enactments
def spy(since):
    seen["thread"] = threading.current_thread() is threading.main_thread()
    return real(since)
cl._recent_enactments = spy

async def main():
    flow_switch._reset_cache(); os.environ.pop("NASCENCE_FLOW_ENACTMENTS_OFF_LOOP", None)
    off = await enactments_offloop.recent(0)
    assert seen["thread"] is True, "off = inline"
    assert await enactments_offloop.prefetch([{"load_bearing": True, "held_since": 0}]) is None
    os.environ["NASCENCE_FLOW_ENACTMENTS_OFF_LOOP"] = "1"
    on = await enactments_offloop.recent(0)
    assert seen["thread"] is False, "on = worker thread"
    assert on == off and len(on) == 40 and on[0]["ts"] > on[-1]["ts"]
    pf = await enactments_offloop.prefetch([{"load_bearing": True, "held_since": 0}, {"load_bearing": False}])
    assert pf == off
    assert await enactments_offloop.prefetch([{"load_bearing": False}]) is None
    # fail-open: thread path raising falls back inline
    def boom(since):
        if not threading.current_thread() is threading.main_thread(): raise RuntimeError("x")
        return real(since)
    cl._recent_enactments = boom
    assert await enactments_offloop.recent(0) == off
    # _check_achievements takes handed-in deeds
    cl._recent_enactments = lambda s: (_ for _ in ()).throw(AssertionError("must not read"))
    out = cl._check_achievements([{"id": "a", "load_bearing": True, "held_since": 0, "statement": "zzz"}], "c", 1.0, ens=[])
    assert isinstance(out, list)
asyncio.run(main())
print("PASS J-5980")
