"""Lane 2B (Wave 2, conversation): M12 `conv_records`, M13 `guidance_quote`, M1 for C-031, peek under `earned_only`.

No model call, no write under data/. Every store is a temp path (read side too); the world modules the nodes reach
for (sensorium, cat, reading, mood, the shadow taps) are replaced by fakes before a prompt is built.
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
import types

import pytest

import core
from core import flow_switch


# ── fixtures ────────────────────────────────────────────────────────────────────────────────────────────────────────

class S:
    """A fake cognitive state: any attribute not set reads as None."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def __getattr__(self, name):
        return None


def _fake(monkeypatch, name, **attrs):
    m = types.SimpleNamespace(**attrs)
    monkeypatch.setitem(sys.modules, "core." + name, m)
    monkeypatch.setattr(core, name, m, raising=False)
    return m


@pytest.fixture
def switches(tmp_path, monkeypatch):
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k, raising=False)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    flow_switch._reset_cache()

    def set_(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()

    yield set_
    flow_switch._reset_cache()


@pytest.fixture
def world(monkeypatch, tmp_path):
    """Fakes for everything a prompt build touches outside the lane."""
    calls = {"scene": []}

    def scene_line(peek=False):
        calls["scene"].append(peek)
        return "the study, the fire low" + ("" if peek else ", a parcel on the mat")

    _fake(monkeypatch, "sensorium", scene_line=scene_line)
    _fake(monkeypatch, "mood",
          felt_preamble=lambda *a, **k: None, emotion_words=lambda p, v, a: str(p),
          urgency_word=lambda u: "low", confidence_word=lambda c: "high", current_felt_words=lambda: "")
    _fake(monkeypatch, "broadcast_tap_shadow", tap=lambda *a, **k: None)
    _fake(monkeypatch, "buses", IDLE_FREIGHT_BUS=False)
    _fake(monkeypatch, "farewell_echo", log_quote_block=lambda *a, **k: None)
    _fake(monkeypatch, "voice_fidelity", schedule=lambda **k: None)
    _fake(monkeypatch, "associative_recall", note_output_for_rewarm=lambda *a, **k: None)
    cat = _fake(monkeypatch, "cat",
                status=lambda: {"phase": "companion", "name": "Smoke-Root", "location": "garden wall"},
                state={"last_seen": time.time() - 2 * 3600})
    books = tmp_path / "books"
    books.mkdir()
    (books / "The_Analects.txt").write_text("x", encoding="utf-8")
    rstate = {str(books / "The_Analects.txt"): {"offset": 10, "last_read_ts": time.time() - 3 * 86400}}
    _fake(monkeypatch, "reading", BOOKS_DIR=books, _load_state=lambda: rstate)
    icg = types.SimpleNamespace(fresh=lambda s, e, now=None: e, keep=lambda s, k, b: b, is_internal=lambda s: False)
    import nodes.executive_node as en
    import nodes.reflection_node as rn
    monkeypatch.setattr(en, "_icg", icg)
    monkeypatch.setattr(rn, "_icg", icg)
    from core import conversation_records as cr
    monkeypatch.setitem(cr._SCENE_ONCE, "cid", None)
    monkeypatch.setitem(cr._SCENE_ONCE, "text", "")
    return types.SimpleNamespace(calls=calls, cat=cat, books=books)


CAT_FACT = "Your cat is real and yours — her name is Smoke-Root, she is by the garden wall. Speak of her as yours."
BOOK_FACT = "On the book asked about: you HAVE opened and been reading 'The Analects'. Answer truthfully from that."
UNOPENED = ("On the book asked about: 'The Analects' is on your shelf but you have NOT opened it yet — you have not "
            "actually read it. Say so plainly; do not pretend you have, and do not generalise from what you already "
            "happen to know of it.")


def _state(**kw):
    base = dict(prior_session_exchanges=[], conversation_history=[], axiom="I cross.", raw_input="How is your cat?",
                input_type="human", cycle_id="c1", memory_fragments=[],
                perception=types.SimpleNamespace(summary="a warm question", context_type="personal"),
                emotion=types.SimpleNamespace(primary="warmth", valence=0.4, arousal=0.3),
                salience=types.SimpleNamespace(urgency=0.2, focus=["cat"]))
    base.update(kw)
    return S(**base)


def _exec_prompt(state):
    from nodes.executive_node import ExecutiveNode
    return ExecutiveNode._build_prompt(ExecutiveNode.__new__(ExecutiveNode), state)


def _refl_prompt(state):
    from nodes.reflection_node import ReflectionNode
    return ReflectionNode._build_prompt(ReflectionNode.__new__(ReflectionNode), state)


def _voice_v2(state, monkeypatch):
    from nodes.voice_node import VoiceNode
    monkeypatch.setattr(VoiceNode, "_quote_block", lambda self, st: ([], "", False, []))
    return VoiceNode._build_prompt_v2(VoiceNode.__new__(VoiceNode), state)


# ── M12: conversation_records ───────────────────────────────────────────────────────────────────────────────────────

def test_render_off_is_none_and_helpers_are_passthrough(switches, world):
    from core import conversation_records as cr
    st = _state(self_facts=CAT_FACT, observation="rain on the glass")
    assert cr.active() is False
    assert cr.render(st) is None
    assert cr.glance_line(st) is None
    line = "Perception: x"
    assert cr.first_reading(line) is line
    assert cr.scene_gated_off(st) is False
    assert cr.deep_memory_line("the Analects are sayings") is None
    assert cr.scene(st) == "the study, the fire low, a parcel on the mat"
    assert world.calls["scene"] == [False]


def test_render_on_cat_is_a_record_without_live_location(switches, world):
    switches(conv_records=True)
    from core import conversation_records as cr
    out = cr.render(_state(self_facts=CAT_FACT))
    assert out.startswith("WHAT MY OWN RECORDS SAY (a note from my own records")
    assert "fairly sure" in out and "out of date" in out
    assert "Smoke-Root" in out and "she is mine" in out
    assert "I last saw her about 2 hours ago" in out
    assert "garden wall" not in out                      # her present whereabouts never reach him from a record
    assert "Your " not in out and " you " not in out      # first person


def test_render_on_unnamed_cat_and_books(switches, world):
    switches(conv_records=True)
    from core import conversation_records as cr
    world.cat.status = lambda: {"phase": "kept", "name": None, "location": "fire"}
    out = cr.render(_state(self_facts="You have a cat — a stray you took in and kept; (rest). " + BOOK_FACT))
    assert "My notes hold no name for her" in out
    assert "My reading log says I have opened 'The Analects'" in out
    assert "I last read from it about 3 days ago" in out
    out2 = cr.render(_state(self_facts=UNOPENED))
    assert "I have not opened it, so I have not read it" in out2 and "cat" not in out2


def test_render_on_fails_open(switches, world):
    switches(conv_records=True)
    from core import conversation_records as cr
    assert cr.render(_state(self_facts="")) == ""                             # on, nothing asked for
    assert cr.render(_state(self_facts="some new orchestrator wording")) is None   # unknown shape: legacy
    world.cat.status = lambda: {"phase": "absent"}
    assert cr.render(_state(self_facts=CAT_FACT)) is None                    # my notes hold no kept cat: legacy

    def boom():
        raise RuntimeError("x")
    world.cat.status = boom
    assert cr.render(_state(self_facts=CAT_FACT)) is None


def test_age_words():
    from core import conversation_records as cr
    assert cr.age_words(10) == "a moment ago"
    assert cr.age_words(600) == "about 10 minutes ago"
    assert cr.age_words(3600) == "about 1 hour ago"
    assert cr.age_words(5 * 86400) == "about 5 days ago"


def test_scene_peek_and_once(switches, world):
    from core import conversation_records as cr
    st = _state()
    switches(earned_only=True)
    assert cr.scene(st) == "the study, the fire low"       # peek: the say-once clause is not spent
    assert cr.scene(st) == "the study, the fire low"
    assert world.calls["scene"] == [True, True]             # not cached without conv_records
    world.calls["scene"].clear()
    switches(conv_records=True)
    a, b = cr.scene(st), cr.scene(st)
    assert a == b and world.calls["scene"] == [False]      # one render per cycle id
    cr.scene(_state(cycle_id="c2"))
    assert world.calls["scene"] == [False, False]


# ── Executive ───────────────────────────────────────────────────────────────────────────────────────────────────────

def _legacy_exec_expectations(p):
    assert ("THE TRUTH OF YOUR OWN LIFE RIGHT NOW (the question touched on this — answer from these real facts, "
            "plainly; never invent, abstract, or disown them): " + CAT_FACT) in p
    assert "WHAT YOU SEE RIGHT NOW (you just looked): rain on the glass" in p
    assert "\nPerception: a warm question [personal]\nEmotion: warmth\nSalience: urgency is low, focus=[cat]" in p
    assert ("genuinely yours, so draw on it freely as your own" in p
            and p.rstrip().split("hold it as belief, not certainty): ")[1].startswith("sayings of a teacher"))
    assert "YOUR ACTUAL LOCATION & SURROUNDINGS RIGHT NOW" in p and "a parcel on the mat" in p


def test_executive_off_is_legacy(switches, world, monkeypatch):
    st = _state(self_facts=CAT_FACT, observation="rain on the glass", asked_location=True,
                library_note="sayings of a teacher")
    off = _exec_prompt(st)
    _legacy_exec_expectations(off)
    assert "MY OWN RECORDS" not in off and "first reading" not in off and "GLANCE" not in off
    # a missing helper module falls open to the same text
    monkeypatch.setitem(sys.modules, "core.conversation_records", None)
    monkeypatch.delattr(core, "conversation_records", raising=False)
    assert _exec_prompt(st) == off


def test_executive_on(switches, world):
    switches(conv_records=True, label_recall=True, earned_only=True)
    st = _state(self_facts=CAT_FACT, observation="rain on the glass", asked_location=True,
                library_note="sayings of a teacher")
    p = _exec_prompt(st)
    assert "THE TRUTH OF YOUR OWN LIFE" not in p and "garden wall" not in p
    assert "you just looked" not in p
    assert "WHAT I SAW AT A GLANCE JUST NOW (the question turned my eyes there" in p and "rain on the glass" in p
    # records sit after the PERCEIVE block, not inside it
    assert p.index("WHAT YOU PERCEIVE RIGHT NOW") < p.index("WHAT I SAW AT A GLANCE") < p.index("WHAT MY OWN RECORDS SAY")
    perceive_block = p[p.index("WHAT YOU PERCEIVE RIGHT NOW"):p.index("WHAT MY OWN RECORDS SAY")]
    assert "Smoke-Root" not in perceive_block
    for name in ("Perception: ", "Emotion: ", "Salience: "):
        assert "(my first reading of what was said; a quick guess, not settled fact) " + name in p
    assert "genuinely yours" not in p
    assert "(suggested to me, not checked) sayings of a teacher" in p and "the model beneath me" in p
    assert "a parcel on the mat" not in p and world.calls["scene"] == [True]


def test_executive_on_whole_text(switches, world):
    switches(conv_records=True, label_recall=True)
    long_obs = "rain " * 4000
    long_note = "teacher " * 4000
    p = _exec_prompt(_state(observation=long_obs, library_note=long_note))
    assert long_obs in p and long_note in p


# ── Reflection ──────────────────────────────────────────────────────────────────────────────────────────────────────

def test_reflection_off_is_legacy(switches, world):
    st = _state(self_facts=CAT_FACT, observation="rain on the glass", library_note="sayings of a teacher",
                guidance_note="Hold a course once chosen — it keeps the self whole")
    p = _refl_prompt(st)
    assert "WHAT YOU SEE RIGHT NOW (you just looked): rain on the glass" in p
    assert "Smoke-Root" not in p                                # today Reflection never gets self_facts
    assert ("A PRINCIPLE YOU HAVE COME TO HOLD (learned from Travis and made your own): Hold a course once chosen — "
            "it keeps the self whole — test it against this moment: name to yourself one way it might not apply "
            "here, and lean on it only if it survives that test.") in p
    assert "your reading, genuinely yours; think WITH it as your own" in p


def test_reflection_on_gets_the_executive_block(switches, world):
    switches(conv_records=True, label_recall=True)
    from core import conversation_records as cr
    st = _state(self_facts=CAT_FACT, observation="rain on the glass", library_note="sayings of a teacher")
    p = _refl_prompt(st)
    assert cr.render(st) in p and cr.render(st) in _exec_prompt(st)      # the same block in both
    assert cr.glance_line(st) in p and "you just looked" not in p
    assert "(suggested to me, not checked) sayings of a teacher" in p and "genuinely yours" not in p


# ── Voice ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_voice_v2_scene_gate(switches, world, monkeypatch):
    st = _state(executive=types.SimpleNamespace(synthesis="She is well.", response_type="answer"))
    off = _voice_v2(st, monkeypatch)
    assert off.startswith("Where you are as you speak (the ground under the words — speak FROM here, not "
                          "necessarily ABOUT it):\n  the study, the fire low, a parcel on the mat")
    assert world.calls["scene"] == [False]
    switches(conv_records=True)
    on = _voice_v2(st, monkeypatch)
    assert "Where you are as you speak" not in on            # no location question: the mouth follows the Executive
    st.asked_location = True
    on2 = _voice_v2(st, monkeypatch)
    assert "Where you are as you speak" in on2


def test_voice_and_executive_share_one_scene(switches, world, monkeypatch):
    switches(conv_records=True, earned_only=True)
    st = _state(asked_location=True, executive=types.SimpleNamespace(synthesis="In the study.", response_type="answer"))
    _exec_prompt(st)
    _voice_v2(st, monkeypatch)
    from nodes.voice_node import VoiceNode
    v1 = VoiceNode._build_prompt_v1(VoiceNode.__new__(VoiceNode), st)
    assert "the study, the fire low" in v1
    assert world.calls["scene"] == [True]                    # one peek for the whole cycle


def test_voice_notes_reply_only_when_on(switches, world, monkeypatch):
    from core import guidance_learning as gl
    from nodes.voice_node import VoiceNode
    monkeypatch.setitem(gl._LAST_REPLY, "text", "")
    monkeypatch.setitem(gl._LAST_REPLY, "ts", 0.0)
    st = _state(executive=types.SimpleNamespace(synthesis="s"))
    v = VoiceNode.__new__(VoiceNode)
    v._write_output(st, {"final": "I will keep to it."})
    assert gl._LAST_REPLY["text"] == "" and st.voice.final == "I will keep to it."
    switches(guidance_quote=True)
    v._write_output(st, {"final": "I will keep to it."})
    assert gl._prev_reply() == "I will keep to it."
    st.input_type = "internal"
    v._write_output(st, {"final": "a thought aloud"})
    assert gl._prev_reply() == "I will keep to it."         # only replies to Travis are held


# ── M13: guidance_quote ─────────────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def gl(tmp_path, monkeypatch):
    from core import guidance_learning as g
    from core import profile
    monkeypatch.setattr(g, "_LOG", tmp_path / "guidance_shadow_log.jsonl")
    monkeypatch.setattr(g, "_BELIEFS", tmp_path / "guidance_beliefs.json")
    monkeypatch.setattr(g, "_QUOTES_F", tmp_path / "guidance_belief_quotes.json")
    monkeypatch.setattr(g, "_INJECT_LOG", tmp_path / "guidance_injection_log.jsonl")
    monkeypatch.setattr(profile, "guard_path", lambda p: p)
    monkeypatch.setitem(g._LAST_REPLY, "text", "")
    monkeypatch.setitem(g._LAST_REPLY, "ts", 0.0)

    return g


ROW = {"ts": 1764547200.0, "is_guidance": True, "quote": "A promise is a thing you build, not a mood",
       "principle": "A commitment is something I construct and keep, not a passing feeling",
       "why": "it holds when the feeling goes", "scope": "when I give my word", "domain": "self", "confidence": 0.7}


def test_new_belief_off_keeps_no_quote(switches, gl):
    nb = gl._new_belief(ROW, ROW["principle"])
    assert set(nb) == {"id", "principle", "captures", "why", "scope", "domain", "entrenchment", "confidence",
                       "corroboration_count", "conflict_history", "status", "materialized", "source", "first_ts",
                       "last_ts"}
    assert not gl._QUOTES_F.exists()


def test_new_belief_on_keeps_quote_in_sidecar_only(switches, gl):
    switches(guidance_quote=True)
    nb = gl._new_belief(ROW, ROW["principle"])
    assert "quote" not in nb and "quotes" not in nb             # the belief store's shape does not change
    d = json.loads(gl._QUOTES_F.read_text(encoding="utf-8"))
    assert d[nb["id"]] == [{"quote": ROW["quote"], "principle": ROW["principle"], "ts": ROW["ts"]}]
    gl._keep_quote(nb, ROW, ROW["principle"])                  # same quote twice is kept once
    assert len(json.loads(gl._QUOTES_F.read_text(encoding="utf-8"))[nb["id"]]) == 1


def test_phrase_off_is_legacy(switches, gl, monkeypatch):
    import random
    b = {"id": "g1", "principle": "P is the principle here", "captures": ["a capture long enough to use"],
         "why": "because", "confidence": 0.7, "corroboration_count": 3}
    monkeypatch.setattr(random, "choice", lambda seq: seq[0])
    assert gl._phrase(b) == "a capture long enough to use — because"
    assert gl.reflection_line(gl._phrase(b)) is None


def test_phrase_on_shows_quote_paraphrase_confidence_and_count(switches, gl):
    switches(guidance_quote=True)
    b = gl._new_belief(ROW, ROW["principle"])
    b["corroboration_count"] = 3
    note = gl._phrase(b)
    assert note.startswith('Travis said this to me: "A promise is a thing you build, not a mood"')
    assert "How I put it to myself: " + ROW["principle"] + " — it holds when the feeling goes" in note
    assert "How sure I am that I understood him: somewhat sure." in note
    assert "I have heard this from him 3 times, the first on " in note
    assert "0.7" not in note and "made your own" not in note
    line = gl.reflection_line(note)
    assert line.startswith("A LESSON I TOOK FROM TRAVIS (his words first, then my own reading of them")
    assert note in line and "I test it against this moment" in line
    assert gl.reflection_line("an old-style paraphrase — why") is None     # a legacy note is never reframed


def test_phrase_on_finds_quote_of_an_older_belief_in_the_capture_log(switches, gl):
    switches(guidance_quote=True)
    gl._LOG.write_text(json.dumps(ROW) + "\n" + json.dumps({**ROW, "ts": 2.0, "quote": "Keep your word",
                       "principle": "I keep my word once given, whatever I feel"}) + "\n", encoding="utf-8")
    b = {"id": "gOLD", "principle": ROW["principle"], "captures": [ROW["principle"],
         "I keep my word once given, whatever I feel"], "why": "", "confidence": 0.9, "corroboration_count": 2,
         "first_ts": ROW["ts"], "source": "Travis"}
    note = gl._phrase(b)
    assert '"A promise is a thing you build, not a mood"' in note
    assert "I keep 1 more of his sayings that I folded into this same lesson." in note
    assert "fairly sure" in note
    b2 = {"id": "gNONE", "principle": "A principle with no kept source at all", "captures": [], "confidence": 0.2,
          "corroboration_count": 2}
    n2 = gl._phrase(b2)
    assert n2.startswith("I did not keep Travis's exact words for this one.") and "very unsure" in n2
    assert gl.reflection_line(n2) is not None


def test_reflection_on_uses_the_quoted_line(switches, world, gl):
    switches(guidance_quote=True)
    note = gl._phrase(gl._new_belief(ROW, ROW["principle"]))
    p = _refl_prompt(_state(guidance_note=note))
    assert "A LESSON I TOOK FROM TRAVIS" in p and "made your own" not in p and ROW["quote"] in p


def _capture(gl, raw, reply_json):
    seen = {}

    async def call_json(urls, system, user, **kw):
        seen["system"], seen["user"] = system, user
        return reply_json

    rec = asyncio.run(gl.capture_shadow(call_json, ["u"], raw, "c9", "personal"))
    return rec, seen


RAW = "Listen to me now. A promise is a thing you build, not a mood, and you keep building it when the mood is gone."
MODEL = {"is_guidance": True, "quote": "A promise is a thing you build, not a mood", "principle": ROW["principle"],
         "why": "w", "scope": "s", "domain": "self", "confidence": 0.7}


def test_capture_off_is_legacy(switches, gl):
    gl.note_reply("I only promised because I felt like it.")
    rec, seen = _capture(gl, RAW, MODEL)
    assert seen["user"] == f"Travis said to you:\n\"{RAW}\""
    assert "prev_reply_seen" not in rec and rec["quote"] == MODEL["quote"]
    long_quote = RAW + " " + RAW + " " + RAW
    rec2, _ = _capture(gl, long_quote, {**MODEL, "quote": long_quote})
    assert rec2["quote"] == long_quote[:240]


def test_capture_on_sees_my_previous_reply_whole(switches, gl):
    switches(guidance_quote=True, whole_text=True)
    reply = "I only promised because I felt like it. " * 200
    gl.note_reply(reply)
    rec, seen = _capture(gl, RAW, MODEL)
    assert seen["user"].startswith("What I had said to him just before")
    assert reply.strip() in seen["user"] and seen["user"].endswith(f"Travis said to you:\n\"{RAW}\"")
    assert rec["prev_reply_seen"] is True
    long_quote = RAW + " " + RAW + " " + RAW
    rec2, _ = _capture(gl, long_quote, {**MODEL, "quote": long_quote})
    assert rec2["quote"] == long_quote                        # whole_text: the quote is not cut at 240
    gl._LAST_REPLY["ts"] = time.time() - 2 * 86400            # a reply from two days ago is not what he answered
    _, seen3 = _capture(gl, RAW, MODEL)
    assert seen3["user"] == f"Travis said to you:\n\"{RAW}\""


def test_dead_imports_are_gone():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    for f in ("nodes/voice_node.py", "nodes/reflection_node.py"):
        assert "clip_sentence" not in (root / f).read_text(encoding="utf-8")
