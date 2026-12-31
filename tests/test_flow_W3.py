"""Factory flow lane W3 (Wave 3): shadow-judge cuts under `whole_text`, the judge line in the dwell steer under
`label_seed`, one reply-scan prompt site, the retired tablet write (C-151), the climate bucket under `obs_lane2`,
and `origin='work'` in the curiosity flow.

Temp paths for every file a test may write; no model call (fake callables); nothing under data/ is opened for writing.
"""
import asyncio
import inspect
import json
import sqlite3

import pytest

from core import flow_switch


@pytest.fixture(autouse=True)
def _switches(tmp_path, monkeypatch):
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
    from core import observer_sink
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "judge_verdicts.jsonl")
    flow_switch._reset_cache()
    yield
    flow_switch._reset_cache()


def _set(tmp_path, **names):
    (tmp_path / "flow_switches.json").write_text(json.dumps(names), encoding="utf-8")
    flow_switch._reset_cache()


def _sink_rows(tmp_path):
    p = tmp_path / "judge_verdicts.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


# ── task 1: shadow-judge cuts (M7 whole_text) ─────────────────────────────────────────────────────────────────────

def test_voice_fidelity_off_is_legacy_on_is_whole(tmp_path):
    from core import voice_fidelity as vf
    raw, syn, rep = "r" * 900, "s" * 5000, "p" * 7000
    legacy = "\n\n".join([
        "WHAT WAS SAID TO THE SPEAKER (context only; answering it is not an addition):\n" + raw[:vf._RAW_CAP],
        "SYNTHESIS:\n" + syn[:vf._SYNTH_CAP], "REPLY:\n" + rep[:vf._REPLY_CAP],
        "What does the REPLY add (claim, commitment, question) that the SYNTHESIS does not say?"])
    assert vf.build_user(syn, rep, raw) == legacy
    _set(tmp_path, whole_text=True)
    out = vf.build_user(syn, rep, raw)
    assert raw in out and syn in out and rep in out


def test_guidance_judge_off_is_legacy_on_is_whole(tmp_path):
    from core import guidance_behavior_judge as g
    pr, th = "p" * 800, "t" * 6000
    assert g.build_user(pr, th) == "PRINCIPLE: " + pr[:g._PRINCIPLE_CAP] + "\n\nTHOUGHT: " + th[:g._THOUGHT_CAP]
    assert g.build_user(None, "short") == "PRINCIPLE: \n\nTHOUGHT: short"
    _set(tmp_path, whole_text=True)
    assert g.build_user(pr, th) == "PRINCIPLE: " + pr + "\n\nTHOUGHT: " + th


def test_social_cognition_judge_input_is_whole_off_and_on(tmp_path):
    from core import social_cognition_shadow as s
    long = "word " * 600
    flat = " ".join(long.split())
    assert s._whole(long) == flat                                  # never cut (J-5141), no switch involved
    assert s._whole("a  b\nc") == "a b c"
    off = s._user("refs_earlier", long, long, [long])
    assert off == ("TRAVIS'S EARLIER MESSAGES:\n" + flat + "\n\nTRAVIS'S CURRENT MESSAGE:\n"
                   + flat + "\n\nREPLY:\n" + flat)
    _set(tmp_path, whole_text=True)
    assert s._user("refs_earlier", long, long, [long]) == off
    assert s._user_v4("attrib_clause", long, long, []).endswith("\n" + flat)
    v4 = s._user_v4("clause_supported", long, long, [long])
    assert v4.count(flat) == 3 and " ..." not in v4


def test_judge_panel_has_no_prefire_cut():
    from core import judge_panel as jp
    src = inspect.getsource(jp)
    assert "world[:half * 2]" not in src and "own[:half]" not in src and "judge_panel.prefire." not in src   # D-1461


def test_tail_helpers_off_is_last_n_on_is_all(tmp_path):
    from core import pursuit_close_shadow as pc, sitting
    items = [f"t{i}" for i in range(10)]
    for mod, n in ((pc, pc.TRAJECTORY_N), (sitting, sitting._MAX_NAMINGS)):
        assert mod._flow_tail(items, n) == items[-n:]
    _set(tmp_path, whole_text=True)
    assert pc._flow_tail(items, pc.TRAJECTORY_N) == items and sitting._flow_tail(items, 6) == items


