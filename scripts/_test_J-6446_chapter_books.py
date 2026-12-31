"""J-6446 (F-7663): the chapter writer is told which other books a chapter's notes are from, and a chapter with no
note from the essay's own book is not called a chapter on that book (switch essay_chapter_books).

Fake model only, temp state file only. The stored 'The Way To Geometry' state is READ from the live tree and copied
into a temp folder; the live file is hashed before and after. Run: python scripts/_test_J-6446_chapter_books.py
"""
import asyncio
import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import core  # noqa: E402
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import essay_chapters as ec  # noqa: E402

LIVE = ROOT / "data" / "essay_chapters_state.json"
if not LIVE.exists():                      # a worktree has no data/: read the shared tree, never write it
    LIVE = Path(r"C:\Nascence\data\essay_chapters_state.json")
TITLE = "The Way To Geometry"


def old_head(title, chapters, ch):
    return ("/no_think\nI am writing one chapter of my essay on '" + title + "'. It is scholarship about the book's "
            "subject, never about myself, grounded in what my notes say.\n"
            "My chapters: " + "; ".join(c["heading"] for c in chapters) + "\n"
            "This chapter is '" + ch["heading"] + "'.\n")


class Fake:
    def __init__(self):
        self.calls = []

    async def __call__(self, url, system, user, **kw):
        self.calls.append((system, user))
        n = len(self.calls)
        return {"chapter": f"Draft {n} stands alone here. " + f"Sentence {n} of this draft says something new each time. " * 3}


async def run(st, on):
    ec._books_on = lambda: on
    fake = Fake()
    st = copy.deepcopy(st)
    for c in st["chapters"]:
        c["text"] = ""
    assert await ec._write_chapters(fake, TITLE, st)
    return st, fake.calls


async def main():
    td = Path(tempfile.mkdtemp(prefix="J-6446_"))
    ec._STATE = td / "essay_chapters_state.json"
    assert "Nascence" not in str(ec._STATE.resolve()).split("Temp")[-1]
    checks = 0

    # 1: label reading, by hand
    notes = [{"text": "- own a", "wider": False},
             {"text": "- [from 'Physics'] force and motion", "wider": True},
             {"text": "- [from \"The Poor Man's Friend\"] bread", "wider": True},
             {"text": "- [from source not recorded] a stray note", "wider": True},
             {"text": "- [from 'Physics'] again", "wider": True},
             {"text": "- [from my EARLIER reading of this book] old", "wider": False}]
    assert ec.chapter_books(notes, [0, 1, 2, 3, 4, 5]) == (2, ["Physics", "The Poor Man's Friend"], 1)
    assert ec.chapter_books(notes, [0, 5]) == (2, [], 0)
    checks += 1

    # 2: mixed and unnamed chapters (synthetic)
    chs = [{"heading": "A", "subject": "A", "notes": [0, 1, 2], "text": ""},
           {"heading": "B", "subject": "B", "notes": [3], "text": ""},
           {"heading": "C", "subject": "C", "notes": [0, 5], "text": ""}]
    ec._books_on = lambda: True
    h = ec._chapter_head("Geo", chs, chs[0], notes)
    assert h.startswith(old_head("Geo", chs, chs[0])) and "'Physics'; 'The Poor Man's Friend'" in h
    assert "name its book" in h
    h = ec._chapter_head("Geo", chs, chs[1], notes)
    assert "my essay on 'Geo'" not in h and "No note for this chapter is from 'Geo'" in h
    assert "whose name I did not record" in h and "writing one chapter" in h
    assert ec._chapter_head("Geo", chs, chs[2], notes) == old_head("Geo", chs, chs[2])
    ec._books_on = lambda: False
    assert all(ec._chapter_head("Geo", chs, c, notes) == old_head("Geo", chs, c) for c in chs)
    checks += 1

    # J-6570: the whole title reaches the writer's system prompt from a label made of the 50-character tag
    from core import essay_sources as es
    full = "The Revelation Explained An Exposition Text by Text"
    es._file_books = lambda: {("x", "y"): full}
    _, other = es.split_by_source("Geo", ["[My study note: 'N' \u00b7 on '%s' \u00b7 subject: s] b" % full[:50]], ["a"], ["a"])
    ec._books_on = lambda: True
    assert "'" + full + "'" in ec._chapter_head("Geo", chs, chs[1], [None] * 3 + [{"text": other[0], "wider": True}])
    ec._books_on = lambda: False
    checks += 1

    # 3-6: the stored Geometry state, copied
    if not LIVE.exists():
        print("J-6446: live state not found, stored-state checks SKIPPED; %d checks pass" % checks)
        return
    before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    st0 = json.loads(LIVE.read_text(encoding="utf-8"))[TITLE]
    notes = st0["notes"]

    # 3: off = every prompt as before the switch existed
    st, calls = await run(st0, False)
    assert len(calls) == len(st["chapters"])
    for ch, (system, user) in zip(st["chapters"], calls):
        assert system.startswith(old_head(TITLE, st["chapters"], ch)), ch["heading"]
    off_users = [u for _, u in calls]
    checks += 1

    # 4: on = an only-other chapter is not 'my essay on <title>', and every book on its notes is named
    st, calls = await run(st0, True)
    only = mixed = plain = 0
    for ch, (system, user) in zip(st["chapters"], calls):
        own, books, unnamed = ec.chapter_books(notes, ch["notes"])
        if not books and not unnamed:
            assert system.startswith(old_head(TITLE, st["chapters"], ch)); plain += 1
            continue
        for b in books:
            assert "'" + b + "'" in system, (ch["heading"], b)
        if own:
            mixed += 1
        else:
            only += 1
            assert "my essay on '" + TITLE + "'" not in system, ch["heading"]
            assert "No note for this chapter is from '" + TITLE + "'" in system
        assert "This chapter is '" + ch["heading"] + "'." in system
        assert "if I use it I name its book" in system        # the old tail line is still there
    assert only == 10 and plain == 1 and mixed == 0, (only, mixed, plain)
    checks += 1

    # 5: no note dropped or cut, on or off: the user turn carries every note of the chapter, whole
    for ch, (system, user), off_user in zip(st["chapters"], calls, off_users):
        assert user == off_user
        assert user == "My notes for this chapter:\n" + "\n".join(notes[i]["text"] for i in ch["notes"])
    assert sorted(i for c in st["chapters"] for i in c["notes"]) == list(range(len(notes)))
    checks += 1

    # 6: the live file was only read; the temp file took the writes
    assert hashlib.sha256(LIVE.read_bytes()).hexdigest() == before
    assert TITLE in json.loads(ec._STATE.read_text(encoding="utf-8"))
    checks += 1
    biggest = max(len(s) + len(u) for s, u in calls)
    print("J-6446 TESTS PASS (%d checks): %d chapters with no note of this book, largest prompt %d chars" % (checks, only, biggest))
    print("--- sample (chapter 2 system prompt, switch on) ---")
    print(calls[1][0])


if __name__ == "__main__":
    asyncio.run(main())
