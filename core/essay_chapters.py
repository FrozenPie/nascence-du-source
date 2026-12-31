"""J-ESSAY (founder 2026-12-09, design B): the capstone essay as chapters by subject, switch `essay_chapters`.

docs/reviews/talkthrough_essays_and_new_self_2026-12-09.md section 1. With the switch on:
  1. I sort every note into a subject (several calls of whole notes). A note I leave unplaced goes in a last chapter.
  2. Each subject is a chapter, written from its whole notes. A subject with more notes than one chapter holds is
     written as several chapters of that subject ("... (2 of 3)"), so that each one and its notes can be read in one
     visit by my teacher.
  3. Each chapter is graded against its OWN notes (core/essay_grade_groups); a failed call loses that chapter's grade.
  4. I choose the one chapter my teacher reads. No code chooses it: no usable choice means no visit.
Nothing is cut or left out. Sizes below decide how many calls are made. Every finished call is saved, so a failed one
leaves the book pending and the next try goes on from there. All writing goes to the 24,576-token hot lane.
Every other note from another book carries that book's name (core/essay_sources).

What is stored (founder 2026-12-09, J-5829 follow-on): one memory per chapter, whole, and a box memory for the essay
(contents only, the book's gist), joined in memory_edges. See store().
"""
from __future__ import annotations

import ast
import json
import logging
import os
import re
import time
from pathlib import Path

from core import essay_sources, profile
from core.text_clip import clip_field

logger = logging.getLogger("nascence.essay_chapters")