def test_pursuit_trajectory_whole_when_on(tmp_path, monkeypatch):
    from core import pursuit_close_shadow as pc
    monkeypatch.setattr(pc, "V3_PROMPT", True)
    monkeypatch.setattr(pc, "askable", lambda p: (True, "question", "What holds the bench up?"))
    p = {"question": "What holds the bench up?", "thoughts": [f"thought {i}" for i in range(9)], "standing": "s"}
    _, user, fields = pc.build_prompt(p)
    assert fields["trajectory"] == p["thoughts"][-pc.TRAJECTORY_N:] and "thought 2" not in user
    _set(tmp_path, whole_text=True)
    _, user, fields = pc.build_prompt(p)
    assert fields["trajectory"] == p["thoughts"] and "1. thought 0" in user


def test_work_grade_sends_cut_off_and_whole_on(tmp_path, monkeypatch):
    from core import work_grade_shadow as wg, left_lane
    sent = []

    async def fake_grade(topic, _x, body):
        sent.append(body)
        return {"grounded": 0.5}
    monkeypatch.setattr(left_lane, "grade_work", fake_grade)
    monkeypatch.setattr(wg, "record", lambda *a, **k: True)
    monkeypatch.setattr(wg, "SHADOW_ENABLED", True)
    body = "b" * 9000
    asyncio.run(wg.grade_and_record("topic", "title", body))
    _set(tmp_path, whole_text=True)
    asyncio.run(wg.grade_and_record("topic", "title", body))
    assert sent == [body[:wg.SENT_CHARS], body]


def test_cut_helpers_fail_open(monkeypatch):
    from core import voice_fidelity as vf, guidance_behavior_judge as g, social_cognition_shadow as s
    from core import pursuit_close_shadow as pc

    def boom(*a, **k):
        raise RuntimeError("switch broken")
    monkeypatch.setattr(flow_switch, "legacy_cut", boom)
    monkeypatch.setattr(flow_switch, "on", boom)
    for mod in (vf, g):
        assert mod._flow_cut("x" * 50, 10, "t") == "x" * 10
    assert pc._flow_tail([1, 2, 3], 2) == [2, 3]


# ── task 1: the judge line in the dwell steer (P-0015, label_seed) ────────────────────────────────────────────────

def _sit(monkeypatch, kind, ts=111.0):
    from core import sitting
    d = {"active": True, "integrable": False, "kind": kind, "ts": ts,
         "text": "Travis contradicted a stand you hold: I never rush."}
    monkeypatch.setattr(sitting, "_load", lambda: dict(d))
    sitting._observed_sits.clear()
    return sitting


def test_dwell_steer_off_is_todays_string(tmp_path, monkeypatch):
    sitting = _sit(monkeypatch, "self-claim")
    out = sitting.dwell_steer()
    assert out.startswith("\n\nSomething hard has just happened: Travis contradicted a stand you hold: I never rush. "
                          "Before you make it into a lesson")
    assert _sink_rows(tmp_path) == []


def test_dwell_steer_on_withholds_judge_line_and_observes_once(tmp_path, monkeypatch):
    sitting = _sit(monkeypatch, "self-claim")
    _set(tmp_path, label_seed=True)
    assert sitting.dwell_steer() == "" and sitting.dwell_steer() == ""
    rows = _sink_rows(tmp_path)
    assert len(rows) == 1 and rows[0]["verdict"] == "judge_verdict"
    assert "I never rush" in json.dumps(rows[0])


def test_dwell_steer_on_keeps_other_kinds(tmp_path, monkeypatch):
    sitting = _sit(monkeypatch, "loss")
    _set(tmp_path, label_seed=True)
    assert "Something hard has just happened" in sitting.dwell_steer() and _sink_rows(tmp_path) == []


def test_dwell_steer_broken_provenance_keeps_steer(tmp_path, monkeypatch):
    from core import provenance
    sitting = _sit(monkeypatch, "self-claim")
    _set(tmp_path, label_seed=True)

    def boom(*a, **k):
        raise RuntimeError("x")
    monkeypatch.setattr(provenance, "tag", boom)
    assert "Something hard has just happened" in sitting.dwell_steer()


