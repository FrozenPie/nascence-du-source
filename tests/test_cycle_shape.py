"""core/cycle_shape.py: both stored shapes of a conversation turn, and the readers that ask it."""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import cycle_fragment as cf
from core import cycle_shape as cs

FAREWELL = "渡, I am stopping you for a while. I will be here when you wake."
OLD = "Q: What is the tide doing?\nA: It is going out.\nTensions: a | b\nScene: the shore\nPerception: asks about tide"
OLD_FAREWELL = f"Q: {FAREWELL}\nA: Until then."


def authored(said="What is the tide doing?", reply="It is going out.", who="Travis said this to me", inner=False,
             tail=True):
    first = cf.LINE_INNER.format(text=said) if inner else cf.LINE_OTHER.format(label=who, text=said)
    lines = [first, cf.LINE_REPLY.format(text=reply) if reply else cf.LINE_NO_REPLY]
    if tail:
        lines.append(cf.LINE_TENSIONS.format(text="a | b | c"))
        lines.append(cf.LINE_REFLECTION.format(text="I wonder about the moon."))
    return "\n".join(lines)


# ---- the helper ---------------------------------------------------------------------------------------------

def test_old_shape():
    assert cs.is_cycle_text(OLD) and not cs.is_authored(OLD)
    assert cs.split_cycle(OLD) == ("What is the tide doing?", "It is going out.")
    assert cs.parts(OLD).tail.startswith("Tensions: a | b")


def test_authored_shape_all_speakers():
    for kw in ({}, {"who": "someone said this to me"}, {"who": "Darwin said this to me"}, {"inner": True}):
        t = authored(**kw)
        assert cs.is_cycle_text(t) and cs.is_authored(t), kw
        assert cs.split_cycle(t) == ("What is the tide doing?", "It is going out."), kw
    p = cs.parts(authored())
    assert p.shape == "authored" and p.speaker == "Travis said this to me"
    assert p.tail.startswith("Tensions I held in this: a | b | c") and "I wonder about the moon." in p.tail


def test_authored_no_reply_and_multiline():
    t = authored(said="line one\nline two", reply="")
    assert cs.split_cycle(t) == ("line one\nline two", "")
    assert cs.parts(t).tail.startswith("Tensions I held in this")
    t2 = authored(reply="first\nsecond", tail=False)
    assert cs.split_cycle(t2) == ("What is the tide doing?", "first\nsecond")


def test_built_by_cycle_fragment(monkeypatch):
    class V: final = "It is going out."
    class S:
        raw_input = "What is the tide doing?"; input_type = "human"; founder_canon = True; voice = V()
        recall = None; episodic_scene = None; reflection = None; perception = None; emotion = None
        memory_fragments = []; cycle_id = "c1"
    monkeypatch.setattr(cf, "_on", lambda: True)
    built = cf.build(S())
    assert cs.split_cycle(built["text"]) == ("What is the tide doing?", "It is going out.")
    S.input_type = "internal"
    assert cs.split_cycle(cf.build(S())["text"]) == ("What is the tide doing?", "It is going out.")


def test_not_a_cycle():
    for t in ("", None, "[Travis said to me] hello there", "A note about tides.",
              "Travis said this to me: hello",                      # a first line alone is not a cycle row
              "I thought: Travis said this to me: x\nI answered: y"):
        assert not cs.is_cycle_text(t), t
        assert cs.split_cycle(t) is None
    assert cs.authored_parts("Travis said this to me: hello", partial=True).question == "hello"


def test_like_patterns_select_both_shapes():
    clause, pats = cs.like_clause("content")
    assert "Q: %" in pats and clause.count("LIKE ?") == len(pats)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE m (content TEXT)")
    rows = [OLD, authored(), authored(who="someone said this to me"), authored(inner=True),
            "[Travis said to me] hello", "a study note that says Travis said this to me: nothing"]
    conn.executemany("INSERT INTO m VALUES (?)", [(r,) for r in rows])
    got = [r[0] for r in conn.execute(f"SELECT content FROM m WHERE {clause}", pats)]
    assert got == rows[:4]


# ---- the readers --------------------------------------------------------------------------------------------

def test_farewell_echo_reader():
    from core import farewell_echo as fe
    assert fe.fragment_answers_farewell(OLD_FAREWELL)
    assert fe.fragment_answers_farewell(authored(said=FAREWELL, reply="Until then."))
    assert not fe.fragment_answers_farewell(OLD)
    assert not fe.fragment_answers_farewell(authored())
    assert not fe.fragment_answers_farewell(FAREWELL)


def test_store_q_line_reader():
    from core.memory import store
    assert store._q_line(OLD) == "What is the tide doing?"
    assert store._q_line(authored()) == "What is the tide doing?"
    assert store._q_line(authored(inner=True)) == "What is the tide doing?"
    assert store._q_line("A note about tides.") is None
    assert store._q_line(" Q: leading space is not the old shape") is None      # unchanged strictness


def test_follow_line_reader():
    from core import follow_line as fl
    assert fl._is_conversation_record(OLD)
    assert fl._is_conversation_record("[Travis said to me] hello")
    assert fl._is_conversation_record(authored())
    assert fl._is_conversation_record(authored(inner=True, reply=""))
    assert not fl._is_conversation_record("A note about tides.")


def test_guidance_answer_half_reader():
    from core import guidance_behavior_judge as g
    assert g.answer_half("Q: be kind A: I will try") == "I will try"
    assert g.answer_half("just a thought") == "just a thought"
    out = g.answer_half(authored(said="be kind to the cat"))
    assert out.startswith("It is going out.") and "be kind to the cat" not in out
    assert "Travis said" not in out and "I wonder about the moon." in out
    assert g.answer_half(authored(said="be kind", reply="", tail=False)) == ""


def test_gist_segmenter_reader():
    from core import gist_claims_verifier as gv
    old = gv.segment_sources(["Q: what is it A: a tide Tensions: a"])
    assert [s["tag"] for s in old] == ["QUESTION", "ANSWER", "DU_NOTE"]
    new = gv.segment_sources([authored()])
    assert [s["tag"] for s in new] == ["QUESTION", "ANSWER", "DU_NOTE"]
    assert new[0]["text"] == "What is the tide doing?" and new[1]["text"] == "It is going out."
    assert gv.segment_sources(["A note about tides."])[0]["tag"] == "STUDY_NOTE"


def test_evidence_recall_own_reply_reader():
    from core import evidence_recall as er
    assert er._OWN_REPLY_RE.match(OLD)
    assert er._cycle_shape.authored_parts(authored()) is not None
    assert er._cycle_shape.authored_parts("[Travis said to me] hello") is None


def test_letter_context_reader(monkeypatch):
    from nodes.idle_thought import attempt_letter_context as lc
    from core.memory.store import FOUNDER_UTTERANCE_PREFIX as pre

    def run(cycle_row):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE memory_fragments (content TEXT, origin TEXT, timestamp REAL)")
        conn.execute("INSERT INTO memory_fragments VALUES (?, 'lived', 1000.0)", (pre + "What is the tide doing?",))
        conn.execute("INSERT INTO memory_fragments VALUES (?, 'lived', 1001.0)", (cycle_row,))
        conn.commit()
        monkeypatch.setattr(lc, "_connect_store", lambda: conn)
        return lc._last_travis_exchange()

    assert run(OLD)[:2] == ("What is the tide doing?", "It is going out.")
    assert run(authored())[:2] == ("What is the tide doing?", "It is going out.")
    assert run("A note about tides.")[:2] == ("What is the tide doing?", "")
