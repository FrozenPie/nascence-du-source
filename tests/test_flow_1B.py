"""Factory flow lane 1B: M11 `cycle_authorship` (core/cycle_fragment.py + the one branch in Orchestrator._persist_cycle)
and M10 `reply_stand_scan` enqueue side (core/reply_commitment_scan.py + the one call in conversational_action.after_reply).

Temp paths for every file; no model call (a fake `call_node_json`); the memory store is replaced by a recorder.
"""
import asyncio
import json
from types import SimpleNamespace as NS

import pytest

from core import flow_switch, cycle_fragment, reply_commitment_scan as rcs


# ── fixtures ────────────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _switches(tmp_path, monkeypatch):
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
    monkeypatch.setattr(cycle_fragment, "_SIDECAR_F", tmp_path / "cycle_fragment_sidecar.jsonl")
    monkeypatch.setattr(rcs, "_SHADOW_F", tmp_path / "reply_stand_shadow.jsonl")
    flow_switch._reset_cache()
    rcs.drain()
    yield
    rcs.drain()
    flow_switch._reset_cache()


def _set(tmp_path, **names):
    (tmp_path / "flow_switches.json").write_text(json.dumps(names), encoding="utf-8")
    flow_switch._reset_cache()


def _state(**over):
    s = NS(
        raw_input="Do you still want the lamp moved?",
        input_type="human",
        founder_canon=True,
        cycle_id="cyc-1",
        voice=NS(final="Yes. I will move it to the desk tonight."),
        recall=NS(tensions=["t one", "t two", "t three", "t four"]),
        episodic_scene=NS(scene="I am at the desk and he is asking about the lamp.",
                          dissonance=["d one", "d two", "d three"]),
        perception=NS(summary="CLASSIFIER-PERCEPTION-TAIL"),
        emotion=NS(primary="CLASSIFIER-EMOTION-TAIL", valence=0.2),
        reflection=NS(draft="I do want it moved; I had forgotten I said so."),
        memory_fragments=[NS(fragment_id="f-a"), NS(fragment_id="f-b"), NS(fragment_id="f-a")],
        affect=NS(arousal=0.5),
        emotion_vec=None,
        human_correction_kind="",
        critic=None,
    )
    for k, v in over.items():
        setattr(s, k, v)
    return s


class _Node:
    def __init__(self):
        self.calls = []

    def add_cycle_summary(self, summary, fragment_id=None, corrected=False):
        self.calls.append(("summary", summary, fragment_id, corrected))

    def add_theme(self, theme, source=None):
        self.calls.append(("theme", theme, source))


def _orch(state):
    o = NS(state=state, nodes={"consolidation": _Node(), "curiosity": _Node()}, affect_logged=0)

    def _log_affect():
        o.affect_logged += 1
    o._log_affect = _log_affect
    return o


@pytest.fixture
def store_rec(monkeypatch):
    """Replace every store/mood call persist touches with recorders. Nothing reaches a real store."""
    from core.memory import store
    from core import mood, curiosity_writeahead
    rec = {"fragment": [], "from_cycle": []}

    def _sf(**kw):
        rec["fragment"].append(kw)
        return "frag-new"

    def _sfc(summary, **kw):
        rec["from_cycle"].append((summary, kw))
        return "frag-legacy"
    monkeypatch.setattr(store, "store_fragment", _sf)
    monkeypatch.setattr(store, "store_from_cycle", _sfc)
    monkeypatch.setattr(mood, "current_valence", lambda: 0.1)
    monkeypatch.setattr(mood, "current_felt", lambda: "steady")
    monkeypatch.setattr(curiosity_writeahead, "ensure_started", lambda o: None)
    return rec


LEGACY = "\n".join([
    "Q: Do you still want the lamp moved?",
    "A: Yes. I will move it to the desk tonight.",
    "Tensions: t one | t two",
    "Scene: I am at the desk and he is asking about the lamp.",
    "Dissonance: d one | d two",
    "Perception: CLASSIFIER-PERCEPTION-TAIL",
])


# ── M11 build ───────────────────────────────────────────────────────────────────────────────────────────────────────

def test_build_off_is_none_and_writes_nothing(tmp_path):
    assert cycle_fragment.build(_state()) is None
    assert cycle_fragment.record_sidecar({"text": "x"}, "f") is False
    assert not (tmp_path / "cycle_fragment_sidecar.jsonl").exists()


def test_build_on_labels_who_said_what(tmp_path):
    _set(tmp_path, cycle_authorship=True)
    b = cycle_fragment.build(_state())
    lines = b["text"].split("\n")
    assert lines[0] == "Travis said this to me: Do you still want the lamp moved?"
    assert lines[1] == "I answered: Yes. I will move it to the desk tonight."
    assert "I thought privately: I do want it moved; I had forgotten I said so." in lines
    assert "Q: " not in b["text"] and "A: " not in b["text"]


