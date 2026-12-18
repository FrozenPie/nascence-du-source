"""Factory flow lane 2C (store): M9 recall_kind / own_origins, M14 canon_whole, M8 lineage (C-128).

Every store here is a temp sqlite file made by the test or a monkeypatched function. Nothing under data/ is opened
for writing, no model is called, the live database is never connected to.
"""
from __future__ import annotations

import json
import os
import sqlite3

import pytest

from core import flow_switch
from core import schema
from core.schema import MemoryFragment


@pytest.fixture
def switches(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k, raising=False)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    flow_switch._reset_cache()

    def _set(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()

    yield _set
    flow_switch._reset_cache()


def _frag(origin, content="c", **kw):
    return MemoryFragment("f1", content, "episodic", 0.5, 0.0, origin=origin, **kw)


# ── schema: labels ────────────────────────────────────────────────────────────────────────────────────────────────

OLD = {
    "peer": "A letter from a friend (another voice, not my own thought)",
    "gist": "My own memory, compressed (a gist of earlier memories)",
    "study": "My own study note (my work, about the world)",
    "lived": "Our conversation",
    "letter": "A letter I wrote to Travis, on my own initiative",
    "peer_reflection": "peer_reflection",
    "understanding": "My own understanding note (distilled from my reading and study, about the world)",
}


def test_dataclass_defaults_are_none():
    f = MemoryFragment("x", "c", "episodic", 0.5, 0.0)
    assert (f.derived_n, f.grounding, f.kind) == (None, None, None)
    assert f.readable_label() == "Our conversation"


def test_off_labels_identical(switches):
    for origin, want in OLD.items():
        for content in ("c", "(my letter to Keats) dear friend", "(a letter from Keats) hello",
                        "[My study note: 'On Tides'] body", "[A letter I wrote to Travis, unsent] hi"):
            f = _frag(origin, content, derived_n=7, grounding="derived", kind="self")
            assert f.readable_label() == want
            assert f.readable_label() == f._base_label()


def test_off_read_helpers_return_same_object(switches):
    c = "[A letter I wrote to Travis, unsent] hi"
    assert schema.read_content("letter", c) is c
    assert schema.read_origin("peer", "(my letter to Keats) x") == "peer"


def test_recall_kind_labels(switches):
    switches(recall_kind=True)
    assert _frag("gist", derived_n=4).readable_label() == "My own memory, compressed from 4 of my memories"
    assert (_frag("understanding", derived_n=2).readable_label()
            == OLD["understanding"] + "; compressed from 2 of my memories")
    assert _frag("gist", derived_n=0).readable_label() == OLD["gist"]
    assert _frag("gist").readable_label() == OLD["gist"]
    assert _frag("peer").readable_label() == OLD["peer"]          # own_origins is off: untouched


def test_own_origins_labels(switches, monkeypatch):
    switches(own_origins=True)
    assert _frag("peer", "(my letter to Keats) dear friend").readable_label() == schema.FLOW_LABELS["my_letter"]
    assert _frag("peer", "(my letter to Keats, written first) x").readable_label() == schema.FLOW_LABELS["my_letter"]
    assert (_frag("peer", "(a letter from Keats) hello").readable_label()
            == "A letter from Keats (their words and view, not checked; may be wrong)")
    assert _frag("peer", "(a letter he received) hello").readable_label() == schema.FLOW_LABELS["peer_unnamed"]
    lab = _frag("peer_reflection", "(what you've come to understand of Keats) ...").readable_label()
    assert lab == schema.FLOW_LABELS["peer_reflection"] and "peer_reflection" not in lab
    from core import associative_recall as ar
    monkeypatch.setattr(ar, "is_own_work_fragment", lambda c, titles=None: "On Tides" in c)
    assert _frag("study", "[My study note: 'On Tides'] body").readable_label() == schema.FLOW_LABELS["work"]
    assert _frag("study", "[My study note: 'Darwin ch 3'] body").readable_label() == OLD["study"]
    assert _frag("lived").readable_label() == OLD["lived"]


def test_new_origin_names_have_labels_with_switch_off(switches):
    assert _frag("my_letter").readable_label() == "A letter I wrote to a friend (my own words)"
    assert _frag("work").readable_label() == schema.FLOW_LABELS["work"]
    assert "I " in schema.FLOW_LABELS["work"] or "my " in schema.FLOW_LABELS["work"]


def test_unsent_dropped_at_read_time(switches):
    switches(own_origins=True)
    c = "[A letter I wrote to Travis, unsent] The tide came in."
    assert schema.read_content("letter", c) == "[A letter I wrote to Travis] The tide came in."
    assert schema.read_content("lived", c) is c


def test_label_fails_open(switches, monkeypatch):
    switches(own_origins=True, recall_kind=True)
    monkeypatch.setattr(schema, "_flow_label", lambda frag, base: 1 / 0)
    assert _frag("peer").readable_label() == OLD["peer"]


# ── store ────────────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def store(tmp_path, monkeypatch):
    from core.memory import store as st          # importing opens nothing: init_db() is a function, never called here
    db = tmp_path / "mem" / "t.db"
    db.parent.mkdir()
    conn = sqlite3.connect(str(db))
    conn.executescript("""
        CREATE TABLE memory_fragments (
            fragment_id TEXT PRIMARY KEY, content TEXT, layer TEXT, importance REAL, timestamp REAL,
            origin TEXT, derived_from TEXT NOT NULL DEFAULT '[]', replay_count INTEGER DEFAULT 0,
            cold INTEGER DEFAULT 0, chapter_id TEXT, kind TEXT DEFAULT 'episodic',
            grounding TEXT DEFAULT 'grounded', protected INTEGER DEFAULT 0);
        CREATE TABLE memory_links (parent_id TEXT, child_id TEXT, link_type TEXT, weight REAL, created REAL);
    """)
    long = "The heron stood in the shallows for a long while and I watched it. " * 4
    conn.executemany(
        "INSERT INTO memory_fragments (fragment_id, content, layer, importance, timestamp, origin, derived_from, kind, grounding) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        [("r1", long, "episodic", 0.5, 100.0, "reading", "[]", "semantic", "grounded"),
         ("l1", "short lived one", "episodic", 0.5, 100.0, "lived", "[]", "episodic", "grounded"),
         ("g1", "a gist", "semantic", 0.5, 100.0, "gist", '["a","b"]', "self", "derived"),
         ("u1", "an understanding", "semantic", 0.5, 100.0, "understanding", '["a"]', "semantic", "derived")])
    conn.executemany("INSERT INTO memory_links VALUES (?,?,?,?,?)",
                     [("g1", c, "distilled_from", 1.0, 1.0) for c in ("a", "b", "c", "d", "e")])
    conn.commit()
    conn.close()
    monkeypatch.setattr(st, "DB_PATH", db)
    monkeypatch.setattr(st._edit_log, "log_edits", lambda *a, **k: 0)
    st._long = long
    return st


