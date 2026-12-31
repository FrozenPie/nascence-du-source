"""Factory flow lane 1F (stands): core/commitment_ledger, concerns, pursuits, tension_ledger, closure, closure_gate,
follow_line. Every store is a temp path, every model a fake callable; nothing under data/ is opened for writing.

For each change: the switch off gives today's text, the switch on does what the mechanism says."""
import asyncio
import json
import sys
import time
import types

import pytest

import core
from core import flow_switch, observer_sink


# ── fixtures ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def flow(tmp_path, monkeypatch):
    """set(**switches) writes the temp switch file. The observer sink is a temp file too."""
    import os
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
    """A stand-in module, so a local `from core import x` / `from core.x import y` never loads the real one."""
    m = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(m, k, v)
    monkeypatch.setitem(sys.modules, name, m)
    pkg, _, leaf = name.rpartition(".")
    if pkg in sys.modules:
        monkeypatch.setattr(sys.modules[pkg], leaf, m, raising=False)
    return m


def _fake_store(monkeypatch):
    if "core.memory" not in sys.modules:
        _fake_mod(monkeypatch, "core.memory")
    return _fake_mod(monkeypatch, "core.memory.store", _embed=lambda s: None)


# ── commitment_ledger ───────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def cl(tmp_path, monkeypatch, flow):
    from core import commitment_ledger as m
    for name in ("_ACTIVE", "_LEDGER", "_OBSERVED", "_SCAN_RAW_LOG", "_ATTEMPTS_LOG", "_SECOND_LOOK_LOG",
                 "_HOLDRATE_LOG"):
        monkeypatch.setattr(m, name, tmp_path / (name.strip("_").lower() + ".jsonl"))
    monkeypatch.setattr(m, "_ACHIEVED_SHADOW_LOG", tmp_path / "achieved_shadow.jsonl")
    monkeypatch.setattr(m, "_spawn_deed_link_shadow", lambda *a, **k: None)
    monkeypatch.setattr(m, "_spawn_second_look", lambda *a, **k: None)
    monkeypatch.setattr(m, "_spawn_done_when_call", lambda *a, **k: None)
    monkeypatch.setattr(m, "_check_achievements", lambda active, cid, now, *a, **k: active)
    monkeypatch.setattr(m, "_stakes", lambda c, ev: None)
    monkeypatch.setattr(m, "_dw_scan_fragment", lambda: "")
    _fake_mod(monkeypatch, "core.done_when", record=lambda *a, **k: None, parse=lambda nc: "",
              JUDGE_COMMITMENT="j", scan_fragment=lambda: "", get=lambda *a, **k: {})
    _fake_store(monkeypatch)
    from core import achieved_night
    monkeypatch.setattr(achieved_night, "JUDGE_AT_NIGHT", False)   # D-1464: night queue is tests/test_j5941_achieved_night.py
    m._judge_verdicts.clear(); m._judge_pending.clear()
    return m


THOUGHT = "The evening is quiet. I will write Travis a letter tonight, before the lamp goes out. The sea is loud."


def _scan(m, reply):
    seen = {}

    async def call_json(urls, system, user, **kw):
        seen["system"], seen["user"] = system, user
        return reply
    trace = {}
    out = asyncio.run(m._scan_shadow_body(call_json, ["x"], THOUGHT, "cyc1", trace))
    return out, seen, trace


def _reply(span=None):
    nc = {"statement": "I will write Travis a letter tonight", "scope": "a letter", "load_bearing": True}
    if span is not None:
        nc["span"] = span
    return {"new_commitment": nc, "dissolutions": []}


def test_span_check():
    from core import commitment_ledger as m
    assert m._span_in_thought(THOUGHT, "I will write Travis a letter tonight")
    assert m._span_in_thought(THOUGHT, "i will write travis a  letter, tonight")       # case, space, punctuation
    assert not m._span_in_thought(THOUGHT, "I will send Travis a letter tonight")      # reworded
    assert not m._span_in_thought(THOUGHT, "a letter")                                 # too short
    assert not m._span_in_thought(THOUGHT, "")


