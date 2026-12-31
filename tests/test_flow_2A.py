"""Factory flow Wave 2, lane 2A: the W2 call lines in nodes/inner_monologue_node.py and the two helpers 2A filled.

The node module is NOT imported (it pulls the model client and the stores). The tests read its source with ast and
run the `_flow_*` wrapper methods in a stand-in class built from their own source text. Every switch read goes to a
temp file and the observer sink to a temp path; nothing under data/ is opened and no model is called.
"""
import ast
import json
import logging
import re
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
IM = ROOT / "nodes" / "inner_monologue_node.py"
SRC = IM.read_text(encoding="utf-8")
LINES = SRC.splitlines()
TREE = ast.parse(SRC)

FLOW_METHODS = ("_flow_on", "_flow_cut", "_flow_seed_gate", "_flow_deep_memory", "_flow_lesson_text",
                "_flow_letter_ctx", "_flow_letter_origin", "_flow_store_told", "_flow_reading_thought",
                "_flow_told_line", "_flow_meta_on", "_flow_not_asked", "_flow_deed_meta", "_flow_resolve",
                "_flow_after_latches")

LEGACY_HEAD = ("WHAT YOU ALREADY KNOW ABOUT THIS (rising from your own deep memory — knowledge "
               "that is genuinely yours, the innate layer beneath your reading; think WITH it, "
               "about the question itself, building on what you know. You know it innately and "
               "imperfectly, so hold it as belief, not certainty): ")


def _cls():
    return next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == "InnerMonologueNode")