def test_origin_kind_free_strings(store):
    assert store._origin_kind("my_letter") == "social"
    assert store._origin_kind("work") == "self"
    assert store._origin_kind("lived") == "episodic" and store._origin_kind("study") == "semantic"
    assert store._origin_kind("never_seen") == "episodic"
    assert "my_letter" not in store._ORIGIN_KIND and "work" not in store._ORIGIN_KIND   # no new init_db statement


def test_canon_body(store, switches):
    msg = "  " + ("word " * 600) + " "
    assert store._canon_body(msg) == msg.strip()[:1400]
    assert store._canon_body("short") == "short"
    assert store._canon_body(None) == ""
    switches(canon_whole=True)
    assert store._canon_body(msg) == msg.strip() and len(store._canon_body(msg)) > 1400
    switches(whole_text=True)
    assert store._canon_body(msg) == msg.strip()


def test_store_founder_utterance_stores_whole(store, switches, monkeypatch):
    got = []
    monkeypatch.setattr(store, "store_fragment", lambda **kw: got.append(kw) or "fid-1")
    msg = "x" * 2000
    assert store.store_founder_utterance(msg, context_stamp=False) == "fid-1"
    assert got[-1]["content"] == store.FOUNDER_UTTERANCE_PREFIX + "x" * 1400
    assert got[-1]["origin"] == "lived"
    switches(canon_whole=True)
    store.store_founder_utterance(msg, context_stamp=False)
    assert got[-1]["content"] == store.FOUNDER_UTTERANCE_PREFIX + msg