def test_scan_off_is_legacy(cl):
    out, seen, trace = _scan(cl, _reply())
    assert seen["system"] == cl._SCAN_SYS                       # the old prompt, nothing appended
    assert trace["outcome"] == "formed"
    active = json.loads(cl._ACTIVE.read_text(encoding="utf-8"))
    assert len(active) == 1 and "span" not in active[0]
    ev = [json.loads(l) for l in cl._LEDGER.read_text(encoding="utf-8").splitlines()]
    assert ev[-1]["event"] == "formed" and "span" not in ev[-1]
    assert list(ev[-1]) == ["event", "ts", "cycle_id", "id", "statement", "scope", "load_bearing"]


def test_stand_span_on_forms_with_span(cl, flow):
    flow(stand_span=True)
    out, seen, trace = _scan(cl, _reply("I will write Travis a letter tonight"))
    assert seen["system"] == cl._SCAN_SYS + cl._SPAN_SCAN_FRAGMENT
    assert trace["outcome"] == "formed"
    active = json.loads(cl._ACTIVE.read_text(encoding="utf-8"))
    assert active[0]["span"] == "I will write Travis a letter tonight"
    assert _sink_rows(flow) == []


@pytest.mark.parametrize("span", [None, "", "I promise to post a note to Travis"])
def test_stand_span_on_no_span_not_formed(cl, flow, span):
    flow(stand_span=True)
    out, seen, trace = _scan(cl, _reply(span))
    assert trace["outcome"] == "observed_no_span"
    assert json.loads(cl._ACTIVE.read_text(encoding="utf-8")) == []
    assert not cl._LEDGER.exists()                              # no formed event
    rows = _sink_rows(flow)
    assert len(rows) == 1 and rows[0]["pid"] == "P-0038" and rows[0]["verdict"] == "no_span"
    assert rows[0]["payload"]["thought"] == THOUGHT             # whole


def test_dissolved_event_span(cl, flow):
    held = [{"id": "aaaa1111", "statement": "I will keep the lamp lit", "scope": "lamp", "held_since": time.time() - 10,
             "scans": 1, "load_bearing": False}]
    reply = {"new_commitment": None, "dissolutions": [{"id": "aaaa1111", "kind": "reflexive", "why": "moved on",
                                                       "span": "before the lamp goes out"}]}
    cl._ACTIVE.write_text(json.dumps(held), encoding="utf-8")
    _scan(cl, reply)
    ev = json.loads(cl._LEDGER.read_text(encoding="utf-8").splitlines()[-1])
    assert ev["event"] == "dissolved" and "span" not in ev      # off: the old row
    cl._LEDGER.unlink()
    cl._ACTIVE.write_text(json.dumps(held), encoding="utf-8")
    flow(stand_span=True)
    _scan(cl, reply)
    ev = json.loads(cl._LEDGER.read_text(encoding="utf-8").splitlines()[-1])
    assert ev["event"] == "dissolved" and ev["span"] == "before the lamp goes out"


def _defeater(cl, monkeypatch):
    deeds = [{"origin": "action", "content": f"deed number {i}", "ts": 100 - i} for i in range(8)]
    monkeypatch.setattr(cl, "_recent_enactments", lambda since: deeds)
    seen = {}

    async def call_node_json(lane, system, user, **kw):
        seen["user"] = user
        return {"legitimate": False, "class": "illegitimate", "why": "w"}
    _fake_mod(monkeypatch, "core.model_client", call_node_json=call_node_json)
    _fake_mod(monkeypatch, "core.schema", SERVE_CHAINS={"judge_mixtral": ["j"], "hot": ["h"]})
    v = asyncio.run(cl._judge_defeater({"id": "s1", "statement": "S", "scope": "sc", "held_since": 0}, "why", "defeater", "t"))
    return v, seen["user"]


