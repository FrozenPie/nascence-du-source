"""J-5840 (D-1399): own writing is not outside support. No model calls; isolated with job-queue/lab_env."""
import json, sqlite3, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from core import associative_recall as ar, balance, evidence_recall as ev, flow_switch, follow_own_material as own  # core first
from core import frontier, wandering
from core.memory import store
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
from lab_env import isolate


def check(sw: Path, value: bool):
    sw.write_text(json.dumps({own.WORLD_SWITCH: value}), encoding="utf-8")
    flow_switch._SWITCH_F = sw
    flow_switch._reset_cache()
    assert own.world_on() is value


with isolate(also=[(flow_switch, ["_SWITCH_F"])]) as lab:
    sw = Path(lab) / "switches_test.json"
    eps = [{"origin": "study", "content": "[My study note: 'X'] NOTE-BODY", "timestamp": time.time()},
           {"origin": "reading", "content": "[From 'B'] BOOK-BODY", "timestamp": time.time()}]
    res = {"episodes": eps, "outcome": "found"}

    check(sw, False)
    assert own.musing_mark("study", "x") == ""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE memory_fragments (content TEXT, input_type TEXT, origin TEXT, timestamp REAL)")
    db.executemany("INSERT INTO memory_fragments VALUES (?,?,'lived',1)", [
        ("[Travis said to me] hello there", None), ("Travis said this to me: hello there\nI answered: yes", "human"),
        ("Q: another thing\nA: ok", "human"), ("Q: unknown speaker\nA: ok", None),
        ("What set this turn going, from inside me (no one spoke): x\nI answered: y", "internal")])
    assert own.spoken_counts(db, 0) == (0, 0)
    assert balance._world_origins() == balance._WORLD
    assert frontier.grounded_sources() == frontier._GROUNDED_SOURCES
    assert wandering._outward_sql() == "('reading','research','study','essay','understanding')"
    assert own.MUSING_MARK not in ev.render("q", res) and "not outside support" not in ev.render("q", res)

    # (the switch cache is keyed on the path)
    sw = Path(lab) / "switches_on.json"       # a second file, so no 10 s read cache is reused
    check(sw, True)
    assert balance._world_origins() == ("reading", "research")
    assert frontier.grounded_sources() == ("reading", "curiosity")
    assert wandering._outward_sql() == "('reading','research')"
    for o, t in (("reading", "[From 'B'] x"), ("research", "[Looked up x"), ("lived", "[Travis said to me] hi"),
                 ("peer", "(a letter from John) x"), ("sound", "You hear x"), ("action", "I did this: x")):
        assert own.musing_mark(o, t) == "", (o, t)
    for o, t in (("study", "n"), ("essay", "e"), ("understanding", "u"), ("journal", "j"),
                 ("peer", "(my letter to John) x"), ("journal_week", "[my week 3] x")):
        assert own.musing_mark(o, t) == own.MUSING_MARK, (o, t)
    for o, t in (("night_thought", "n"), ("standing_insight", "s"), ("peer_reflection", "p"),
                 ("nature", "[My nature study] x"), ("lived", "Q: unknown speaker\nA: ok"),
                 ("lived", "What set this turn going, from inside me (no one spoke): x\nI answered: y")):
        assert own.musing_mark(o, t) == own.MUSING_MARK, (o, t)
    assert own.musing_mark("lived", "Travis said this to me: hi\nI answered: yo", "human") == own.RECORD_MARK
    assert own.musing_mark("lived", "Q: hi\nA: yo", "human") == own.RECORD_MARK
    assert own.their_words("lived", "Q: hi\nA: yo", "human") == "hi"
    assert own.spoken_counts(db, 0) == (2, 1)
    out = ev.render("q", res)
    head, tail = out.split("Also came back")
    assert "BOOK-BODY" in head and "NOTE-BODY" not in head and "NOTE-BODY" in tail
    only = ev.render("q", {"episodes": eps[:1], "outcome": "found"})
    assert "nothing from outside" in only and "NOTE-BODY" in only
    assert "study" in ar._GROUNDED_ORIGINS          # still recallable
    assert "study" in ev.WORLD_ORIGINS              # still short-listed
    balance.invalidate_shares_cache()

print("PASS own_writing_not_world")
