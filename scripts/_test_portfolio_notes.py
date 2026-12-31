"""core.portfolio_notes on temp files with stub calls. No model, never touches data/."""
import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import portfolio_notes as pn  # noqa: E402

now = time.time()
contacts = [
    {"ts": now - 90 * 86400, "kind": "i_wrote", "ref": ["letter", "old.md"], "text": "Too old."},
    {"ts": now - 300, "kind": "said_to_me", "ref": ["fragment", "a"], "text": "Are you there?"},
    {"ts": now - 290, "kind": "i_answered", "ref": ["fragment", "b"], "to": "a", "text": "Yes."},
    {"ts": now - 100, "kind": "i_wrote", "ref": ["letter", "new.md"], "text": "I looked at the cat."},
]
originals = pn.originals(contacts)
assert [o["key"] for o in originals] == ["letter:old.md", "fragment:a", "letter:new.md"]
assert "Travis said: Are you there?" in originals[1]["text"] and "I answered: Yes." in originals[1]["text"]


def reply(**kw):
    return {"points": [{"who": "me", "text": "p"}], "why": "", "asked": [], "differed": [], "answers": [], **kw}


async def run(replies, verdicts, d, running=lambda: True):
    asked = []

    async def call(system, user):
        asked.append(user)
        r = replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r, "stub"

    async def judge(system, user):
        return verdicts.pop(0), "stubjudge"

    s = await pn.attempt_portfolio_notes(running, contacts=contacts, out_dir=d, call=call, judge=judge,
                                         lane_free_fn=lambda: True, pause=0)
    return s, asked, pn.load(d)


async def main():
    d = Path(tempfile.mkdtemp())
    # first night: his question stays open, the second original fails, the judge is away
    s, _, book = await run([reply(asked=[{"who": "Travis", "text": "there?"}]), ValueError("x")], [None], d)
    assert book["originals"]["fragment:a"]["status"] == "awaiting_check"
    assert book["originals"]["letter:new.md"]["status"] == "failed"
    assert book["counts"]["before_start"] == 1 and book["counts"]["not_processed"] == 0
    assert [t["id"] for t in book["open_threads"]] == ["fragment:a#asked0"]
    # second night: the failed one is retried, shown the open question, and answers it; the old one is not redone
    s, asked, book = await run([reply(answers=[1, 9])], [True, False], d)
    assert len(asked) == 1 and "there?" in asked[0]
    assert book["originals"]["letter:new.md"]["attempts"] == 2
    assert book["originals"]["letter:new.md"]["notes"]["answers"] == ["fragment:a#asked0"]
    assert book["originals"]["fragment:a"]["status"] == "checked"
    assert book["originals"]["letter:new.md"]["status"] == "check_failed"
    assert len(book["open_threads"]) == 1, "an answer in notes the judge rejected closes nothing"
    # asleep no more: nothing is called
    d2 = Path(tempfile.mkdtemp())
    s, asked, book = await run([], [], d2, running=lambda: False)
    assert not asked and s["stopped"] == "sleep over" and book["counts"]["not_processed"] == 2
    # an unreadable notes file is left as it is
    (d2 / pn.NAME).write_text("{broken", encoding="utf-8")
    s = await pn.attempt_portfolio_notes(
        lambda: True, contacts=contacts, out_dir=d2, pause=0)
    assert s["stopped"].startswith("error") and (d2 / pn.NAME).read_text(encoding="utf-8") == "{broken"


asyncio.run(main())
print("portfolio notes ok")