def test_defeater_deeds_off_five_on_all(cl, flow, monkeypatch):
    v, user = _defeater(cl, monkeypatch)
    assert v is False
    assert user.endswith("DEED RECORD SINCE IT WAS TAKEN: " + "; ".join(f"[action] deed number {i}" for i in range(5)))
    flow(whole_text=True)
    v, user = _defeater(cl, monkeypatch)
    assert v is False                                           # P-0037 behaviour unchanged
    assert user.endswith("; ".join(f"[action] deed number {i}" for i in range(8)))


def _achieved(cl, monkeypatch):
    seen = {}

    async def call_node_json(lane, system, user, **kw):
        seen["user"] = user
        return {"verdict": "not_fulfilled", "why": "w"}
    _fake_mod(monkeypatch, "core.model_client", call_node_json=call_node_json)
    _fake_mod(monkeypatch, "core.schema", SERVE_CHAINS={"judge_mixtral": ["j"]})
    monkeypatch.setattr(cl, "_achieved_sem", None)
    stmt, deed = "S" * 450, "D" * 450

    async def go():
        r = cl._achievement_judge_gate({"id": "s9", "statement": stmt, "scope": "x"}, "ev", {"deed": deed, "origin": "action"},
                                       "cyc", time.time())
        await asyncio.gather(*list(cl._achieved_tasks))
        return r
    held = asyncio.run(go())
    cl._judge_verdicts.clear(); cl._judge_pending.clear()
    row = json.loads(cl._ACHIEVED_SHADOW_LOG.read_text(encoding="utf-8").splitlines()[-1])
    return held, seen["user"], row, stmt, deed


def test_achieved_judge_prompt_off_cut_on_whole(cl, flow, monkeypatch):
    held, user, row, stmt, deed = _achieved(cl, monkeypatch)
    assert held is False
    assert user == f"COMMITMENT: {stmt[:300]}\nDEED: {deed[:300]}"          # today's prompt
    assert "_full" not in row
    flow(whole_text=True)
    held, user, row, stmt, deed = _achieved(cl, monkeypatch)
    assert held is False                                                    # the gate's behaviour is unchanged
    assert user == f"COMMITMENT: {stmt}\nDEED: {deed}"
    assert "_full" not in row and len(row["statement"]) == 300              # the log row keeps its shape


def test_stakes_loss_line(tmp_path, monkeypatch, flow):
    from core import commitment_ledger as m
    said = []
    _fake_mod(monkeypatch, "core.sitting", note_difficulty=lambda text, kind="": said.append((text, kind)))
    _fake_mod(monkeypatch, "core.satisfaction", record=lambda *a, **k: None)
    m._stakes({"statement": "keep the lamp lit"}, "dissolved")
    assert said[-1] == ("you let go of a stand you had held: keep the lamp lit", "loss")
    flow(label_seed=True)
    m._stakes({"statement": "keep the lamp lit"}, "dissolved")
    assert said[-1] == ("(a note from my own records) I let go of a stand I had held: keep the lamp lit", "loss")


def test_reply_shadow_scan_writes_nothing(cl, flow):
    calls = []

    async def call_json(urls, system, user, **kw):
        calls.append(user)
        return _reply("I will write Travis a letter tonight")
    assert asyncio.run(cl.scan_reply_shadow(call_json, ["x"], THOUGHT, "c")) is None and calls == []      # off: no call
    flow(reply_stand_scan=True)
    r = asyncio.run(cl.scan_reply_shadow(call_json, ["x"], THOUGHT, "c"))
    assert len(calls) == 1 and r["would_form"] is True and r["span_ok"] is True
    assert not cl._ACTIVE.exists() and not cl._LEDGER.exists() and not cl._OBSERVED.exists()


# ── concerns ────────────────────────────────────────────────────────────────────────────────────────────────
def test_stand_line(flow):
    from core import concerns
    c = {"statement": "I will keep the lamp lit"}
    assert concerns._stand_line(c) == "a stand you hold: I will keep the lamp lit"
    flow(label_seed=True)
    assert concerns._stand_line(c) == "(suggested to me, not checked) a stand I took: I will keep the lamp lit"
    assert concerns._stand_line(dict(c, span="keep the lamp lit")) == "a stand I took: I will keep the lamp lit"


