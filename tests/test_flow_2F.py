"""Factory flow lane 2F (night): nodes/dream_node, nodes/dream_episode/*, consolidation_node, curiosity_node,
core/curiosity_flow, frontier, curiosity_worth, lane2, coupling_rides, competence.

Every store is a temp path or an in-memory stand-in, every model a fake callable; nothing under data/ is opened
for writing. For each change: the switch off gives today's behaviour, the switch on does what the mechanism says."""
import asyncio
import json
import os
import sqlite3
import sys
import types

import pytest

from core import flow_switch, observer_sink


# ── fixtures ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def flow(tmp_path, monkeypatch):
    """set(**switches) writes the temp switch file. The observer sink is a temp file too."""
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "observer" / "judge_verdicts.jsonl")
    flow_switch._reset_cache()

    def _set(**kw):
        f.write_text(json.dumps(kw), encoding="utf-8")
        flow_switch._reset_cache()
    _set.sink = tmp_path / "observer" / "judge_verdicts.jsonl"
    yield _set
    flow_switch._reset_cache()


def _sink_rows(flow):
    p = flow.sink
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def _fake_mod(monkeypatch, name, **attrs):
    m = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(m, k, v)
    monkeypatch.setitem(sys.modules, name, m)
    pkg, _, leaf = name.rpartition(".")
    if pkg in sys.modules:
        monkeypatch.setattr(sys.modules[pkg], leaf, m, raising=False)
    return m


def _run(coro):
    return asyncio.run(coro)


# ── obs_lane2: the Witness cup (C-209, C-086) ───────────────────────────────────────────────────────────────
@pytest.fixture
def rides(monkeypatch):
    from core import coupling_rides as cr
    import core.lane2  # noqa: F401  (publish_witness imports it for _topic_of)
    monkeypatch.setattr(cr, "COUPLING_PUBLISH", True)
    monkeypatch.setattr(cr, "_append", lambda row: None)
    monkeypatch.setattr(cr, "publish", lambda *a, **k: None)
    monkeypatch.setattr(cr, "_trailing_break_rate_baseline", lambda now, rate: None)
    monkeypatch.setattr(cr, "_CUP_WITNESS", None)
    cr._cup_place_log.clear()
    cr._witness_window.clear()
    _fake_mod(monkeypatch, "core.lane2_break_habituation",
              observe_break=lambda *a, **k: {"would_ride": True}, log_cup_consumed_would=lambda *a, **k: None)
    _fake_mod(monkeypatch, "core.climate_engine",
              witness_bucket_value=lambda r: 0.0, witness_bucket_value_sized=lambda r, b: 0.0)
    monkeypatch.setattr(core.lane2, "_topic_of", lambda text: "tide")
    yield cr
    cr._cup_place_log.clear()
    cr._witness_window.clear()


_BROKE = {"prior_verdict": "broke", "judged_expect": "the tide will be out", "judged_horizon": "hour", "notice": "n"}


def test_lane2_cup_placed_when_off(flow, rides):
    rides.publish_witness(dict(_BROKE), {})
    assert rides._CUP_WITNESS and rides._CUP_WITNESS["topic"] == "tide"
    assert rides._CUP_WITNESS["verdict"] == "broke"
    got = rides.read("idle thought seed", "witness", keys=["verdict", "topic", "horizon", "cup_would_ride"], dose="cup")
    assert got == {"verdict": "broke", "topic": "tide", "horizon": "hour", "cup_would_ride": True}
    assert _sink_rows(flow) == []


def test_lane2_no_cup_and_observer_row_when_on(flow, rides):
    flow(obs_lane2=True)
    rides.publish_witness(dict(_BROKE), {})
    assert rides._CUP_WITNESS is None
    assert rides.read("idle thought seed", "witness", dose="cup") is None      # nothing for the idle seed to say
    rows = _sink_rows(flow)
    assert len(rows) == 1 and rows[0]["pid"] == "P-0109" and rows[0]["verdict"] == "broke"
    assert rows[0]["payload"]["expect"] == "the tide will be out"


def test_lane2_cup_placed_before_the_flip_is_not_handed_over(flow, rides):
    rides.publish_witness(dict(_BROKE), {})
    assert rides._CUP_WITNESS
    flow(obs_lane2=True)
    assert rides.read("idle thought seed", "witness", dose="cup") is None
    assert rides._CUP_WITNESS is None


