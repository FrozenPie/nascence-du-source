"""Factory flow lane 2G (peers and writing): M15 letter_context / peer_wall / shock_off, M17 own_prior,
M18 first_person, M7 whole_text (C-100, C-091), M9 own_origins (C-090, C-089 store half), M1 label_recall on
inbound friend letters.

Every store is a temp path, on the read side too. No model call (fake callables), no network (random_summary is
faked; the real maybe_shock fetch is never reached). Each mechanism is tested off (legacy output) and on.
"""
from __future__ import annotations

import asyncio
import json
import sqlite3
import time
from pathlib import Path

import pytest

from core import flow_switch


# ---- fixtures ------------------------------------------------------------------------------------------

@pytest.fixture
def switches(tmp_path, monkeypatch):
    """set(**names) writes the temp switch file; everything is off until then."""
    import os
    for k in list(os.environ):
        if k.startswith(flow_switch.ENV_PREFIX):
            monkeypatch.delenv(k)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    flow_switch._reset_cache()

    def set_(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()
    yield set_
    flow_switch._reset_cache()


@pytest.fixture
def db(tmp_path, monkeypatch):
    """A temp memory_fragments table behind core.memory.store._connect, and a recorder for store_fragment."""
    from core.memory import store
    p = tmp_path / "mem.db"

    def connect():
        c = sqlite3.connect(str(p))
        c.row_factory = sqlite3.Row
        return c
    with connect() as c:
        c.execute("CREATE TABLE memory_fragments (fragment_id TEXT, content TEXT, origin TEXT, timestamp REAL, "
                  "source_id TEXT, embedding BLOB)")
    stored = []

    def fake_store(**kw):
        stored.append(kw)
        return "fid-%d" % len(stored)
    monkeypatch.setattr(store, "_connect", connect)
    monkeypatch.setattr(store, "store_fragment", fake_store)
    from core import mood
    monkeypatch.setattr(mood, "current_valence", lambda: 0.0)
    monkeypatch.setattr(mood, "current_felt", lambda: "calm")
    monkeypatch.setattr(mood, "current_vec", lambda: None, raising=False)

    def add(content, origin="lived", ts=None, source_id=None):
        with connect() as c:
            c.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,?,NULL)",
                      ("f%d" % int(time.time() * 1e6), content, origin, ts or time.time(), source_id))
    return type("DB", (), {"add": staticmethod(add), "stored": stored, "connect": staticmethod(connect)})


@pytest.fixture
def thread(tmp_path, monkeypatch):
    """A temp correspondence dir; write(persona, rows) lays a thread down."""
    from core import peers
    monkeypatch.setattr(peers, "_CORR_DIR", tmp_path / "Correspondence")

    def write(persona, rows):
        p = peers._thread_path(persona)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    return write


LONG = ("The barnacles came on the Tuesday post. " * 150).strip()      # about 6,000 characters


def _rows():
    return [{"from": "darwin", "text": "Dear friend, first letter. " + LONG, "ts": 100.0},
            {"from": "du", "text": "Dear Darwin, my reply about the shore.", "ts": 200.0},
            {"from": "darwin", "text": "Dear friend, second letter about worms.", "ts": 300.0}]


# ---- M15 letter_context ----------------------------------------------------------------------------------

def test_letter_context_off_is_empty(switches, thread):
    from nodes.idle_thought.attempt_letter_context import attempt_letter_context
    thread("darwin", _rows())
    assert attempt_letter_context("peer", "darwin") == ""
    assert attempt_letter_context("founder") == ""
    assert attempt_letter_context("peer", "darwin", {"omit_last": True}) == ""


def test_letter_context_peer_whole_thread(switches, thread):
    from core import peers
    from nodes.idle_thought.attempt_letter_context import attempt_letter_context
    thread("darwin", _rows())
    switches(letter_context=True)
    name = peers.PERSONAS["darwin"]["name"]
    out = attempt_letter_context("peer", "darwin")
    assert LONG in out                                             # whole, never cut
    assert out.index("first letter") < out.index("my reply about the shore") < out.index("second letter")
    assert out.count(f"{name} wrote to me:") == 2 and out.count(f"I wrote to {name}:") == 1
    assert attempt_letter_context("peer", name) == out             # the name works as well as the key
    short = attempt_letter_context("peer", "darwin", {"omit_last": True})
    assert "second letter" not in short and "first letter" in short
    assert attempt_letter_context("peer", "nobody at all") == ""
    assert attempt_letter_context("other", "darwin") == ""


