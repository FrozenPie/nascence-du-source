"""J-5626: other books' notes stay in a named block; offline (stub model, no store)."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import essay_lesson as el, essay_sources as es, plain_prose
# 2026-12-09: written for switches-off behaviour; the live data/flow_switches.json must not change the answer.
from core import flow_switch as _fs  # noqa: E402
_fs._SWITCH_F = __import__('pathlib').Path(__import__('tempfile').gettempdir()) / 'no_flow_switches.json'
plain_prose.GRAND_WORK_PLAIN_PROSE = False

es._file_books = lambda: {("Old note", "caddis worms build cases"): "Pond Life"}
out = ["tide follows the moon",
       "[My study note: 'Old note'] caddis worms build cases",
       "[Understanding — from 'Curiosities of the Sky'] Antares is red",
       "[Understanding — from 'Time and Tide'] spring tides at new moon",
       "[gist · semantic] bees dig burrows",
       "gist child of this book"]
ids = list("abcdef")
own, other = es.split_by_source("Time and Tide", out, ids, ["b", "c", "d", "e"])
assert own == [out[0], out[3], out[5]], own
assert other[0].startswith("- [from 'Pond Life'] ") and other[1].startswith("- [from 'Curiosities of the Sky'] ")
assert other[2].startswith("- [from source not recorded] ")
text = es.notes_block(own, other)
body, block = es.split_block(text)
assert body + block == text and "Antares" in block and "Antares" not in body
assert es.split_block("- a\n- b") == ("- a\n- b", "") and es.writer_line("T", "") == ""

seen = []
async def stub(urls, system, user, **kw):
    seen.append((system, user))
    if "KEY FACTUAL" in system:
        return {"points": "point"}
    if "plan a real ESSAY" in system:
        return {"thesis": "t", "sections": [{"heading": "a"}, {"heading": "b"}]}
    return {"section": "x" * 80}

def run(notes):
    seen.clear()
    asyncio.run(el._compose_once(stub, "u", "Time and Tide", notes))
    return list(seen)

long_own = ["own note %d " % i + "word " * 30 for i in range(90)]
calls = run(es.notes_block(long_own, other))
reduce_ = [u for s, u in calls if "KEY FACTUAL" in s]
assert reduce_ and not any("Antares" in u for u in reduce_)
assert all(any(n in u for u in reduce_) for n in long_own)
rest = [(s, u) for s, u in calls if "KEY FACTUAL" not in s]
outline, first, last = rest
assert "FROM OTHER BOOKS" in outline[1] and "FROM OTHER BOOKS" in outline[0]
assert "FROM OTHER BOOKS" not in first[1] and "FROM OTHER BOOKS" not in first[0]
assert last[1].count("Antares") == 1 and "not from 'Time and Tide'" in last[0]
assert not any("FROM OTHER BOOKS" in s + u for s, u in run("- a\n- b"))   # no block, no new words
# J-6570: a 50-character match tag is written as the whole title; the stored line is not changed
cut = "[My study note: 'N' \u00b7 on '%s' \u00b7 subject: s] body"
full = "The Revelation Explained An Exposition Text by Text"
es._file_books = lambda: {("x", "y"): full}
assert es.whole_heads([cut % full[:50]]) == [cut % full] and es.whole_heads([cut % "Pond Life"]) == [cut % "Pond Life"]
_, other = es.split_by_source("Time and Tide", [cut % full[:50]], ["a"], ["a"])
assert other == ["- [from %r] " % full + cut % full[:50]], other
two = ["A Very Long Common Book Title Shared By Volume One", "A Very Long Common Book Title Shared By Volume Two"]
assert es.whole_title("A Very Long Common Book Title Shared By", two) == "A Very Long Common Book Title Shared By"
assert es.whole_title("Physics", ["Physics Of The Air"]) == "Physics"
print("PASS J-5626")
