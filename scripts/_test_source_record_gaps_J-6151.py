"""J-6151 / F-7166: the source-recording gaps. Isolated empty db, temp stores, no model calls.

Run: python "scripts/_test_source_record_gaps_J-6151.py"
"""
import importlib
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
from core import closure, flow_switch, follow_line, frontier, source_record, study  # noqa: E402
from core.memory import store  # noqa: E402
import run_nascence  # noqa: E402  (scripts/ is sys.path[0])
assert Path(core.__file__).resolve().parent == ROOT / "core", core.__file__
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402


def row(kind, ident):
    with store._connect() as c:
        r = c.execute("SELECT writer, source_kind, state, confidence, partial, sources FROM source_state "
                      "WHERE kind=? AND id=?", (kind, ident)).fetchone()
    return None if r is None else (r[0], r[1], r[2], r[3], r[4], [tuple(s[:2]) for s in json.loads(r[5])])


def newest(origin):
    with store._connect() as c:
        return c.execute("SELECT fragment_id FROM memory_fragments WHERE origin=? ORDER BY rowid DESC", (origin,)).fetchone()[0]


class State:
    class affect:
        valence = arousal = surprise = 0.0
    conversation_history = [{"human": "hello", "entity": "hi", "cycle": "cy1"},
                            {"human": "again", "entity": "yes", "cycle": "cy2"}]


with lab_env.isolate(db="empty", also=[(frontier, ["_F"]), (study, ["STUDY_DIR"]), (run_nascence, ["CONV_STATE_PATH"]),
                                       (follow_line, ["PENDING_F", "SHADOW_LOG", "CONS_QUOTA_LOG"])]):
    store._embed = lambda *_a, **_k: None
    flow_switch.on = lambda n: n in ("source_record", "own_origins")
    follow_line.FOLLOW_LINE_OFFLOAD = False
    follow_line._publish = follow_line._ride = lambda *_a, **_k: None
    follow_line._pending_load_once = lambda: None

    # 1. an unmet return's finding names the follow_return it is, though its asked-age words were refreshed
    g = store.store_fragment("a ground", origin="inner_thought", context_stamp=False)
    frontier._save({"questions": [{"id": "q1", "q": "why do reeds bend", "status": "open"}]})
    text = "Something you asked just now: why do reeds bend. Does it hold?"
    ent = {"source": "asked", "ts": 0, "kind": "question"}
    cargo = {"grounds": [{"fragment_id": g}]}
    follow_line._record_return_sources("q1", text, cargo)
    follow_line._place_pending("q1", text, ent, cargo, {})
    ref = follow_line._return_ref("q1", text)
    assert row("follow_return", ref), "return not recorded"
    follow_line._expire("q1", "ttl")
    q = frontier.get("q1")
    assert q["finding"] != text, "the age words did not change: the test is not testing the rewrite"
    got = row("finding", f"q1@{q['finding_ts']}")
    assert got[1] == "retelling" and got[5] == [("question", "q1"), ("follow_return", ref)], got
    # a record from before this change (no source_ref) still resolves from its text as built
    frontier._save({"questions": [{"id": "q2", "q": "why", "status": "open"}]})
    follow_line._record_return_sources("q2", text, cargo)
    follow_line._PENDING["q2"] = {"ts": 0, "text": text, "ent": ent, "cargo": cargo, "judged": {}}
    follow_line._expire("q2", "ttl")
    q = frontier.get("q2")
    assert ("follow_return", follow_line._return_ref("q2", text)) in row("finding", f"q2@{q['finding_ts']}")[5]
    # a text with no return row adds nothing
    frontier._save({"questions": [{"id": "q3", "q": "why", "status": "open"}]})
    follow_line._PENDING["q3"] = {"ts": 0, "text": "never recorded", "ent": {}, "cargo": {}, "judged": {}}
    follow_line._expire("q3", "ttl")
    q = frontier.get("q3")
    assert row("finding", f"q3@{q['finding_ts']}")[5] == [("question", "q3")]

    # 2. a WORK piece names the memories the writer was given
    assert study.write_tablet("Reeds", "I set down what I hold about reeds. " * 3, prefix="WORK", sources=[g, None])
    got = row("fragment", newest("work"))
    assert got[1:3] == ("own_note", "recorded") and got[4] == 1 and got[5] == [("fragment", g)], got
    assert study.write_tablet("Reeds two", "I set down what I hold about reeds again. " * 3, prefix="WORK")
    assert row("fragment", newest("work"))[2] == "not_recorded"

    # 3. a session summary names its turns
    run_nascence._save_conversation_state(State(), "Du")
    got = row("fragment", newest("session_summary"))
    assert got[1:3] == ("retelling", "recorded") and got[4] == 0 and got[5] == [("cycle", "cy1"), ("cycle", "cy2")], got

    # 4. a closure's seed id is typed, not unknown_ref
    for seed_kind, want in (("frontier", "question"), ("commitment", "commitment")):
        fid = closure._write_live(closure.would_be_fragment("line", seed_kind, f"{seed_kind[:4]}0123abcd", f"I hold {seed_kind}.", "j"))
        assert row("fragment", fid)[5] == [(want, f"{seed_kind[:4]}0123abcd")], row("fragment", fid)

    # 5. a failing recorder is said at WARNING, once per site
    seen: list = []

    class Catch(logging.Handler):
        def emit(self, r):
            seen.append(r.levelno)

    source_record.logger.addHandler(Catch())
    source_record.logger.setLevel(logging.DEBUG)

    def boom():
        raise RuntimeError("no db")

    real_open, source_record._open = source_record._open, boom
    source_record._WARNED.clear()
    assert not source_record.record("fragment", "x") and not source_record.record("fragment", "y")
    assert seen == [logging.WARNING, logging.DEBUG], seen
    seen.clear()
    source_record.on_write("z", "study", derived_from=5)
    source_record.on_write("z", "study", derived_from=5)
    assert seen == [logging.WARNING, logging.DEBUG], seen
    source_record._open = real_open

print("J-6151 source record gaps: all checks passed")