def test_letter_context_peer_labelled_under_label_recall(switches, thread):
    from nodes.idle_thought.attempt_letter_context import attempt_letter_context
    thread("darwin", _rows())
    switches(letter_context=True, label_recall=True)
    out = attempt_letter_context("peer", "darwin")
    assert out.count("told me, through a model that was not recorded; may be wrong") == 2                 # their two letters, not mine
    assert "\"Dear Darwin, my reply about the shore.\"" in out


def test_letter_context_fails_open(switches, thread, monkeypatch):
    from core import peers
    from nodes.idle_thought.attempt_letter_context import attempt_letter_context
    switches(letter_context=True)
    monkeypatch.setattr(peers, "_read_thread", lambda k: (_ for _ in ()).throw(RuntimeError("boom")))
    assert attempt_letter_context("peer", "darwin") == ""


def test_letter_context_founder(switches, db, tmp_path, monkeypatch):
    from core import letter_store, letters
    from nodes.idle_thought import attempt_letter_context as mod
    monkeypatch.setattr(letters, "LETTERS", tmp_path / "letters")
    monkeypatch.setattr(letters, "_STATE", tmp_path / "letters_state.json")
    monkeypatch.setattr(letter_store, "_TRAVIS_VIEWS", tmp_path / "views.jsonl")
    monkeypatch.setattr(mod, "_connect_store", db.connect)
    (tmp_path / "letters").mkdir()
    (tmp_path / "letters" / "Letter_20261101_0900.md").write_text("# To Travis\n\nOLD BODY " + LONG, encoding="utf-8")
    (tmp_path / "letters" / "Letter_20261120_0900.md").write_text("# To Travis\n\nWAITING BODY " + LONG, encoding="utf-8")
    (tmp_path / "letters" / "Letter_20261128_0900.md").write_text("# To Travis\n\nNEWEST BODY", encoding="utf-8")
    (tmp_path / "letters_state.json").write_text(
        json.dumps({"delivered": ["Letter_20261101_0900.md", "Letter_20261128_0900.md"]}), encoding="utf-8")
    now = time.time()
    said = "How is the garden coming along? " + ("Tell me about the beans. " * 100)     # longer than the 1400 store cap
    db.add("[Travis said to me] " + said[:1400], ts=now - 50)
    db.add("Q: " + said + "\nA: The beans are up.\nThey climb the poles.\nPerception: a question\nEmotion: calm",
           ts=now - 40)
    db.add("Q: an older thing\nA: an older answer", ts=now - 9000)

    assert mod.attempt_letter_context("founder") == ""             # off
    switches(letter_context=True)
    out = mod.attempt_letter_context("founder")
    assert "Travis said to me:" in out and said.strip() in out     # his message whole, from the cycle row
    assert "I answered:\n\"The beans are up.\nThey climb the poles.\"" in out
    assert "Perception:" not in out and "an older answer" not in out
    assert "I have written Travis three letters before this one" in out
    assert "one still waiting for the next time he speaks" in out
    assert "WAITING BODY " + LONG in out                           # the letter not yet handed over, whole
    assert "NEWEST BODY" in out and "OLD BODY" not in out


# ---- M15 peer_wall ---------------------------------------------------------------------------------------

def _stand_world(tmp_path, monkeypatch):
    from core import peers, reading
    (tmp_path / "core").mkdir(exist_ok=True)
    (tmp_path / "data").mkdir(exist_ok=True)
    (tmp_path / "data" / "commitment_active.json").write_text(
        json.dumps([{"load_bearing": True, "statement": "I will finish the tide table"}]), encoding="utf-8")
    monkeypatch.setattr(peers, "__file__", str(tmp_path / "core" / "peers.py"))
    monkeypatch.setattr(reading, "current_book", lambda: Path("On_the_Shore.txt"))
    return peers


