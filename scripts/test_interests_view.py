"""J-5712: temp-path tests for core/interests_view.py. No model, no live store."""
import datetime as dt
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import interests_view as iv  # noqa: E402

NOW = dt.datetime(2026, 12, 1, 12).timestamp()
D = 86400


def one_group(texts):
    return [0] * len(texts)


def act(ago, kind, text="oystercatcher nesting", state=None):
    return iv._act(NOW - ago * D, kind, text, state, kind == "asked")


def main():
    b = lambda acts, exp=(), g=one_group, **kw: iv.build(list(acts), list(exp), set(), NOW, g, **kw)
    # threshold: 3 days and 2 kinds
    assert not b([act(1, "asked"), act(2, "asked"), act(3, "asked")])
    assert not b([act(1, "asked"), act(2, "wrote")])
    three = [act(1, "asked"), act(2, "wrote"), act(3, "asked")]
    assert b(three)[0]["days"] == 3 and b(three)[0]["share"] == iv.MAX_SHARE
    # volume within a day does not grow the weight
    assert b(three + [act(1, "asked")] * 20)[0]["weight"] == b(three)[0]["weight"]
    # reading counts only when his own act follows on a later day within 7 days
    two = [act(1, "asked"), act(2, "wrote")]
    assert b(two, [act(5, "exposure")])[0]["days"] == 3
    assert not b(two, [act(0, "exposure")])
    assert not b(two, [act(12, "exposure")])
    # settled 'no' lowers the pull; boredom drains by nearness only when bored
    no = [act(1, "asked", state="settled_no"), act(2, "wrote"), act(3, "asked")]
    assert b(no)[0]["weight"] < b(three)[0]["weight"]
    assert b(three, boredom_level=0.0, nearness=lambda s: 1.0)[0]["weight"] == b(three)[0]["weight"]
    assert b(three, boredom_level=0.5, nearness=lambda s: 1.0)[0]["weight"] == b(three)[0]["weight"] * 0.5
    # at most one self subject
    two_selves = [act(a, k, t) for t in ("my identity", "self consciousness")
                  for a, k in ((1, "asked"), (2, "wrote"), (3, "asked"))]
    by_text = lambda ts: [int("identity" in t) for t in ts]
    assert len(b(two_selves, g=by_text)) == 1

    with tempfile.TemporaryDirectory(prefix="J-5712_") as tmp:
        data = Path(tmp)
        (data / "Study").mkdir()
        (data / "memory").mkdir()
        (data / "frontier.json").write_text(json.dumps({"questions": [
            {"q": "How do birds nest?", "source": "asked", "born": NOW - D, "status": "open"},
            {"q": "node question", "source": "curiosity", "born": NOW - D, "status": "open"}]}), encoding="utf-8")
        for name, title in (("WORK_20261020_1000_a", "Old Piece"), ("WORK_20261130_1000_b", "Old Piece (Part II)"),
                            ("WORK_20261129_1000_c", "Nesting"), ("WORK_20261130_1100_d", "A Letter to Travis")):
            (data / "Study" / f"{name}.md").write_text(f"# {title}\n\nBODYWORD\n", encoding="utf-8")
        (data / "book_selection_log.jsonl").write_text("".join(json.dumps(
            {"ts": NOW - D, "reason": r, "title": t, "subject": "x"}) + "\n"
            for r, t in (("browse_pick", "The Birds"), ("explore", "Sampler Book"))), encoding="utf-8")
        with open(data / "book_selection_log.jsonl", "a", encoding="utf-8") as fh:    # J-6362: engine pick, not his
            fh.write(json.dumps({"ts": NOW - D, "reason": "browse_pick", "route": "engine", "title": "Engine Book",
                                 "subject": "x"}) + "\n")
        con = sqlite3.connect(data / "memory" / "nascence.db")
        con.execute("create table memory_fragments (origin, source_type, timestamp, content)")
        con.executemany("insert into memory_fragments values (?,?,?,?)", [
            ("research", None, NOW - D, "[Looked up: 'Plover' (asked by him: plover)] text"),
            ("research", None, NOW - D, "[Looked up: 'Shock' (external shock)] text"),
            ("reading", None, NOW - D, "[From 'The Birds'] text"),
        ] + [("inner_thought", None, NOW - i * D, "silence again") for i in range(1, 11)])
        con.commit()
        con.close()
        c = iv.collect(data, NOW)
        texts = sorted(a["text"] for a in c["acts"])
        assert texts == ["How do birds nest?", "Nesting", "Plover", "The Birds x"], texts
        assert "silence" in c["everyday"] and len(c["exposure"]) == 1 and not c["missing"], c
        assert iv.collect(data / "nowhere", NOW)["missing"]
    print("OK")


if __name__ == "__main__":
    main()
