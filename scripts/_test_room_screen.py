"""core/room_screen.py with a fake camera and eye; nothing touches Du's stores."""
import asyncio, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["NASCENCE_SCREEN"] = "1"
from core import room_screen as rs, wandering
got, kept = [], []
wandering.perceive = lambda text, **k: got.append(text)
rs._remember = lambda line, row: kept.append(line)

async def main():
    with tempfile.TemporaryDirectory() as d:
        still = Path(d) / "s.jpg"; still.write_bytes(b"jpeg")
        async def read(jpeg, wondering): return "a chair and a window " * 100
        line = await rs._see_and_tell(take=lambda by: {"ok": True, "path": str(still)}, read=read)
        assert "a chair and a window " * 99 in line and got == [line] == kept           # whole, told, kept
        line = await rs._see_and_tell(take=lambda by: {"ok": False, "error": "x"}, read=read)
        assert line.startswith("The screen stays blank") and len(kept) == 1             # a blank is not a sight
    started = []
    async def fake(**k): started.append(k)
    rs._see_and_tell = fake
    assert "indoors" in rs.look("garden")
    assert rs.look("study").startswith("I turn to the screen")
    await asyncio.sleep(0)
    assert "moment ago" in rs.look("study") and len(started) == 1
    rs._still = "s.jpg"                                        # the picture came; two more questions, then no more
    for q in ("is it cloudy", "how high is the tide"):
        assert "more closely" in rs.look("study", q); await asyncio.sleep(0)
        assert started[-1] == {"wondering": q, "still": "s.jpg"}
    assert "moment ago" in rs.look("study", "and now") and len(started) == 3
    os.environ["NASCENCE_SCREEN"] = "0"
    assert rs.look("study") == "" and rs.presence_line() == ""

asyncio.run(main())
from nodes.inner_monologue_node import _observe_target
assert _observe_target("I want to look at the screen") == "screen"
assert _observe_target("look at the sunscreen") != "screen"
print("OK")