# ── task 2: one reply-scan prompt site ────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def scan(tmp_path, monkeypatch):
    from core import commitment_ledger as cl, reply_commitment_scan as rcs
    monkeypatch.setattr(rcs, "_SHADOW_F", tmp_path / "reply_stand_shadow.jsonl")
    monkeypatch.setattr(cl, "_load_active", lambda: [{"id": "K1", "statement": "I will finish the bench.", "scans": 3}])
    monkeypatch.setattr(cl, "_dw_scan_fragment", lambda: "")

    def _forbidden(*a, **k):
        raise AssertionError("the shadow scan must never write the ledger")
    for name in ("_save_active", "_log_event", "_append_shadow", "_check_achievements", "scan_shadow"):
        if hasattr(cl, name):
            monkeypatch.setattr(cl, name, _forbidden)
    rcs.drain()
    yield cl, rcs
    rcs.drain()


def _fake(answer):
    calls = []

    async def call_node_json(urls, system, user, **kw):
        calls.append({"system": system, "user": user})
        if isinstance(answer, Exception):
            raise answer
        return answer
    return call_node_json, calls


def _shadow_rows(tmp_path):
    p = tmp_path / "reply_stand_shadow.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


REPLY = "Yes. I will move the lamp to the desk tonight, before I sleep."
ANSWER = {"new_commitment": {"statement": "I will move the lamp to the desk tonight.",
                             "span": "I will move the lamp to the desk tonight"},
          "dissolutions": [{"id": "K1"}, {"id": "nope"}]}


def test_reply_scan_goes_through_the_ledger_once(tmp_path, scan):
    cl, rcs = scan
    _set(tmp_path, reply_stand_scan=True)
    fake, calls = _fake(ANSWER)
    assert rcs.scan_drained([{"ts": 1.0, "reply": REPLY, "cycle_id": "c1"}], fake, ["u"]) == 1
    (c,) = calls                                               # ONE model call, the ledger's prompt
    assert c["system"] == cl._SCAN_SYS + cl._SPAN_SCAN_FRAGMENT and REPLY in c["user"]
    (row,) = _shadow_rows(tmp_path)
    assert row["via"] == "commitment_ledger.scan_reply_shadow" and row["shadow"] is True and row["reply"] == REPLY
    assert row["outcome"] == "would_form" and row["would_form"] == "I will move the lamp to the desk tonight."
    assert row["would_dissolve"] == ["K1"] and row["raw"] == ANSWER and row["span_ok"] is True
    assert "would_form_checked" in row and "would_reject" in row


def test_reply_scan_falls_back_when_the_ledger_has_no_dry_run(tmp_path, scan, monkeypatch):
    cl, rcs = scan
    monkeypatch.delattr(cl, "scan_reply_shadow")
    _set(tmp_path, reply_stand_scan=True)
    fake, calls = _fake(ANSWER)
    assert rcs.scan_drained([{"ts": 1.0, "reply": REPLY, "cycle_id": "c1"}], fake, ["u"]) == 1
    (c,) = calls
    assert c["system"] == cl._SCAN_SYS                         # lane 1B's own question
    (row,) = _shadow_rows(tmp_path)
    assert "via" not in row and row["outcome"] == "would_form" and row["would_dissolve"] == ["K1"]


def test_reply_scan_ledger_failure_before_asking_falls_back_once(tmp_path, scan, monkeypatch):
    cl, rcs = scan

    async def broken(*a, **k):
        raise RuntimeError("ledger helper broken")
    monkeypatch.setattr(cl, "scan_reply_shadow", broken)
    _set(tmp_path, reply_stand_scan=True)
    fake, calls = _fake({"new_commitment": None})
    assert rcs.scan_drained([{"ts": 1.0, "reply": REPLY, "cycle_id": "c1"}], fake, ["u"]) == 1
    assert len(calls) == 1 and _shadow_rows(tmp_path)[0]["outcome"] == "null"


def test_reply_scan_error_no_reply_and_short_reply(tmp_path, scan):
    cl, rcs = scan
    _set(tmp_path, reply_stand_scan=True)
    boom, bcalls = _fake(RuntimeError("lane down"))
    none, ncalls = _fake(None)
    short, scalls = _fake(ANSWER)
    rcs.scan_drained([{"ts": 1.0, "reply": REPLY, "cycle_id": "a"}], boom, ["u"])
    rcs.scan_drained([{"ts": 1.0, "reply": REPLY, "cycle_id": "b"}], none, ["u"])
    rcs.scan_drained([{"ts": 1.0, "reply": "Yes, I will.", "cycle_id": "c"}], short, ["u"])
    assert [r["outcome"] for r in _shadow_rows(tmp_path)] == ["error", "no_reply", "not_scanned"]
    assert len(bcalls) == 1 and len(ncalls) == 1 and scalls == []    # never asked twice; a short reply is not asked


