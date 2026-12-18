"""source_record in the later writers: isolated empty db, no model calls. LAB_ALLOW_CONTENTION=1 is fine.

Run: python scripts/_test_source_record_writers.py
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import activity_memory, cycle_fragment, flow_switch, journal, skill_musings, source_record  # noqa: E402
from core.memory import store  # noqa: E402
from nodes.idle_thought.after_thought_sources import after_thought_sources, seed_part_sources  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402


def refs(fid):
    with store._connect() as c:
        r = c.execute("SELECT sources FROM source_state WHERE kind='fragment' AND id=?", (fid,)).fetchone()
    return [tuple(s[:2]) for s in json.loads(r[0])] if r else None


with lab_env.isolate(db="empty"):
    store._embed = lambda *_a, **_k: None
    activity_memory._embed = lambda *_a, **_k: None
    flow_switch.on = lambda n: n == "source_record"
    new = lambda text, origin="inner_thought": store.store_fragment(text, origin=origin, context_stamp=False)

    a, b = new("a wren"), new("a stone")
    parts = ["A different memory, surfacing: a wren", "rain on the roof", "A question lingering in you: why?",
             "Right now: a knock"]
    node = NS(_src_recall_ids=[], _fl_delivered=None, _train_thread="")
    source_record.moved_by_thought(a)                       # left over from an unstored thought: dropped
    seed_part_sources(node, NS(recent_dreams=[]), parts, {"divergent_id": a, "_sml": "rain on the roof",
                                                          "_tline": "dropped by the gate"})
    letter = new("my letter", "letter")
    source_record.moved_by_thought(letter)
    thought = new("I think so")
    after_thought_sources(node, thought, "I think so")
    got = refs(thought)
    assert ("fragment", a) in got and ("seed_part", "smell") in got and ("seed_part", "lingering_question") in got, got
    assert ("seed_part", "witnessed_event") in got and ("seed_part", "thermal") not in got
    assert refs(letter) == [("fragment", thought)] and refs(a) == []
    assert source_record.last_thought_ref("I think so") == ("fragment", thought)
    assert source_record.last_thought_ref("something else") is None

    c = new("a cycle", "lived")
    cycle_fragment.record_sources(NS(cycle_id="cy1", memory_fragments=[NS(fragment_id=b)]), c)
    assert refs(c) == [("cycle", "cy1"), ("fragment", b)], refs(c)

    d = activity_memory.record("practice", "arithmetic")
    assert activity_memory.record("practice", "arithmetic") == d
    assert [k for k, _ in refs(d)] == ["activity_event"] * 2, refs(d)

    j = new("(my journal) x", "journal")
    journal._record_day_sources(j, 0.0)
    assert ("fragment", d) in refs(j)

    seen = []
    skill_musings.keep_musing(lambda **kw: seen.append(store.store_fragment(context_stamp=False, **kw)) or seen[-1],
                              "drift", [b, None])
    assert refs(seen[0]) == [("fragment", b)]
    assert all("fragment_id" in r for r in store.recent_lived_inputs(since_ts=0, limit=5))
print("OK")