# ── whole_text in core/lane2.py (C-210 and the coherence record) ────────────────────────────────────────────
def test_metaphor_passage_cut_off_whole_on(flow):
    from core import lane2
    out = {"notice": "a" * 400, "uncertain": "b" * 400, "expect_next": "c" * 400}
    full = " ".join([out["notice"], out["uncertain"], out["expect_next"]])
    assert lane2._metaphor_passage(out) == (full[:500], len(full), True)
    flow(whole_text=True)
    assert lane2._metaphor_passage(out) == (full, len(full), False)


def test_coherence_prompt_cut_off_whole_on(flow, monkeypatch):
    from core import judge_panel, lane2
    seen = []

    async def _rule(sysmsg, usr, key, **kw):
        seen.append(usr)
        return {"verdict": True, "how": "agree", "why": "w"}
    monkeypatch.setattr(judge_panel, "rule_detail", _rule)
    monkeypatch.setattr(lane2, "_COHERENCE_NEWEST_FIRST", True)
    store = {"factual": [{"notice": f"entry {i} " + "x" * 300, "place": "study", "standpoint": "desk"} for i in range(6)]}
    out = {"notice": "new " + "y" * 900}
    _run(lane2._coherence_check(out, store, {"world": {"place": "study"}, "standpoint": "desk"}))
    off = seen[-1]
    assert "entry 0" not in off                                   # the budget dropped the oldest entries
    assert len(off.split("NEW OBSERVATION: ")[1]) == lane2._COHERENCE_NEW_OBS_CAP
    flow(whole_text=True)
    _run(lane2._coherence_check(out, store, {"world": {"place": "study"}, "standpoint": "desk"}))
    on = seen[-1]
    assert all(f"entry {i} " in on for i in range(6))
    assert on.endswith("y" * 900)


# ── obs_worth (C-148, C-187) ────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def worth(tmp_path, monkeypatch):
    from core import curiosity_worth as cw
    from core import frontier as fr
    from core import curiosity_progress as cp
    monkeypatch.setattr(cw, "_SCORES", tmp_path / "curiosity_worth_scores.json")
    monkeypatch.setattr(cw, "_LOG", tmp_path / "curiosity_worth_log.jsonl")
    monkeypatch.setattr(cw, "_FAILED_AT", {})
    cands = [{"q": "why do tides lag the moon?", "source": "study", "born": 1.0, "id": "a"},
             {"q": "what is a neap tide?", "source": "curiosity", "born": 2.0, "id": "b"}]
    monkeypatch.setattr(fr, "pursuit_candidates", lambda data=None: cands)
    monkeypatch.setattr(fr, "_load_ro", lambda: {"questions": cands})
    monkeypatch.setattr(fr, "_load", lambda: {"questions": cands})
    monkeypatch.setattr(cp, "score", lambda q: 0.0)
    calls = []

    async def call_json(urls, system, user, **kw):
        calls.append(user)
        return {"interesting": 0.1, "reason": "idle"}
    return cw, fr, call_json, calls


def test_worth_scores_persist_and_order_pursuit_when_off(flow, worth):
    cw, fr, call_json, calls = worth
    out = _run(cw.shadow_pass(call_json, []))
    assert out["graded"] == 2 and cw._SCORES.exists()
    assert cw.interest_for("why do tides lag the moon?") == 0.1
    assert _sink_rows(flow) == []


def test_worth_goes_to_observer_and_no_score_store_when_on(flow, worth):
    cw, fr, call_json, calls = worth
    flow(obs_worth=True)
    out = _run(cw.shadow_pass(call_json, []))
    assert out["graded"] == 2 and out["observed"] == 2
    assert not cw._SCORES.exists()                               # the store the pursuit order reads is not written
    rows = _sink_rows(flow)
    assert [r["pid"] for r in rows] == ["P-0049", "P-0049"] and rows[0]["verdict"] == 0.1
    assert rows[0]["payload"]["q"] == "why do tides lag the moon?"


def test_worth_grade_no_longer_orders_pursuit_when_on(flow, worth):
    cw, fr, call_json, calls = worth
    cw._save_score("why do tides lag the moon?", 0.0)            # an 'aimless' grade on the oldest grounded question
    assert fr.pending_pursuit()["id"] == "b"                     # off: demoted behind the ungraded one
    flow(obs_worth=True)
    assert cw.interest_for("why do tides lag the moon?") == cw.DEFAULT_INTEREST
    assert fr.pending_pursuit()["id"] == "a"                     # on: grounded, oldest-born; the grade plays no part