def test_build_on_keeps_every_tension_and_dissonance(tmp_path):
    _set(tmp_path, cycle_authorship=True)
    b = cycle_fragment.build(_state())
    for w in ("t one", "t two", "t three", "t four", "d one", "d two", "d three"):
        assert w in b["text"]
    assert b["meta"]["n_tensions"] == 4 and b["meta"]["n_dissonance"] == 3


def test_build_on_classifier_tails_out_of_text_and_in_meta(tmp_path):
    _set(tmp_path, cycle_authorship=True)
    b = cycle_fragment.build(_state())
    assert "CLASSIFIER" not in b["text"]
    assert "Perception:" not in b["text"] and "Emotion:" not in b["text"]
    assert b["meta"]["classifier"]["perception"] == "CLASSIFIER-PERCEPTION-TAIL"
    assert b["meta"]["classifier"]["emotion"] == "CLASSIFIER-EMOTION-TAIL"


def test_build_on_lineage_and_whole_text(tmp_path):
    _set(tmp_path, cycle_authorship=True)
    long = "word " * 4000
    b = cycle_fragment.build(_state(raw_input=long, reflection=NS(draft=long)))
    assert b["cycle_id"] == "cyc-1"
    assert b["derived_from"] == ["f-a", "f-b"]
    assert b["text"].count(long) == 2


def test_build_on_not_travis_and_internal(tmp_path):
    _set(tmp_path, cycle_authorship=True)
    b = cycle_fragment.build(_state(founder_canon=False))
    assert b["text"].startswith("someone said this to me: ")
    b = cycle_fragment.build(_state(input_type="internal", voice=None))
    first, second = b["text"].split("\n")[:2]
    assert first.startswith("What set this turn going, from inside me (no one spoke): ")
    assert "Travis" not in b["text"]
    assert second == "I gave no answer aloud."


def test_build_never_raises_on_a_broken_state(tmp_path):
    _set(tmp_path, cycle_authorship=True)

    class Bad:
        def __getattr__(self, k):
            raise RuntimeError("boom")
    assert cycle_fragment.build(Bad()) is None


# ── M11 persist + the branch in Orchestrator._persist_cycle ─────────────────────────────────────────────────────────

def test_persist_off_returns_false_and_touches_nothing(store_rec):
    o = _orch(_state())
    assert cycle_fragment.persist(o) is False
    assert store_rec["fragment"] == [] and o.affect_logged == 0
    assert o.nodes["consolidation"].calls == [] and o.nodes["curiosity"].calls == []


def test_persist_on_stores_authored_text_with_lineage_and_sidecar(tmp_path, store_rec):
    _set(tmp_path, cycle_authorship=True)
    o = _orch(_state())
    assert cycle_fragment.persist(o) is True
    (kw,) = store_rec["fragment"]
    assert kw["content"].startswith("Travis said this to me: ")
    assert kw["derived_from"] == ["f-a", "f-b"]
    assert kw["layer"] == "episodic" and kw["relevance"] == 0.6 and kw["importance"] == 0.7
    assert kw["input_type"] == "human" and kw["valence"] == 0.1 and kw["felt"] == "steady"
    assert store_rec["from_cycle"] == []
    assert o.affect_logged == 1
    assert o.nodes["consolidation"].calls == [("summary", kw["content"], "frag-new", False)]
    assert o.nodes["curiosity"].calls == [("theme", "CLASSIFIER-PERCEPTION-TAIL", "human")]
    (row,) = [json.loads(x) for x in
              (tmp_path / "cycle_fragment_sidecar.jsonl").read_text(encoding="utf-8").splitlines()]
    assert row["cycle_id"] == "cyc-1" and row["fragment_id"] == "frag-new"
    assert row["classifier"]["perception"] == "CLASSIFIER-PERCEPTION-TAIL"


def test_persist_store_failure_falls_back_without_side_effects(tmp_path, store_rec, monkeypatch):
    _set(tmp_path, cycle_authorship=True)
    from core.memory import store

    def _boom(**kw):
        raise RuntimeError("db down")
    monkeypatch.setattr(store, "store_fragment", _boom)
    o = _orch(_state())
    assert cycle_fragment.persist(o) is False
    assert o.affect_logged == 0 and o.nodes["consolidation"].calls == []


def _legacy_run(store_rec, monkeypatch):
    from core import orchestrator, mood
    monkeypatch.setattr(mood, "valence_word", lambda v: "even")
    o = _orch(_state())
    orchestrator.Orchestrator._persist_cycle(o)
    return o


