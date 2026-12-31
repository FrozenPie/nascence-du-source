"""J-6774 (D-1732): the Path 2 witness sample writes the observer log and nothing else; Path 1 is gone."""
import asyncio
import json
import types

import pytest

from core import competence, flow_switch, model_client, observer_sink, witness_sample as ws


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "judge_verdicts.jsonl")
    monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
    monkeypatch.setattr(competence, "_BELIEFS_FILE", tmp_path / "capability_beliefs.json")
    monkeypatch.setattr(competence, "_ACCURACY_OBS_FILE", tmp_path / "accuracy_observations.jsonl")
    monkeypatch.setattr(competence, "_STABILITY_OBS_FILE", tmp_path / "stability_observations.jsonl")
    monkeypatch.setenv("NASCENCE_FLOW_WITNESS_SAMPLE", "1")
    flow_switch._reset_cache()
    ws._queue.clear()
    ws._attempts.clear()
    for name in ("capability_beliefs.json", "accuracy_observations.jsonl"):
        (tmp_path / name).write_bytes(b"{}\n")
    yield tmp_path
    flow_switch._reset_cache()
    ws._queue.clear()
    ws._attempts.clear()


def _item(q="what causes a tide?", answer="The moon pulls the sea.", domains=("science",), cycle="c1"):
    return {"question": q, "answer": answer, "domains": list(domains), "cycle_id": cycle}


def test_eligibility():
    assert ws.eligible("what causes a tide?", ["science"], 2, 0)
    assert not ws.eligible("what causes a tide?", ["science"], 1, 0)
    assert not ws.eligible("what causes a tide?", ["science"], 2, 1)
    assert not ws.eligible("what causes a tide?", ["music", "comprehension"], 3, 0)
    for q in ("If the moon left, what then?", "would it float", "Could it be", "  \"might it rain?"):
        assert not ws.eligible(q, ["science"], 3, 0), q
    assert ws.eligible("iffy weather, why?", ["science"], 3, 0)


def test_switch_off_queues_nothing(env, monkeypatch):
    monkeypatch.delenv("NASCENCE_FLOW_WITNESS_SAMPLE")
    assert ws.offer(_item(), 3, 0, 0.9) is False and ws._queue == []


def test_day_cap(env):
    assert [ws.offer(_item(cycle=str(i)), 3, 0, 0.9) for i in range(5)] == [True] * 3 + [False] * 2
    ws._queue.clear()
    for _ in range(3):
        observer_sink.observe("P-0041", "AGREE", {}, site=ws.SITE)
    assert ws.offer(_item(), 3, 0, 0.9) is False          # the cap survives a restart, read from the log


def test_probe_writes_observer_only(env, monkeypatch):
    long_answer = "The moon pulls the sea. " * 200
    seen = []

    async def fake(url, system, user, **k):
        seen.append((url, system, user, k))
        if system == ws.ANSWER_SYSTEM:
            return "The sun alone causes tides."
        return "Reason: moon against sun alone\nVerdict: CONTRADICT\nConfidence: 0.8"
    monkeypatch.setattr(model_client, "call_node", fake)
    before = {p: (env / p).read_bytes() for p in ("capability_beliefs.json", "accuracy_observations.jsonl")}
    assert ws.offer(_item(answer=long_answer), 3, 0, 0.91)
    assert asyncio.run(ws.probe(ws._queue.pop(0))) is True
    assert before == {p: (env / p).read_bytes() for p in before}
    assert [c[0] for c in seen] == [ws.WITNESS_URL] * 2
    assert all(c[3]["model_override"] == ws.WITNESS_MODEL for c in seen)
    assert "moon" not in seen[0][2].replace("what causes a tide?", "")     # the first call is blind
    assert long_answer.strip() in seen[1][2]                               # whole, never cut
    row = json.loads((env / "judge_verdicts.jsonl").read_text(encoding="utf-8"))
    assert row["pid"] == "P-0041" and row["site"] == ws.SITE and row["verdict"] == "CONTRADICT"
    assert row["payload"]["answer"] == long_answer.strip() and row["payload"]["stability"] == 0.91
    assert row["payload"]["witness_answer"] == "The sun alone causes tides."
    assert row["payload"]["compare"]["confidence"] == 0.8


def test_parse_verdict():
    assert ws.parse_verdict("Reason: x\nVerdict: NOT CHECKABLE\nConfidence: 1")["verdict"] == "NOT CHECKABLE"
    assert ws.parse_verdict("CONTRADICT: two dates")["verdict"] == "CONTRADICT"
    assert ws.parse_verdict("**Verdict:** Agree")["verdict"] == "AGREE"
    assert ws.parse_verdict("they agree")["verdict"] == "UNPARSED"
    assert ws.parse_verdict("Verdict: MAYBE")["verdict"] == "UNPARSED"


def test_stability_check_offers_with_the_answer(env, monkeypatch):
    """The stability engine hands a finished check, with my answer, to the sample."""
    t = competence.CompetenceTracker.__new__(competence.CompetenceTracker)
    t._beliefs, t._stability_queue = {}, []
    t._stability_score = lambda xs: 0.9
    t.enqueue_stability("what causes a tide?", ["science"], "c9", "The moon.")

    async def fake(*a, **k):
        return "The moon pulls the sea."
    monkeypatch.setattr(model_client, "call_node", fake)
    monkeypatch.setattr(competence, "_STABILITY_INTERVAL", 0.01)

    async def go():
        task = asyncio.create_task(t.run_stability_loop(
            types.SimpleNamespace(last_human_ts=0.0, interrupt_requested=False)))
        for _ in range(200):
            await asyncio.sleep(0.01)
            if ws._queue:
                break
        task.cancel()
    asyncio.run(go())
    assert ws._queue and ws._queue[0]["answer"] == "The moon." and ws._queue[0]["cycle_id"] == "c9"


def test_path_1_is_gone():
    t = competence.CompetenceTracker
    assert not hasattr(t, "enqueue_tier3_probe") and not hasattr(t, "run_tier3_probe_loop")
    assert not hasattr(competence, "_obs_tier3")