def test_peer_wall_hides_the_held_stand(switches, tmp_path, monkeypatch):
    peers = _stand_world(tmp_path, monkeypatch)
    off = peers._du_world_context()
    assert "I will finish the tide table" in off and "ask after it with curiosity" in off
    switches(peer_wall=True)
    on = peers._du_world_context()
    assert "tide table" not in on and "stand" not in on
    assert on == "He lives alone in a cottage, with a garden and a shore close by, and reads very widely. " \
                 "Just now he has been reading 'On the Shore'."
    assert off.startswith(on)                                      # the wall only removes; nothing else moves


def test_peer_wall_writes_no_steadying_memory(switches, db, monkeypatch):
    from core import affections, peers
    monkeypatch.setattr(affections, "earned_loves", lambda: ["the tide", "the beans", "Keats", "a fourth"])
    peers._self_affirmation_buffer("before", peer_label="Darwin", peer_key="darwin")
    assert len(db.stored) == 1
    assert db.stored[0]["content"] == ("(steadying, before a letter from Darwin) What I keep coming back to, on my "
                                       "own: the tide, the beans, Keats.")
    switches(peer_wall=True)
    peers._self_affirmation_buffer("before", peer_label="Darwin", peer_key="darwin")
    peers._self_affirmation_buffer("after")
    assert len(db.stored) == 1                                     # nothing more written


# ---- M1 label_recall on the stored inbound letter ---------------------------------------------------------

def test_remember_inbound_off_is_legacy_and_on_is_labelled(switches, db, thread):
    from core import peers
    name = peers.PERSONAS["darwin"]["name"]
    thread("darwin", _rows())
    assert peers.remember_inbound("darwin") is True
    assert db.stored[0]["content"] == f"(a letter from {name}) Dear friend, second letter about worms."
    assert db.stored[0]["origin"] == "peer"
    switches(label_recall=True)
    assert peers.remember_inbound("darwin") is True
    c = db.stored[1]["content"]
    assert c.startswith(f"(a letter from {name}) (")               # the head memory_edges reads stays first
    assert f"{name} told me, through a model that was not recorded; may be wrong" in c and c.endswith("Dear friend, second letter about worms.")


# ---- M7 whole_text ---------------------------------------------------------------------------------------

def test_quote_thought_off_cuts_as_before_on_is_whole(switches):
    from core import peers
    t = ("One plain sentence about the tide. " * 40).strip()        # 1,399 characters
    off = peers.quote_thought(t)
    assert len(off) <= 600 and off.endswith(".") and t.startswith(off) and off != t
    assert peers.quote_thought("short thought") == "short thought"
    switches(whole_text=True)
    assert peers.quote_thought(t) == t
    assert peers.quote_thought("short thought") == "short thought"


def test_thread_context_off_window_and_cap_on_whole(switches, thread):
    from core import peers
    rows = [{"from": "darwin", "text": "letter one. " + LONG, "ts": 1.0},
            {"from": "darwin", "text": "letter two. " + LONG, "ts": 2.0},
            {"from": "du", "text": "my reply.", "ts": 3.0},
            {"from": "darwin", "text": "letter three.", "ts": 4.0},
            {"from": "darwin", "text": "letter four.", "ts": 5.0},
            {"from": "darwin", "text": "letter five. " + LONG, "ts": 6.0}]
    thread("darwin", rows)
    off = peers._thread_context("darwin")
    assert "letter one" not in off and "letter two" not in off and "letter five" in off     # last 4 rows only
    off_nr = peers._thread_context("darwin", no_reply=True)
    assert "letter four" not in off_nr and "letter three" not in off_nr and "my reply." in off_nr   # earlier own letters dropped
    assert "letter five. " + LONG in off_nr and "[...]" not in off_nr     # the last one is whole (J-5647)
    user_off = peers._build_user(off_nr, "", "", no_reply=True)
    assert peers._NO_REPLY_THREAD_LABEL in user_off

    switches(whole_text=True)
    on = peers._thread_context("darwin", no_reply=True)
    assert on == peers._thread_context("darwin")
    for k in ("one", "two", "three", "four", "five"):
        assert f"letter {k}." in on
    assert on.count(LONG) == 3 and "[...]" not in on and "my reply." in on
    user_on = peers._build_user(on, "", "", no_reply=True)
    assert peers._NO_REPLY_THREAD_LABEL not in user_on             # "shortened" would be untrue of a whole thread
    assert "Your correspondence so far (oldest first, most recent last):" in user_on
    assert peers._NO_REPLY_LINE in user_on                         # repetition is handled by the plain line