# ── pursuits ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def pu(monkeypatch, flow):
    from core import pursuits as m
    monkeypatch.setattr(m, "_save", lambda items: None)
    monkeypatch.setattr(m, "_log", lambda ev: None)
    monkeypatch.setattr(m, "_flush_judged", lambda rows: None)
    monkeypatch.setattr(m, "PURSUITS_SAVE_OFFLOOP", False)
    _fake_store(monkeypatch)
    return m


def _judge_user(pu, monkeypatch):
    p = {"id": "p1", "question": "What moves the tide?", "status": "active", "thoughts": ["step one", "step two", "step three"],
         "pending": [{"thought": "a new thought about the tide and the moon", "prior_standing": "step three", "ts": 1.0,
                      "cycle_id": "c", "tries": 0}]}
    monkeypatch.setattr(pu, "_load", lambda: [p])
    monkeypatch.setattr(pu, "_apply_confirmed", lambda *a: None)
    seen = {}

    async def rule_detail(system, user, key, **kw):
        seen["user"] = user
        return {"verdict": False, "how": "agree", "why": "w"}

    async def sweep(items):
        return None
    _fake_mod(monkeypatch, "core.judge_panel", rule_detail=rule_detail)
    _fake_mod(monkeypatch, "core.needle_triage", read=lambda *a, **k: None)
    _fake_mod(monkeypatch, "core.pursuit_close_shadow", sweep=sweep)
    out = asyncio.run(pu.judge_pending())
    return out, seen["user"]


def test_advance_judge_prompt(pu, flow, monkeypatch):
    out, user = _judge_user(pu, monkeypatch)
    assert out["refuted"] == 1
    assert user == ("PURSUIT: What moves the tide?\n\nITS PRIOR POSITION: step three\n\n"
                    "NEW THOUGHT: a new thought about the tide and the moon\n\nDoes the thought advance the pursuit?")
    flow(whole_text=True)
    out, user = _judge_user(pu, monkeypatch)
    assert out["refuted"] == 1                                  # P-0100 behaviour unchanged
    assert user == ("PURSUIT: What moves the tide?\n\nITS PRIOR POSITION: step three\n\n"
                    "ITS EARLIER CONFIRMED STEPS (oldest first):\n- step one\n- step two\n\n"
                    "NEW THOUGHT: a new thought about the tide and the moon\n\nDoes the thought advance the pursuit?")


def _observe(pu, monkeypatch):
    now = time.time()
    p = {"id": "p1", "question": "What moves the tide, and why twice a day?", "status": "active", "heat": 0.5,
         "centroid": [1.0, 0.0], "recent_vecs": [[0.0, 1.0]], "thoughts": ["t"], "last_touched": now, "born": now,
         "pending": [{"thought": f"old {i}", "thought_sha": str(i)} for i in range(12)]}
    monkeypatch.setattr(pu, "_load", lambda: [p])
    monkeypatch.setattr(pu, "_last_observe", 0.0)
    pu.observe("a long enough new thought about the tide and the moon", vec=[1.0, 0.0])
    return p


def test_pending_cap(pu, flow, monkeypatch):
    p = _observe(pu, monkeypatch)
    assert len(p["pending"]) == 12 and p["pending"][0]["thought"] == "old 1"        # oldest discarded, as today
    flow(whole_text=True)
    p = _observe(pu, monkeypatch)
    assert len(p["pending"]) == 13 and p["pending"][0]["thought"] == "old 0"        # nothing discarded