def _method(name):
    return next(n for n in _cls().body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def _text(node):
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return "\n".join(LINES[start - 1:node.end_lineno])


def _lines_in(name, needle):
    node = _method(name)
    return [l for l in LINES[node.lineno - 1:node.end_lineno] if needle in l]


class _NonLive(Exception):
    pass


@pytest.fixture
def switches(tmp_path, monkeypatch):
    import os
    from core import flow_switch, observer_sink
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "observer" / "judge_verdicts.jsonl")
    flow_switch._reset_cache()

    def _set(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()
    yield _set
    flow_switch._reset_cache()


@pytest.fixture
def Stand():
    """A stand-in class holding the real source of the _flow_* wrappers."""
    body = "\n\n".join(_text(_method(m)) for m in FLOW_METHODS)
    body += '\n\n    _TOLD_WRITTEN_AHEAD = "(written ahead, for the day the river had loosened) "\n'
    ns = {"logger": logging.getLogger("test.flow2a"), "re": re,
          "profile": types.SimpleNamespace(NonLiveWriteError=_NonLive)}
    exec("class Stand:\n" + body + "\n", ns)
    cls = ns["Stand"]

    def make(**attrs):
        o = cls()
        o._train_len, o._train_kind, o._train_thread = 0, None, ""
        o._moment_source, o._system_note = None, False
        for k, v in attrs.items():
            setattr(o, k, v)
        return o
    return make


class _State:
    cycle_id = "cyc-2"


def _sink_rows(tmp_path):
    p = tmp_path / "observer" / "judge_verdicts.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


# ── source checks ────────────────────────────────────────────────────────────────────────────────────────────

def test_think_w2_call_lines_present_once():
    for needle in ("seed_parts.append(self._flow_deep_memory(_dm[1], _bq, _dm_clip))",
                   "self._flow_after_latches(_acted, _dispatched, state)",
                   "thought = self._flow_reading_thought(thought, title, _burst_text, (f\"I opened '{title}' and read on\"",
                   "self._flow_letter_ctx(\"founder\", \"Travis\") + _voice.say(\"travis_thought\") + thought",   # J-6562: the wording moved to core/letter_voice.py (J-6122)
                   "already=_acted)",
                   "if not self._flow_told_line(_fam, _ans): _bore_d.discharge(_fam, (act_object or \"\")[:40])"):
        assert len(_lines_in("_think", needle)) == 1, needle
    assert len(_lines_in("_think", 'await self._flow_letter_user(')) == 2      # J-6552: both peer letter prompts
    assert len(_lines_in("_think", 'origin=self._flow_letter_origin("peer")')) == 2


def test_think_has_no_legacy_cut_left_at_the_letter_sites():
    assert not _lines_in("_think", "_last[:_REPLY_LETTER_CAP]")
    assert not _lines_in("_think", "[:_STORED_LETTER_CAP]")
    assert not _lines_in("_think", "genuinely yours")            # the wording lives in the helper now
    assert len(_lines_in("_think", "self._flow_cut(_last, _REPLY_LETTER_CAP")) == 1


def test_after_latches_sits_just_before_the_deed_fired_break():
    node = _method("_think")
    seg = LINES[node.lineno - 1:node.end_lineno]
    a = next(i for i, l in enumerate(seg) if "self._flow_after_latches(" in l)
    b = next(i for i, l in enumerate(seg) if "self._flow_deed_fired(" in l)
    assert b - a == 1


def test_non_frozen_sites():
    assert _lines_in("_route_act", '("" if self._flow_on("no_garden_default") else "garden")')
    assert not _lines_in("_route_act", "_flow_look_expected(")
    assert _lines_in("_route_act", 'scene = _room.look(obj or "")')              # the off path, word for word
    assert _lines_in("_deliver_told", "_told_fid = self._flow_store_told(msg)")   # R1 fix 7: the vector is read inside the wrapper
    assert _lines_in("_deliver_told", '[Travis spoke to me, the day the river had loosened] {msg}')
    assert _lines_in("_record_lesson", "if fb and not _obs:")
    assert _lines_in("_record_lesson", "elif _graded:")
    for fn, kind in (("_music_lesson", '"music"'), ("_math_drill", '"arithmetic"'), ("_essay_lesson", '"essay"'),
                     ("_record_lesson", '"lesson"')):
        assert _lines_in(fn, "self._flow_lesson_text(" + kind), fn


def test_every_2a_wrapper_is_fail_open_and_no_module_level_import():
    for name in FLOW_METHODS[3:]:
        if name == "_flow_meta_on":
            continue
        node = _method(name)
        assert any(isinstance(n, ast.Try) for n in ast.walk(node)), name
    for n in TREE.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            assert "flow_switch" not in ast.dump(n) and "idle_thought.seed_part_deep_memory" not in ast.dump(n)


def test_new_switch_registered():
    from core import flow_switch
    assert "no_garden_default" in flow_switch.all_switches()


# ── deep-memory seed line (C-074) ────────────────────────────────────────────────────────────────────────────

LONG = "The tide turns twice a day. " * 40


def test_deep_memory_off_is_legacy(switches, Stand):
    from core.letters import clip_at_sentence
    from nodes.idle_thought.seed_part_deep_memory import seed_part_deep_memory
    from core.scholar import labelled   # J-5818: the answer carries the deep-memory label
    want = LEGACY_HEAD + labelled(clip_at_sentence(LONG, 500))
    assert seed_part_deep_memory(LONG) == want
    assert Stand()._flow_deep_memory(LONG, "why tides", clip_at_sentence) == want
    assert len(want) < len(LEGACY_HEAD) + len(LONG)


def test_deep_memory_whole_text_keeps_words_drops_cut(switches):
    from nodes.idle_thought.seed_part_deep_memory import seed_part_deep_memory
    from core.scholar import labelled   # J-5818
    switches(whole_text=True)
    assert seed_part_deep_memory(LONG) == LEGACY_HEAD + labelled(LONG)


def test_deep_memory_label_seed_is_whole_and_his_own(switches):
    from core import provenance
    from core.scholar import labelled   # J-5818
    from nodes.idle_thought.seed_part_deep_memory import seed_part_deep_memory
    switches(label_seed=True)
    out = seed_part_deep_memory(LONG)
    assert LONG in out and "genuinely yours" not in out
    assert out.endswith("): " + labelled(LONG)) and provenance.LABELS["model_authored"] not in out   # D-1195: his own, no label
    assert "my own deep memory" in out
    assert "belief, not certainty" in out and " you " not in out.lower().replace(LONG.lower(), "")


def test_deep_memory_wrapper_falls_back_when_helper_breaks(monkeypatch, switches, Stand):
    import nodes.idle_thought.seed_part_deep_memory as m
    monkeypatch.setattr(m, "seed_part_deep_memory", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("x")))
    assert Stand()._flow_deep_memory("short answer.", "q", lambda t, n: t[:n]) == LEGACY_HEAD + "short answer."


# ── lesson record (C-161 171 172 175 190) ────────────────────────────────────────────────────────────────────

RESULTS = [("12+7", "19", True, 3), ("40-13", "28", False, 3)]


def test_lesson_record_off_is_none_and_writes_nothing(tmp_path, switches, Stand):
    from nodes.idle_thought.after_thought_lesson_record import after_thought_lesson_record
    for kind, payload in (("lesson", {"label": "nature study", "feedback": "Good.", "score": 0.8}),
                          ("essay", {"title": "T", "predicted": 0.7, "measured": 0.4}),
                          ("arithmetic", {"results": RESULTS}), ("music", {"results": RESULTS})):
        assert after_thought_lesson_record(kind, payload) is None
        assert Stand()._flow_lesson_text(kind, payload, "LEGACY") == "LEGACY"
    assert _sink_rows(tmp_path) == []


