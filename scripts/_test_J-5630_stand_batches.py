"""J-5630 / D-1296: batched stand-drop judge. Hermetic: temp paths, stubbed model, no data/ reads or writes."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core.commitment_ledger as cl            # noqa: E402
import core.model_client as mc                 # noqa: E402
import core.flow_switch as fs                  # noqa: E402
import core.memory.store as store              # noqa: E402
import core.stand_judge_batches as sjb         # noqa: E402

assert Path(sjb.__file__).resolve().is_relative_to(ROOT)
DATA = Path(tempfile.mkdtemp(prefix="J5630_"))
cl._DIR = DATA
for name in ("_LEDGER", "_ACTIVE", "_OBSERVED", "_HOLDRATE_LOG", "_SECOND_LOOK_LOG", "_ATTEMPTS_LOG", "_SCAN_RAW_LOG"):
    setattr(cl, name, DATA / (name.strip("_").lower() + ".jsonl"))
fs._SWITCH_F = DATA / "flow_switches.json"
store._embed = lambda s: None
cl._stakes = lambda c, e: STAKES.append(e)
cl._drop_denial = lambda *a: None
cl._check_achievements = lambda active, *a: active
cl._sort_noted = lambda active, *a: active
cl._spawn_deed_link_shadow = lambda *a: None
cl._record_not_done = lambda *a: None
cl._sit_gate = lambda c, now: (False, "test")

STAKES, CALLS, SCRIPT, DEEDS, KWARGS = [], [], [], [], []


def last_attempt():
    return json.loads(cl._ATTEMPTS_LOG.read_text(encoding="utf-8").splitlines()[-1])
cl._recent_enactments = lambda since: list(DEEDS)
GATE = None


async def fake(urls, system, user, **kw):
    CALLS.append((urls, user))
    KWARGS.append(kw)
    if GATE:
        await GATE.wait()
    v = SCRIPT.pop(0)
    if v == "raise":
        raise TimeoutError("hub")
    return {} if v is None else {"legitimate": v, "class": "x", "why": "y"}


mc.call_node_json = fake


def switch(**kw):
    fs._SWITCH_F.write_text(json.dumps(kw), encoding="utf-8")
    fs._cache.update(ts=0.0, path=None)


def events():
    return [json.loads(l)["event"] for l in open(cl._LEDGER, encoding="utf-8")] if cl._LEDGER.exists() else []


async def scan():
    async def call_json(*a, **k):
        return {"new_commitment": None, "dissolutions": [{"id": "s1", "kind": "defeater", "why": "it is done"}]}
    await cl.scan_shadow(call_json, [], "a thought long enough to be scanned for a stand", "cyc")


async def drain():
    while sjb._tasks:
        await asyncio.gather(*list(sjb._tasks))


async def run(script, deeds, on=True):
    switch(stand_batches=on, whole_text=True)
    cl._save_active([{"id": "s1", "statement": "I will write the letter", "scope": "a letter",
                      "held_since": 0, "load_bearing": True}])
    cl._LEDGER.unlink(missing_ok=True)
    CALLS.clear(); STAKES.clear()
    SCRIPT[:] = script
    DEEDS[:] = [{"origin": "study", "content": t, "ts": 1} for t in deeds]
    await scan()
    await drain()
    return bool(cl._load_active())


async def main():
    global GATE
    big = [f"{i}-" + "a" * 9000 for i in range(5)]       # two to a batch, three batches
    assert await run([False, False, False], big) and "drop_denied_judge" in events()
    assert len(CALLS) == 3
    sent = "".join(u for _, u in CALLS)
    assert all(sent.count(t) == 1 for t in big), "every entry whole, exactly once"
    assert cl._load_active()[0]["drop_denied"] == 1
    # J-6041: one log row per batch called, and the long client timeout
    bv = last_attempt()["batch_verdicts"]
    assert [b["n"] for b in bv] == [1, 2, 3] and all(b["legitimate"] is False and b["error"] is None for b in bv)
    assert all(b["class"] == "x" and b["lane"].endswith(":11440") and b["latency_s"] >= 0 for b in bv)
    assert KWARGS[-1]["timeout"] == sjb._TIMEOUT_S == 600
    await run(["raise", None, True], big)
    bv = last_attempt()["batch_verdicts"]
    assert [b["error"] for b in bv] == ["TimeoutError", "no_verdict", None]
    assert [b["legitimate"] for b in bv] == [None, None, True]
    assert not await run([False, True], big) and "dissolved" in events() and len(CALLS) == 2 and STAKES == ["dissolved"]
    assert await run(["raise", False, False], big) and "drop_held_judge_unavailable" in events()
    assert await run([None, False, False], big) and "drop_held_judge_unavailable" in events()
    assert not await run(["raise", True], big), "a real defeater counts even beside a failed call"
    huge = "h" * 60000
    assert await run([False], [huge, "small"]) and "drop_held_judge_unavailable" in events()
    assert len(CALLS) == 1 and "small" in CALLS[0][1] and "h" * 100 not in CALLS[0][1]
    assert await run([], [huge]) and not CALLS
    assert not await run([True], [huge, "small"])
    assert await run([False], []) and "(no deeds on record)" in CALLS[0][1]
    # a bigger lane later in the judge chain takes an oversize entry alone and whole
    mc._NUM_CTX_BY_BASE["19999"] = 32768
    batches, unfit = sjb.plan_batches([huge, "small"], ["http://x:11440", "http://x:19999"], 1000)
    assert unfit == 0 and batches == [("http://x:19999", huge), ("http://x:11440", "small")]
    # off the scan lock: the scan returns and a second scan runs while the judge waits; one judge per stand
    GATE = asyncio.Event()
    switch(stand_batches=True, whole_text=True)
    cl._save_active([{"id": "s1", "statement": "I will write", "scope": "", "held_since": 0, "load_bearing": True}])
    CALLS.clear(); SCRIPT[:] = [True]; DEEDS[:] = []
    await asyncio.wait_for(scan(), 5)
    await asyncio.wait_for(scan(), 5)
    assert cl._load_active() and len(sjb._tasks) == 1
    GATE.set()
    await drain()
    assert not cl._load_active() and len(CALLS) == 1
    GATE = None
    # switch off: the old in-place path, one call, failure lets the drop through
    assert not await run(["raise"], big, on=False) and len(CALLS) == 1 and not sjb._tasks
    assert "batch_verdicts" not in last_attempt()
    print("OK J-5630")


asyncio.run(main())