def test_worth_recent_list_whole_text(flow):
    from core import curiosity_worth as cw
    seen = []

    async def call_json(urls, system, user, **kw):
        seen.append(user)
        return {"interesting": 0.5, "reason": ""}
    recent = [f"question {i}" for i in range(9)]
    _run(cw.grade("q", recent, call_json, []))
    assert "question 5" in seen[-1] and "question 6" not in seen[-1]
    flow(whole_text=True)
    _run(cw.grade("q", recent, call_json, []))
    assert "question 8" in seen[-1]


# ── frontier seed (C-077, C-149) and question lineage (C-145) ───────────────────────────────────────────────
@pytest.fixture
def frontier(monkeypatch):
    from core import frontier as fr
    data = {"questions": [
        {"id": "s1", "q": "The tide is a slow breath", "status": "open", "last_offered": 0, "source": "intention", "born": 1.0},
        {"id": "q1", "q": "Why does the tide lag the moon?", "status": "open", "last_offered": 0, "source": "study",
         "born": 2.0, "finding": "", "finding_via": "wiki", "finding_url": "u"},
        {"id": "c1", "q": "Is this a claim?", "kind": "claim", "status": "open", "last_offered": 0, "source": "asked", "born": 3.0},
    ]}
    saves = []
    monkeypatch.setattr(fr, "_load", lambda: data)
    monkeypatch.setattr(fr, "_load_ro", lambda: data)
    monkeypatch.setattr(fr, "_save", lambda d: saves.append(1))
    return fr, data, saves


def test_seed_offers_a_statement_when_off(flow, frontier):
    fr, data, _ = frontier
    got = fr.open_question_for_seed()
    assert got == {"q": "The tide is a slow breath", "finding": "", "finding_title": ""}


def test_seed_offers_only_questions_with_source_when_on(flow, frontier):
    fr, data, _ = frontier
    flow(label_seed=True)
    got = fr.open_question_for_seed()
    assert got["q"] == "Why does the tide lag the moon?"
    assert got["source"] == "study" and got["finding_via"] == "wiki" and got["finding_url"] == "u"
    assert data["questions"][0]["last_offered"] == 0             # the statement was not marked offered


def test_stamp_question_from(flow, frontier):
    fr, data, saves = frontier
    assert fr.stamp_question_from([("Why does the tide lag the moon?", "A thought I had @ 5.0")]) == 0
    assert "from" not in data["questions"][1] and not saves
    flow(lineage=True)
    assert fr.stamp_question_from([("Why does the tide lag the moon?.", "A thought I had @ 5.0")]) == 1
    assert data["questions"][1]["from"] == "A thought I had @ 5.0" and saves


def test_curiosity_node_stamps_from_only_with_item_refs(flow, monkeypatch):
    from nodes import curiosity_node as cn
    from core import frontier as fr
    got = []
    monkeypatch.setattr(fr, "stamp_question_from", lambda pairs: got.append(pairs) or len(pairs))
    cn._flow_stamp_from(None, ["q?"], ["2"])
    cn._flow_stamp_from({"n_items": 1}, ["q?"], ["2"])           # lineage off: the run kept no item list
    assert got == []
    meta = {"item_refs": [{"n": 1, "kind": "Where my last thinking ended", "ts": 10.0},
                          {"n": 2, "kind": "A thought I had", "ts": 20.0}]}
    cn._flow_stamp_from(meta, ["q?", "r?"], ["2", "9"])
    assert got == [[("q?", "A thought I had @ 20.0")]]


# ── own_prior in the curiosity flow (C-146) ─────────────────────────────────────────────────────────────────
def _flow_inputs(monkeypatch):
    from core import curiosity_flow as cf
    from core import frontier as fr
    monkeypatch.setattr(cf, "last_cycle", lambda: {"content": "Q: what is a tide\nA: water moving", "ts": 100.0, "input_type": ""})
    monkeypatch.setattr(cf, "since_items", lambda t0, t1=None: [(110.0, "A thought I had", "the sea keeps time")])
    monkeypatch.setattr(cf, "bored", lambda: False)
    monkeypatch.setattr(fr, "open_question_texts", lambda: ["Why does the tide lag the moon?", "What is a neap tide?"])
    return cf


