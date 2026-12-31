"""Fixture stores for the K1 tests. Everything is generated in a temp directory; the live stores are never read."""
import hashlib
import json
import os
import sqlite3
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

T0 = 1797000000.0
MARK = "ZQXPRIVATE"            # stands for his text: must reach the volumes and never the stats or the console
THOUGHT = "a thought long enough to be matched by its whole text " + MARK
PRINCIPLE = "a principle the founder gave, long enough to match " + MARK


def tmpdir():
    return tempfile.TemporaryDirectory(prefix="k1lab_", ignore_cleanup_errors=True)


def _dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def make_data(root):
    """A small data folder with one or two rows of every store the lab reads. Returns its path."""
    d = os.path.join(root, "data")
    os.makedirs(os.path.join(d, "memory"))
    _dump(os.path.join(d, "world_substrate.json"), {
        "o1": {"object_id": "o1", "name": "thing", "observations": [{"observation_id": "ob1", "timestamp": T0 + 200,
                                                                    "action": "look", "provenance": "OBSERVED"}],
               "inferences": [{"inference_id": "hyp 1 with space", "timestamp": T0 + 210, "hypothesis": "h " + MARK,
                               "confidence": 0.3, "supporting_observations": ["ob1"], "outcome": "UNOBSERVED",
                               "superseded_by": None, "intervention_test": []}]},
        "o2": {"object_id": "o2", "name": "other", "observations": [], "inferences": []}})
    _dump(os.path.join(d, "commitment_active.json"), [
        {"id": "s1", "statement": "stand one " + MARK, "scope": "x", "held_since": T0 + 800, "scans": 3,
         "cycle_id": "cycS", "load_bearing": True, "reaffirmed": 2},
        {"id": "s2", "statement": "stand two", "scope": "y", "held_since": T0 + 900, "scans": 1,
         "cycle_id": "cycAmb", "load_bearing": False}])
    _dump(os.path.join(d, "guidance_beliefs.json"), [
        {"id": "g1", "principle": PRINCIPLE, "captures": ["quote " + MARK], "why": "w", "scope": "s", "domain": "d",
         "entrenchment": 0.5, "confidence": 0.9, "corroboration_count": 2, "conflict_history": [{"a": 1}],
         "status": "promoted", "materialized": True, "source": "Travis", "first_ts": T0 + 4990, "last_ts": T0 + 6000},
        {"id": "g2", "principle": "another principle", "captures": [], "why": "w", "scope": "", "domain": "d",
         "entrenchment": 0.3, "confidence": 0.8, "corroboration_count": 1, "conflict_history": [],
         "status": "tentative", "materialized": False, "source": "Travis", "first_ts": T0 + 9000, "last_ts": T0 + 9000}])
    _dump(os.path.join(d, "identity_estate.json"), {"_what_this_is": "x", "seeded_ts": T0, "nodes": [
        {"id": "guidance_g1", "type": "value_earned", "text": PRINCIPLE, "weight": 0.6,
         "evidence": ["guidance_beliefs.json"], "first_ts": None, "last_ts": None, "source": "guidance"},
        {"id": "history_x", "type": "history", "text": "a history node", "weight": 0.4, "evidence": ["f_est"],
         "first_ts": T0, "last_ts": None, "source": "consolidation"}]})
    _dump(os.path.join(d, "procedures.json"), {"procedures": {"k:1": {
        "key": "k:1", "scope": "place", "statement": "how I do it " + MARK, "why_I_hold_it": "because",
        "held_since": T0, "rung": "occurred", "confidence": 0.4, "evidence": [{"ts": T0 + 300, "outcome": "ok"}],
        "defeaters": [], "durability": 1, "successes": 1, "failures": 0, "docks": 0, "days_ok": ["2026-12-01"]}},
        "archive": {}})
    _dump(os.path.join(d, "capability_beliefs.json"), {"some_domain": {
        "confidence": 0.5, "evidence_count": 4, "positive": 3, "negative": 1, "stability": 0.2, "accuracy": None,
        "calib_pairs": [[0.5, 1]], "domain_type": "skill", "last_tested": T0}})
    _dump(os.path.join(d, "frontier.json"), {"questions": [
        {"id": "q1", "q": "a question", "source": "self", "born": T0, "offers": 1, "encounters": 2, "status": "resolved",
         "asked_by": {"fragment_id": "f_est"}, "finding": "what I found " + MARK, "finding_title": "t",
         "finding_ts": T0 + 50, "toks": ["a", "question"]},
        {"id": "q2", "q": "an open question", "source": "self", "born": T0, "offers": 0, "encounters": 0,
         "status": "open", "asked_by": {}}]})
    _dump(os.path.join(d, "pursuits_active.json"), [
        {"id": "p1", "question": "what is it", "about": "it", "born": T0, "standing": "where I stand " + MARK,
         "thoughts": [THOUGHT, "short"], "established": ["one thing"], "open": "", "centroid": [0.1, 0.2],
         "recent_vecs": [[0.1, 0.2]], "advances": 2, "restates": 0, "last_touched": T0, "heat": 0.5,
         "status": "active", "cycle_id": "cycP", "coheres": 1, "scatters": 0}])
    db = sqlite3.connect(os.path.join(d, "memory", "nascence.db"))
    db.executescript("""
        create table memory_fragments (fragment_id text primary key, content text, timestamp real, origin text,
            importance real, derived_from text, source_type text, source_id text, encounter_id text,
            source_pass integer, abstraction_level integer, grounding text, replay_count integer default 0);
        create table memory_links (parent_id text, child_id text, link_type text, weight real, created real);
        create table memory_edges (edge_id integer primary key, src_kind text, src_id text, dst_kind text,
            dst_id text, edge_type text, weight real, provenance text, created real);
        create table memory_themes (theme_id text primary key, theme_name text, current_stance text, evolution text,
            epoch_count integer, last_updated real, member_epoch_ids text);
        create table memory_epochs (epoch_id text primary key, timestamp_start real, timestamp_end real);
        create table light_events (event_id text primary key, timestamp real, cycle_id text, source text);
        create table activity_events (id integer primary key, ts real, action_type text, target text, fragment_id text);
        create table source_state (kind text, id text, writer text, source_kind text, state text, confidence real,
            partial integer, sources text, ts real);
    """)
    F = [  # id, content, ts, origin, derived_from, source_type, encounter_id
        ("f_lived1", "said " + MARK, T0 + 15, "lived", "[]", None, None),
        ("f_lived2", "said later", T0 + 5000, "lived", "[]", None, None),
        ("f_th1", THOUGHT, T0 + 100, "inner_thought", "[]", None, None),
        ("f_src1", "source one", T0 + 20, "inner_thought", "[]", None, None),
        ("f_src2", "source two", T0 + 30, "inner_thought", "[]", None, None),
        ("f_wis", "a wisdom " + MARK, T0 + 1000, "consolidation", '["f_src1", "not_a_fragment"]', None, None),
        ("f_gist", "a gist", T0 + 1100, "gist", "[]", None, None),
        ("f_note", "a study note", T0 + 1200, "study", "[]", "study_note", "enc1"),
        ("f_read1", "a passage", T0 + 1150, "reading", "[]", "book", "enc1"),
        ("f_read2", "another passage", T0 + 1160, "reading", "[]", "book", "enc2"),
        ("f_ufg", "I understand: " + PRINCIPLE + " and more", T0 + 6100, "understanding_from_guidance", "[]", None, None),
        ("f_obs", "I looked", T0 + 200.5, "action", "[]", None, None),
        ("f_est", "kept", T0 + 40, "inner_thought", "[]", None, None),
        ("f_q", "an answer", T0 + 45, "inner_thought", "[]", None, None),
        ("f_q2", "for the open question", T0 + 46, "inner_thought", "[]", None, None),
        ("f_cyc", "made in the cycle", T0 + 60, "inner_thought", "[]", None, None),
        ("f_proc", "did it", T0 + 300.2, "action", "[]", None, None),
        ("f_jour", "a week", T0 + 2000, "journal_week", "[]", None, None)]
    db.executemany("insert into memory_fragments (fragment_id,content,timestamp,origin,derived_from,source_type,"
                   "encounter_id,importance,abstraction_level,grounding) values (?,?,?,?,?,?,?,0.5,0,'grounded')", F)
    db.executemany("insert into memory_links values (?,?,?,?,?)", [
        ("f_gist", "f_src2", "distilled_from", 0.7, T0), ("f_jour", "f_src1", "distilled_from", 0.5, T0),
        ("f_note", "f_note", "relates_to", 1.0, T0)])
    db.executemany("insert into memory_edges (src_kind,src_id,dst_kind,dst_id,edge_type) values (?,?,?,?,?)", [
        ("fragment", "f_q", "question", "q1", "answers"), ("fragment", "f_q2", "question", "q2", "answers"),
        ("fragment", "f_cyc", "cycle", "cycP", "made_from"), ("cycle", "cycS", "shadow_event", "x", "resolves")])
    db.execute("insert into memory_themes values ('th1','a theme',?,'evo',1,?,?)", ("my stance " + MARK, T0, '["ep1"]'))
    db.execute("insert into memory_epochs values ('ep1',?,?)", (T0, T0 + 150))
    db.executemany("insert into light_events values (?,?,?,?)", [
        ("e1", T0, "cycS", "resolved_complexity"), ("e2", T0 + 5000, "cycAmb", "integration"),
        ("e3", T0 + 7000, "cycAmb", "integration")])
    db.execute("insert into activity_events (ts,action_type,target,fragment_id) values (?,?,?,?)",
               (T0 + 201, "observe", "somewhere", "f_obs"))
    db.execute("insert into source_state values ('fragment','f_note','study','own_note','primary',0.8,0,'[]',?)", (T0,))
    db.commit()
    db.close()
    return d


def tree_hash(path):
    """One hash over every file name, size and content under a folder (to prove nothing there changed)."""
    h = hashlib.sha256()
    for root, dirs, files in os.walk(path):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(root, f)
            h.update(os.path.relpath(p, path).encode("utf-8"))
            with open(p, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()


EXPECT_EVIDENCE = {   # (claim id, fragment id) -> rule
    ("claim:estate:history_x", "f_est"): "row_names_fragment",
    ("claim:frontier:q1", "f_est"): "row_names_fragment",
    ("claim:fragments:f_wis", "f_src1"): "derived_from_column",
    ("claim:fragments:f_gist", "f_src2"): "distilled_from_link",
    ("claim:fragments:f_note", "f_read1"): "study_note_sitting",
    ("claim:frontier:q1", "f_q"): "frontier_edge",
    ("claim:pursuits:p1", "f_cyc"): "cycle_edge",
    ("claim:stands:s1", "f_lived1"): "cycle_light_lived",
    ("claim:pursuits:p1", "f_th1"): "pursuit_thought_text_equal",
    ("claim:guidance:g1", "f_lived2"): "guidance_first_ts_window",
    ("claim:procedures:k:1", "f_proc"): "procedure_evidence_ts",
}