SWITCH = "essay_chapters"
BOOKS_SWITCH = "essay_chapter_books"     # J-6446: off = the chapter writer's prompt as it was
_FROM = re.compile(r"^- \[from (.+?)\] ", re.S)
HOT = os.environ.get("NASCENCE_ESSAY_CHAPTERS_URL", "http://127.0.0.1:11433")
_STATE = Path(__file__).resolve().parent.parent / "data" / "essay_chapters_state.json"    # tests monkeypatch this
_SORT_CHARS = 40000       # notes read in one sorting call
# One chapter's notes: with the chapter itself they fit my teacher's 8192-token seat (core/teacher.py).
_CHAPTER_CHARS = 16000
_TRIES = 2
# J-6383 / F-7494: a draft is a copy when more than this share of its sentences stand in an earlier chapter.
_COPIED = 0.5
_TIMEOUT_S = 600
_REST = "Other things in my notes"
_PRIOR_MARK = "\n\n── FROM AN EARLIER READING"
# How sure each link is (the edge's weight; never 1.0).
_SURE_PART = 0.95      # the code that built the essay recorded it
_SURE_ABOUT = 0.6      # my own sorting of a note into a subject
_SURE_FROM = 0.8       # the note was given to the chapter's writer; that it was used is not checked


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def _load() -> dict:
    try:
        d = json.loads(_STATE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _save(d: dict) -> None:
    path = profile.guard_path(_STATE)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _put(title: str, st: dict) -> None:
    d = _load()
    d[title] = st
    _save(d)


def units(notes: str) -> list[dict]:
    """Every note of a gather, whole: {"text": line as the model reads it, "wider": from another book}."""
    from core.essay_grade_groups import note_units
    cut = notes.find(_PRIOR_MARK)
    prior = notes[cut:] if cut >= 0 else ""
    main, other = essay_sources.split_block(notes[:cut] if cut >= 0 else notes)

    def whole(block):
        return [u for u in note_units(block) if not u.startswith("──")]

    out = [{"text": u, "wider": False} for u in whole(main)]
    out += [{"text": u, "wider": True} for u in whole(other)]
    out += [{"text": "- [from my EARLIER reading of this book] " + u.removeprefix("- "), "wider": False}
            for u in whole(prior)]
    return out


def _attach_ids(notes: list[dict], pairs: list) -> None:
    """Give each note the id of the memory (or note file) it was gathered from. Earlier-reading notes have none."""
    known = [("\n".join(l for l in str(text).split("\n") if l.strip()).strip(), fid) for fid, text in pairs if fid]
    for note in notes:
        body = note["text"].removeprefix("- ")
        if note["wider"] and body.startswith("[from ") and "] " in body:
            body = body[body.index("] ") + 2:]
        body = body.strip()
        fid = next((f for t, f in known if t == body), None)
        if fid is None:          # a note with its own '- ' lines is read as several units
            fid = next((f for t, f in known if body and body in t), None)
        if fid:
            note["id"] = fid


def _pack(idx: list[int], notes: list[dict], room: int) -> list[list[int]]:
    """Note numbers in order, grouped to about `room` characters; a larger note is a group by itself."""
    groups: list[list[int]] = []
    size = 0
    for i in idx:
        n = len(notes[i]["text"]) + 1
        if groups and size + n <= room:
            groups[-1].append(i)
            size += n
        else:
            groups.append([i])
            size = n
    return groups


async def _ask(call_json, system: str, user: str, max_tokens: int, temperature: float, usable, again=None):
    """One hot-lane call, tried twice. The usable part of the reply, or None. `again()` may give a try another
    (system, user) shape; None keeps the first."""
    for _ in range(_TRIES):
        try:
            s, u = (again() if again else None) or (system, user)
            got = usable(await call_json(HOT, s, u, max_tokens=max_tokens, temperature=temperature,
                                         timeout=_TIMEOUT_S))
        except Exception as exc:
            logger.info("[essay] chapter call failed: %r", exc)
            continue
        if got is not None:
            return got
    return None


async def _sort(call_json, title: str, st: dict) -> bool:
    notes = st["notes"]
    groups = _pack(list(range(len(notes))), notes, _SORT_CHARS)
    for k in range(st["sorted"], len(groups)):
        group = groups[k]
        have = list(st["subjects"])
        system = (
            "/no_think\nI have finished the book '" + title + "'. Before I write about it I am sorting my notes by "
            "subject; each subject will be a chapter. For every numbered note I say which subject it belongs to.\n"
            + (("Subjects I have so far: " + "; ".join(have) + "\nI use one of these where it fits, in the same "
                "words, and name a new subject where none does.\n") if have else "")
            + "Output ONLY JSON: {\"subjects\": [{\"subject\": \"<a short name>\", \"notes\": [<note numbers>]}]}")
        user = "My notes:\n" + "\n".join(f"[{i + 1}] {notes[i]['text'].removeprefix('- ')}" for i in group)

        def usable(data, group=group):
            placed: dict = {}
            for row in (data or {}).get("subjects") or []:
                name = " ".join(str(row.get("subject") or "").split())
                for n in row.get("notes") or []:
                    i = int(n) - 1
                    if name and i in group:
                        placed.setdefault(i, name)
            return placed or None

        placed = await _ask(call_json, system, user, 1800, 0.2, usable)
        if placed is None:
            return False
        for i, name in sorted(placed.items()):
            key = next((s for s in st["subjects"] if s.lower() == name.lower()), name)
            st["subjects"].setdefault(key, []).append(i)
        st["sorted"] = k + 1
        _put(title, st)
    return True


def _plan(st: dict) -> list[dict]:
    notes = st["notes"]
    subjects = {s: list(v) for s, v in st["subjects"].items()}
    homed = {i for v in subjects.values() for i in v}
    rest = [i for i in range(len(notes)) if i not in homed]
    if rest:
        subjects.setdefault(_REST, []).extend(rest)
    chapters = []
    for name, idx in subjects.items():
        parts = _pack(sorted(idx), notes, _CHAPTER_CHARS)
        for k, part in enumerate(parts, 1):
            head = name if len(parts) == 1 else "%s (%d of %d)" % (name, k, len(parts))
            chapters.append({"heading": head, "subject": name, "notes": part, "text": ""})
    return chapters


def _sentence_keys(text: str) -> list[str]:
    """Sentences of four words or more, lower-cased, for comparing two chapters. Never goes to a model."""
    parts = re.split(r"(?<=[.!?])\s+", " ".join((text or "").lower().split()))
    return [p for p in parts if len(p.split()) >= 4]


def _copied_share(text: str, earlier: list[str]) -> float:
    """Share of `text`'s sentences that already stand in one of the `earlier` chapters."""
    mine = _sentence_keys(text)
    had = {s for t in earlier for s in _sentence_keys(t)}
    return sum(s in had for s in mine) / len(mine) if mine else 0.0


def _books_on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(BOOKS_SWITCH))
    except Exception:
        return False


def chapter_books(notes: list[dict], idx: list[int]) -> tuple[int, list[str], int]:
    """For one chapter's notes: (how many are from this book, the other books named on the rest in the order they
    come, how many are from another book whose name was not recorded). Reads the label core/essay_sources wrote."""
    own, books, unnamed = 0, [], 0
    for i in idx:
        note = notes[i]
        if not note.get("wider"):
            own += 1
            continue
        m = _FROM.match(note["text"])
        label = m.group(1).strip() if m else ""
        if not label or label == essay_sources._UNKNOWN:
            unnamed += 1
            continue
        try:
            book = str(ast.literal_eval(label))
        except Exception:
            book = label.strip("'\"")
        if book not in books:
            books.append(book)
    return own, books, unnamed