def test_replay_off_is_plain_cut(store, switches):
    out = store.replay_strengthen(0.0)
    assert out and all(type(s) is str for s in out)
    assert store._long[:90] in out and "short lived one" in out
    assert all(len(s) <= 90 for s in out)


def test_replay_lineage_carries_id_origin_whole(store, switches):
    switches(lineage=True)
    out = store.replay_strengthen(0.0)
    by = {s.fragment_id: s for s in out}
    assert set(by) >= {"r1", "l1"}
    s = by["r1"]
    assert isinstance(s, str) and isinstance(s, store.ReplaySnippet)
    assert s == store._long[:90] and s.whole == store._long and s.origin == "reading"
    assert json.dumps([s]) == json.dumps([store._long[:90]])


def test_replay_whole_text(store, switches):
    switches(whole_text=True)
    out = store.replay_strengthen(0.0)
    assert store._long in out and all(type(s) is str for s in out)


def test_flow_fragments_off_untouched(store, switches):
    frags = [MemoryFragment("g1", "a gist", "semantic", 0.5, 0.0, origin="gist")]
    assert store._flow_fragments(frags) is frags
    assert frags[0].derived_n is None and frags[0].grounding is None and frags[0].kind is None


def test_flow_fragments_recall_kind(store, switches):
    switches(recall_kind=True)
    frags = [MemoryFragment("g1", "a gist", "semantic", 0.5, 0.0, origin="gist"),
             MemoryFragment("u1", "an understanding", "semantic", 0.5, 0.0, origin="understanding"),
             MemoryFragment("l1", "short lived one", "episodic", 0.5, 0.0),
             MemoryFragment("gone", "x", "episodic", 0.5, 0.0)]
    out = store._flow_fragments(frags)
    assert out is frags
    assert (frags[0].derived_n, frags[0].grounding, frags[0].kind) == (5, "derived", "self")   # links beat the list
    assert frags[1].derived_n == 1 and frags[2].derived_n == 0 and frags[2].grounding == "grounded"
    assert frags[3].derived_n is None
    assert frags[0].readable_label() == "My own memory, compressed from 5 of my memories"
    assert frags[2].readable_label() == "Our conversation"


def test_flow_fragments_own_origins_content(store, switches):
    switches(own_origins=True)
    frags = [MemoryFragment("x", "[A letter I wrote to Travis, unsent] hi", "episodic", 0.5, 0.0, origin="letter")]
    store._flow_fragments(frags)
    assert frags[0].content == "[A letter I wrote to Travis] hi"


# ── associative_recall ───────────────────────────────────────────────────────────────────────────────────────────

def test_grounded_split():
    from core import associative_recall as ar
    assert {"my_letter", "work", "peer", "study", "letter"} <= ar._GROUNDED_ORIGINS
    assert ar._EARNED_ORIGINS | ar._DERIVED_ORIGINS == ar._GROUNDED_ORIGINS
    assert not (ar._EARNED_ORIGINS & ar._DERIVED_ORIGINS)
    assert ar.origin_class("gist") == "derived" and ar.origin_class("lived") == "earned"
    assert ar.origin_class("work") == "earned" and ar.origin_class("inner_thought") == "other"


def test_recall_marks(switches):
    from core import associative_recall as ar
    rows = {"g1": {"derived_from": '["a","b","c"]', "grounding": "derived"},
            "p1": {"derived_from": "[]", "grounding": "grounded"}}
    def mk():
        return [{"content": "a gist", "origin": "gist", "activation": 1.0, "fragment_id": "g1"},
                {"content": "(my letter to Keats) hello", "origin": "peer", "activation": 0.5, "fragment_id": "p1"}]
    out = mk()
    assert ar._flow_recall_marks(out, rows) is out and out == mk()            # off: untouched
    switches(recall_kind=True, own_origins=True)
    out = ar._flow_recall_marks(mk(), rows)
    assert out[0]["origin_class"] == "derived" and out[0]["derived_n"] == 3 and out[0]["grounding"] == "derived"
    assert out[1]["origin"] == "peer" and out[1]["origin_read"] == "my_letter" and out[1]["origin_class"] == "earned"
    assert out[1]["content"] == "(my letter to Keats) hello"


