"""Chaptered capstone (switch essay_chapters): fake models only, no live data.

LAB_ALLOW_CONTENTION=1 is fine (no model is called). Run: python scripts/_test_essay_chapters.py
"""
import asyncio
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import essay_chapters as ec, essay_grade_groups, essay_lesson, teacher, teacher_challenge  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

TITLE = "Curiosities of the Sky"
NOTES = ("\n".join(f"- note{i} " + "x" * 7000 + f" end{i}" for i in range(8))
         + "\n\n── FROM OTHER BOOKS (not the book this essay is on) ──\n- [from 'Birds'] wren end90"
         + "\n\n── FROM AN EARLIER READING OF THIS BOOK ──\n- (pass 0) old end91")
ENDS = [f"end{i}" for i in range(8)] + ["end90", "end91"]


class Fake:
    def __init__(self, fail_write=None, choice=2):
        self.calls, self.writes, self.fail_write, self.choice = [], 0, fail_write, choice

    async def __call__(self, url, system, user, **kw):
        self.calls.append((url, system, user))
        if "sorting my notes" in system:
            nums = [int(n) for n in re.findall(r"^\[(\d+)\]", user, re.M)]
            return {"subjects": [{"subject": "Stars", "notes": [n for n in nums if n <= 6]},
                                 {"subject": "Comets", "notes": [n for n in nums if n in (7, 9)]}]}
        if "writing one chapter" in system:
            self.writes += 1
            if self.fail_write and self.writes >= self.fail_write:
                raise TimeoutError()
            return {"chapter": f"Chapter text number {self.writes}. " + f"The stars of draft {self.writes} of {id(self)} are far away. " * 4}
        if "choose which" in system:
            return {"chapter": self.choice}
        if "visiting teacher reading" in system:
            return {"observation": "o", "question": "q", "try": "t", "mark": "solid"}
        return {"levels": {"essay": "plain"}, "summary": "s%d" % len(self.calls)}