def _chapter_head(title: str, chapters: list[dict], ch: dict, notes: list[dict]) -> str:
    """The opening of the chapter writer's system prompt. J-6446 (F-7663), switch essay_chapter_books: a chapter that
    holds notes from other books is told which books, and a chapter with no note from this book is not called a
    chapter 'on' this book. Off, or a chapter of this book's notes only: the wording as it was."""
    listing = ("My chapters: " + "; ".join(c["heading"] for c in chapters) + "\n"
               "This chapter is '" + ch["heading"] + "'.\n")
    plain = ("/no_think\nI am writing one chapter of my essay on '" + title + "'. It is scholarship about the book's "
             "subject, never about myself, grounded in what my notes say.\n" + listing)
    if not _books_on():
        return plain
    own, books, unnamed = chapter_books(notes, ch["notes"])
    if not books and not unnamed:
        return plain
    named = "; ".join("'" + b + "'" for b in books)
    lost = ("" if not unnamed else
            ("One note is" if unnamed == 1 else "%d notes are" % unnamed) + " from another book whose name I did not "
            "record: where I use it I say that it is from another book and that I did not record which.\n")
    logger.info("[essay] chapter '%s': %d notes of this book, other books %s, %d with no book recorded",
                ch["heading"], own, books, unnamed)
    if own:
        return plain + (
            (("Some of this chapter's notes are not from '" + title + "'. They are from: " + named + ". In the sentence "
              "where I use one of them I name its book.\n") if books else "") + lost)
    return (
        "/no_think\nI am writing one chapter of the essay I began on '" + title + "'. No note for this chapter is "
        "from '" + title + "'. "
        + (("Every note here is from another book: " + named + ". " if not unnamed else
            "The notes here are from other books: " + named + ". ") if books else "")
        + "So this chapter is about what " + ("that book says" if len(books) + unnamed == 1 else "those books say")
        + " on its subject. In the sentence where I use a note I name the book it is from. I never write that '" + title
        + "' says, holds or teaches any of it, and I do not call it a part of '" + title + "'. It is scholarship about "
        "the subject, never about myself, grounded in what my notes say.\n" + lost + listing)


async def _write_chapters(call_json, title: str, st: dict) -> bool:
    chapters, notes = st["chapters"], st["notes"]
    for n, ch in enumerate(chapters):
        if ch["text"]:
            continue
        before = chapters[n - 1] if n and chapters[n - 1]["subject"] == ch["subject"] else None
        earlier = [c["text"] for c in chapters[:n] if c["subject"] == ch["subject"]]
        head = _chapter_head(title, chapters, ch, notes)
        after = (("The chapter before it, on the same subject:\n" + before["text"] + "\nI go on from it and do not say "
                  "again what it says.\n") if before else "")
        tail = (
            "I write it from the notes below, in my own voice, keeping their figures, units and names as they are. "
            "250-500 words, no heading inside the text.\n"
            "A note marked [from '...'] comes from another book, not from '" + title + "': I never present it as what '"
            + title + "' says, and if I use it I name its book. A note marked as from my EARLIER reading is what I "
            "understood before.\nOutput ONLY JSON: {\"chapter\": \"...\"}")
        system = head + after + tail
        user = "My notes for this chapter:\n" + "\n".join(notes[i]["text"] for i in ch["notes"])
        copied: list = []

        def usable(data, earlier=earlier, copied=copied, heading=ch["heading"]):
            text = str((data or {}).get("chapter") or "").strip()
            if len(text) < 60:
                return None
            share = _copied_share(text, earlier)
            if share > _COPIED:
                copied.append(share)
                logger.warning("[essay] chapter '%s' draft refused: %.0f%% of its sentences are in an earlier chapter",
                               heading, share * 100)
                return None
            return text

        def again(copied=copied, before=before, head=head, tail=tail, user=user):
            # after a copy, the earlier chapter moves (whole) from the system prompt to the top of the user turn
            if not copied or not before:
                return None
            return head + tail, (
                "The chapter before this one, on the same subject. It is written and stands as it is:\n"
                + before["text"] + "\n\n" + user + "\n\nNow I write the next chapter from these notes. It begins "
                "with something in these notes that the chapter before does not say, in new sentences.")

        text = await _ask(call_json, system, user, 1600, 0.5, usable, again)
        if text is None:
            return False
        ch["text"] = text
        # J-6758 (F-8047): named now, while the reply is still in the recorder's ring; store() may come long after
        from core import source_record
        who = source_record.who_wrote(text)
        if who:
            ch["written_by"] = who
        _put(title, st)
    return True