def test_flow_prompt_unchanged_when_off(flow, monkeypatch):
    cf = _flow_inputs(monkeypatch)
    prompt, meta = cf.build_user_prompt()
    assert prompt == cf.compose("Q: what is a tide\nA: water moving", [(110.0, "A thought I had", "the sea keeps time")], False, "")
    assert cf.OPEN_QUESTIONS_HEAD not in prompt
    assert set(meta) == {"lived_ts", "n_items", "kinds", "bored", "last_input_type", "chars"}


def test_flow_prompt_carries_my_open_questions_when_on(flow, monkeypatch):
    cf = _flow_inputs(monkeypatch)
    flow(own_prior=True, lineage=True)
    prompt, meta = cf.build_user_prompt()
    assert cf.OPEN_QUESTIONS_HEAD + "\n- Why does the tide lag the moon?\n- What is a neap tide?" in prompt
    assert prompt.endswith("Write my next questions.")
    assert meta["n_own_open"] == 2
    assert meta["item_refs"] == [{"n": 1, "kind": "Where my last thinking ended", "ts": 100.0},
                                 {"n": 2, "kind": "A thought I had", "ts": 110.0}]
    assert cf.from_label(meta, "2") == "A thought I had @ 110.0" and cf.from_label(meta, "7") == ""


# ── first_person (C-147, C-131) ─────────────────────────────────────────────────────────────────────────────
def test_curiosity_fallback_first_person(flow):
    from nodes import curiosity_node as cn
    stub = types.SimpleNamespace(_flow_meta=None)
    off = cn.CuriosityNode.system_prompt.fget(stub)
    assert off.startswith("You are the curiosity node of a cognitive architecture.")
    flow(first_person=True)
    on = cn.CuriosityNode.system_prompt.fget(stub)
    assert on == cn._FALLBACK_SYSTEM_FIRST_PERSON and "You " not in on and " you " not in on
    assert 'Schema: {"questions": ["..."], "research_directions": ["..."]}' in on
    user = cn._fallback_user_first_person("  - a theme", [{"subject": "tides", "snippet": "the whole snippet"}], ["a thread"])
    assert "the whole snippet" in user and "a thread" in user and " you " not in user


def test_consolidation_system_first_person(flow):
    from nodes import consolidation_node as con
    off = con.ConsolidationNode.system_prompt.fget(types.SimpleNamespace())
    assert off.startswith("You are the memory consolidation node of a cognitive architecture.")
    flow(first_person=True)
    on = con.ConsolidationNode.system_prompt.fget(types.SimpleNamespace())
    assert on == con._SYSTEM_FIRST_PERSON and "You " not in on
    assert 'Schema: {"wisdom_extracted": "one sentence or null"}' in on


# ── obs_grades at the Tier-3 probe (C-184) ──────────────────────────────────────────────────────────────────
def test_tier3_probe_observer_only(flow):
    from core import competence
    item = {"question": "what is a tide?", "domains": ["world"], "cycle_id": "c1"}
    assert competence._obs_tier3(item, 0.4, 0.0) is False and _sink_rows(flow) == []
    flow(obs_grades=True)
    assert competence._obs_tier3(item, 0.4, 0.0) is True
    rows = _sink_rows(flow)
    assert rows[0]["pid"] == "P-0041" and rows[0]["verdict"] == 0.0 and rows[0]["payload"]["domains"] == ["world"]


# ── obs_dream: the met verdict and the close-reason label (C-125, C-230, P-0107) ────────────────────────────
def _extract(monkeypatch, phrase, met):
    from nodes.dream_episode import after_dream_extract as ade

    async def _cj(system, user):
        return {"symbols": ["a lamp"], "unresolved": phrase}

    async def _cm(system, user, context):
        return {"verdict": met, "why1": "a", "why2": "b", "how": "agree"}
    monkeypatch.setattr(ade, "_call_json", _cj)
    monkeypatch.setattr(ade, "_call_met", _cm)
    return _run(ade.extract_after_dream("the dream text", ["stay", "go"], dream_key="d1"))


def test_met_verdict_rewrites_the_phrase_when_off(flow, monkeypatch):
    out = _extract(monkeypatch, "I did not go", True)
    assert out["unresolved_core"] == "" and out["poles_met"] is True
    out = _extract(monkeypatch, "", False)
    assert out["core_placeholder"] is True
    assert _sink_rows(flow) == []


