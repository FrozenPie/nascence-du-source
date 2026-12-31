"""core/creation_facts_detail.py (J-5989): isolated empty db, no model calls, no live data. Run: python scripts/_test_J-5989_creation_facts_detail.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import creation_facts, creation_facts_detail as cfd, flow_switch, source_record  # noqa: E402  (core BEFORE lab_env)
from core.memory import store  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

assert Path(cfd.__file__).resolve().parents[1] == Path(__file__).resolve().parents[1], cfd.__file__

with lab_env.isolate(db="empty"):
    store._embed = lambda *_a, **_k: None
    flow_switch.on = lambda n: False
    cfd.thought_began()
    cfd.formed("stand", "s0", "a thought")
    cfd.letter("x1", "sent")
    cfd.thought_stored("t0", "key0")
    with store._connect() as c:
        for t in ("creation_facts", "creation_facts_detail"):
            assert not c.execute("SELECT 1 FROM sqlite_master WHERE name=?", (t,)).fetchone(), "off must create nothing"

    flow_switch.on = lambda n: n == "creation_facts"
    # an idle thought: began -> hypothesis formed BEFORE the thought is stored -> linked when stored, with prompt key
    cfd.thought_began()
    cfd.formed("hypothesis", "inf_1")
    assert cfd.read("hypothesis", "inf_1") == {}, "unknown thought id must not be guessed"
    tid = store.store_fragment("I wonder about the cup", origin="inner_thought", context_stamp=False)
    cfd.thought_stored(tid, cfd.IDLE_THOUGHT_PROMPT_KEY)
    source_record.thought_stored(tid, "I wonder about the cup")
    assert cfd.read("hypothesis", "inf_1") == {"formed_by_thought": tid}, cfd.read("hypothesis", "inf_1")
    assert cfd.read("fragment", tid) == {"prompt_key": cfd.IDLE_THOUGHT_PROMPT_KEY}
    assert creation_facts.read("hypothesis", "inf_1")["site"].endswith("<module>"), creation_facts.read("hypothesis", "inf_1")
    # formed AFTER the thought is stored (no text -> current thought)
    cfd.formed("hypothesis", "inf_2")
    assert cfd.read("hypothesis", "inf_2") == {"formed_by_thought": tid}
    # stand: found by exact text; a different text stays unknown
    cfd.formed("stand", "s1", "I wonder about the cup")
    assert cfd.read("stand", "s1") == {"formed_by_thought": tid}
    cfd.formed("stand", "s2", "some other text")
    assert cfd.read("stand", "s2") == {} and creation_facts.read("stand", "s2") is not None
    # a new thought forgets the old id
    cfd.thought_began()
    cfd.formed("hypothesis", "inf_3")
    assert cfd.read("hypothesis", "inf_3") == {}
    # guidance belief
    cfd.guidance_belief({"id": "g1", "source_fragment_ids": ["f9"]}, {"cycle_id": "cycX"})
    assert cfd.read("guidance_belief", "g1") == {"exchange_cycle_id": "cycX", "said_fragments": '["f9"]'}
    # J-6302: what the stand's own thought was about, and whether it carried an intention
    cfd.thought_tags("I will mend the net.", "reading a book", "go to the shed")
    cfd.thought_tags("The tide is late.", "", None)
    cfd.stand_shape("s1", "I will mend the net", "I will mend the net.")
    cfd.stand_shape("s2", "The tide is late", "The tide is late.")
    cfd.stand_shape("s3", "Unheard", "a thought never tagged")
    assert cfd.read("stand", "s1")["thought_about"] == "reading a book"
    assert cfd.read("stand", "s1")["same_thought_intention"] == "yes"
    assert cfd.read("stand", "s2")["same_thought_intention"] == "no" and "thought_about" not in cfd.read("stand", "s2")
    assert "same_thought_intention" not in cfd.read("stand", "s3")
    # letters; first write wins
    cfd.letter("L1", "sent"); cfd.letter("L1", "received"); cfd.letter("L2", "received"); cfd.letter("L3", "bogus")
    assert cfd.read("fragment", "L1") == {"direction": "sent"} and cfd.read("fragment", "L2") == {"direction": "received"}
    assert cfd.read("fragment", "L3") == {}
    # peers helper stores the unresolved letter and flags it
    from core import peers
    fid = peers.store_unresolved_inbound("hello friend")
    assert cfd.read("fragment", fid) == {"direction": "received"}
    # fail-open on junk
    cfd.formed("stand", None); cfd.guidance_belief(None, None); cfd.thought_stored(None)
print("ok")