# ── study ────────────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def tablet(tmp_path, monkeypatch):
    from core import study, mood
    from core.memory import store as st
    got = []
    monkeypatch.setattr(study, "STUDY_DIR", tmp_path / "Study")
    monkeypatch.setattr(st, "store_fragment", lambda **kw: got.append(kw) or "fid")
    monkeypatch.setattr(mood, "current_vec", lambda: None)
    monkeypatch.setattr(mood, "current_valence", lambda: 0.0)
    monkeypatch.setattr(mood, "current_felt", lambda: "calm")
    return study, got


BODY = "The tide keeps its own time and I have been wrong about it twice this week already."


def test_work_off_is_study(tablet, switches):
    study, got = tablet
    assert study.write_tablet("On Tides", BODY, source="self-authored", prefix="WORK") is not None
    assert got[-1]["origin"] == "study" and got[-1]["keywords"] == ["study", "on tides"]
    assert got[-1]["content"] == f"[My study note: 'On Tides'] {BODY}"


def test_work_on_is_work_and_notes_stay_study(tablet, switches):
    study, got = tablet
    switches(own_origins=True)
    study.write_tablet("On Tides", BODY, source="self-authored", prefix="WORK")
    assert got[-1]["origin"] == "work" and got[-1]["content"] == f"[My own work: 'On Tides'] {BODY}"
    study.write_tablet("Darwin ch 3", BODY, source="Origin")
    assert got[-1]["origin"] == "study" and got[-1]["content"].startswith("[My study note: 'Darwin ch 3'] ")
    study.write_tablet("An essay", BODY, prefix="ESSAY")
    assert got[-1]["origin"] == "study"


# ── own_origins readers / recall_kind allow-list (2026-12-02 follow-up) ──────────────────────────────────────────────

def test_count_label_only_on_compressions(switches):
    """derived_from on a conversation fragment is "ids served to the turn" (core/cycle_fragment.py), not compression."""
    switches(recall_kind=True, cycle_authorship=True)
    assert _frag("lived", derived_n=6).readable_label() == OLD["lived"]
    for o in ("action", "essay", "subconscious_synthesis", "active_imagination", "inner_thought", "study"):
        f = _frag(o, derived_n=3)
        assert f.readable_label() == f._base_label()
    for o in ("understanding", "standing_insight", "chapter", "consolidation", "journal_week", "journal_moon"):
        f = _frag(o, derived_n=3)
        assert f.readable_label() == f._base_label() + "; compressed from 3 of my memories"
    assert "gist" in schema.COMPRESSION_ORIGINS and "lived" not in schema.COMPRESSION_ORIGINS


def test_own_origin_deeds_still_fulfil_stands(tmp_path, monkeypatch):
    from core import commitment_ledger as cl
    from core import closure
    assert "my_letter" in cl._ACHIEVE_MARKERS["letter"] and "my_letter" in cl._ACHIEVE_MARKERS["write"]
    assert "peer" in cl._ACHIEVE_MARKERS["letter"] and "work" in cl._ACHIEVE_MARKERS["study"]
    assert {"my_letter", "work", "peer", "study"} <= closure._WRITTEN_ORIGINS
    (tmp_path / "memory").mkdir()
    conn = sqlite3.connect(str(tmp_path / "memory" / "nascence.db"))
    conn.execute("CREATE TABLE memory_fragments (content TEXT, origin TEXT, timestamp REAL)")
    conn.executemany("INSERT INTO memory_fragments VALUES (?,?,?)",
                     [("(my letter to Keats) dear friend", "my_letter", 10.0), ("[My own work: 'On Tides'] b", "work", 11.0),
                      ("(a letter from Keats) hello", "peer", 12.0), ("a thought", "inner_thought", 13.0)])
    conn.commit()
    conn.close()
    monkeypatch.setattr(cl, "_DIR", tmp_path)
    got = {e["origin"] for e in cl._recent_enactments(0.0) if e["origin"] != "action"}
    assert got == {"my_letter", "work", "peer"}
    assert cl._overlap_proposes("my_letter", set(cl._ACHIEVE_MARKERS["letter"]), {"keats"})


def test_products_name_a_work():
    from core import journal
    hits = [fmt(m) for rx, fmt in journal._PRODUCT_RES for m in [rx.match("[My own work: 'On Tides'] body")] if m]
    assert hits == ["a work of my own, 'On Tides'"]
