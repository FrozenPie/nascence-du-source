"""J-5643: grouped essay grading. No model call, temp switch file."""
import asyncio, sys, tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import essay_grade_groups as eg, flow_switch, left_lane as ll

tmp = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = tmp / "flow_switches.json"
ll._note_call = lambda *a, **k: None


def switch(on):
    flow_switch._SWITCH_F.write_text('{"essay_groups": %s, "whole_text": true}' % ("true" if on else "false"),
                                     encoding="utf-8")
    flow_switch._reset_cache()


book = "\n".join(f"- book note {i} " + "x" * 990 for i in range(60))
wider = "\n".join(f"- wider note {i} " + "y" * 990 for i in range(30)) + "\ncontinuation of the last note"
essay = "## A heading\nCats purr. Bees sting.\nI felt glad."
seen = []


async def fake(system, user):
    seen.append(user)
    if "- book note 59 " in user:
        return [1, 99]
    return [2] if "- wider note 0 " in user else []


switch(True)
with mock.patch.object(eg, "_ask", fake):
    r = asyncio.run(ll.grade_essay("T", book, essay, wider_material=wider))
assert len(seen) > 4 and all(len(u) <= ll._PROMPT_CHARS for u in seen), len(seen)
assert all(sum(u.count(n) for u in seen) == 1 for n in eg.note_units(book) + eg.note_units(wider))
assert all("## A heading\n1. Cats purr.\n2. Bees sting.\n3. I felt glad." in u for u in seen)
assert r["grounded"] == round(1 / 3, 3) and r["grounded_wider"] == round(2 / 3, 3), r


async def boom(system, user):
    raise TimeoutError


with mock.patch.object(eg, "_ask", boom):
    assert asyncio.run(eg.grade("T", book, essay, wider)) is None
with mock.patch.object(eg, "_ask", fake):
    del seen[:]
    assert asyncio.run(eg.grade("T", "- " + "z" * 30000, essay)) is None and not seen
    assert asyncio.run(eg.grade("T", "", essay)) is None

called = []


async def spy(*a, **k):
    called.append(1)


class Stop(Exception):
    pass


def no_net(*a, **k):
    raise Stop


with mock.patch.object(eg, "grade", spy), mock.patch.object(ll.aiohttp, "ClientSession", no_net):
    asyncio.run(ll.grade_essay("T", "- short", essay))          # fits: single grader
    switch(False)
    asyncio.run(ll.grade_essay("T", book, essay))               # switch off: single grader
    assert not called
    switch(True)
    asyncio.run(ll.grade_essay("T", book, essay))
    assert called == [1]
print("J-5643 PASS")
