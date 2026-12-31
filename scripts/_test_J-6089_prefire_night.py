"""J-6089: the pre-fire check is saved at pre-fire time and judged in sleep. No model, temp paths only.
Run: python scripts/_test_J-6089_prefire_night.py"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import achieved_night              # noqa: E402
from core import curiosity_prefire as cp     # noqa: E402
from core import night_queue, profile        # noqa: E402

assert Path(cp.__file__).resolve().parents[1] == ROOT, cp.__file__
FAILS = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {str(extra)[:300]}"))
    if not ok:
        FAILS.append(name)


STUDY = "Recently studied or read: " + "a long passage about tide tables. " * 400
CANDS = ["why do tides lag the moon?", "is a tide table a kind of memory?"]
judged = []


async def scores_ok(cands, material, **kw):
    judged.append(material)
    return {"url": "u", "n_parts": 1, "scores": [{"i": i, "q": q, "score": i, "err": None} for i, q in enumerate(cands)]}


async def scores_timeout(cands, material, **kw):
    return {"url": "u", "n_parts": 1, "scores": [{"i": i, "q": q, "score": None, "err": "timeout"}
                                                 for i, q in enumerate(cands)]}


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    old = (cp._SHADOW, cp.NIGHT_DIR, achieved_night.NIGHT_DIR, night_queue.asleep_for_judging, profile.LIVE)
    profile.LIVE = True
    cp._SHADOW = td / "curiosity_prefire_shadow.jsonl"
    cp.NIGHT_DIR = None
    achieved_night.NIGHT_DIR = td / "commitment_night"
    asleep = [False]
    night_queue.asleep_for_judging = lambda: asleep[0]
    try:
        folder = td / "curiosity_prefire_night"
        check("saved with no running loop", cp.shadow_spawn(CANDS, CANDS[0], STUDY) is True)
        check("second one is queued, not dropped", cp.shadow_spawn(CANDS, CANDS[1], STUDY) is True)
        files = night_queue.files(folder, "wait")
        rec = json.loads(files[0].read_text(encoding="utf-8"))
        check("two files, material whole", len(files) == 2 and rec["material"] == cp.material_from_prompt(STUDY)
              and len(rec["material"]) > 10000, (len(files), len(rec["material"])))
        check("no log row and no judge call at pre-fire", not cp._SHADOW.exists() and not judged)
        check("awake: nothing judged", asyncio.run(cp.drain(score_fn=scores_ok)) == 0 and not judged)

        asleep[0] = True
        check("judge down: stays queued", asyncio.run(cp.drain(score_fn=scores_timeout)) == 0
              and len(night_queue.files(folder, "wait")) == 2 and not cp._SHADOW.exists())
        check("asleep: both judged", asyncio.run(cp.drain(score_fn=scores_ok)) == 2
              and not night_queue.files(folder, "wait"))
        rows = [json.loads(l) for l in cp._SHADOW.read_text(encoding="utf-8").splitlines()]
        r = rows[0]
        check("row keeps the reader's shape", r["would_pick_i"] == 1 and r["fired_i"] == 0 and r["agree"] is False
              and r["material_format"] == "study_block" and r["judged_at_night"] and r["fired_ts"] == rec["queued"]
              and rows[1]["fired_i"] == 1, r)
        check("judged the whole material", judged[0] == rec["material"])
        check("reader reads it", cp.status(cp._SHADOW)["scored_rows"] == 2)

        cp.shadow_spawn(CANDS, CANDS[0], STUDY)
        for _ in range(cp.NIGHT_MAX_TRIES):
            asyncio.run(cp.drain(score_fn=scores_timeout))
        last = json.loads(cp._SHADOW.read_text(encoding="utf-8").splitlines()[-1])
        check("after the last try the row is logged with its errors", not night_queue.files(folder, "wait")
              and last["would_pick_i"] is None and last["candidates"][0]["err"] == "timeout", last)

        cp.shadow_spawn(CANDS, CANDS[0], STUDY)
        night_queue.write(achieved_night.NIGHT_DIR / "000000000000001_k.wait.json", {})

        async def one_tick():
            cp._retry_after = 0.0
            cp._night_task = None
            cp.tick()
            return cp._night_task

        check("tick waits for the commitment queue", asyncio.run(one_tick()) is None)

        # J-6535: the turn inside the commitment drain (switch prefire_turn)
        from core import flow_switch
        real_on, on = flow_switch.on, [False]
        flow_switch.on = lambda name: on[0] if name == "prefire_turn" else real_on(name)
        try:
            cp.shadow_spawn(CANDS, CANDS[0], STUDY)
            waiting = lambda: len(night_queue.files(folder, "wait"))
            before = waiting()
            turns = lambda k: [asyncio.run(cp.turn(score_fn=scores_ok)) for _ in range(k)]
            cp._retry_after, cp._night_task, cp._since_turn = 0.0, None, 0
            check("switch off: no turn", sum(turns(2 * cp.TURN_EVERY)) == 0 and waiting() == before)
            on[0] = True
            check("on: nothing before the Nth verdict", sum(turns(cp.TURN_EVERY - 1)) == 0 and waiting() == before)
            check("on: the Nth verdict judges exactly one", turns(1) == [1] and waiting() == before - 1, waiting())
            asleep[0] = False
            check("awake: no turn", sum(turns(cp.TURN_EVERY)) == 0 and waiting() == before - 1)
        finally:
            flow_switch.on = real_on
    finally:
        cp._SHADOW, cp.NIGHT_DIR, achieved_night.NIGHT_DIR, night_queue.asleep_for_judging, profile.LIVE = old

src = (ROOT / "core" / "follow_line.py").read_text(encoding="utf-8")
check("drain_tick calls the tick", "curiosity_prefire.tick()" in src)
print("\n%s" % ("ALL PASS" if not FAILS else "FAILED: " + ", ".join(FAILS)))
sys.exit(1 if FAILS else 0)
