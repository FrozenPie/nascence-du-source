"""J-5738 (F-6679): switch `closing_words_recall` admits only his own settling words into grounded recall.
Temp-path store and switch file; no model, nothing under data/."""
import json
import sqlite3

import pytest

from core import associative_recall as ar
from core import closure, flow_switch
from core.memory import store

OWN = "closure line: judge his_own_settling met"
ROWS = [("own", "resolution", OWN), ("composed", "resolution", "closure line: judge follow_line_panel+settled met"),
        ("dream", "resolution", "closure dream: judge dream_met met"), ("bare", "resolution", None),
        ("book", "reading", None)]


@pytest.fixture
def env(tmp_path, monkeypatch):
    db = tmp_path / "m.db"

    def connect():
        c = sqlite3.connect(str(db))
        c.row_factory = sqlite3.Row
        return c

    c = connect()
    c.execute("CREATE TABLE memory_fragments (fragment_id TEXT, content TEXT, origin TEXT, timestamp REAL, temp TEXT)")
    c.execute("CREATE TABLE memory_edges (src_kind TEXT, src_id TEXT, edge_type TEXT, provenance TEXT)")
    for fid, origin, prov in ROWS:
        c.execute("INSERT INTO memory_fragments VALUES (?,?,?,0,'warm')", (fid, "words of " + fid, origin))
        if prov:
            c.execute("INSERT INTO memory_edges VALUES ('fragment',?,'resolves',?)", (fid, prov))
    c.commit()
    c.close()
    sw = tmp_path / "flow_switches.json"

    def switch(value):
        sw.write_text(json.dumps({"closing_words_recall": value}), encoding="utf-8")
        flow_switch._reset_cache()

    monkeypatch.setattr(flow_switch, "_SWITCH_F", sw)
    monkeypatch.setattr(store, "_connect", connect)
    monkeypatch.setattr(store, "_embed", lambda text: [1.0])
    monkeypatch.setattr(ar, "recall_trail", lambda qv, **kw: [{"fragment_id": r[0], "activation": 1.0} for r in ROWS])
    monkeypatch.setattr(ar, "_note_rewarm_surfaced", lambda *a: None)
    monkeypatch.setattr(ar, "_THETA_LIVE_LOG", tmp_path / "theta.jsonl")
    switch(False)
    yield switch
    flow_switch._reset_cache()


def _ids(**kw):
    return [m["fragment_id"] for m in ar.recall_fragments("q", k=10, **kw)]


def _theta(fid):
    return [f["fragment_id"] for f in ar._theta_inject([], {"top3_ids": [fid]}, 4, True)]


def test_off_is_unchanged(env):
    assert _ids(grounded_only=True) == ["book"]
    assert _theta("own") == []


def test_on_admits_only_his_own_words(env):
    env(True)
    assert _ids(grounded_only=True) == ["own", "book"]
    assert _theta("own") == ["own"]
    for fid in ("composed", "dream", "bare"):
        assert _theta(fid) == []


def test_ungrounded_recall_is_not_touched(env):
    env(True)
    assert _ids() == [r[0] for r in ROWS]


def test_provenance_matches_the_writer(env):
    wb = closure.would_be_fragment("line", "frontier", "s1", "t", "his_own_settling")
    assert wb["edge"]["provenance"] == ar._OWN_SETTLING_PROVENANCE
    assert "resolution" not in ar._GROUNDED_ORIGINS
