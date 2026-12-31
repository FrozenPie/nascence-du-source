"""core/source_record.py: isolated empty db, no model calls. LAB_ALLOW_CONTENTION=1 is fine.

Run: python scripts/_test_source_record.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (challenge_return, frontier, memory_edges, retraction_ledger, source_record, study_note,  # noqa: E402
                  flow_switch)
from core.memory import store  # noqa: E402
from nodes.idle_thought.after_thought_sources import after_thought_sources  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parent))
import source_coverage  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402


def row(kind, ident):
    with store._connect() as c:
        r = c.execute("SELECT writer, source_kind, state, confidence, partial, sources FROM source_state "
                      "WHERE kind=? AND id=?", (kind, ident)).fetchone()
    return None if r is None else (r[0], r[1], r[2], r[3], r[4], [tuple(s[:2]) for s in json.loads(r[5])])


with lab_env.isolate(db="empty", also=[(challenge_return, ["_STORE"]), (retraction_ledger, ["_LEDGER"]),
                                       (frontier, ["_F"] if hasattr(frontier, "_F") else [])]):
    store._embed = lambda *_a, **_k: None
    real_on = flow_switch.on

    flow_switch.on = lambda n: False
    off = store.store_fragment("off", origin="sound", context_stamp=False)
    with store._connect() as c:
        assert not c.execute("SELECT 1 FROM sqlite_master WHERE name='source_state'").fetchone()

    flow_switch.on = lambda n: n in ("source_record", "challenge_keep")
    a = store.store_fragment("a wren sang", origin="sound", context_stamp=False)
    b = store.store_fragment("a thought", origin="inner_thought", context_stamp=False)
    assert row("fragment", a)[1:5] == ("percept", "primary", 0.95, 0)
    assert row("fragment", b)[2:4] == ("not_recorded", None)
    assert row("fragment", b)[0].startswith("__main__.")
    d = store.store_fragment("summary", origin="consolidation", derived_from=[a, "nowhere"], context_stamp=False)
    got = row("fragment", d)
    assert got[1] == "retelling" and got[2] == "recorded" and got[5] == [("fragment", a), ("unknown_ref", "nowhere")]
    assert got[3] < 1
    with store._connect() as c:
        assert c.execute("SELECT COUNT(*) FROM memory_edges WHERE src_id=? AND edge_type='made_from'", (d,)).fetchone()[0] == 2
    assert memory_edges.edge_aware_neighbors([d]) in ([], {}), "recall must not walk made_from"

    t = store.store_founder_utterance("hello", context_stamp=False)
    assert row("fragment", t)[1:3] == ("said_to_me", "recorded") and ("person", "travis") in row("fragment", t)[5]

    class Node:
        _src_recall_ids = [a]
    after_thought_sources(Node(), b)
    assert row("fragment", b)[2] == "recorded" and row("fragment", b)[4] == 1

    study_note._record_sources(b, "Birds", [{"encounter_id": "e1"}])
    assert ("book", "Birds") in row("fragment", b)[5] and ("encounter", "e1") in row("fragment", b)[5]

    assert challenge_return.keep("I do not think that is so.", "cyc1", now=1000.0)
    assert row("challenge", "ts-1000000")[5] == [("person", "travis"), ("cycle", "cyc1")]

    retraction_ledger.retract("the moon is cheese", "human correction", "rock", source="human")
    ts = repr(json.loads(retraction_ledger._LEDGER.read_text(encoding="utf-8").splitlines()[0])["ts"])
    assert row("retraction", ts)[1] == "human" and row("retraction", ts)[4] == 1
    assert retraction_ledger.retire("moon", by="test")
    assert ("withdrawn_by", "test") in row("retraction", ts)[5]

    data = {"questions": [{"id": "q1", "q": "why?", "status": "open"}]}
    frontier._load, frontier._save = lambda: data, lambda d: None
    assert frontier.attach_lookup_finding("q1", "Wren", "text", url="https://x.example/wren")
    got = row("finding", "q1@%s" % data["questions"][0]["finding_ts"])
    assert got[1] == "outside_text" and got[5] == [("question", "q1"), ("url", "https://x.example/wren")]

    rep = source_coverage.coverage(store.DB_PATH)
    assert sum(v["writes"] for v in rep["writers"].values()) >= 6
    assert any(v["no row"] for v in rep["writers"].values()), "the switch-off write shows as no row"
    flow_switch.on = real_on
print("OK")