def test_met_verdict_goes_to_observer_when_on(flow, monkeypatch):
    flow(obs_dream=True)
    out = _extract(monkeypatch, "I did not go", True)
    assert out["unresolved_core"] == "I did not go"              # the judge did not clear what was read
    out2 = _extract(monkeypatch, "", False)
    assert out2["unresolved_core"] == "" and out2["core_placeholder"] is False   # and did not invent a stock phrase
    rows = _sink_rows(flow)
    assert [r["pid"] for r in rows] == ["P-0141", "P-0141"] and rows[0]["verdict"] is True
    assert rows[0]["payload"]["judge_user"].endswith("the dream text")


@pytest.fixture
def bridge(monkeypatch):
    import core.memory.store as store
    from nodes import dream_node as dn
    events = []
    monkeypatch.setattr(store, "store_shadow_event", lambda **kw: events.append(("shadow", kw)))
    monkeypatch.setattr(store, "store_light_event", lambda **kw: events.append(("light", kw)))
    _fake_mod(monkeypatch, "core.dream_rest", rest_event_source=lambda cr, core: "unresolved_dream")
    return dn, events


def _last(core, collision=True):
    last = {"narrative": "the dream", "symbols": ["a lamp", "a door"], "tension_source": "stay / go",
            "unresolved_core": core, "movement": "arrived", "phase": "close"}
    if collision:
        last["poles_met"] = None
    return last


def test_bridge_writes_shadow_or_light_when_off(flow, bridge):
    dn, events = bridge
    dn.DreamNode._bridge_final(None, _last("I did not go"), "ended-unfaced")
    dn.DreamNode._bridge_final(None, _last(""), "resolved")
    assert [e[0] for e in events] == ["shadow", "light"]
    assert events[0][1]["rejected_draft"] == "I did not go. Unfaced at the dream's end: a lamp, a door."
    assert events[0][1]["corrections"] == ["unresolved dream: I did not go"]


def test_bridge_writes_neither_when_on(flow, bridge):
    dn, events = bridge
    flow(obs_dream=True)
    dn.DreamNode._bridge_final(None, _last("I did not go"), "ended-unfaced")
    dn.DreamNode._bridge_final(None, _last(""), "resolved")
    assert events == []
    rows = _sink_rows(flow)
    assert [r["payload"]["would_write"] for r in rows] == ["shadow", "light"]
    dn.DreamNode._bridge_final(None, _last("I did not go", collision=False), "ended-unfaced")
    assert [e[0] for e in events] == ["shadow"]                  # a legacy ending is the dreamer's own report: untouched


def test_unfaced_phrase_labelled_as_a_reading(flow, bridge):
    dn, events = bridge
    flow(label_sleep=True)
    dn.DreamNode._bridge_final(None, _last("I did not go"), "ended-unfaced")
    assert events[0][1]["rejected_draft"].startswith("(suggested to me, not checked) I did not go. Unfaced")
    dn.DreamNode._bridge_final(None, _last("I did not go", collision=False), "ended-unfaced")
    assert events[1][1]["rejected_draft"].startswith("I did not go. Unfaced")


def test_close_reason_judge_sets_label_off_logs_only_on(flow, monkeypatch, tmp_path):
    from core import judge_panel
    from nodes import dream_node as dn
    seen = []

    async def _rule(system, user, key, **kw):
        seen.append(user)
        return {"verdict": True, "how": "agree", "v1": True, "v2": True}
    monkeypatch.setattr(judge_panel, "rule_detail", _rule)
    monkeypatch.setattr(dn, "_RESOLUTION_SHADOW_LOG", tmp_path / "dream_resolution_shadow.jsonl")
    monkeypatch.setattr(dn, "JUDGE_SETS_CLOSE_REASON", True)
    node = types.SimpleNamespace(_judge_close_reason=dn.DreamNode._judge_close_reason)
    scenes = [{"narrative": "S" + "x" * 6000 + "END", "unresolved_core": "I did not go"}]
    assert _run(dn.DreamNode._judge_resolution_shadow(node, scenes, "d1", "ended-unfaced")) == "resolved"
    assert "Sxxx" not in seen[-1] and "END" in seen[-1]          # the 5,000-character tail
    flow(obs_dream=True, whole_text=True)
    assert _run(dn.DreamNode._judge_resolution_shadow(node, scenes, "d1", "ended-unfaced")) == "ended-unfaced"
    assert "Sxxx" in seen[-1] and "END" in seen[-1]              # whole
    rows = _sink_rows(flow)
    assert rows[-1]["pid"] == "P-0107" and rows[-1]["verdict"] is True and rows[-1]["payload"]["would_set"] == "resolved"