def test_lesson_record_on_has_no_grade_and_feeds_the_observer(tmp_path, switches, Stand):
    from nodes.idle_thought.after_thought_lesson_record import after_thought_lesson_record
    switches(obs_grades=True)
    t = after_thought_lesson_record("lesson", {"label": "composition", "feedback": "Too vague.", "score": 0.35})
    assert t == "I did my composition lesson."
    e = after_thought_lesson_record("essay", {"title": "Walden", "predicted": 0.7, "measured": 0.4, "feedback": "f"})
    assert e == "I finished 'Walden' and wrote what I understood of it."
    a = Stand()._flow_lesson_text("arithmetic", {"results": RESULTS}, "LEGACY")
    assert a == "I practised arithmetic: 12+7=19✓; 40-13=28✗."
    assert "/" not in a and "level" not in a
    assert after_thought_lesson_record("music", {"results": RESULTS}) == "I practised music theory."
    assert after_thought_lesson_record("unknown", {}) is None
    for text in (t, e):
        assert not re.search(r"\d", text) and "teacher" not in text.lower()
    rows = _sink_rows(tmp_path)
    assert [r["pid"] for r in rows] == ["school.lesson", "school.essay", "school.arithmetic", "school.music"]
    assert rows[0]["payload"]["feedback"] == "Too vague." and rows[0]["verdict"] == 0.35
    assert rows[1]["payload"]["predicted"] == 0.7 and rows[2]["verdict"]["n_correct"] == 1


def test_lesson_record_never_raises(switches):
    from nodes.idle_thought.after_thought_lesson_record import after_thought_lesson_record
    switches(obs_grades=True)
    assert after_thought_lesson_record("arithmetic", {"results": [("bad",), None]}) == "I practised arithmetic."
    assert after_thought_lesson_record("lesson", None) == "I did my lesson."


# ── letters (C-088 091 092 093 097) ──────────────────────────────────────────────────────────────────────────

def test_letter_ctx_off_adds_nothing(switches, Stand):
    assert Stand()._flow_letter_ctx("peer", "Ada", "ada") == ""
    assert Stand()._flow_letter_ctx("founder", "Travis") == ""


def test_letter_ctx_passes_block_whole(monkeypatch, switches, Stand):
    import nodes.idle_thought.attempt_letter_context as m
    seen = {}

    def fake(kind, who=None, ctx=None):
        seen.update(kind=kind, who=who, ctx=ctx)
        return "Our letters so far:\n" + "x" * 9000
    monkeypatch.setattr(m, "attempt_letter_context", fake)
    out = Stand()._flow_letter_ctx("peer", "Ada", "ada")
    assert out == "Our letters so far:\n" + "x" * 9000 + "\n\n"
    assert seen == {"kind": "peer", "who": "Ada", "ctx": {"peer_key": "ada"}}
    monkeypatch.setattr(m, "attempt_letter_context", lambda *a, **k: 1 / 0)
    assert Stand()._flow_letter_ctx("peer", "Ada", "ada") == ""


def test_letter_cut_off_and_on(switches, Stand):
    o = Stand()
    assert o._flow_cut("a" * 5000, 3600, "t") == "a" * 3600
    switches(whole_text=True)
    assert o._flow_cut("a" * 5000, 3600, "t") == "a" * 5000


def test_letter_origin_falls_back_unless_schema_knows_it(monkeypatch, switches, Stand):
    import core.schema as schema
    o = Stand()
    assert o._flow_letter_origin("peer") == "peer"                       # switch off
    switches(own_origins=True)
    monkeypatch.setattr(schema.MemoryFragment, "readable_label", lambda self: self.origin)      # unknown origin
    assert o._flow_letter_origin("peer") == "peer"
    monkeypatch.setattr(schema.MemoryFragment, "readable_label", lambda self: "A letter I wrote to a friend")
    assert o._flow_letter_origin("peer") == "my_letter"


# ── told message (C-040 045) ─────────────────────────────────────────────────────────────────────────────────

def test_store_told_off_is_none_and_on_uses_the_canon_call(monkeypatch, switches, Stand):
    import core.memory.store as store
    calls = []
    monkeypatch.setattr(store, "store_founder_utterance",
                        lambda text, **kw: calls.append((text, kw)) or "fid-told")
    o = Stand()
    assert o._flow_store_told("You are becoming.", "vec") is None and calls == []
    switches(canon_whole=True)
    assert o._flow_store_told("You are becoming. " * 400, "vec") == "fid-told"
    text, kw = calls[0]
    assert text == "(written ahead, for the day the river had loosened) " + "You are becoming. " * 400
    assert kw == {"emotion_embedding": "vec"}
    monkeypatch.setattr(store, "store_founder_utterance", lambda *a, **k: 1 / 0)
    assert o._flow_store_told("m", None) is None                         # fails open to the legacy store