async def main():
    with lab_env.isolate(db="empty", also=[(ec, ["_STATE"]), (teacher, ["_STATE"])]):
        ec.on = lambda: True
        teacher.on = lambda: True
        teacher_challenge.deliver = lambda *a: []
        teacher._store = teacher._observe = lambda *a: None

        # J-6383: a draft that copies the chapter before it is refused; the retry moves that chapter, whole
        old = "The wake robin opens in April. Its three leaves stand in a whorl. The birds arrive with it."
        new = "Traps are set along the creek bank. A flat stone makes the weight. The trigger is cut from hazel."
        assert ec._copied_share(old, [old]) == 1.0 and ec._copied_share(new, [old]) == 0.0

        def two(title="Copy"):
            return {"notes": [{"text": "- a", "wider": False}, {"text": "- b", "wider": False}], "chapters": [
                {"heading": "S (1 of 2)", "subject": "S", "notes": [0], "text": old},
                {"heading": "S (2 of 2)", "subject": "S", "notes": [1], "text": ""}]}

        seen = []

        def copier(replies):
            async def call(url, system, user, **kw):
                seen.append((system, user))
                return {"chapter": replies.pop(0)}
            return call

        st = two()
        assert await ec._write_chapters(copier([old, new]), "Copy", st) and st["chapters"][1]["text"] == new
        assert old in seen[0][0] and old not in seen[1][0] and old in seen[1][1] and "- b" in seen[1][1]
        st = two()
        assert not await ec._write_chapters(copier([old, old]), "Copy", st) and st["chapters"][1]["text"] == ""
        seen.clear()
        st = two()
        assert await ec._write_chapters(copier(["", new]), "Copy", st) and seen[0] == seen[1]

        first = Fake(fail_write=3)
        essay, path = await ec.compose(first, TITLE, NOTES)
        assert essay == "" and "2 of" in path["reason"], path
        second = Fake()
        essay, path = await ec.compose(second, TITLE, "- different gather")
        assert essay and path["path"] == "chapters"
        assert not any("sorting my notes" in s for _, s, _u in second.calls), "sorting was repeated"
        st = ec._load()[TITLE]
        assert second.writes == len(st["chapters"]) - 2, "finished chapters were rewritten"
        assert all(u == ec.HOT for u, _, _ in first.calls + second.calls)
        written = "".join(u for _, s, u in first.calls + second.calls if "writing one chapter" in s)
        assert all(e in written for e in ENDS), "a note never reached a chapter"
        assert "[from 'Birds']" in written and "EARLIER reading" in written
        assert sorted(i for c in st["chapters"] for i in c["notes"]) == list(range(10))
        assert any(c["subject"] == ec._REST for c in st["chapters"])

        graded = []

        async def fake_grade(title, own, text, wider_notes=""):
            graded.append((own, wider_notes, text))
            if len(graded) == 2:
                return None
            return {"grounded": 0.5, "grounded_wider": 1.0, "chars": {"sentences": 5}}

        essay_grade_groups.grade = fake_grade
        res = await ec.grade(TITLE, essay)
        assert res["grounded"] == 0.5 and len(graded) == len(st["chapters"])
        assert res["chars"]["chapters"][1][1] is None
        assert all("Birds" not in own for own, _, _ in graded)

        pupil = Fake(choice=2)
        out = await teacher.visit(pupil, "essay", "task", NOTES, essay)
        ch = st["chapters"][1]
        reads = [u for _, s, u in pupil.calls if "visiting teacher reading" in s]
        assert len(reads) == 2 and ch["text"] in reads[0] and st["chapters"][0]["text"] not in reads[0]
        assert "chapter I chose" in out["lines"][0] and ch["text"] in ec.marked_piece(essay)
        none = Fake(choice=99)
        out = await teacher.visit(none, "essay", "task", NOTES, essay)
        assert out["lines"] == [] and not any("visiting teacher" in s for _, s, _u in none.calls)

        term = [{"id": str(i), "ts": 1.0, "subject": "essay", "mark": 2, "statement": "w" * 4000}
                for i in range(20)]
        d = {"pieces": term, "term_start": 1.0}
        rep = Fake()
        assert await teacher._report(rep, d, 99.0) and d["term_start"] == 99.0 and len(rep.calls) > 1
        assert sum(u.count("w" * 4000) for _, _, u in rep.calls) == 20

        # storage: one memory per chapter, a box, links
        from core import memory_edges, study
        from core.memory.store import _connect
        study.STUDY_DIR = Path(tempfile.mkdtemp())
        ec._attach_ids(st["notes"], [(f"id{i}", f"note{i} " + "x" * 7000 + f" end{i}") for i in range(8)]
                       + [("file:TAB_w.md", "wren end90")])
        assert [n.get("id") for n in st["notes"]] == [f"id{i}" for i in range(8)] + ["file:TAB_w.md", None]
        st["essay"], st["teacher_chapter"] = essay, 2
        ec._put(TITLE, st)
        tag = f"[Essay — on '{TITLE}']"
        box = ec.store(essay, tag, dict(layer="semantic", origin="essay", source_type="essay"))
        assert study.write_tablet("T", essay, prefix="ESSAY", remember=False).exists()
        with _connect() as conn:
            rows = conn.execute("SELECT fragment_id, content FROM memory_fragments ORDER BY timestamp").fetchall()
            edges = conn.execute("SELECT * FROM memory_edges").fetchall()
        n = len(st["chapters"])
        assert len(rows) == n + 1 and rows[-1]["fragment_id"] == box and all(r["content"].startswith(tag) for r in rows)
        assert all(c["text"] in r["content"] for c, r in zip(st["chapters"], rows))
        assert not any(c["text"] in rows[-1]["content"] for c in st["chapters"])
        assert all(0 < e["weight"] < 1 and e["provenance"] for e in edges)
        count = lambda t, k: sum(1 for e in edges if e["edge_type"] == t and e["dst_kind"] == k)
        assert count("part_of", "fragment") == n and count("transformed_into", "fragment") == 8
        assert count("transformed_into", "note_file") == 1
        assert count("about", "subject") == sum(c["subject"] != ec._REST for c in st["chapters"])
        ch0 = rows[0]["fragment_id"]
        assert box in [c["fragment_id"] for c in memory_edges.edge_aware_neighbors([ch0], mode="relational")]
        got = {c["fragment_id"] for c in memory_edges.edge_aware_neighbors([box], mode="relational")}
        assert got == {r["fragment_id"] for r in rows[:-1]}
        assert any(c["edge_type"] == "about" for c in memory_edges.edge_aware_neighbors([ch0]))  # same subject

        # J-6758: the writer is taken when the chapter is written and is on the row although the reply ring is empty
        from core import source_record
        source_record.on = lambda: True

        async def heard_call(url, system, user, **kw):
            reply = "Glaciers carve wide valleys over many thousands of cold years, and leave long ridges of stone."
            source_record.heard("http://127.0.0.1:11433", "model-x", reply, system + user, "site-x", "fn-x")
            return {"chapter": reply}

        kept = {"notes": [{"text": "- a", "wider": False}], "subjects": {}, "chapters": [
            {"heading": "Ice", "subject": "Ice", "notes": [0], "text": ""}]}
        assert await ec._write_chapters(heard_call, "Ice book", kept)
        assert ec._load()["Ice book"]["chapters"][0]["written_by"]["model"] == "model-x"
        source_record._HEARD.clear()
        kept["essay"] = ec._essay(kept["chapters"])
        ec._put("Ice book", kept)
        ice_box = ec.store(kept["essay"], "[Essay]", dict(layer="semantic", origin="essay", source_type="essay"))
        with _connect() as conn:
            named = dict(conn.execute("SELECT id, model FROM written_by WHERE kind='fragment'").fetchall())
        assert named == {ec._load()["Ice book"]["chapters"][0]["fragment_id"]: "model-x"} and ice_box not in named, named

        ec.recorded(TITLE)
        fresh = Fake()
        await ec.compose(fresh, TITLE, "- one new note")
        assert any("sorting my notes" in s for _, s, _u in fresh.calls)

        # the whole compose -> check path through essay_lesson
        essay_lesson._GATHER_META["B"] = {"n_own": 8}
        assert await essay_lesson.compose(Fake(), None, "B", NOTES)
        assert essay_lesson._CHECKS["B"]["attempts"] == 1 and essay_lesson._PATHS["B"]["path"] == "chapters"
    print("OK essay chapters")


asyncio.run(main())
