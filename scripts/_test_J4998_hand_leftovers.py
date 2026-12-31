"""J-4998: clean_prose strip_lead, image_eye breaker/latency, pictures() cache. Run: python scripts/_test_J4998_hand_leftovers.py"""
import asyncio, json, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import model_client as mc, image_engine as ie, image_eye, telemetry

assert mc.clean_prose("## A Title\n\nBody") == "Body"                                   # default unchanged
assert mc.clean_prose("# FILE: a.py\nprint(1)", strip_lead=False) == "# FILE: a.py\nprint(1)"
assert mc.clean_prose("# Notes\n\ntext", strip_lead=False) == "# Notes\n\ntext"
assert mc.clean_prose("Sure, here's the file:\n# FILE: a.py\nx=1", strip_lead=False) == "# FILE: a.py\nx=1"
from core import code_hand
assert code_hand.parse_reply(mc.clean_prose("# FILE: a.py\nx=1", strip_lead=False), "d.py") == ("a.py", "x=1\n")

# pictures cache
d = Path(tempfile.mkdtemp()); ie._ART = d
for i in range(5):
    (d / f"s{i}.json").write_text(json.dumps({"stem": f"s{i}", "rendered_ts": i}))
    (d / f"s{i}.webp").write_bytes(b"x")
assert [p["stem"] for p in ie.pictures()] == [f"s{i}" for i in range(5)]
(d / "s9.json").write_text(json.dumps({"stem": "s9", "rendered_ts": 9}))
assert len(ie.pictures()) == 5                                                           # no webp yet
(d / "s9.webp").write_bytes(b"x"); assert len(ie.pictures()) == 6
time.sleep(0.02); (d / "s0.json").write_text(json.dumps({"stem": "s0", "rendered_ts": 0, "deleted_at": 1}))
assert len(ie.pictures()) == 5 and len(ie.pictures(True)) == 6
ie.pictures()[0]["stem"] = "mut"; assert ie.pictures()[0]["stem"] != "mut"                # copies, cache not poisoned
(d / "s1.json").unlink(); assert len(ie.pictures()) == 4

# eye latency row + breaker
rows = []
telemetry.log_llm_latency = lambda *a, **k: rows.append((a, k))
import aiohttp
class R:
    def raise_for_status(self): pass
    async def json(self): return {"message": {"content": "ok"}}
class Ctx:
    def __init__(s, r): s.r = r
    async def __aenter__(s): return s.r
    async def __aexit__(s, *a): pass
class Sess:
    fail = False
    async def __aenter__(s): return s
    async def __aexit__(s, *a): pass
    def post(s, *a, **k):
        if Sess.fail: raise aiohttp.ClientError("x")
        return Ctx(R())
aiohttp.ClientSession = Sess
assert asyncio.run(image_eye.attempt_look("AA", "generated", "http://127.0.0.1:1", "m")) == "ok"
assert rows and rows[-1][0][2] == "image_eye:look" and rows[-1][0][4] is True
Sess.fail = True
try: asyncio.run(image_eye.attempt_look("AA", "generated", "http://127.0.0.1:1", "m")); raise SystemExit("no raise")
except aiohttp.ClientError: pass
assert rows[-1][0][4] is False
print("OK")