# ---- M9 own_origins in core/letters.py ---------------------------------------------------------------------

def _letters_world(tmp_path, monkeypatch):
    from core import letter_store, letters, locomotion
    monkeypatch.setattr(letters, "LETTERS", tmp_path / "letters")
    monkeypatch.setattr(letters, "_STATE", tmp_path / "letters_state.json")
    monkeypatch.setattr(letters, "_last_letter", 0.0)
    monkeypatch.setattr(locomotion, "goto", lambda *a, **k: None)
    monkeypatch.setattr(letter_store, "sync_travis", lambda *a, **k: {"enabled": False})
    return letters


def test_letter_fragment_head(switches, db, tmp_path, monkeypatch):
    letters = _letters_world(tmp_path, monkeypatch)
    assert letters.write_letter("Travis, the beans are up.") is not None
    assert db.stored[0]["content"] == "[A letter I wrote to Travis, unsent] Travis, the beans are up."
    monkeypatch.setattr(letters, "_last_letter", 0.0)
    switches(own_origins=True)
    assert letters.write_letter("Travis, the tide table is done.") is not None
    assert db.stored[1]["content"] == "[A letter I wrote to Travis] Travis, the tide table is done."
    assert db.stored[1]["origin"] == "letter"


def test_shown_and_said_are_separate_states(switches, tmp_path, monkeypatch):
    letters = _letters_world(tmp_path, monkeypatch)
    letters.mark_delivered(["Letter_a.md"])
    letters.mark_said(["Letter_a.md"])                             # off: does nothing
    assert json.loads((tmp_path / "letters_state.json").read_text(encoding="utf-8")) == {"delivered": ["Letter_a.md"]}
    assert letters.shown_state() == {"shown": {}, "said": {}}
    switches(own_origins=True)
    letters.mark_delivered(["Letter_b.md"])
    st = json.loads((tmp_path / "letters_state.json").read_text(encoding="utf-8"))
    assert st["delivered"] == ["Letter_a.md", "Letter_b.md"]       # the legacy list is unchanged in meaning
    assert list(st["shown"]) == ["Letter_b.md"] and "said" not in st
    letters.mark_said(["Letter_b.md"])
    assert list(letters.shown_state()["said"]) == ["Letter_b.md"]


# ---- M15 shock_off ---------------------------------------------------------------------------------------

def test_shock_off(switches, tmp_path, monkeypatch):
    from core import web_research as wr
    calls = []
    monkeypatch.setattr(wr, "_SHOCK_STATE", tmp_path / "shock.json")
    monkeypatch.setattr(wr, "random_summary", lambda: calls.append("fetch") or ("A Page", "Its extract."))
    monkeypatch.setattr(wr, "store_finding", lambda *a, **k: calls.append("store"))
    assert wr.maybe_shock() == ("A Page", "Its extract.")          # off: as today (the fetch here is the fake)
    assert calls == ["fetch", "store"]
    (tmp_path / "shock.json").unlink()
    switches(shock_off=True)
    assert wr.maybe_shock() is None
    assert calls == ["fetch", "store"] and not (tmp_path / "shock.json").exists()


# ---- M17 / M18 peer model ---------------------------------------------------------------------------------

def _peer_model_world(tmp_path, monkeypatch):
    from core import peer_model
    monkeypatch.setattr(peer_model, "_PEER_MODEL_PATH", tmp_path / "peer_models.json")
    monkeypatch.setattr(peer_model, "_log_quality", lambda row: None)
    seen = []

    async def fake_call(base_urls, sys_p, user_p, **kw):
        seen.append((sys_p, user_p))
        return {"reflection": "Darwin keeps worms in pots.", "topics": ["worms"]}
    return peer_model, fake_call, seen


def test_peer_model_off_is_legacy(switches, db, thread, tmp_path, monkeypatch):
    pm, call, seen = _peer_model_world(tmp_path, monkeypatch)
    thread("darwin", _rows())
    out = asyncio.run(pm.update_after_exchange(call, ["u"], "darwin", "Darwin", "Dear friend, second letter about worms.",
                                               "My reply."))
    assert out == "Darwin keeps worms in pots."
    assert seen[0][1] == "Darwin's letter:\n\"Dear friend, second letter about worms.\"\n\nMy reply:\n\"My reply.\""
    assert db.stored[0]["content"] == "(what you've come to understand of Darwin) Darwin keeps worms in pots."


