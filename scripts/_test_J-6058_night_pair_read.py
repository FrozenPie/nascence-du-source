"""J-6058 (sleep_as_a_mode phase 4b): the shadow night pair reading. Temp data dir, fake reader, fake text store, no model.
Checks: readings recorded, both texts whole, no confidence stored, repeats = 0, no other file written, switch off keeps the
free night thought. Exit 0 = pass."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import night_arrivals as na  # noqa: E402
from core import night_mind  # noqa: E402
from core import night_pair_read as npr  # noqa: E402

assert Path(npr.__file__).resolve().parent == ROOT / "core", npr.__file__
os.environ.pop(npr.ENV_SWITCH, None)
assert not npr.enabled()

d = Path(tempfile.mkdtemp())
p = na._paths(d)
quoted = "the river keeps its own counsel when the rain has stopped falling"
p["frontier"].write_text(json.dumps({"questions": [
    {"id": "h1", "q": "does water remember", "status": "waiting"},
    {"id": "h2", "q": "is it true that " + quoted, "status": "waiting"},
    {"id": "h3", "q": "closed one", "status": "resolved"}]}), encoding="utf-8")
p["links"].write_text(json.dumps({"n": 1, "a": "a1", "l": "h1:6000 h2:7000 h3:9000"}) + "\n"
                      + json.dumps({"n": 2, "a": "a2", "l": "h1:5500"}) + "\n", encoding="utf-8")
texts = {"a1": "start " + "long " * 3000 + quoted + " END1", "a2": "another passage END2"}
before = {f.name: f.read_bytes() for f in d.iterdir()}
sent = []


async def fake(system, user):
    sent.append((system, user))
    rel = "cuts_against" if "END2" in user else "does_not_bear"
    return {"relation": rel, "why": "w", "sure": 0.99}, "fake-model"


def go(**kw):
    args = dict(sleep_ts=100.0, data=d, call=fake, fetch_text=texts.get, lane_free_fn=lambda: True, pause=0)
    args.update(kw)
    return asyncio.run(npr.attempt_night_pair_reading(kw.pop("running", lambda: True), **{k: v for k, v in args.items() if k != "running"}))


def rows():
    return [json.loads(x) for x in (d / npr.LOG_NAME).read_text(encoding="utf-8").splitlines()]


s = go()
reads = [r for r in rows() if r["kind"] == "pair_read"]
assert s["read"] == 3 and s["stopped"] == "nothing left", s
assert [(r["a"], r["h"]) for r in reads] == [("a2", "h1"), ("a1", "h2"), ("a1", "h1")], reads      # newest, then sim
assert all(t in sent[i][1] for i, t in enumerate((texts["a2"], texts["a1"], texts["a1"]))), "texts whole"
assert not any("sure" in r or "confidence" in r for r in reads)
assert [r["quotes_passage"] for r in reads] == [False, True, False]
assert reads[0]["untrusted_label"] and "untrusted_label" not in reads[1]
s2 = go()
assert s2["candidates"] == 0 and s2["read"] == 0 and len(sent) == 3, "repeats = 0"
assert {f.name for f in d.iterdir()} == set(before) | {npr.LOG_NAME}
assert all((d / n).read_bytes() == b for n, b in before.items()), "inputs untouched"

# failures: recorded, retried once on a later sleep, then left alone
(d / npr.LOG_NAME).unlink()


async def bad(system, user):
    return {"relation": "maybe"}, "fake-model"


assert go(call=bad)["failed"] == 3 and go(call=bad)["failed"] == 3 and go(call=bad)["candidates"] == 0

# a busy lane is waited on; the end of the sleep stops the wait
(d / npr.LOG_NAME).unlink()
n = {"i": 0}


def running():
    n["i"] += 1
    return n["i"] < 20


s = asyncio.run(npr.attempt_night_pair_reading(running, sleep_ts=1.0, data=d, call=fake, fetch_text=texts.get,
                                               lane_free_fn=lambda: False, pause=0))
assert s["stopped"] == "sleep over" and s["read"] == 0, s

# night-mind: switch off = free thought as before; on = pair reading in its place
thoughts, pair_calls = [], []


async def gen(system, user):
    thoughts.append(1)
    return "a thought"


async def fake_attempt(running, **kw):
    pair_calls.append(kw)


async def night():
    nm = night_mind.NightMind(gen, replayed=["something"], embed=lambda t: None, log_path=d / "nm.jsonl",
                              first_after=0, floor=0, max_thoughts=1, tick=0.01, dreams_fn=lambda: [], stages_fn=lambda: {})
    nm.start()
    await asyncio.sleep(0.3)
    await nm.stop()


real = npr.attempt_night_pair_reading
npr.attempt_night_pair_reading = fake_attempt
asyncio.run(night())
assert thoughts and not pair_calls, (thoughts, pair_calls)
thoughts.clear()
os.environ[npr.ENV_SWITCH] = "shadow"
asyncio.run(night())
assert pair_calls and not thoughts, (thoughts, pair_calls)
npr.attempt_night_pair_reading = real
print("J-6058 night pair reading test PASS")