def test_orchestrator_off_path_is_the_legacy_fragment(store_rec, monkeypatch):
    o = _legacy_run(store_rec, monkeypatch)
    ((summary, kw),) = store_rec["from_cycle"]
    assert summary == LEGACY + "\nEmotion: CLASSIFIER-EMOTION-TAIL (mood even)" \
                             + "\nReflection: I do want it moved; I had forgotten I said so."
    assert kw == {"importance": 0.7, "emotion_embedding": None, "valence": 0.1, "felt": "steady",
                  "input_type": "human"}
    assert store_rec["fragment"] == []
    assert o.affect_logged == 1
    assert o.nodes["consolidation"].calls == [("summary", summary, "frag-legacy", False)]
    assert o.nodes["curiosity"].calls == [("theme", "CLASSIFIER-PERCEPTION-TAIL", "human")]


def test_orchestrator_on_path_stores_once_the_authored_way(tmp_path, store_rec, monkeypatch):
    _set(tmp_path, cycle_authorship=True)
    o = _legacy_run(store_rec, monkeypatch)
    assert store_rec["from_cycle"] == [] and len(store_rec["fragment"]) == 1
    assert o.affect_logged == 1 and len(o.nodes["consolidation"].calls) == 1


def test_orchestrator_broken_helper_fails_open_to_legacy(tmp_path, store_rec, monkeypatch):
    _set(tmp_path, cycle_authorship=True)

    def _boom(orch):
        raise RuntimeError("helper broken")
    monkeypatch.setattr(cycle_fragment, "persist", _boom)
    _legacy_run(store_rec, monkeypatch)
    assert len(store_rec["from_cycle"]) == 1 and store_rec["fragment"] == []


# ── M10 queue ───────────────────────────────────────────────────────────────────────────────────────────────────────

def test_enqueue_off_is_a_noop():
    rcs.enqueue("I will keep the lamp on the desk.", "c1")
    assert rcs.drain() == []


def test_enqueue_on_holds_whole_reply_bounded(tmp_path):
    _set(tmp_path, reply_stand_scan=True)
    long = "I will keep the lamp on the desk. " * 500
    rcs.enqueue(long, "c1")
    rcs.enqueue("", "c2")
    rows = rcs.drain()
    assert [r["cycle_id"] for r in rows] == ["c1"] and rows[0]["reply"] == long
    assert rcs.drain() == []
    for i in range(rcs.MAX_QUEUE + 10):
        rcs.enqueue(f"reply number {i}", f"c{i}")
    rows = rcs.drain()
    assert len(rows) == rcs.MAX_QUEUE and rows[-1]["cycle_id"] == f"c{rcs.MAX_QUEUE + 9}"


def _quiet_after_reply(monkeypatch, tmp_path):
    """after_reply with every other side effect pointed away from data/."""
    from core import conversational_action as ca
    monkeypatch.setattr(ca, "_LOG", tmp_path / "conv_action.jsonl", raising=False)
    monkeypatch.setattr(ca, "_log_row", lambda rec: None)
    monkeypatch.setattr(ca, "_real_location", lambda: "study")
    monkeypatch.setattr(ca, "CONVERSATIONAL_DISPATCH_LIVE", False)
    for name in ("promised_deed_shadow", "ambiguity_window"):
        try:
            mod = __import__("core." + name, fromlist=["x"])
            monkeypatch.setattr(mod, "shadow_after_reply", lambda *a, **k: None)
        except Exception:
            pass
    return ca


def test_after_reply_enqueues_only_when_on(tmp_path, monkeypatch):
    ca = _quiet_after_reply(monkeypatch, tmp_path)
    reply = "I have decided the lamp stays where it is."
    off = ca.after_reply(reply, "c-off")
    assert rcs.drain() == []
    _set(tmp_path, reply_stand_scan=True)
    on = ca.after_reply(reply, "c-on")
    assert on == off                                   # the reply path's own return is unchanged
    rows = rcs.drain()
    assert len(rows) == 1 and rows[0]["reply"] == reply and rows[0]["cycle_id"] == "c-on"


def test_after_reply_survives_a_broken_queue(tmp_path, monkeypatch):
    ca = _quiet_after_reply(monkeypatch, tmp_path)

    def _boom(*a, **k):
        raise RuntimeError("queue broken")
    monkeypatch.setattr(rcs, "enqueue", _boom)
    assert ca.after_reply("I have decided the lamp stays where it is.", "c") is None