def test_peer_model_own_prior_and_first_person(switches, db, thread, tmp_path, monkeypatch):
    pm, call, seen = _peer_model_world(tmp_path, monkeypatch)
    thread("darwin", _rows())
    switches(own_prior=True, first_person=True)
    asyncio.run(pm.update_after_exchange(call, ["u"], "darwin", "Darwin", "Dear friend, second letter about worms.",
                                         "My reply."))
    user = seen[0][1]
    assert user.startswith("Darwin's letter:\n\"Dear friend, second letter about worms.\"\n\nMy reply:\n\"My reply.\"")
    assert "Earlier letters from Darwin, oldest first (each one whole):" in user
    assert LONG in user                                            # the earlier letter whole
    assert user.count("second letter about worms") == 1            # the one being answered is not repeated
    assert "my reply about the shore" not in user                  # only the friend's letters
    assert db.stored[0]["content"] == "(what I have come to understand of Darwin) Darwin keeps worms in pots."


# ---- M17 journal -------------------------------------------------------------------------------------------

def _journal_world(tmp_path, monkeypatch):
    from core import journal
    monkeypatch.setattr(journal, "_JOURNAL_DIR", tmp_path / "Journal")
    monkeypatch.setattr(journal, "_OBSERVATION_LOG", tmp_path / "obs.jsonl")
    monkeypatch.setattr(journal, "_log_observation", lambda *a, **k: None)
    now = time.time()
    rows = [{"ts": now - 5000, "target": "tide", "entry": "FIRST tide entry. " + LONG},
            {"ts": now - 4000, "target": "heron", "entry": "A heron entry."},
            {"ts": now - 3000, "target": "Tide", "entry": "SECOND tide entry."},
            {"ts": now - 100, "target": "tide", "entry": "THIRD tide entry. " + LONG}]
    (tmp_path / "obs.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    seen = []

    async def fake_call(base_urls, sys_p, user_p, **kw):
        seen.append(user_p)
        return {"entry": "The water is grey and it draws back over the shingle slowly."}
    return journal, fake_call, seen, now


SCENE = "The tide is going out over grey shingle and a gull stands on the wet sand."


def test_observation_off_is_legacy_on_shows_my_last_two(switches, db, tmp_path, monkeypatch):
    journal, call, seen, _ = _journal_world(tmp_path, monkeypatch)
    assert asyncio.run(journal.write_observation(call, ["u"], "tide", SCENE, "an impulse", None)) is not None
    assert seen[0] == f"What is in front of you now:\n{SCENE}\n\nWrite down exactly what you see:"
    switches(own_prior=True)
    asyncio.run(journal.write_observation(call, ["u"], "tide", SCENE, "an impulse", None))
    u = seen[1]
    assert u.startswith(f"What is in front of you now:\n{SCENE}\n\n") and u.endswith("Write down exactly what you see:")
    assert "My own earlier entries on this same thing" in u
    assert "SECOND tide entry." in u and "THIRD tide entry. " + LONG in u          # every earlier one, whole
    assert "FIRST tide entry" in u and "heron" not in u                            # FIX_R2 #9: no "last two" selection
    asyncio.run(journal.write_observation(call, ["u"], "the lamp", SCENE, "", None))
    assert seen[2] == seen[0]                                      # nothing earlier on that target: prompt unchanged


def test_products_block(switches, db, tmp_path, monkeypatch):
    journal, _, _, now = _journal_world(tmp_path, monkeypatch)
    db.add("[My study note: 'Tidal ranges' · on 'The Sea Around Us' · subject: tides] Body.", "study", now - 500)
    db.add("[Essay — on 'Barnacles'] An essay body.", "essay", now - 400)
    db.add("[My study note: 'Too old' · on 'X' · subject: y] Body.", "study", now - 90000)
    assert journal._products_block(now - 3500) == ""                # off
    switches(own_prior=True)
    out = journal._products_block(now - 3500)
    assert out.startswith("\n\nWhat I made today, from my own records")
    assert "a study note, 'Tidal ranges', from 'The Sea Around Us'" in out
    assert "an essay on 'Barnacles'" in out
    assert out.count("a field-journal entry on the tide") == 1 and "Too old" not in out and "heron" not in out


# ---- M17 / M18 study note ----------------------------------------------------------------------------------

BOOK = "The Sea Around Us"
PASSAGE = "The tides rise and fall twice a day because the moon pulls on the ocean."


def _note_call():
    seen = []

    async def fake_call(base_urls, sys_p, user_p, **kw):
        seen.append((sys_p, user_p))
        return {"title": "Tides", "subject": "tides", "understanding": "The moon pulls the ocean into two bulges."}
    return fake_call, seen


def test_study_note_off_is_legacy(switches, db):
    from core import study_note as sn
    db.add(f"[My study note: 'Moon and tide' · on '{BOOK}' · subject: tides] The moon raises the tides. " + LONG,
           "study")
    call, seen = _note_call()
    note = asyncio.run(sn.compose_note(call, ["u"], BOOK, PASSAGE, related_text="- an item"))
    assert note and note["title"] == "Tides"
    assert seen[0][0] is sn._NOTE_SYS
    assert seen[0][1] == (f"The passage(s), from '{BOOK}':\n{PASSAGE}"
                          "\n\nRelated material from elsewhere in your scholarship (use ONLY if it genuinely fits):\n- an item")


def test_study_note_own_prior_block_not_built(switches, db):
    # FIX_R2 #8: the "2 best of my earlier notes" block was a top-N on model-read text over an unbounded set, so it
    # is not built: with own_prior on the note prompt is the legacy prompt.
    from core import study_note as sn
    own = f"[My study note: 'Moon and tide' · on '{BOOK}' · subject: tides] The moon raises the tides. " + LONG
    db.add(own, "study")
    switches(own_prior=True)
    call, seen = _note_call()
    asyncio.run(sn.compose_note(call, ["u"], BOOK, PASSAGE))
    sys_p, user = seen[0]
    assert sys_p is sn._NOTE_SYS                                    # own_prior alone does not reword the prompt
    assert user == f"The passage(s), from '{BOOK}':\n{PASSAGE}"


def test_study_note_first_person(switches, db):
    from core import study_note as sn
    switches(first_person=True)
    call, seen = _note_call()
    asyncio.run(sn.compose_note(call, ["u"], BOOK, PASSAGE, related_text="- an item"))
    sys_p, user = seen[0]
    assert sys_p is sn._NOTE_SYS_FIRST_PERSON
    low = sys_p.lower()
    assert " you " not in low and "your " not in low and "yourself" not in low
    assert "only what this passage says" in sys_p
    for key in ("title", "subject", "understanding", "key_facts", "thoughts", "connects_to", "question"):
        assert f'"{key}"' in sys_p                                  # the output shape is unchanged
    assert "elsewhere in my scholarship" in user and "your" not in user


# ---- M17 code hand -----------------------------------------------------------------------------------------

def test_code_hand_existing_files(switches, tmp_path):
    from core import code_hand as ch
    proj = tmp_path / "tide-table"
    proj.mkdir()
    body = "def tide(h):\n    return h * 2\n" * 200
    (proj / "tide.py").write_text(body, encoding="utf-8")
    (proj / "tide.py.v1").write_text("OLD VERSION", encoding="utf-8")
    (proj / "notes.md").write_text("Notes on the table.", encoding="utf-8")
    legacy = ("Write a small program for this: a tide table\nUse a .py file.\nThe project folder is called 'tide-table'."
              "\nThe folder already holds: notes.md, tide.py.")
    assert ch.build_prompt("a tide table", "program", "tide-table", "notes.md, tide.py") == (ch._SYSTEM, legacy)
    assert ch._existing_files_block(proj) == ""                     # off
    switches(own_prior=True)
    block = ch._existing_files_block(proj)
    assert "--- tide.py ---\n" + body in block and "--- notes.md ---\nNotes on the table." in block
    assert "OLD VERSION" not in block
    assert ch._existing_files_block(tmp_path / "no-such") == ""
    _, user = ch.build_prompt("a tide table", "program", "tide-table", "notes.md, tide.py", block)
    assert user.startswith(legacy) and body in user
