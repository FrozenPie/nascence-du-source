"""J-6430: oversized prompts go out in parts, nothing left out. Fake model caller, temp directories only."""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("NASCENCE_DATA_DIR", tempfile.mkdtemp(prefix="j6430_"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import prompt_split  # noqa: E402


def _diary(deeds, limit, fail_on=None):
    calls = []

    async def ask(user):
        calls.append(user)
        return {} if len(calls) == fail_on else {"entry": f"entry {len(calls)}"}

    lead, extras, close = "LEAD:", "\n\nFELT", "CLOSE"
    user = lead + "\n  - " + "\n  - ".join(deeds) + extras + close
    data = asyncio.run(prompt_split.day_entries(ask, user, limit=limit, reserve=20, lead=lead, deeds=deeds,
                                                extras=extras, close=close))
    return user, calls, data


def test_under_budget_is_one_identical_call():
    user, calls, data = _diary(["read a book", "walked"], limit=10_000)
    assert calls == [user] and data == [{"entry": "entry 1"}]


def test_over_budget_carries_every_deed_whole_and_keeps_each_part():
    deeds = [f"deed number {i} " + "x" * 40 for i in range(20)]
    _, calls, data = _diary(deeds, limit=300)
    assert len(calls) > 1 and all(len(c) <= 300 for c in calls)
    assert [d for d in deeds for c in calls if f"- {d}\n" in c] == deeds
    assert [("FELT" in c) for c in calls] == [False] * (len(calls) - 1) + [True]
    # D-1630: one entry per part, and no call reads the entries back to merge them
    assert data == [{"entry": f"entry {i}"} for i in range(1, len(calls) + 1)]
    assert not any("entry 1" in c for c in calls)


def test_failed_part_gives_no_entry():
    _, calls, data = _diary(["a" * 200, "b" * 200], limit=300, fail_on=2)
    assert data == [] and len(calls) == 2


def _choose(blocks, limit):
    calls = []

    async def ask(user, numbers):
        calls.append(user)
        return max(numbers)

    won = asyncio.run(prompt_split.choose(ask, blocks, limit=limit, reserve=10))
    return calls, won


def test_choice_under_and_over_budget():
    blocks = {n: f"Chapter {n}: " + "y" * 90 for n in range(1, 7)}
    calls, _ = _choose(blocks, 10_000)
    assert calls == ["\n\n".join(blocks.values())]
    calls, won = _choose(blocks, 250)
    assert won == 6 and all(len(c) <= 250 for c in calls)
    assert all(any(b in c for c in calls) for b in blocks.values())


def test_write_entry_splits_a_long_day(monkeypatch, tmp_path):
    from core import journal
    from core.memory import store

    deeds = [f"tended bed {i} " + "z" * 2000 for i in range(12)]
    monkeypatch.setattr(journal, "_JOURNAL_DIR", tmp_path)
    monkeypatch.setattr(journal, "_DAY_STATE_F", tmp_path / ".state.json")
    monkeypatch.setattr(journal, "_ENTRY_DEEDS_LOG", tmp_path / "deeds.jsonl")
    monkeypatch.setattr(journal, "_deeds_since", lambda since: list(deeds))
    monkeypatch.setattr(journal, "_frontier_note", lambda since: None)
    monkeypatch.setattr(journal, "_felt_line", lambda state, since, now: "\n\nFELT\n\n")
    monkeypatch.setattr(journal, "_products_block", lambda since: "")
    monkeypatch.setattr(journal, "_record_day_sources", lambda fid, since: None)
    kept, likes = [], []
    monkeypatch.setattr(store, "store_fragment", lambda **kw: kept.append(kw["content"]) or "fake")
    from core import affections
    monkeypatch.setattr(affections, "record_likes", lambda date, liked: likes.extend(liked))
    monkeypatch.setattr(prompt_split, "cap_chars", lambda urls: len(journal.JOURNAL_SYS) + 3 * 768 + 2500)
    calls = []

    async def fake(urls, system, user, **kw):
        assert system == journal.JOURNAL_SYS
        calls.append(user)
        return {"entry": f"I tended the beds, part {len(calls)}.", "liked": ["the beds", f"bed {len(calls)}"]}

    path = asyncio.run(journal.write_entry(fake, ["http://fake"], None))
    assert path is not None and path.parent == tmp_path
    n = len(calls)
    assert n > 1
    book = path.read_text(encoding="utf-8")
    assert all(f"the day (part {i} of {n})*" in book and f"part {i}." in book for i in range(1, n + 1))
    assert kept == [f"(my journal) I tended the beds, part {i}." for i in range(1, n + 1)]
    assert likes == ["the beds"] + [f"bed {i}" for i in range(1, n + 1)]
    assert all(sum(d in c for c in calls) == 1 for d in deeds)