def _essay(chapters: list[dict]) -> str:
    contents = "Contents: " + "; ".join(c["heading"] for c in chapters) + "."
    return contents + "\n\n" + "\n\n".join("## " + c["heading"] + "\n\n" + c["text"] for c in chapters)


async def compose(call_json, title: str, notes: str) -> tuple[str, dict]:
    """(essay, path record). '' when a call failed: what is done is saved and the next try goes on from it."""
    st = _load().get(title)
    if not st or st.get("recorded"):
        st = {"notes": units(notes), "subjects": {}, "sorted": 0, "chapters": []}
        if not st["notes"]:
            return "", {"path": "none", "reason": "chapters: no notes"}
        try:
            from core import essay_lesson
            _attach_ids(st["notes"], essay_lesson._GATHER_META.get(title, {}).get("pairs") or [])
        except Exception as exc:
            logger.warning("[essay] note ids not attached for '%s': %r", title, exc)
        _put(title, st)
    if not st["chapters"]:
        if not await _sort(call_json, title, st):
            return "", {"path": "none", "reason": "chapters: sorting call failed, saved"}
        st["chapters"] = _plan(st)
        _put(title, st)
    if not await _write_chapters(call_json, title, st):
        done = sum(1 for c in st["chapters"] if c["text"])
        return "", {"path": "none", "reason": "chapters: %d of %d written, saved" % (done, len(st["chapters"]))}
    st["essay"] = _essay(st["chapters"])
    _put(title, st)
    return st["essay"], {"path": "chapters", "plan": {
        "thesis": "", "words": [len(c["text"].split()) for c in st["chapters"]],
        "sections": [{"heading": c["heading"][:80], "covers": ""} for c in st["chapters"]]}}


def _find(essay: str) -> tuple[str, dict] | None:
    for title, st in _load().items():
        if essay and st.get("essay") == essay:
            return title, st
    return None


def matches(essay: str) -> bool:
    return on() and _find(essay) is not None


def recorded(title: str) -> None:
    """The essay is stored: a later reading of this book starts afresh."""
    st = _load().get(title)
    if st:
        st["recorded"] = True
        _put(title, st)


def store(essay: str, tag: str, memory: dict) -> str | None:
    """One memory per chapter, whole; then the box (title and contents, not the text again), stored last so it is the
    newest essay memory of the book and so its gist. Links in memory_edges:
      chapter -part_of-> box, chapter -about-> subject, chapter -transformed_into-> each note it was written from
    (same direction as the existing essay lineage). `memory` = the store_fragment arguments every row shares.
    Returns the box's fragment id; None when this essay is not a chaptered one (the caller stores it whole)."""
    found = _find(essay) if on() else None
    if not found:
        return None
    from core import memory_edges, source_record
    from core.memory.store import store_fragment
    title, st = found
    chapters, now = st["chapters"], time.time()
    ids = []
    for n, ch in enumerate(chapters, 1):
        sources = list(dict.fromkeys(st["notes"][i]["id"] for i in ch["notes"] if st["notes"][i].get("id")))
        fid = store_fragment(
            content=f"{tag} Chapter {n} of {len(chapters)}, '{ch['heading']}':\n{ch['text']}",
            timestamp=now + n * 0.001,
            derived_from=[{"edge_type": "transformed_into", "target_ids": sources}] if sources else [], **memory)
        ids.append(fid)
        ch["fragment_id"] = fid
        if ch.get("written_by"):   # J-6758: the writer kept at writing time; none kept = nothing named here
            source_record.fragment(fid, writer="core.essay_chapters.store", by=ch["written_by"])
        by = f"essay_chapters.store: '{clip_field(title, 60)}' ch {n}"
        if ch["subject"] != _REST:
            memory_edges.add_edge("fragment", fid, "subject", " ".join(ch["subject"].lower().split()), "about",
                                  weight=_SURE_ABOUT, provenance=by + "; my own sorting of my notes")
        for sid in sources:
            kind = "note_file" if sid.startswith("file:") else "fragment"
            memory_edges.add_edge("fragment", fid, kind, sid, "transformed_into", weight=_SURE_FROM,
                                  provenance=by + "; note given to this chapter's writer")
    contents = "\n".join(f"{n}. {c['heading']}" for n, c in enumerate(chapters, 1))
    box = store_fragment(content=f"{tag} My essay on '{title}' is in {len(chapters)} chapters:\n{contents}",
                         timestamp=now + (len(chapters) + 1) * 0.001,
                         derived_from=[{"edge_type": "has_part", "target_ids": ids}], **memory)
    for n, fid in enumerate(ids, 1):
        memory_edges.add_edge("fragment", fid, "fragment", box, "part_of", weight=_SURE_PART,
                              provenance=f"essay_chapters.store: '{clip_field(title, 60)}' ch {n} of {len(ids)}")
    st["box"] = box
    _put(title, st)
    return box