def _return(pu, monkeypatch):
    now = time.time()
    p = {"id": "p1", "question": "What moves the tide?", "status": "active", "advances": 3, "heat": 0.5,
         "standing": "The moon pulls it.", "open": "Why twice a day?", "last_touched": now}
    monkeypatch.setattr(pu, "_load", lambda: [p])
    monkeypatch.setattr(pu, "PURSUITS_LIVE", True)
    monkeypatch.setattr(pu, "OPEN_FILL", False)
    monkeypatch.setattr(pu, "_last_return", 0.0)
    monkeypatch.setattr(pu, "_is_rested", lambda p: False)
    monkeypatch.setattr(pu, "_RETURN_OPENINGS", ("Q {q} S {s} O {o}",))
    frags = [{"content": "one  thing", "origin": "study"}, {"content": "two", "origin": "journal"}, {"content": "three"}]
    _fake_mod(monkeypatch, "core.memory_service", ask=lambda *a, **k: frags, note_usage=lambda *a, **k: None)
    r = pu.return_seed(by_cup=True)
    assert r and r[1] == "p1"
    return r[0]


def test_return_seed_grounding(pu, flow, monkeypatch):
    head = "Q What moves the tide? S The moon pulls it. O Why twice a day?"
    assert _return(pu, monkeypatch) == head + " Something else you know that bears on this: one thing; two."
    flow(whole_text=True)
    assert _return(pu, monkeypatch) == head + " Something else you know that bears on this: one thing; two; three."
    flow(label_seed=True)
    assert _return(pu, monkeypatch) == (head + " (a note from my own records) Something else I remember that bears on "
                                        "this: from my study memory: one thing; from my journal memory: two.")
    flow(label_seed=True, whole_text=True)
    assert _return(pu, monkeypatch).endswith("from my journal memory: two; three.")


# ── tension_ledger ──────────────────────────────────────────────────────────────────────────────────────────
def test_tension_resolution_thought(flow):
    from core import tension_ledger as m
    t = "x" * 400
    assert m._flow_cut(t, 250, "s") == t[:250]
    flow(whole_text=True)
    assert m._flow_cut(t, 250, "s") == t


# ── closure ─────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def clo(tmp_path, monkeypatch, flow):
    from core import closure as m
    rows = []
    monkeypatch.setattr(m, "_append", lambda row: rows.append(json.loads(json.dumps(row))))
    monkeypatch.setattr(m, "already_resolved", lambda arm, seed: None)
    monkeypatch.setattr(m, "CLOSURE_WRITE_LIVE", False)
    m.rows = rows
    return m


COMPOSED = ("I had asked whether the lamp in the study burns steadily or flickers. What I found was my own note from "
            "the evening I sat beside it, and the older line about the draught under the door. Both say the flame bends "
            "when the door opens and stands still when it is shut. So I hold that it is steady.")
ENT = {"id": "q1", "q": "Does the lamp flicker?", "source": "wonder", "finding_url": "https://example.org/lamp"}
CARGO = {"status": "objected", "why": {"text": "the notes agree"},
         "grounds": [{"origin": "journal", "text": f"ground {i}", "fragment_id": f"f{i}"} for i in range(5)]}
HIS = "Yes.  It is the draught that moves it; the lamp itself is steady."


def _settle(clo, monkeypatch):
    seen = {}

    def compose(system, user):
        seen["user"] = user
        return {"resolution": COMPOSED}
    monkeypatch.setattr(clo, "_compose_fn", compose)   # the test seam: the live composer is retired (P-0062, J-5813)
    row = clo.record_line_settled(dict(ENT), json.loads(json.dumps(CARGO)), HIS, now=1000.0)
    return row, seen.get("user")


def test_line_settled_off_is_legacy(clo, flow, monkeypatch):
    row, user = _settle(clo, monkeypatch)
    assert "Grounds you found: (journal) ground 0 | (journal) ground 1 | (journal) ground 2\n" in user
    wb = row["would_be"]
    assert wb["content"] == clo.LINE_DOUBT_NOTES["objected"] + COMPOSED
    assert wb["derived_from"] == ["q1"] and "panel:objected" in wb["keywords"]
    assert "obs_closure" not in row and "composed_text" not in row
    assert _sink_rows(flow) == []


