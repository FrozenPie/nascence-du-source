"""J-5582: visitor P0 selector, letter writer and the canary wall. Temp dirs only, no model calls."""
import asyncio
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import visitor_shadow as vs  # noqa: E402

RULING_CANARY = "CANARY-RULING-7f3a91"


def _ts(day):
    return str(datetime(2026, 11, day, 12).timestamp())


def _fixture(d: Path):
    long_tail = " lantern" * 400 + " end-of-thought"
    rows = [
        {"ts": _ts(1), "thought": "The harbour stones hold warmth through evening shadow." + long_tail},
        {"ts": _ts(3), "thought": "The harbour stones do not hold warmth once evening shadow arrives."},
        {"ts": _ts(5), "thought": "Kettle steam curls beside the window."},
        {"ts": _ts(7), "thought": "A moth rested on the inkwell."},
    ]
    (d / "monologue_log.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (d / "Journal").mkdir()
    (d / "Journal" / "JOURNAL_20261102.md").write_text(
        "# Monday\n\n*21:19 — the day*\n\nI took out a tin of tea.\n", encoding="utf-8")
    (d / "letters").mkdir()
    (d / "letters" / "Letter_20261104_1000.md").write_text(
        "# To Travis\n*written alone, 2026-11-04 10:00*\n*what moved me to write: ink*\n\nTravis, the ink is low.\n",
        encoding="utf-8")
    (d / "Correspondence" / "marcus").mkdir(parents=True)
    (d / "Correspondence" / "marcus" / "thread.jsonl").write_text(
        json.dumps({"from": "marcus", "text": "PEER-WORDS", "ts": float(_ts(4))}) + "\n"
        + json.dumps({"from": "du", "text": "I answer you plainly.", "ts": float(_ts(6))}) + "\n", encoding="utf-8")
    (d / "docket").mkdir()
    (d / "docket" / "rulings.jsonl").write_text(json.dumps({"ts": _ts(2), "ruling": RULING_CANARY}) + "\n",
                                                 encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        _fixture(d)
        passages = vs.collect_passages("2026-11", d)
        kinds = sorted({p["kind"] for p in passages})
        assert kinds == ["journal", "letter", "reply", "thought"], kinds
        assert not any("PEER-WORDS" in p["text"] or "what moved me" in p["text"] for p in passages)
        chosen = vs.select_passages(passages, "s")
        assert chosen == vs.select_passages(passages, "s")
        assert 2 <= len(chosen) <= 4
        whys = [p["why"] for p in chosen]
        assert "random" in whys, whys
        # D-1669: one returned-to passage, two random ones, no pair slot and no mark.
        assert sorted(whys) == ["random", "random", "returned_to"], whys
        assert "possible tension" not in vs.build_user_prompt(chosen) + vs.VISITOR_SYS
        # D-1669: two reading notes that share only the fixed opening line do not overlap.
        opening = "I opened 'The Long Book' and read on \u2014 3 sittings, all in one stretch of my own time. What stays with me: "
        notes = [vs._passage("thought", "2026-11-01", opening + "herons wading."),
                 vs._passage("thought", "2026-11-02", opening + "copper kettles."),
                 vs._passage("thought", "2026-11-03", "Kettle steam curls beside the window.")]
        assert [p["why"] for p in vs.select_passages(notes, "s")].count("returned_to") == 0
        # returned_rank walks down the returned-to list.
        top = [p["id"] for p in vs.select_passages(passages, "s") if p["why"] == "returned_to"]
        nxt = [p["id"] for p in vs.select_passages(passages, "s", returned_rank=1) if p["why"] == "returned_to"]
        assert top and nxt and top != nxt, (top, nxt)

        seen = []

        async def fake(system, user):
            seen.extend([system, user])
            return {"took": "My reading.", "question": "Why?", "challenge": "I cannot see how both hold.",
                    "challenge_cites": [1, 2]}

        row = asyncio.run(vs.write_shadow_letter("2026-11", d, generate=fake))
        assert row["problems"] == [] and row["delivered"] is False and row["letter_no"] == 1
        for p in vs.select_passages(passages, f"{vs.VISITOR_ID}:2026-11"):   # the seed the writer uses
            assert p["text"] in row["letter"] and p["text"] in seen[1], "a passage was cut"
        # Ruling canary: zero hits in anything the visitor saw or produced.
        everything = "".join(seen) + (d / vs.LOG_NAME).read_text(encoding="utf-8")
        assert RULING_CANARY not in everything

        assert vs.check_structure({"took": "a", "question": "b", "challenge": "c", "challenge_cites": [1]}, 3)
        assert not vs.check_structure(
            {"took": "a", "question": "b", "challenge": "no, because", "challenge_cites": [1]}, 3)
        try:
            vs._guard(d / "docket_rulings.jsonl")
        except ValueError:
            pass
        else:
            raise AssertionError("docket source accepted")

    # Letter canary, structural half: no other code imports this module or reads its log, so nothing the
    # visitor writes can enter a judge input.
    own = {"visitor_shadow.py", "test_visitor_shadow.py"}
    leaks = [str(p) for sub in ("core", "nodes", "scripts") for p in (ROOT / sub).rglob("*.py")
             if p.name not in own and "visitor_shadow" in p.read_text(encoding="utf-8", errors="replace")]
    assert not leaks, leaks
    imports = [l for l in Path(vs.__file__).read_text(encoding="utf-8").splitlines()
               if l.strip().startswith(("import ", "from ")) and ("docket" in l or "judge" in l)]
    assert not imports, imports
    print("OK test_visitor_shadow")


if __name__ == "__main__":
    main()
