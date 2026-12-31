"""J-5674: the record-only take. Temp paths only (log, axiom, switch file); no model call, no live store."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import flow_switch, left_lane, take_reads_state as trs   # noqa: E402
from core import concerns   # noqa: E402

tmp = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = tmp / "flow_switches.json"
trs._LOG = tmp / "take.jsonl"
trs._AXIOM = tmp / "axiom.json"
trs._AXIOM.write_text(json.dumps({"L0_constitution": {"commitments": ["I am one.", "I speak truly."]},
                                  "emergent_self": {"self_concept": "I am a crossing."}}), encoding="utf-8")
concerns.primary_concern = lambda anchor=False: {"text": "why rivers bend"}
left_lane._note_call = lambda *a, **k: None
os.environ.pop("NASCENCE_FLOW_TAKE_READS_STATE", None)


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({"take_reads_state": on}), encoding="utf-8")
    flow_switch._reset_cache()


LONG = "word " * 3000 + "END-OF-MEMORY"


class Untouchable:
    def __getattr__(self, name):
        raise AssertionError(f"state read while off: {name}")


def make_orch():
    state = NS(affect=NS(as_dict=lambda: {"valence": 0.5, "arousal": 0.1}),
               recent_inner_thoughts=[{"thought": "old"}, {"thought": "the latest thought"}],
               recent_dreams=[{"narrative": "a newest dream"}, {"narrative": "an older dream"}],
               memory_fragments=[NS(readable_label=lambda: "lived", content=LONG)],
               left_take={"literal_ask": "bare"}, reflection=NS(draft="draft"))
    return NS(state=state, _cycle_active=False, _cycles_in_flight=0)


def rows():
    return [json.loads(x) for x in trs._LOG.read_text(encoding="utf-8").splitlines()] if trs._LOG.exists() else []


async def run(orch, post, during=None):
    trs._post = post
    trs._task = None
    trs.record_after_cycle(orch, "What bends a river?", "internal", "c1")
    if during:
        await during()
    if trs._task:
        await trs._task
    return rows()[-1]


async def main():
    seen = {}

    async def good(url, payload):
        seen.update(payload=payload, url=url)
        return {"message": {"content": json.dumps({"literal_ask": "The question asks what bends a river.",
                                                   "direct_answer": None, "key_facts": []})}, "eval_count": 9}

    # off: nothing at all, not even a state read
    switch(False)
    before = len(asyncio.all_tasks())
    assert trs.record_after_cycle(NS(state=Untouchable()), "x", "internal", "c0") is None
    assert len(asyncio.all_tasks()) == before and trs._task is None and not trs._LOG.exists()

    switch(True)
    orch = make_orch()
    r = await run(orch, good)
    assert r["outcome"] == "produced" and r["missing"] == [], r
    user, system = r["looks"][0]["user_prompt"], seen["payload"]["messages"][0]["content"]
    assert len(r["looks"]) == 1 and r["not_looked_at"] == [] and r["too_big"] == []
    for text in ("What bends a river?", "I am one.\nI speak truly.", "I am a crossing.", "Right now I am carrying",
                 "the latest thought", "a newest dream", "why rivers bend", "[lived] " + LONG):
        assert text in user, text[:60]
    assert "an older dream" not in user and "Let it colour" not in user and "you are" not in user
    assert system.startswith("I am taking one narrow") and "comes from inside me" in system
    assert user.endswith("THE MOMENT, AGAIN:\nWhat bends a river?\n") and r["looks"][0]["ask_copied_from"] == ""
    assert trs._ask_copied_from("Why rivers bend?", "What now?", {"concern": "why rivers bend"}) == "concern"
    assert trs._ask_copied_from("what now", "What now?", {"concern": "what now"}) == ""
    assert seen["url"] == left_lane.TAKE_URL and orch.state.left_take == {"literal_ask": "bare"}
    assert r["live_take"] == {"literal_ask": "bare"} and r["looks"][0]["timing"] == {"eval_count": 9}

    # a source that cannot be read is left out and named
    orch = make_orch()
    orch.state.recent_dreams = []
    orch.state.affect = None
    r = await run(orch, good)
    assert sorted(r["missing"]) == ["dream", "mood"] and "A DREAM I HAD" not in r["looks"][0]["user_prompt"]

    # a cycle already running: skipped, no call
    async def never(url, payload):
        raise AssertionError("called during a cycle")
    orch = make_orch()
    orch._cycle_active = True
    assert (await run(orch, never))["outcome"] == "skipped_cycle_running"

    # a cycle starting mid-call cancels the call
    cancelled = []

    async def slow(url, payload):
        try:
            await asyncio.sleep(30)
        except asyncio.CancelledError:
            cancelled.append(True)
            raise

    orch = make_orch()

    async def start_cycle():
        await asyncio.sleep(0.4)
        orch._cycle_active = True
    r = await run(orch, slow, start_cycle)
    await asyncio.sleep(0)
    assert r["outcome"] == "cancelled_by_cycle" and cancelled == [True]

    async def timeout(url, payload):
        raise asyncio.TimeoutError()
    r = await run(make_orch(), timeout)
    assert r["outcome"] == "error" and "TimeoutError" in r["looks"][0]["error"]
    assert r["not_looked_at"] == ["concern", "latest_thought", "dream", "memory_1"]

    async def junk(url, payload):
        return {"message": {"content": "not json"}}
    assert (await run(make_orch(), junk))["outcome"] == "empty"

    # several short looks: every item whole in exactly one call, the core in all, facts listed together
    def mem(tag, chars):
        return NS(readable_label=lambda: "lived", content=tag + "x" * chars + tag + "-END")

    def many():
        orch = make_orch()
        orch.state.memory_fragments = [mem("M1", 9000), mem("M2", 9000), mem("HUGE", 30000), mem("M4", 9000)]
        return orch

    prompts = []

    async def facts(url, payload):
        prompts.append(payload["messages"][1]["content"])
        assert (len(payload["messages"][0]["content"]) + len(prompts[-1])) / 2.5 + trs.REPLY_TOKENS < 8192
        own = [f"fact {len(prompts)}-{i}" for i in range(4)]
        return {"message": {"content": json.dumps({"literal_ask": "The question asks about rivers.",
                                                   "direct_answer": None, "key_facts": ["shared fact"] + own})}}

    r = await run(many(), facts)
    assert len(prompts) > 1 and r["outcome"] == "produced", r["outcome"]
    for tag in ("M1x", "M2x", "M4x", "the latest thought", "a newest dream", "why rivers bend"):
        assert sum(tag in p for p in prompts) == 1, tag
    for core in ("I am one.", "I am a crossing.", "Right now I am carrying", "What bends a river?"):
        assert all(core in p for p in prompts), core
    assert [x["item"] for x in r["too_big"]] == ["memory_3"] and r["not_looked_at"] == ["memory_3"]
    assert not any("HUGE" in p for p in prompts)
    assert r["key_facts"].count("shared fact") == 1 and len(r["key_facts"]) == 1 + 4 * len(prompts)

    # a cycle starting during the second look keeps the first and names what was not looked at
    orch, n = many(), []

    async def second_slow(url, payload):
        n.append(1)
        if len(n) == 1:
            return await good(url, payload)
        orch._cycle_active = True
        await asyncio.sleep(30)

    r = await run(orch, second_slow)
    assert r["outcome"] == "cancelled_by_cycle" and r["looks"][0]["outcome"] == "produced"
    done = set(r["looks"][0]["items"])
    assert done and set(r["not_looked_at"]) == {"concern", "latest_thought", "dream", "memory_1", "memory_2", "memory_3",
                                                "memory_4"} - done

    # a broken orchestrator never raises into the cycle
    trs._task = None
    trs.record_after_cycle(None, "x", "internal", "c9")
    print("PASS J-5674", len(rows()), "rows in", trs._LOG)


asyncio.run(main())