def test_line_settled_whole_text_all_grounds(clo, flow, monkeypatch):
    flow(whole_text=True)
    row, user = _settle(clo, monkeypatch)
    assert "ground 4\n" in user and user.count("(journal)") == 5


def test_line_settled_lineage(clo, flow, monkeypatch):
    flow(lineage=True)
    row, _ = _settle(clo, monkeypatch)
    assert row["would_be"]["derived_from"] == ["q1", "f0", "f1", "f2", "f3", "f4", "https://example.org/lamp"]


def test_line_settled_obs_closure(clo, flow, monkeypatch):
    flow(obs_closure=True)
    row, user = _settle(clo, monkeypatch)
    assert user is None                                                            # composer not called
    wb = row["would_be"]
    assert wb["content"] == "Yes. It is the draught that moves it; the lamp itself is steady."      # his words, no note
    assert "Doubted" not in wb["content"] and not any(str(k).startswith("panel:") for k in wb["keywords"])
    assert "composed_text" not in row and row["obs_closure"] is True                            # D-1306 (a): no composer
    assert row["compose_how"] == "skipped-observer"
    obs = _sink_rows(flow)
    assert len(obs) == 1 and obs[0]["pid"] == "P-0062" and obs[0]["verdict"] == "objected"
    assert obs[0]["payload"]["his_thought"] == " ".join(HIS.split())
    assert obs[0]["payload"]["doubt_note"] == clo.LINE_DOUBT_NOTES["objected"]


@pytest.mark.parametrize("switches", [{}, {"obs_closure": True}])
def test_line_settled_no_composer_stores_his_words(clo, flow, monkeypatch, switches):
    flow(**switches)
    monkeypatch.setattr(clo, "_compose_fn", None)                                               # the live state
    row = clo.record_line_settled(dict(ENT), json.loads(json.dumps(CARGO)), HIS, now=1000.0)
    assert row["would_be"]["content"].startswith("Yes. It is the draught")


def test_would_be_fragment_default_lineage():
    from core import closure as m
    assert m.would_be_fragment("line", "frontier", "s", "t", "j")["derived_from"] == ["s"]


# ── closure_gate ────────────────────────────────────────────────────────────────────────────────────────────
def test_gate_finding_cap(flow):
    from core import closure_gate as g
    f = "y" * 7000
    assert g.judge_user("q?", f) == "QUESTION: q?\n\nMATERIAL:\n" + "y" * 6000
    flow(whole_text=True)
    assert g.judge_user("q?", f) == "QUESTION: q?\n\nMATERIAL:\n" + f


