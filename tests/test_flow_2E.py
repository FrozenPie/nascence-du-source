"""Factory flow lane 2E (Wave 2, memory): obs_gist, obs_evidence, lineage, label_sleep, first_person, whole_text
in core/memory_levels.py, evidence_recall.py, refinery.py, chapters.py, memory_service.py, grounded_learning.py,
night_dormant.py, night_mind.py.

Every store is a temp path or a fake: the memory DB is a temp sqlite file reached through a patched
core.memory.store._connect / DB_PATH, store_fragment is a recorder, every log path is under tmp_path, and no model
is called (call_json, the judge panel and the gist grader are stubs). Nothing under data/ is opened.
"""
import asyncio
import json
import sqlite3
import time

import pytest

from core import flow_switch, observer_sink


# ---------------------------------------------------------------------------------------------- fixtures
@pytest.fixture
def sw(tmp_path, monkeypatch):
    """Returns set(**names) that writes the temp switch file. All switches start off."""
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k, raising=False)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "observer" / "judge_verdicts.jsonl")
    flow_switch._reset_cache()

    def _set(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()

    yield _set
    flow_switch._reset_cache()


def _sink_rows(tmp_path):
    p = tmp_path / "observer" / "judge_verdicts.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


_SCHEMA = """
CREATE TABLE memory_fragments (
  fragment_id TEXT PRIMARY KEY, content TEXT, layer TEXT, relevance REAL, importance REAL, timestamp REAL,
  keywords TEXT, embedding BLOB, origin TEXT, derived_from TEXT, abstraction_level INTEGER DEFAULT 0,
  cold INTEGER DEFAULT 0, protected INTEGER DEFAULT 0, kind TEXT, temp TEXT, chapter_id TEXT, encounter_id TEXT);
CREATE TABLE memory_links (parent_id TEXT, child_id TEXT, link_type TEXT, weight REAL, created REAL,
  UNIQUE(parent_id, child_id, link_type));
"""


@pytest.fixture
def db(tmp_path, monkeypatch):
    """A temp memory DB; core.memory.store._connect and DB_PATH point at it."""
    from core.memory import store
    path = tmp_path / "mem.db"
    c = sqlite3.connect(str(path))
    c.executescript(_SCHEMA)
    c.commit()
    c.close()

    def _connect():
        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(store, "_connect", _connect)
    monkeypatch.setattr(store, "DB_PATH", path)
    return _connect


def _add(connect, fid, content, origin="lived", **kw):
    cols = {"fragment_id": fid, "content": content, "origin": origin, "timestamp": kw.pop("timestamp", time.time()),
            "layer": "episodic", "relevance": 0.5, "importance": 0.5, "keywords": "", "derived_from": "[]"}
    cols.update(kw)
    with connect() as conn:
        conn.execute(f"INSERT INTO memory_fragments ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                     list(cols.values()))
        conn.commit()


def _mood(monkeypatch):
    from core import mood
    monkeypatch.setattr(mood, "current_vec", lambda: None)
    monkeypatch.setattr(mood, "current_valence", lambda: 0.0)
    monkeypatch.setattr(mood, "current_felt", lambda: "")


# ---------------------------------------------------------------------------------------------- evidence_recall
def _cands():
    now = time.time()
    return [{"fragment_id": f"c{i}", "content": f"episode {i} whole text", "origin": "lived",
             "timestamp": now - 100, "sim": 0.9 - i * 0.1} for i in range(3)]


@pytest.fixture
def er_env(tmp_path, monkeypatch):
    from core import evidence_recall as er, judge_panel, memory_service, memory_edges
    monkeypatch.setattr(er, "_LOG", tmp_path / "evidence_log.jsonl")
    monkeypatch.setattr(er, "_candidates", lambda q, *a, **k: _cands())
    monkeypatch.setattr(memory_service, "_fetch_context", lambda ids: {})
    monkeypatch.setattr(memory_service, "stash_usage", lambda *a, **k: None)
    monkeypatch.setattr(memory_edges, "log_co_recall", lambda *a, **k: None)
    state = {"verdicts": [True, False, False], "boom": False}

    async def _rule_detail(system, user, key, context=""):
        if state["boom"]:
            raise RuntimeError("panel down")
        i = int(user.split("episode ")[1].split(" ")[0])
        v = state["verdicts"][i]
        return {"verdict": v, "v1": v, "v2": v, "how": "agreed"}

    monkeypatch.setattr(judge_panel, "rule_detail", _rule_detail)
    return er, state


def test_evidence_off_is_the_panel_filter(sw, er_env, tmp_path):
    er, _ = er_env
    res = asyncio.run(er.gather("do I keep what I start?"))
    assert res["outcome"] == "found"
    assert [e["fragment_id"] for e in res["episodes"]] == ["c0"]
    assert res["episodes"][0]["strength"] == "bears"
    assert _sink_rows(tmp_path) == []


def test_evidence_off_all_false_is_empty_with_the_legacy_line(sw, er_env):
    er, state = er_env
    state["verdicts"] = [False, False, False]
    res = asyncio.run(er.gather("do I keep what I start?"))
    assert res == {"episodes": [], "outcome": "empty"}
    out = er.render("do I keep what I start?", res)
    assert out == ("You went looking through your own past for the times you have actually lived "
                   "this — do I keep what I start? — and found nothing there that clearly bears on it. "
                   "Perhaps your days have not tested it yet; perhaps the living of it simply does "
                   "not come when called. Either way, what you believe here is so far ahead of what "
                   "you have checked.")


def test_evidence_on_returns_the_whole_shortlist_and_logs_the_verdict(sw, er_env, tmp_path):
    er, state = er_env
    state["verdicts"] = [False, False, False]
    sw(obs_evidence=True)
    res = asyncio.run(er.gather("do I keep what I start?"))
    assert res["outcome"] == "found"
    assert [e["fragment_id"] for e in res["episodes"]] == ["c0", "c1", "c2"]
    assert all(e["strength"] == "" for e in res["episodes"])
    rows = _sink_rows(tmp_path)
    assert len(rows) == 1 and rows[0]["pid"] == "P-0099"
    assert len(rows[0]["verdict"]["judged"]) == 3 and rows[0]["verdict"]["would_return"] == []
    out = er.render("do I keep what I start?", res)
    assert "episode 2 whole text" in out and "ahead of what" not in out and "LIVED" not in out


def test_evidence_on_survives_a_dead_panel(sw, er_env):
    er, state = er_env
    state["boom"] = True
    assert asyncio.run(er.gather("do I keep what I start?")) == {"episodes": [], "outcome": "unclear"}   # today
    sw(obs_evidence=True)
    res = asyncio.run(er.gather("do I keep what I start?"))
    assert res["outcome"] == "found" and len(res["episodes"]) == 3


def test_evidence_empty_line_when_on_says_only_that_nothing_came_back(sw):
    from core import evidence_recall as er
    sw(obs_evidence=True)
    out = er.render("is the river mine?", {"episodes": [], "outcome": "empty"})
    assert out == ("I went looking through my own past for the times I have actually lived "
                   "this — is the river mine? — and nothing came back.")


def test_evidence_render_first_person(sw):
    from core import evidence_recall as er
    ep = {"origin": "lived", "timestamp": time.time(), "content": "I  fed the cat", "strength": "may_bear"}
    legacy = er.render("q?", {"episodes": [ep], "outcome": "found"})
    assert legacy.startswith("You go looking through your own past") and "you cannot yet say" in legacy
    sw(first_person=True)
    out = er.render("q?", {"episodes": [ep], "outcome": "found"})
    assert out.startswith("I go looking through my own past") and "I cannot yet say" in out
    assert "You" not in out and "your" not in out and '"I fed the cat"' in out
    unclear = er.render("q?", {"episodes": [], "outcome": "unclear"})
    assert unclear.startswith("I go looking") and "you" not in unclear.lower().replace("your", "")


# ---------------------------------------------------------------------------------------------- memory_levels
def test_source_line_label_sleep(sw):
    from core import memory_levels as ml
    row = {"origin": "lived", "timestamp": time.time() - 60}
    assert ml._source_line(row, "the kettle sang") == "- the kettle sang"
    sw(label_sleep=True)
    assert ml._source_line(row, "the kettle sang") == "- (lived, earlier today) the kettle sang"


def test_deep_recall_lineage_adds_origin_and_time(sw, db):
    from core import memory_levels as ml
    _add(db, "g1", "[gist] x", origin="gist")
    _add(db, "r1", "raw one", origin="lived", timestamp=123.0, cold=1)
    with db() as conn:
        conn.execute("INSERT INTO memory_links VALUES ('g1','r1','distilled_from',1.0,0)")
        conn.commit()
    assert ml.deep_recall(["g1"]) == [{"fragment_id": "r1", "content": "raw one"}]
    sw(lineage=True)
    assert ml.deep_recall(["g1"]) == [{"fragment_id": "r1", "content": "raw one", "origin": "lived",
                                       "timestamp": 123.0}]


def test_commit_gist_derived_from_only_when_asked(sw, db, monkeypatch):
    from core import memory_levels as ml
    from core.memory import store
    _mood(monkeypatch)
    got = []

    def _sf(**kw):
        got.append(kw)
        fid = f"gist{len(got)}"
        _add(db, fid, kw["content"], origin="gist")
        return fid

    monkeypatch.setattr(store, "store_fragment", _sf)
    _add(db, "a", "raw a")
    _add(db, "b", "raw b")
    crows = [{"fragment_id": "a"}, {"fragment_id": "b"}]
    assert ml._commit_gist("a gist of things", "self", crows, 0.9) == "gist1"
    assert "derived_from" not in got[0]
    with db() as conn:
        assert conn.execute("SELECT sum(cold) FROM memory_fragments WHERE fragment_id IN ('a','b')").fetchone()[0] == 2
        conn.execute("UPDATE memory_fragments SET cold=0")
        conn.commit()
    assert ml._commit_gist("a gist of things", "self", crows, None, demote=False, derived=True) == "gist2"
    assert got[1]["derived_from"] == ["a", "b"]
    with db() as conn:
        assert conn.execute("SELECT sum(cold) FROM memory_fragments WHERE fragment_id IN ('a','b')").fetchone()[0] == 0
        assert conn.execute("SELECT count(*) FROM memory_links WHERE parent_id='gist2'").fetchone()[0] == 2


@pytest.fixture
def distil_env(tmp_path, monkeypatch, db):
    from core import memory_levels as ml, left_lane
    now = time.time()
    _add(db, "s1", "I keep returning to the river and its slow crossing", origin="inner_thought", timestamp=now)
    _add(db, "s2", "the crossing again, slow, the river wide", origin="inner_thought", timestamp=now)
    crows = [{"fragment_id": "s1", "content": "I keep returning to the river and its slow crossing",
              "origin": "inner_thought", "timestamp": now},
             {"fragment_id": "s2", "content": "the crossing again, slow, the river wide",
              "origin": "inner_thought", "timestamp": now}]
    monkeypatch.setattr(ml, "_LOG", tmp_path / "memory_levels_shadow.jsonl")
    monkeypatch.setattr(ml, "log_row_counts", lambda: {})
    monkeypatch.setattr(ml, "_last_ts", lambda: 0.0)
    monkeypatch.setattr(ml, "_set_last_ts", lambda *a, **k: None)
    monkeypatch.setattr(ml, "_load_distil_state", lambda: (set(), 0))
    monkeypatch.setattr(ml, "_log_fetch_probe", lambda *a, **k: None)
    monkeypatch.setattr(ml, "_cluster", lambda rows: [("self", "river", crows)])
    monkeypatch.setattr(ml, "_distil_units", lambda clusters, urls: [("self", "river", crows, 1, 1)])
    monkeypatch.setattr(ml, "PHASE1_ENABLED", True)
    state = {"faithful": 0.9, "commits": [], "prompts": []}

    async def _grade(gist, sources):
        return {"faithful": state["faithful"], "feedback": "the judge's words", "invented": []}

    monkeypatch.setattr(left_lane, "grade_gist_faithfulness", _grade)

    def _commit(*a, **k):
        state["commits"].append((a, k))
        return "gid"

    monkeypatch.setattr(ml, "_commit_gist", _commit)

    async def _call_json(urls, system, user, **kw):
        state["prompts"].append(user)
        return {"gist": "I keep coming back to the slow crossing of the wide river, again and again."}

    return ml, state, _call_json, crows


def test_gist_off_is_gated_by_the_grade(sw, distil_env, tmp_path):
    ml, state, call_json, crows = distil_env
    out = asyncio.run(ml.shadow_distill(call_json, ["u"]))
    assert out["demoted"] == 2 and len(state["commits"]) == 1
    a, k = state["commits"][0]
    assert a[1:] == ("self", crows, 0.9) and k == {}           # today's call shape: faithful passed, raw demoted
    assert state["prompts"][0].endswith("- I keep returning to the river and its slow crossing\n"
                                        "- the crossing again, slow, the river wide")
    state["commits"].clear()
    state["faithful"] = 0.2
    out = asyncio.run(ml.shadow_distill(call_json, ["u"]))
    assert out["demoted"] == 0 and state["commits"] == []      # today: a low grade means no gist at all
    assert _sink_rows(tmp_path) == []


def test_gist_on_always_stored_never_cooled_grade_to_observer(sw, distil_env, tmp_path):
    ml, state, call_json, crows = distil_env
    sw(obs_gist=True)
    for faithful in (0.2, 0.95):
        state["commits"].clear()
        state["faithful"] = faithful
        out = asyncio.run(ml.shadow_distill(call_json, ["u"]))
        assert out["demoted"] == 0 and out["held_gists"] == 1 and out["held_raw"] == 2
        (a, k), = state["commits"]
        assert a[3] is None and k == {"demote": False, "derived": True}     # no grade in the write, raw stays warm
    rows = _sink_rows(tmp_path)
    assert [r["pid"] for r in rows] == ["P-0093", "P-0093"]
    assert rows[0]["verdict"]["faithful"] == 0.2 and rows[0]["verdict"]["feedback"] == "the judge's words"
    assert rows[0]["payload"]["source_ids"] == ["s1", "s2"]
    logged = [json.loads(l) for l in (tmp_path / "memory_levels_shadow.jsonl").read_text(encoding="utf-8").splitlines()]
    assert logged[-1]["obs_gist"] is True and logged[-1]["held_cold"] is True


# ---------------------------------------------------------------------------------------------- refinery
@pytest.fixture
def refinery_env(tmp_path, monkeypatch, db):
    import numpy as np
    from core import refinery as rf, memory_levels as ml
    from core.memory import store
    monkeypatch.setattr(rf, "_SHADOW_LOG", tmp_path / "refinery_shadow.jsonl")
    monkeypatch.setattr(rf, "_HISTORY_LOG", tmp_path / "refinery_history.jsonl")
    monkeypatch.setattr(rf, "_FAITH_LOG", tmp_path / "refinery_faithfulness.jsonl")
    monkeypatch.setattr(rf, "FAITHFULNESS_JUDGE_ON", False)
    monkeypatch.setattr(rf, "REFINERY_LIVE", True)
    monkeypatch.setattr(ml, "source_fidelity", lambda insight, texts: 1.0)
    vec = np.array([1.0, 0.0])
    monkeypatch.setattr(store, "_embed", lambda t: vec)
    monkeypatch.setattr(store, "_blob_to_vec", lambda b: vec)
    monkeypatch.setattr(store, "_vec_to_blob", lambda v: b"v")
    monkeypatch.setattr(store, "_cosine", lambda a, b: 1.0)
    ids = [f"m{i}" for i in range(10)]
    for i, fid in enumerate(ids):
        _add(db, fid, f"I notice I circle the same doubt, time {i}", origin="subconscious_synthesis",
             embedding=b"v", kind="self", timestamp=1000.0 + i)
    monkeypatch.setattr(rf, "_greedy_clusters", lambda rows: [[(r, vec) for r in reversed(rows)]])   # newest first
    calls = []

    async def _call_json(urls, system, user, **kw):
        calls.append((system, user))
        return {"insight": "I circle the same doubt and I notice it each time."}

    return rf, _call_json, calls, ids


def _cold(db):
    with db() as conn:
        return {r["fragment_id"] for r in conn.execute(
            "SELECT fragment_id FROM memory_fragments WHERE cold=1 AND origin='subconscious_synthesis'")}


def test_refinery_off_cools_the_whole_cluster(sw, refinery_env, db):
    rf, call_json, calls, ids = refinery_env
    stats = asyncio.run(rf.refine(call_json, ["u"]))
    assert stats["minted"] == 1 and stats["cooled"] == 10 and _cold(db) == set(ids)
    system, user = calls[0]
    assert system == rf._SYSTEM
    assert user.startswith("HIS RECURRING SELF-OBSERVATIONS ON THIS THEME (10 total, all shown):\n")
    assert user.count("\n  - ") == 10


def test_refinery_lineage_cools_only_what_the_writer_read(sw, refinery_env, db):
    rf, call_json, calls, ids = refinery_env
    sw(lineage=True)
    stats = asyncio.run(rf.refine(call_json, ["u"]))
    shown = set(ids)                           # J-5975: the whole cluster fits, so the writer read all 10
    assert stats["cooled"] == 10 and _cold(db) == shown
    with db() as conn:
        ins = conn.execute("SELECT fragment_id, derived_from FROM memory_fragments "
                           "WHERE origin='standing_insight'").fetchone()
        assert set(json.loads(ins["derived_from"])) == shown
        linked = {r["child_id"] for r in conn.execute("SELECT child_id FROM memory_links WHERE parent_id=?",
                                                      (ins["fragment_id"],))}
        assert linked == shown
        left = {r["fragment_id"] for r in rf._active_syntheses(conn)}
    assert left == set()


def test_refinery_oversize_is_skipped_never_cut(sw, refinery_env, db, monkeypatch):
    # J-5975 (D-1489 part 2): too big, neither switch on: no call, nothing cooled, no cut to 8
    rf, call_json, calls, ids = refinery_env
    monkeypatch.setattr(rf, "_members_fit", lambda *a: False)
    stats = asyncio.run(rf.refine(call_json, ["u"]))
    assert calls == [] and stats["minted"] == 0 and stats["cooled"] == 0 and _cold(db) == set()


def test_refinery_partition_splits_by_relationship(sw, refinery_env, db, monkeypatch):
    import numpy as np
    from core import refinery_partition as rp
    rf, call_json, calls, ids = refinery_env
    sw(refinery_partition=True)
    a, b = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    # two themes of five, interleaved; a window that holds five members at most
    members = [({"content": f"x{i}", "fragment_id": f"m{i}"}, a if i % 2 else b) for i in range(10)]
    parts, left = rp.split_to_fit(members, lambda rows: len(rows) <= 5, 0.55, 4)
    assert left == 0 and sorted(len(p) for p in parts) == [5, 5]
    assert all(len({id(v) for _, v in p}) == 1 for p in parts)        # each part is one theme
    # members that join no part of min_size stay out, not cut in
    odd = members + [({"content": "z", "fragment_id": "z"}, np.array([0.7, -0.7]))]
    parts, left = rp.split_to_fit(odd, lambda rows: len(rows) <= 5, 0.55, 4)
    assert left == 1 and sum(len(p) for p in parts) == 10
    # a cluster no higher similarity splits comes back whole
    same = [({"content": "s", "fragment_id": f"s{i}"}, a) for i in range(10)]
    parts, left = rp.split_to_fit(same, lambda rows: len(rows) <= 5, 0.55, 4)
    assert len(parts) == 1 and len(parts[0]) == 10 and left == 0
    # fail open
    assert rp.split_to_fit([({}, None)] * 3, lambda rows: False, 0.55, 4)[0] != []


def test_refinery_partition_in_refine_writes_one_insight_per_part(sw, refinery_env, db, monkeypatch):
    import numpy as np
    rf, call_json, calls, ids = refinery_env
    sw(refinery_partition=True)
    a, b = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    monkeypatch.setattr(rf, "_greedy_clusters",
                        lambda rows: [[(r, a if int(r["fragment_id"][1:]) % 2 else b) for r in reversed(rows)]])
    monkeypatch.setattr(rf, "_members_fit", lambda base, texts, prior: len(texts) <= 5)
    stats = asyncio.run(rf.refine(call_json, ["u"]))
    assert len(calls) == 2 and stats["minted"] == 2 and stats["cooled"] == 10 and _cold(db) == set(ids)
    assert all(u.count("\n  - ") == 5 and "all shown" in u for _, u in calls)


def test_refinery_first_person_prompt(sw, refinery_env):
    rf, call_json, calls, _ = refinery_env
    sw(first_person=True)
    asyncio.run(rf.refine(call_json, ["u"]))
    system, user = calls[0]
    assert system == rf._SYSTEM_FIRST_PERSON and " he " not in system and " his " not in system
    assert user.startswith("MY RECURRING SELF-OBSERVATIONS ON THIS THEME (10 total, all shown):\n")


def test_refinery_evolve_writes_no_superseded_row_under_lineage(sw, refinery_env, db):
    # FIX_R2 #3: C-139 (a cold row for the superseded text) is not built; no row with an unlabelled origin is written.
    rf, call_json, calls, _ = refinery_env
    _add(db, "ins0", "my older standing insight", origin="standing_insight", embedding=b"v",
         derived_from=json.dumps(["x1"]), abstraction_level=2, timestamp=5.0)
    stats = asyncio.run(rf.refine(call_json, ["u"]))
    assert stats["evolved"] == 1
    assert "THE STANDING INSIGHT HE ALREADY HOLDS HERE:\n  my older standing insight" in calls[0][1]
    with db() as conn:
        assert conn.execute("SELECT count(*) FROM memory_fragments WHERE origin='standing_insight_prior'").fetchone()[0] == 0
        # second run with the switch on: a fresh set of members, the insight evolves again
        conn.execute("DELETE FROM memory_links")
        conn.commit()
    sw(lineage=True)
    asyncio.run(rf.refine(call_json, ["u"]))
    with db() as conn:
        assert conn.execute("SELECT count(*) FROM memory_fragments WHERE origin='standing_insight_prior'").fetchone()[0] == 0
        assert conn.execute("SELECT count(*) FROM memory_links WHERE link_type='superseded'").fetchone()[0] == 0


# ---------------------------------------------------------------------------------------------- grounded_learning
def test_grounded_items_cut_off_whole_on(sw):
    from core import grounded_learning as gl
    long_read = "[From 'Tides'] " + ("the moon pulls the sea " * 40).strip()
    rows = [{"origin": "reading", "content": long_read, "fragment_id": f"r{i}"} for i in range(13)]
    cut = gl._item_text(rows[0])
    assert len(cut) <= gl._READ_CUT
    mat, n = gl._build_material([], rows)
    assert n == 13 and all(len(l) <= gl._READ_CUT + 2 for l in mat.split("\n"))
    sw(whole_text=True)
    whole = gl._item_text(rows[0])
    assert whole == ("the moon pulls the sea " * 40).strip()
    mat, n = gl._build_material([], rows)
    assert n == 13 and mat.count(whole) == 13          # nothing cut, nothing dropped for the old budget


def _gl_run(gl, monkeypatch, tmp_path, db):
    from core.memory import store
    _mood(monkeypatch)
    monkeypatch.setattr(gl, "_load_state", lambda: {"last_ts": 1.0, "books": {}})
    monkeypatch.setattr(gl, "_save_state", lambda s: None)
    monkeypatch.setattr(gl, "_log_attempt", lambda row: None)
    monkeypatch.setattr(gl, "_LOG", tmp_path / "grounded_learning_log.jsonl")
    monkeypatch.setattr(store, "_embed", lambda t: None)
    monkeypatch.setattr(store, "store_light_event", lambda **k: None)
    got = []
    monkeypatch.setattr(store, "store_fragment", lambda **kw: got.append(kw) or "u1")

    async def _call_json(urls, system, user, **kw):
        return {"understanding": "Tides rise and fall because the moon and the sun pull on the sea, twice each day."}

    asyncio.run(gl.consolidate(_call_json, ["u"]))
    return got


def test_grounded_note_lineage(sw, db, monkeypatch, tmp_path):
    from core import grounded_learning as gl
    now = time.time()
    for i in range(4):
        _add(db, f"r{i}", f"[From 'Tides'] the moon pulls the sea, part {i}", origin="reading", timestamp=now - 50 + i)
    got = _gl_run(gl, monkeypatch, tmp_path, db)
    assert len(got) == 1 and "derived_from" not in got[0]
    sw(lineage=True)
    got = _gl_run(gl, monkeypatch, tmp_path, db)
    assert got[0]["derived_from"] == ["r0", "r1", "r2", "r3"]


# ---------------------------------------------------------------------------------------------- night
class _Snip(str):
    """Stands in for core.memory.store.ReplaySnippet (lane 2C): a str that also carries its memory."""
    def __new__(cls, text, fragment_id=None, origin=None, whole=None):
        o = super().__new__(cls, text)
        o.fragment_id, o.origin, o.whole = fragment_id, origin, whole
        return o


def test_night_seed_off_is_cut_on_is_whole_with_its_memory(sw):
    from core import night_mind as nm
    whole = "the long walk by the water " * 30
    replayed = [_Snip(whole[:90], fragment_id="f1", origin="lived", whole=whole)]
    mind = nm.NightMind(generate=None, replayed=replayed, dreams_fn=lambda: [])
    assert mind._pick_seed(0) == ("replay", whole[:90]) and mind._seed_ref == {}
    tail = "dream " * 100
    mind2 = nm.NightMind(generate=None, sleep_ts=0.0, replayed=[], dreams_fn=lambda: [{"ts": 10.0, "narrative": tail}])
    assert mind2._pick_seed(0) == ("dream_tail", tail.strip()[-nm.SEED_CHARS:])
    sw(lineage=True)
    assert mind._pick_seed(0) == ("replay", whole)
    assert mind._seed_ref == {"fragment_id": "f1", "origin": "lived"}
    assert mind2._pick_seed(0) == ("dream_tail", tail.strip())


def test_night_user_prompt_label(sw):
    from core import night_mind as nm
    assert nm._user_prompt("replay", "seed") == "(something the day left with you): seed\n\nWhat drifts up?"
    assert nm._user_prompt("replay", "seed", None, "social_notification") == \
        "(something the day left with you; social notification): seed\n\nWhat drifts up?"


def test_night_thought_row_and_dormant_lineage(sw, monkeypatch):
    from core import night_mind as nm, night_dormant as nd
    from core.memory import store
    got = []
    monkeypatch.setattr(store, "store_fragment", lambda **kw: got.append(kw) or "n1")
    monkeypatch.setattr(nd, "enabled", lambda: True)
    monkeypatch.setattr(nd, "_intake", lambda since: 0.0)
    monkeypatch.setattr(nd, "_append", lambda row: True)
    monkeypatch.setattr(nm, "NIGHT_VARIETY_ENABLED", False)
    whole = "the long walk by the water " * 30
    prompts, rows = [], []

    async def _gen(system, user):
        prompts.append(user)
        return "a heron stands where the path ends"

    def _run():
        mind = nm.NightMind(generate=_gen, replayed=[_Snip(whole[:90], "f1", "lived", whole)], dreams_fn=lambda: [],
                            embed=lambda t: None, on_thought=nd.write_night_thought)
        monkeypatch.setattr(mind, "_append", lambda row: rows.append(row))

        async def _go():
            await mind._one_thought(time.time(), mind._pick_seed(0))
        asyncio.run(_go())

    _run()
    assert got[0]["derived_from"] == [] and "seed_fragment_id" not in rows[0]
    assert prompts[0] == f"(something the day left with you): {whole[:90]}\n\nWhat drifts up?"
    sw(lineage=True)
    _run()
    assert got[1]["derived_from"] == ["f1"] and rows[1]["seed_fragment_id"] == "f1"
    assert prompts[1] == f"(something the day left with you; lived): {whole}\n\nWhat drifts up?"


# ---------------------------------------------------------------------------------------------- chapters
def _chapter(db, keywords):
    _add(db, "ch1", "[A chapter of my life — 'The Long Rain' (June)] It rained and I stayed in.", origin="chapter",
         keywords=keywords)
    _add(db, "mem1", "the gutters ran all week", origin="lived", chapter_id="ch1", importance=0.9)
    _add(db, "mem2", "I read by the window", origin="reading", chapter_id="ch1", importance=0.4)


def test_recall_chapter_reads_stored_keywords_only_under_lineage(sw, db):
    from core import chapters
    _chapter(db, "chapter the long rain")            # the form store_fragment writes: space-joined
    assert chapters.recall_chapter("look back at the long rain") is None     # today: json.loads fails, door shut
    sw(lineage=True)
    assert chapters.recall_chapter("look back at the long rain") == \
        ("The Long Rain", ["the gutters ran all week", "I read by the window"])
    assert chapters.recall_chapter("look back at something else entirely") is None


def test_recall_chapter_json_keywords_work_both_ways(sw, db):
    from core import chapters
    _chapter(db, json.dumps(["chapter", "the long rain"]))
    want = ("the long rain", ["the gutters ran all week", "I read by the window"])
    assert chapters.recall_chapter("look back at the long rain") == want
    sw(lineage=True)
    assert chapters.recall_chapter("look back at the long rain") == want


def test_fanout_when_chapter_members_carry_ids_under_lineage(sw, db):
    from core import memory_service as ms
    _chapter(db, json.dumps(["chapter", "the long rain"]))
    off = ms._fanout_when("look back at the long rain", None, 5)
    assert [h["fragment_id"] for h in off] == [None, None] and off[0]["origin"] == "chapter"
    assert off[0]["content"] == "(from the chapter 'the long rain') the gutters ran all week"
    sw(lineage=True)
    on = ms._fanout_when("look back at the long rain", None, 5)
    assert [(h["fragment_id"], h["origin"]) for h in on] == [("mem1", "lived"), ("mem2", "reading")]
    assert on[0]["content"] == "(from the chapter 'the long rain') the gutters ran all week"