def test_reply_scan_off_does_nothing(tmp_path, scan):
    cl, rcs = scan
    fake, calls = _fake(ANSWER)
    assert rcs.scan_drained([{"ts": 1.0, "reply": REPLY, "cycle_id": "c"}], fake, ["u"]) == 0
    assert calls == [] and _shadow_rows(tmp_path) == []


def test_reply_scan_has_one_model_call_site_besides_the_fallback():
    from core import reply_commitment_scan as rcs
    src = inspect.getsource(rcs)
    assert src.count("await call_node_json(") == 2             # the wrapper handed to the ledger + the fallback
    assert src.count("_cl._SCAN_SYS") == 1                     # prompt text is assembled only on the fallback path


# ── task 4b: symbol tablets (C-151). P-0067 was retired 2026-12-09 (J-5813, D-1372): the pause switch is gone ───────

def test_write_tablet_makes_no_call_and_leaves_one_observer_row(tmp_path, monkeypatch):
    from core import symbol_evolution as se
    stored = []
    monkeypatch.setattr(se.memory_store, "store_symbol_tablet", lambda *a, **k: stored.append(a))
    eng = se.SymbolEvolutionEngine.__new__(se.SymbolEvolutionEngine)   # no model seat at all: a call would fail
    eng._base_urls = ["u"]
    asyncio.run(eng.write_tablet(None, "river", 0.4, "ctx"))
    assert stored == [] and "call_node_json" not in inspect.getsource(se)
    (row,) = _sink_rows(tmp_path)
    assert row["pid"] == "symbol_evolution.tablet" and row["payload"]["symbol"] == "river"


# ── task 4c: the climate bucket under obs_lane2 ───────────────────────────────────────────────────────────────────

def test_climate_bucket_gate(tmp_path):
    from core import climate_engine as ce
    assert ce._flow_obs_lane2() is False
    _set(tmp_path, obs_lane2=True)
    assert ce._flow_obs_lane2() is True
    src = inspect.getsource(ce)
    assert src.count("if _l2_wms.LANE2_LIVE and not _flow_obs_lane2():") == 1
    assert "if _l2_wms.LANE2_LIVE:" not in src                 # the bucket has no ungated read left


# ── task 4a: origin='work' in the curiosity flow ──────────────────────────────────────────────────────────────────

def test_since_items_never_offers_a_work_row(tmp_path, monkeypatch):
    """A Grand Work stored as origin='work' (lane 2C, `own_origins`) is not offered as something that happened to me,
    the same outcome line 130 gives an old work stored as origin='study' (D-1053)."""
    from core import curiosity_flow as cf, associative_recall as ar
    import core.memory.store as store
    db = tmp_path / "m.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE memory_fragments (timestamp REAL, origin TEXT, content TEXT)")
    con.executemany("INSERT INTO memory_fragments VALUES (?,?,?)", [
        (10.0, "inner_thought", "the bench wants a brace"),
        (11.0, "work", "[My own work: 'On Benches'] a bench is a promise to sit"),
        (12.0, "study", "[My study note: 'On Benches'] a bench is a promise to sit"),
        (13.0, "study", "[My study note: 'Joinery'] a mortise holds a tenon")])
    con.commit()
    con.close()

    def _connect():
        c = sqlite3.connect(db)
        c.row_factory = sqlite3.Row
        return c
    monkeypatch.setattr(store, "_connect", _connect)
    monkeypatch.setattr(ar, "own_work_titles", lambda: frozenset({"on benches"}))
    monkeypatch.setattr(ar, "is_own_work_fragment", lambda raw, titles=None: "On Benches" in raw)
    assert "work" not in cf._SINCE_ORIGINS
    texts = [t for _, _, t in cf.since_items(0.0, 100.0)]
    assert any("brace" in t for t in texts) and any("mortise" in t for t in texts)
    assert not any("promise to sit" in t for t in texts)