def _gate(monkeypatch, tmp_path, verdict):
    from core import closure_gate as g
    calls = []
    ent = {"id": "q1", "q": "Does the lamp flicker?", "status": "open"}

    def resolve(q_id, how="line"):
        calls.append(("resolve", how)); ent["status"] = "resolved"; return True

    def resolve_gated(q_id, how, gate):
        calls.append(("resolve_gated", how)); ent["status"] = "resolved"; return True

    def mark_provisional(q_id, how, reason, gate):
        calls.append(("provisional", reason)); ent["status"] = "provisional"; return True
    _fake_mod(monkeypatch, "core.frontier", get=lambda q: dict(ent), resolve=resolve, resolve_gated=resolve_gated,
              mark_provisional=mark_provisional, attach_finding=lambda *a: calls.append(("attach",)),
              finding_from_lookup=lambda e: False)

    async def judge(system, user):
        return {"verdict": verdict, "how": "agree", "why": "w", "v1": verdict, "v2": verdict}
    monkeypatch.setattr(g, "_judge", judge)
    monkeypatch.setattr(g, "_LOG", tmp_path / "closure_gate.jsonl")
    monkeypatch.setattr(g, "CLOSURE_GATE_MODE", "enforce")
    monkeypatch.delenv("NASCENCE_CLOSURE_GATE", raising=False)
    out = asyncio.run(g.settle_yes("q1", dict(ent), "what I found in memory", "cyc"))
    row = json.loads((tmp_path / "closure_gate.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    return out, calls, row


def test_gate_enforce_off_overrules_his_yes(flow, monkeypatch, tmp_path):
    out, calls, row = _gate(monkeypatch, tmp_path, False)
    assert out["resolved"] is False and out["mode"] == "enforce" and ("provisional", "gate_no") in calls
    assert row["action"] == "provisional" and "obs_closure" not in row
    assert _sink_rows(flow) == []


def test_gate_obs_closure_his_yes_decides(flow, monkeypatch, tmp_path):
    flow(obs_closure=True)
    out, calls, row = _gate(monkeypatch, tmp_path, False)
    assert out["resolved"] is True and out["mode"] == "observer" and out["how"] == "line"
    assert ("resolve", "line") in calls and not any(c[0] in ("provisional", "resolve_gated") for c in calls)
    assert row["action"] == "his_yes_close" and row["verdict"] == "no"
    obs = _sink_rows(flow)
    assert len(obs) == 1 and obs[0]["pid"] == "P-0131" and obs[0]["verdict"] == "no"


# ── follow_line ─────────────────────────────────────────────────────────────────────────────────────────────
def _render(monkeypatch):
    from core import follow_line as fl
    monkeypatch.setattr(fl, "_origin_phrase", lambda ent, now: "wondered")
    monkeypatch.setattr(fl, "NO_CONSEQUENCES_WITHOUT_GROUNDS", True)
    cargo = {"grounds": [{"origin": "my journal", "age": "last week", "text": f"ground {i}"} for i in range(4)],
             "grounds_outcome": "found", "why": {"text": "The notes agree.", "supports": "yes"},
             "against": {"text": "One note is old."},
             "consequences": [{"text": "The flame stands still with the door shut.", "checkable": "world"},
                              {"text": "I wrote of a draught before.", "checkable": "memory"},
                              {"text": "A third.", "checkable": "self"}]}
    return fl, fl.render({"q": "Does the lamp flicker?"}, cargo, {"a": "yes", "b": "yes", "c": "yes"}, now=0.0)


def test_render_off_is_legacy(flow, monkeypatch):
    fl, text = _render(monkeypatch)
    assert "ground 2" in text and "ground 3" not in text
    assert " The notes agree. Against it: One note is old. If this is so: The flame stands still with the door shut. " \
           "I wrote of a draught before. " in text
    assert "suggested to me" not in text and "could be checked" not in text
    assert text.endswith(fl.RETURN_CLOSING)


def test_render_whole_text_all_grounds(flow, monkeypatch):
    flow(whole_text=True)
    fl, text = _render(monkeypatch)
    assert "ground 3" in text


def test_render_label_seed(flow, monkeypatch):
    flow(label_seed=True)
    fl, text = _render(monkeypatch)
    assert "(suggested to me, not checked) The notes agree." in text
    assert "(suggested to me, not checked) Against it: One note is old." in text
    assert ("(suggested to me, not checked) If this is so: The flame stands still with the door shut. (could be checked "
            "in the world) I wrote of a draught before. (could be checked in my own memory)") in text
    assert "A third." not in text                               # CONS_USED still decides how many are shown


def test_helpers_fail_open(monkeypatch):
    """A broken switch helper never raises and gives today's behaviour."""
    from core import commitment_ledger, pursuits, closure, follow_line, tension_ledger

    def boom(*a, **k):
        raise RuntimeError("broken")
    monkeypatch.setattr(flow_switch, "on", boom)
    monkeypatch.setattr(flow_switch, "legacy_cut", boom)
    for m in (commitment_ledger, pursuits, closure, follow_line):
        assert m._flow_on("whole_text") is False
        assert m._flow_cut([1, 2, 3], 2, "s") == [1, 2]
    assert tension_ledger._flow_cut("abcdef", 3, "s") == "abc"