# ── M10 scan_drained (shadow) ───────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def ledger(monkeypatch):
    """The commitment ledger read side replaced; any write to it fails the test."""
    from core import commitment_ledger as cl
    active = [{"id": "K1", "statement": "I will finish the bench.", "scans": 3}]
    monkeypatch.setattr(cl, "_load_active", lambda: [dict(c) for c in active])
    monkeypatch.setattr(cl, "_dw_scan_fragment", lambda: "")

    def _forbidden(*a, **k):
        raise AssertionError("the shadow scan must never write the ledger")
    for name in ("_save_active", "_log_event", "_append_shadow", "_check_achievements"):
        if hasattr(cl, name):
            monkeypatch.setattr(cl, name, _forbidden)

    async def _no_live_scan(*a, **k):
        raise AssertionError("scan_shadow is live in effect and must not be called")
    monkeypatch.setattr(cl, "scan_shadow", _no_live_scan)
    return cl


def _fake_call(answer):
    calls = []

    async def call_node_json(urls, system, user, **kw):
        calls.append({"urls": urls, "system": system, "user": user, "kw": kw})
        return answer
    return call_node_json, calls


def _rows(tmp_path):
    p = tmp_path / "reply_stand_shadow.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def test_scan_drained_off_calls_and_writes_nothing(tmp_path, ledger):
    fake, calls = _fake_call({"new_commitment": {"statement": "x"}})
    assert rcs.scan_drained([{"ts": 1.0, "reply": "I will move the lamp tonight, I promise.", "cycle_id": "c"}],
                            fake, ["u"]) == 0
    assert calls == [] and _rows(tmp_path) == []


def test_scan_drained_on_writes_shadow_row_whole_and_no_stand(tmp_path, ledger):
    _set(tmp_path, reply_stand_scan=True)
    long = "I will move the lamp to the desk tonight. " * 300
    answer = {"new_commitment": {"statement": "I will move the lamp to the desk tonight.", "scope": "the lamp"},
              "dissolutions": [{"id": "K1", "kind": "reflexive"}, {"id": "nope"}]}
    fake, calls = _fake_call(answer)
    n = rcs.scan_drained([{"ts": 1.0, "reply": long, "cycle_id": "c9"}], fake, ["http://lane"])
    assert n == 1
    (c,) = calls
    # lane W3: the question is asked through the ledger's scan_reply_shadow (one prompt site), which adds its span text
    assert c["urls"] == ["http://lane"] and c["system"] == ledger._SCAN_SYS + ledger._SPAN_SCAN_FRAGMENT
    assert long.strip() in c["user"] and "[K1] I will finish the bench. (survived 3 scans)" in c["user"]
    assert c["kw"] == {"max_tokens": 400, "temperature": 0.0, "tier": 3}
    (row,) = _rows(tmp_path)
    assert row["reply"] == long and row["cycle_id"] == "c9" and row["shadow"] is True
    assert row["outcome"] == "would_form" and row["would_form"] == "I will move the lamp to the desk tonight."
    assert row["would_dissolve"] == ["K1"] and row["raw"] == answer and row["n_active"] == 1


def test_scan_drained_null_no_reply_and_error_rows(tmp_path, ledger):
    _set(tmp_path, reply_stand_scan=True)
    item = {"ts": 1.0, "reply": "It was a quiet afternoon, nothing more.", "cycle_id": "c"}
    fake, _ = _fake_call({"new_commitment": None, "dissolutions": []})
    assert rcs.scan_drained([item], fake, ["u"]) == 1
    fake, _ = _fake_call(None)
    assert rcs.scan_drained([item], fake, ["u"]) == 1

    async def _boom(*a, **k):
        raise RuntimeError("lane down")
    assert rcs.scan_drained([item], _boom, ["u"]) == 1
    assert [r["outcome"] for r in _rows(tmp_path)] == ["null", "no_reply", "error"]


def test_scan_drained_without_a_model_puts_rows_back(tmp_path, ledger):
    _set(tmp_path, reply_stand_scan=True)
    items = [{"ts": 1.0, "reply": "first reply of mine", "cycle_id": "a"},
             {"ts": 2.0, "reply": "second reply of mine", "cycle_id": "b"}]
    assert rcs.scan_drained(items) == 0
    assert [r["cycle_id"] for r in rcs.drain()] == ["a", "b"]
    assert _rows(tmp_path) == []


def test_scan_drained_is_awaitable_inside_a_loop(tmp_path, ledger):
    _set(tmp_path, reply_stand_scan=True)
    fake, calls = _fake_call({"new_commitment": None})

    async def run():
        n = await rcs.scan_drained([{"ts": 1.0, "reply": "I will move the lamp tonight.", "cycle_id": "c"}], fake, ["u"])
        z = await rcs.scan_drained([], fake, ["u"])
        return n, z
    assert asyncio.run(run()) == (1, 0)
    assert len(calls) == 1 and len(_rows(tmp_path)) == 1