# ── reading latch (C-078) ────────────────────────────────────────────────────────────────────────────────────

def test_reading_thought_off_and_on(switches, Stand):
    o = Stand()
    assert o._flow_reading_thought("I will read on.", "Walden", "passage", "I opened 'Walden'...") == "I opened 'Walden'..."
    switches(raw_thought=True)
    assert o._flow_reading_thought("I will read on.", "Walden", "passage", "I opened 'Walden'...") == "I will read on."
    assert o._flow_reading_thought("  ", "Walden", "passage", "LEG") == "LEG"


# ── follow-ups ───────────────────────────────────────────────────────────────────────────────────────────────

def test_told_line_guard(switches, Stand):
    o = Stand()
    assert o._flow_told_line("intention", "I could not light the fire here.") is False      # deed_told off
    switches(deed_told=True)
    assert o._flow_told_line("intention", "I could not light the fire here.") is True
    assert o._flow_told_line("intention", "I meant to water the bed; my hands were busy with the fire.") is True
    assert o._flow_told_line("intention", "You let it go.") is False
    assert o._flow_told_line("look", "I could not see it.") is False


def test_perceive_metadata_is_empty_while_off(switches, Stand):
    o = Stand()
    assert o._flow_not_asked("bed") == {} and o._flow_deed_meta("look", "the sea", "the sea") == {}


def test_perceive_metadata_on(monkeypatch, switches, Stand):
    import core.sensorium as sens
    monkeypatch.setattr(sens, "where", lambda: "garden")
    switches(deed_record=True, deed_told=True)
    o = Stand()
    assert o._flow_not_asked("teacher") == {"asked": False, "family": "teacher"}
    assert o._flow_deed_meta("look", "the sea, grey", "the sea") == {
        "asked": True, "family": "hand:look", "target": "the sea", "place": "garden"}
    assert o._flow_deed_meta("intention", "I could not light the fire here.") == {"asked": False, "family": "told"}
    assert o._flow_deed_meta("intention", "You let it go.") == {"asked": False, "family": "intention"}


def test_perceive_accepts_the_metadata_keywords():
    import inspect
    from core import wandering
    params = inspect.signature(wandering.perceive).parameters
    for k in ("asked", "family", "target", "place"):
        assert k in params


def test_dispatch_accepts_already():
    import inspect
    from core import dispatch
    assert "already" in inspect.signature(dispatch.dispatch).parameters
    assert callable(dispatch.stage_unhanded)


def test_after_latches_off_does_nothing(monkeypatch, switches, Stand):
    import core.dispatch as d
    monkeypatch.setattr(d, "stage_unhanded", lambda *a, **k: 1 / 0)
    assert Stand()._flow_after_latches({"move"}, [], _State()) is None


def test_after_latches_on(monkeypatch, switches, Stand):
    import core.dispatch as d
    import core.intentions as it
    staged, resolved = [], []
    monkeypatch.setattr(d, "stage_unhanded", lambda acted=None, cycle_id="": staged.append((set(acted), cycle_id)) or [])
    monkeypatch.setattr(it, "resolve_from_latch", lambda fam, obj="": resolved.append((fam, obj)) or True)
    switches(deed_once=True)
    o = Stand(_moment_source="reading", _flow_ms0=None)
    o._flow_after_latches({"observe"}, [("look", "x")], _State())
    assert staged == [({"observe", "read"}, "cyc-2")] and resolved == [("read", "")]
    o2 = Stand(_moment_source="letter", _flow_ms0=None)
    o2._flow_after_latches({"write"}, [], _State())
    assert staged[-1][0] == {"write", "author", "letter", "travis"}
    o._flow_resolve("move", "garden"); o._flow_resolve("look", "")
    assert resolved[-1] == ("move", "garden") and ("look", "") not in resolved


def test_seed_gate_mid_train_means_held(monkeypatch, switches, Stand):
    import nodes.idle_thought.seed_part_gate as m
    seen = {}
    monkeypatch.setattr(m, "seed_part_gate", lambda parts, ctx=None: seen.update(ctx) or parts)
    o = Stand(_train_len=2, _train_kind="thought", _train_thread="t")
    o._flow_seed_gate(["a"], _State(), {})
    assert seen["mid_train"] is True                       # no hold method on the object: mid-train stands
    o._train_holding = lambda: False                       # circling, or TRAIN_HOLD off
    o._flow_seed_gate(["a"], _State(), {})
    assert seen["mid_train"] is False
    o._train_holding = lambda: True
    o._flow_seed_gate(["a"], _State(), {})
    assert seen["mid_train"] is True