# ── lineage: a dream's real sources (C-123, C-124) ──────────────────────────────────────────────────────────
def _mem_conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE memory_fragments (fragment_id TEXT, content TEXT, origin TEXT, cold INTEGER, "
                 "timestamp REAL, layer TEXT)")
    conn.execute("INSERT INTO memory_fragments VALUES ('f1', ?, 'inner_thought', 0, 1000.0, 'episodic')",
                 ("I keep turning the same small stone over in my hand and it stays a stone.",))
    conn.execute("INSERT INTO memory_fragments VALUES ('g1', ?, 'gist', 0, 10.0, 'semantic')",
                 ("A short account of how rivers carry silt down to the wide plain below.",))
    return conn


def test_loose_pool_keeps_fragment_ids_only_with_lineage(flow):
    from nodes.dream_episode import seed_part_loose_thoughts as lt
    pools, stats = lt.build_loose_pool("", conn=_mem_conn(), now=1001.0)
    assert stats["kept"] == 2 and "fragment_ids" not in stats
    flow(lineage=True)
    pools2, stats2 = lt.build_loose_pool("", conn=_mem_conn(), now=1001.0)
    assert pools2 == pools
    assert stats2["fragment_ids"][pools["recent"][0]] == "f1" and stats2["fragment_ids"][pools["read"][0]] == "g1"


def test_tensions_keep_member_events_only_with_lineage(flow):
    from nodes.dream_episode import seed_part_tensions as st
    ranked = [{"label": "staying vs going", "member_event_ids": ["e1", "e2"]}]
    out, _ = st.seed_part_tensions(None, "", n=3, _ranked=ranked)
    assert out and "event_ids" not in out[0]
    flow(lineage=True)
    out2, _ = st.seed_part_tensions(None, "", n=3, _ranked=ranked)
    assert out2[0]["event_ids"] == ["e1", "e2"] and out2[0]["poles"] == out[0]["poles"]


def test_dream_records_real_sources_with_lineage(flow, monkeypatch):
    from core import memory_edges as me
    from nodes import dream_node as dn
    monkeypatch.setattr(dn, "DREAM_COLLISION_ON", True)
    recorded, edges = [], []
    monkeypatch.setattr(me, "record_dream_sources", lambda did, mats, ids=None: recorded.append((did, list(mats), list(ids or []))))
    monkeypatch.setattr(me, "add_edge", lambda *a, **k: edges.append(a) or True)
    node = types.SimpleNamespace(_collision_run={
        "tensions": [{"label": "staying vs going", "poles": ["staying", "going"], "event_ids": ["e1"]},
                     {"label": "never used", "poles": ["x", "y"], "event_ids": ["e9"]}],
        "loose": ["loose a", "loose b", "loose c"], "loose_fragment_ids": ["f1", None, "f3"],
        "scene_log": [{"outcome": "ok", "tension_idx": 0, "loose_idx": [0, 1]},
                      {"outcome": "failed", "tension_idx": 1, "loose_idx": [2]}]})
    assert dn._dream_flow_skip_recall() is False
    assert dn._dream_flow_real_sources(node, "d1") is False and recorded == []   # off: the caller records as before
    flow(lineage=True)
    assert dn._dream_flow_skip_recall() is True
    assert dn._dream_flow_real_sources(node, "d1") is True
    assert recorded == [("d1", ["staying", "going"], ["f1"])]    # only what a written scene was given
    assert [(e[2], e[3], e[4]) for e in edges] == [("shadow_event", "e1", "dreamt_from")]
    assert node._seed_fragment_ids == ["f1"]
    monkeypatch.setattr(dn, "DREAM_COLLISION_ON", False)
    assert dn._dream_flow_skip_recall() is False                  # the legacy dreamer does read the recall


def test_loose_lines_from_the_read_pool_are_labelled(flow):
    from nodes.dream_episode import after_dream_flow as adf
    loose = ["my own thought", "a gist a model wrote"]
    assert adf.label_loose(loose, ["recent", "read"]) is loose
    flow(label_sleep=True)
    assert adf.label_loose(loose, ["recent", "read"]) == ["my own thought", "(suggested to me, not checked) a gist a model wrote"]
