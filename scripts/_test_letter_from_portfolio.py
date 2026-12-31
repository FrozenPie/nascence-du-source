"""attempt_letter_from_portfolio with stub calls. No model, never touches data/."""
import asyncio
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["NASCENCE_FLOW_PORTFOLIO_LETTERS"] = "1"
from nodes.idle_thought import attempt_letter_from_portfolio as m  # noqa: E402

now = time.time()
contacts = [{"ts": now - 100, "kind": "i_wrote", "ref": ["letter", "a.md"], "text": "The whole old letter."},
            {"ts": now - 50, "kind": "said_to_me", "ref": ["fragment", "f"], "text": "Did the cat come back?"}]
note = {"points": [{"who": "me", "text": "noted point"}], "why": "", "asked": [], "differed": [], "answers": []}
book = {"originals": {"letter:a.md": {"status": "checked", "original_ts": now - 100, "notes": note}}}
urls = ["http://127.0.0.1:11433"]


async def run(choice, book=book):
    seen, rows = [], []

    async def choose(u, s, user):
        seen.append(user)
        return choice

    async def write(u, s, user):
        seen.append(user)
        return {"letter": "new letter"}

    got = await m.attempt_letter_from_portfolio(urls, "a thought", contacts=contacts, book=book, choose=choose,
                                                write=write, record=rows.append)
    return got, seen, rows


async def main():
    got, seen, rows = await run({"write": True, "kind": "tell", "matter": "the cat", "originals": [1, 7],
                                 "backing": [{"text": "saw it", "original": 0}]})
    assert got == {"letter": "new letter"} and rows[-1]["outcome"] == "written"
    assert "noted point" in seen[0] and "Did the cat come back?" in seen[0] and "The whole old letter." not in seen[0]
    assert "The whole old letter." not in seen[1] and "I said: noted point" in seen[1]
    assert "my own thought, not checked" in seen[1] and rows[-1]["said_before"] == 0
    contacts.append({"ts": now - 10, "kind": "i_wrote", "ref": ["letter", "b.md"], "text": "Sent after the notes."})
    _, seen, _ = await run({"write": False})
    assert "Sent after the notes." in seen[0]
    contacts.pop()
    note["about"] = ["Only my own saying."]
    book["originals"]["fragment:f"] = {"status": "checked", "original_ts": now - 50,
                                       "notes": dict(note, about=["They ask after the cat first."])}
    calls = []

    async def choose(u, system, user):
        calls.extend([system, user])
        return {"write": True, "kind": "ask", "matter": "m", "originals": [1]}

    async def write(u, system, user):
        calls.extend([system, user])
        return {"letter": "x"}

    await m.attempt_letter_from_portfolio(urls, "a thought", contacts=contacts, book=book, choose=choose,
                                          write=write, record=lambda r: None, name="Darwin")
    assert "Travis" not in "".join(calls) and "{name}" not in "".join(calls)
    assert all("They ask after the cat first." in c for c in (calls[1], calls[3]))
    assert "that is a valid answer" in calls[0]
    assert "Only my own saying." not in "".join(calls)
    del book["originals"]["fragment:f"]
    got, seen, _ = await run({"write": False, "why_not": "nothing yet"})
    assert got == {"letter": ""} and len(seen) == 1
    got, seen, _ = await run({"write": True}, book={"originals": {}})
    assert got is None and not seen
    os.environ["NASCENCE_FLOW_PORTFOLIO_LETTERS"] = "0"
    got, seen, _ = await run({"write": True})
    assert got is None and not seen


asyncio.run(main())
print("letter from portfolio ok")
