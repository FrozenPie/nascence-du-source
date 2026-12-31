"""Wave 0 of the factory flow build: flow_switch, observer_sink, provenance, percept_ledger and the stubs.
Every path is a tmp_path; nothing under data/ is opened, no model call is made."""
import asyncio
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import flow_switch, observer_sink, percept_ledger, provenance  # noqa: E402
from core import conversation_records, cycle_fragment, reply_commitment_scan  # noqa: E402


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "observer" / "judge_verdicts.jsonl")
    monkeypatch.setattr(percept_ledger, "_LEDGER_F", tmp_path / "percepts_by_moment.jsonl")
    flow_switch._reset_cache()
    percept_ledger._buf.clear()
    reply_commitment_scan._queue.clear()
    yield
    flow_switch._reset_cache()
    percept_ledger._buf.clear()
    reply_commitment_scan._queue.clear()


def _set(tmp_path, **switches):
    (tmp_path / "flow_switches.json").write_text(json.dumps(switches), encoding="utf-8")
    flow_switch._reset_cache()


def _rows(path):
    return [json.loads(ln) for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]


# ── flow_switch ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_off_by_default_and_no_file_created(tmp_path):
    for name in flow_switch.all_switches():
        assert flow_switch.on(name) is False
    assert flow_switch.on("") is False and flow_switch.on(None) is False
    assert not (tmp_path / "flow_switches.json").exists()


def test_file_on(tmp_path):
    _set(tmp_path, whole_text=True, lineage="on", deed_once=False)
    assert flow_switch.on("whole_text") is True
    assert flow_switch.on("lineage") is True
    assert flow_switch.on("deed_once") is False
    assert flow_switch.on("label_seed") is False


def test_env_on_and_file_off_wins(tmp_path, monkeypatch):
    monkeypatch.setenv("NASCENCE_FLOW_LABEL_SEED", "1")
    monkeypatch.setenv("NASCENCE_FLOW_LINEAGE", "TRUE")
    monkeypatch.setenv("NASCENCE_FLOW_DEED_ONCE", "yes")          # not an accepted value
    assert flow_switch.on("label_seed") is True
    assert flow_switch.on("lineage") is True
    assert flow_switch.on("deed_once") is False
    _set(tmp_path, label_seed=False)                              # an explicit off in the file overrides the env line
    assert flow_switch.on("label_seed") is False
    assert flow_switch.on("lineage") is True


def test_unreadable_file_is_all_off(tmp_path):
    (tmp_path / "flow_switches.json").write_text("{not json", encoding="utf-8")
    flow_switch._reset_cache()
    assert flow_switch.on("whole_text") is False
    (tmp_path / "flow_switches.json").write_text("[1, 2]", encoding="utf-8")
    flow_switch._reset_cache()
    assert flow_switch.on("whole_text") is False


def test_cache_refresh(tmp_path, monkeypatch):
    clock = {"t": 1000.0}
    monkeypatch.setattr(flow_switch.time, "time", lambda: clock["t"])
    assert flow_switch.on("whole_text") is False                  # caches "no file"
    (tmp_path / "flow_switches.json").write_text(json.dumps({"whole_text": True}), encoding="utf-8")
    clock["t"] += 5.0
    assert flow_switch.on("whole_text") is False                  # still inside the 10 s cache
    clock["t"] += 6.0
    assert flow_switch.on("whole_text") is True                   # re-read after 10 s


def test_legacy_cut_both_ways(tmp_path):
    text = "abcdefghij"
    items = [1, 2, 3, 4, 5]
    assert flow_switch.legacy_cut(text, 4, "t") == "abcd"
    assert flow_switch.legacy_cut(items, 2, "t") == [1, 2]
    assert flow_switch.legacy_cut(None, 4, "t") is None           # never raises
    _set(tmp_path, whole_text=True)
    assert flow_switch.legacy_cut(text, 4, "t") == text
    assert flow_switch.legacy_cut(items, 2, "t") == items


def test_all_switches_names():
    names = flow_switch.all_switches()
    for must in ("label_seed", "label_recall", "label_sleep", "percept_ledger", "deed_record", "deed_memory",
                 "seed_capture", "hold_filter", "deed_once", "deed_told", "obs_deliberation", "obs_grades",
                 "obs_lane2", "obs_closure", "obs_evidence", "obs_gist", "obs_dream", "obs_worth", "obs_tablets", "raw_thought",
                 "whole_text", "lineage", "recall_kind", "own_origins", "reply_stand_scan", "stand_span",
                 "cycle_authorship", "conv_records", "guidance_quote", "canon_whole", "letter_context", "peer_wall",
                 "shock_off", "earned_only", "own_prior", "first_person", "tension_reopen"):
        assert must in names and names[must]
    names["x"] = "y"
    assert "x" not in flow_switch.all_switches()                  # a copy


