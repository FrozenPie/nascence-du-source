"""Readers that were taught the `own_origins` names: 'my_letter' (my own letters, 'peer' before) and 'work'
(my own works, 'study' before). Each test stores the same row once under the old origin and once under the new
one and checks the reader sees both the same way.

Sites: core/memory_edges.py backfill_correspondence + backfill_directed_correspondence,
core/commitment_trials.py _probe_outcome, core/dream_met.py _load_waking.
Every store here is a tmp_path sqlite file; nothing touches data/.
"""
import sqlite3
import time

import numpy as np
import pytest

from core import commitment_trials, dream_met, memory_edges

_FRAGMENTS = ("CREATE TABLE memory_fragments (fragment_id TEXT PRIMARY KEY, content TEXT, timestamp REAL, "
              "origin TEXT, embedding BLOB)")


def _make_db(path, rows):
    con = sqlite3.connect(str(path))
    con.execute(_FRAGMENTS)
    con.executemany("INSERT INTO memory_fragments (fragment_id, content, timestamp, origin, embedding) "
                    "VALUES (?,?,?,?,?)", rows)
    con.commit()
    con.close()


@pytest.fixture
def edges_db(tmp_path, monkeypatch):
    """memory_edges pointed at a temp store: its own _connect is replaced, and _DATA has no correspondence dir."""
    db = tmp_path / "edges.db"

    def make(rows):
        _make_db(db, rows)
        con = sqlite3.connect(str(db))
        con.executescript(memory_edges._SCHEMA)
        con.commit()
        con.close()

    def _connect():
        con = sqlite3.connect(str(db))
        con.row_factory = sqlite3.Row
        return con

    monkeypatch.setattr(memory_edges, "_connect", _connect)
    monkeypatch.setattr(memory_edges, "_DATA", tmp_path)

    def edges():
        con = sqlite3.connect(str(db))
        try:
            return {r[0]: r[1:] for r in con.execute(
                "SELECT src_id, dst_kind, dst_id, edge_type FROM memory_edges")}
        finally:
            con.close()

    make.edges = edges
    return make


# ---- core/memory_edges.py backfill_correspondence ----------------------------------------------------------
def test_correspondence_sees_my_letter_like_peer(edges_db):
    text = "(my letter to Maren, a reply) Travis asked me about the lamp and I told him."
    edges_db([("old", text, 100.0, "peer", None),
              ("new", text, 101.0, "my_letter", None),
              ("other", text, 102.0, "inner_thought", None)])
    out = memory_edges.backfill_correspondence()
    assert "error" not in out, out
    assert out["fragments"] == 2 and out["written"] == 2
    e = edges_db.edges()
    assert e["new"] == e["old"] == ("person", "travis", "correspondence_with")
    assert "other" not in e


# ---- core/memory_edges.py backfill_directed_correspondence -------------------------------------------------
def test_directed_correspondence_sees_my_letter_like_peer(edges_db, monkeypatch):
    from core import peers
    monkeypatch.setattr(peers, "PERSONAS", {"maren": {"name": "Maren"}})
    monkeypatch.setattr(peers, "_read_thread", lambda key: [])
    sent = "(my letter to Maren, a reply) The tide was low when I wrote this."
    got = "(a letter from Maren) I read your note twice."
    edges_db([("old_out", sent, 100.0, "peer", None),
              ("new_out", sent, 101.0, "my_letter", None),
              ("old_in", got, 102.0, "peer", None),
              ("unknown", "(my letter to Nobody) hello", 103.0, "my_letter", None)])
    out = memory_edges.backfill_directed_correspondence()
    assert "error" not in out, out
    assert out["fragments"] == 4 and out["wrote_to"] == 2 and out["received_from"] == 1 and out["unmatched"] == 1
    e = edges_db.edges()
    assert e["new_out"] == e["old_out"] == ("person", "maren", "wrote_to")
    assert e["old_in"] == ("person", "maren", "received_from")
    assert "unknown" not in e


# ---- core/commitment_trials.py _probe_outcome ---------------------------------------------------------------
def test_probe_outcome_counts_my_letter_like_peer(tmp_path, monkeypatch):
    (tmp_path / "memory").mkdir()
    now = time.time()
    use = "I wrote to Maren that Ember slept by the stove."
    _make_db(tmp_path / "memory" / "nascence.db", [
        ("old", use, now - 50, "peer", None),
        ("new", use, now - 40, "my_letter", None),
        ("new2", "Ember again, in a second letter.", now - 30, "my_letter", None),
        ("substr", "I remember the stove.", now - 20, "my_letter", None),        # 'ember' inside a word: no use
        ("early", use, now - 5000, "my_letter", None),                           # before the name was accepted
        ("world", use, now - 10, "world", None),                                 # not one of my own channels
    ])
    monkeypatch.setattr(commitment_trials, "_DATA", tmp_path)
    out = commitment_trials._probe_outcome({"accepted_ts": now - 100, "meta": {"name": "Ember"}})
    assert out["by_channel"] == {"peer": 1, "my_letter": 2}
    assert out["name_uses"] == 3
    assert out["strong_channel_uses"] == 0


# ---- core/dream_met.py _load_waking -------------------------------------------------------------------------
def test_load_waking_sees_work_like_study(tmp_path):
    def vec(x):
        v = np.zeros(384, dtype=np.float32)
        v[0] = x
        return v.tobytes()

    db = tmp_path / "waking.db"
    _make_db(db, [
        ("w_first", "an early work", 50.0, "work", vec(5.0)),        # before since_ts: sets `first` only
        ("thought", "a thought", 100.0, "inner_thought", vec(1.0)),
        ("study", "a study note", 110.0, "study", vec(2.0)),
        ("work", "a work of mine", 120.0, "work", vec(3.0)),
        ("lived", "a turn", 130.0, "lived", vec(4.0)),               # not in the waking set
        ("noemb", "a work with no embedding", 140.0, "work", None),
    ])
    W, w_ts, first = dream_met._load_waking(db, 90.0)
    assert first == 50.0                                   # a 'work' row counts as the first waking thought
    assert list(w_ts) == [100.0, 110.0, 120.0]
    assert W.shape == (3, 384) and [float(x) for x in W[:, 0]] == [1.0, 2.0, 3.0]

    only = tmp_path / "only_work.db"
    _make_db(only, [("work", "a work of mine", 120.0, "work", vec(3.0))])
    W2, ts2, first2 = dream_met._load_waking(only, 0.0)
    assert first2 == 120.0 and list(ts2) == [120.0] and W2.shape == (1, 384)