def box_text(essay: str) -> str:
    """The contents list of a chaptered essay, for a record that must not hold the whole text again."""
    found = _find(essay)
    if not found:
        return essay
    title, st = found
    return f"My essay on '{title}', chapters: " + "; ".join(c["heading"] for c in st["chapters"]) + "."


async def grade(title: str, essay: str) -> dict | None:
    """Each chapter against its own notes. The essay's number is the sentence-weighted share over the chapters that
    were graded; `chars.chapters` says which were not. None when no chapter could be graded."""
    from core import essay_grade_groups
    found = _find(essay)
    if not found:
        return None
    st = found[1]
    rows, total, book, wider = [], 0, 0.0, 0.0
    by_group = {}                      # J-5652: [which notes, supported, asked] per call, the D-1302 defeater read
    for ch in st["chapters"]:
        own = "\n".join(st["notes"][i]["text"] for i in ch["notes"] if not st["notes"][i]["wider"])
        other = "\n".join(st["notes"][i]["text"] for i in ch["notes"] if st["notes"][i]["wider"])
        res = await essay_grade_groups.grade(title, own, ch["text"], wider_notes=other)
        if not res:
            rows.append([ch["heading"], None, None])
            continue
        n = res["chars"]["sentences"]
        by_group[ch["heading"]] = res["chars"].get("groups")
        total += n
        book += res["grounded"] * n
        wider += res["grounded_wider"] * n
        rows.append([ch["heading"], res["grounded"], res["grounded_wider"]])
    logger.info("[essay] chapter grades for '%s': %s", title, rows)
    if not total:
        return None
    return {"grounded": round(book / total, 3), "grounded_wider": round(wider / total, 3), "feedback": "",
            "chars": {"chapters": rows, "chapter_groups": by_group}}


def marked_piece(essay: str) -> str:
    """What my teacher marked: the chapter I chose, whole, with its heading; the essay itself when I chose none."""
    found = _find(essay)
    n = found[1].get("teacher_chapter") if found else None
    if not n:
        return essay
    ch = found[1]["chapters"][n - 1]
    return f"The chapter I chose, '{ch['heading']}':\n{ch['text']}"


async def chapter_for_teacher(call_json, task: str, material: str, piece: str) -> tuple[str, str, str] | None:
    """(task, material, piece, line added to his word) for the teacher. A chaptered essay: the one chapter I choose,
    with its own notes; None when I give no usable choice. Anything else passes through unchanged."""
    found = _find(piece) if on() else None
    if not found:
        return task, material, piece, ""
    title, st = found
    chapters = st["chapters"]
    system = ("/no_think\nI have written my essay on '" + title + "' in chapters. My teacher will read one of them, "
              "and I choose which: the one I most want read.\nOutput ONLY JSON: {\"chapter\": <its number>}")
    blocks = {n: f"Chapter {n}: {c['heading']}\n{c['text']}" for n, c in enumerate(chapters, 1)}

    def ask(user, numbers):
        def usable(data):
            n = int((data or {}).get("chapter"))
            return n if n in numbers else None
        return _ask(call_json, system, user, 80, 0.4, usable)

    from core import prompt_split     # J-6430: an essay too long for the lane is chosen from in parts, chapters whole
    n = await prompt_split.choose(ask, blocks, limit=prompt_split.cap_chars(HOT))
    if n is None:
        logger.info("[essay] I chose no chapter of '%s' for my teacher; no visit", title)
        return None
    ch = chapters[n - 1]
    st["teacher_chapter"] = n
    _put(title, st)
    return (f"Write the chapter '{ch['heading']}' of an essay on '{title}' from your notes. You chose this chapter "
            "for me to read.",
            "\n".join(st["notes"][i]["text"] for i in ch["notes"]), ch["text"],
            f" (This was about the chapter I chose, '{ch['heading']}'.)")