# ── scripts/flow_switch.py ───────────────────────────────────────────────────────────────────────────────────────────
def _cli():
    spec = importlib.util.spec_from_file_location("flow_switch_cli", ROOT / "scripts" / "flow_switch.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_cli_show_is_read_only(tmp_path, capsys):
    cli = _cli()
    assert cli.show(tmp_path / "flow_switches.json") == 0
    assert "absent" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_cli_flip_writes_file_and_log(tmp_path, capsys):
    cli = _cli()
    f, log = tmp_path / "flow_switches.json", tmp_path / "flow_switch_log.jsonl"
    assert cli.flip("not_a_switch", True, path=f, log_path=log) == 2
    assert not f.exists() and not log.exists()
    assert cli.flip("whole_text", True, path=f, log_path=log) == 0
    assert flow_switch.on("whole_text") is True
    assert cli.flip("not_a_switch", True, force=True, path=f, log_path=log) == 0
    assert cli.flip("whole_text", False, path=f, log_path=log) == 0
    assert flow_switch.on("whole_text") is False
    assert json.loads(f.read_text(encoding="utf-8")) == {"not_a_switch": True, "whole_text": False}
    rows = _rows(log)
    assert [(r["name"], r["value"]) for r in rows] == [("whole_text", True), ("not_a_switch", True), ("whole_text", False)]
    assert all("ts" in r for r in rows)
    assert [p.name for p in tmp_path.iterdir() if ".tmp" in p.name] == []


# ── observer_sink ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_observer_sink_appends_whole(tmp_path):
    long = "a verdict sentence. " * 400
    assert observer_sink.observe("P-0001", long, {"score": 3, "why": "żółć"}, site="here") is True
    assert observer_sink.observe("P-0002", {"ok": False}) is True
    rows = _rows(tmp_path / "observer" / "judge_verdicts.jsonl")
    assert len(rows) == 2
    assert rows[0]["verdict"] == long and rows[0]["payload"]["why"] == "żółć" and rows[0]["site"] == "here"
    assert rows[1]["pid"] == "P-0002" and rows[1]["payload"] is None


def test_observer_sink_never_raises(tmp_path, monkeypatch):
    blocker = tmp_path / "blocker"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setattr(observer_sink, "_SINK_F", blocker / "sub" / "v.jsonl")   # parent is a file: cannot be created
    assert observer_sink.observe("P", object()) is False


# ── provenance ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_provenance_off_is_identical(tmp_path):
    text = "The tide table says the water turns at four."
    for sc in provenance.SOURCE_CLASSES + ("something_else",):
        assert provenance.tag("seed", text, sc, author="Mara", confidence=0.4) is text
    assert not (tmp_path / "observer").exists()                   # off: nothing reaches the sink either


def test_provenance_on_labels(tmp_path):
    _set(tmp_path, label_seed=True)
    text = "The tide turns at four."
    assert provenance.tag("seed", text, "du_own", confidence=0.9) == text
    assert provenance.tag("seed", text, "earned_world_percept") == text
    assert provenance.tag("seed", text, "model_authored") == "(suggested to me, not checked) " + text
    assert provenance.tag("seed", text, "peer_text", author="Mara") == "(Mara told me; may be wrong) " + text
    assert provenance.tag("seed", text, "human_text", author="Travis") == "(Travis said this to me) " + text
    assert provenance.tag("seed", text, "system_generated") == "(a note from my own records) " + text
    assert provenance.tag("seed", text, "peer_text") == "(someone told me; may be wrong) " + text
    assert provenance.tag("seed", "", "model_authored") == ""
    assert provenance.tag("seed", text, "no_such_class") == text
    assert provenance.tag("recall", text, "model_authored") == text          # label_recall is still off


def test_provenance_confidence_in_plain_words(tmp_path):
    _set(tmp_path, label_seed=True)
    out = provenance.tag("seed", "It rained.", "model_authored", confidence=0.85)
    assert out == "(suggested to me, not checked; fairly sure) It rained."
    out = provenance.tag("seed", "It rained.", "model_authored", confidence=0.35)
    assert out == "(suggested to me, not checked; unsure) It rained."
    assert "very unsure" in provenance.tag("seed", "It rained.", "peer_text", author="Mara", confidence=0.1)
    assert "somewhat sure" in provenance.tag("seed", "It rained.", "model_authored", confidence="medium")
    for c in (0.0, 0.2, 0.5, 0.7, 1.0, "0.6"):
        label = provenance.tag("seed", "X", "model_authored", confidence=c)[:-1]
        assert not any(ch.isdigit() for ch in label)              # never a number
        assert "certain" not in label
    assert provenance.confidence_words(None) == "" and provenance.confidence_words("nonsense") == ""


def test_provenance_judge_classes_go_to_the_sink(tmp_path):
    _set(tmp_path, label_seed=True)
    assert provenance.tag("seed", "Grade: 4 of 5, weak middle.", "judge_verdict", author="grader") == ""
    assert provenance.tag("seed", "The key is under the third stone.", "hidden_world_truth") == ""
    rows = _rows(tmp_path / "observer" / "judge_verdicts.jsonl")
    assert [r["verdict"] for r in rows] == ["judge_verdict", "hidden_world_truth"]
    assert rows[0]["payload"]["text"] == "Grade: 4 of 5, weak middle." and rows[0]["pid"] == "provenance.seed"
    assert rows[1]["payload"]["text"] == "The key is under the third stone."


# ── percept_ledger ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_percept_ledger_noop_when_off(tmp_path):
    assert percept_ledger.note("sound", "A gull calls.") is None
    assert percept_ledger.drain() == []
    assert percept_ledger.flush("m1", "f1") == 0
    assert len(percept_ledger._buf) == 0
    assert list(tmp_path.iterdir()) == []


def test_percept_ledger_flush_when_on(tmp_path):
    _set(tmp_path, percept_ledger=True)
    text = "The kettle ticks as it cools. " * 50
    percept_ledger.note("sound", text, place="kitchen", engine="soundscape")
    percept_ledger.note("touch", "The page is rough.", earned=True, asked=True, place="study", engine="hands")
    assert percept_ledger.flush("m-7", "frag-9") == 2
    rows = _rows(tmp_path / "percepts_by_moment.jsonl")
    assert [r["family"] for r in rows] == ["sound", "touch"]
    assert rows[0]["text"] == text and rows[0]["mid"] == "m-7" and rows[0]["fid"] == "frag-9"
    assert rows[0]["asked"] is False and rows[1]["asked"] is True and rows[1]["place"] == "study"
    assert percept_ledger.flush("m-8") == 0                       # buffer was cleared
    assert len(_rows(tmp_path / "percepts_by_moment.jsonl")) == 2


def test_percept_ledger_drain_then_flush_rows_and_bound(tmp_path):
    _set(tmp_path, percept_ledger=True)
    for i in range(percept_ledger.MAX_BUFFER + 20):
        percept_ledger.note("sight", f"line {i}")
    rows = percept_ledger.drain()
    assert len(rows) == percept_ledger.MAX_BUFFER and rows[-1]["text"] == f"line {percept_ledger.MAX_BUFFER + 19}"
    assert percept_ledger.drain() == []
    assert percept_ledger.flush("m-1", None, rows=rows[:3]) == 3
    assert len(_rows(tmp_path / "percepts_by_moment.jsonl")) == 3


# ── stubs ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_idle_thought_stubs_are_noops(tmp_path):
    from nodes.idle_thought.after_thought_bind import after_thought_bind
    from nodes.idle_thought.after_thought_lesson_record import after_thought_lesson_record
    from nodes.idle_thought.attempt_letter_context import attempt_letter_context
    from nodes.idle_thought.seed_part_gate import seed_part_gate

    parts = ["one", "two"]
    assert seed_part_gate(parts) is parts and parts == ["one", "two"]
    assert seed_part_gate(parts, {"mid_train": True}) is parts
    assert asyncio.run(after_thought_bind("a thought", "fid-1")) is None
    assert asyncio.run(after_thought_bind("a thought", "fid-1", "mid-1", None, None, {"x": 1})) is None
    assert attempt_letter_context("peer", "Mara") == "" and attempt_letter_context("founder") == ""
    assert after_thought_lesson_record("essay", {"grade": 4}) is None
    assert list(tmp_path.iterdir()) == []


def test_seed_part_deep_memory_is_the_legacy_line():
    from core.letters import clip_at_sentence
    from core.scholar import labelled                                   # J-5818: the answer carries its label
    from nodes.idle_thought.seed_part_deep_memory import seed_part_deep_memory

    answer = "Moss holds water against the bark. " * 40
    legacy = ("WHAT YOU ALREADY KNOW ABOUT THIS (rising from your own deep memory — knowledge "
              "that is genuinely yours, the innate layer beneath your reading; think WITH it, "
              "about the question itself, building on what you know. You know it innately and "
              f"imperfectly, so hold it as belief, not certainty): {labelled(clip_at_sentence(answer, 500))}")
    assert seed_part_deep_memory(answer) == legacy
    assert seed_part_deep_memory("Short.", {"q": "why"}).endswith(f"certainty): {labelled('Short.')}")


def test_core_stubs(tmp_path):
    assert cycle_fragment.build({"any": "state"}) is None and cycle_fragment.build(None) is None
    assert conversation_records.render({"any": "state"}) is None and conversation_records.render(None) is None
    assert reply_commitment_scan.enqueue("I will look at the tide table tomorrow.", "c1") is None
    assert reply_commitment_scan.drain() == []                    # switch off: nothing queued
    _set(tmp_path, reply_stand_scan=True)
    reply_commitment_scan.enqueue("I will look at the tide table tomorrow.", "c1")
    reply_commitment_scan.enqueue("", "c2")
    rows = reply_commitment_scan.drain()
    assert [(r["reply"], r["cycle_id"]) for r in rows] == [("I will look at the tide table tomorrow.", "c1")]
    assert reply_commitment_scan.drain() == []
