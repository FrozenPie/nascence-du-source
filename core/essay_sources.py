"""J-5626 (F-6542): keep other books' notes apart from this book's in the capstone essay.

gather_notes flattened its own and cross-book notes into one list, so the map step ("study notes on '<title>'") and
the section writers ("your notes on '<title>'") read another book's material as this book's. With SOURCE_LABELS on,
the other books' notes ride in their own headed block, each named by its book, whole and never map-reduced, and
gather_notes drops its 80-note limit. Off (default): nothing changes. Restart-gated, flipped by the founder in the
launcher: NASCENCE_ESSAY_SOURCE_LABELS=1.
"""
from __future__ import annotations

import logging
import os
import re

SOURCE_LABELS = os.environ.get("NASCENCE_ESSAY_SOURCE_LABELS", "0") == "1"
MARKER = "\n\n── FROM OTHER BOOKS"
_HEADER = MARKER + " (not the book this essay is on) ──\n"
_UNKNOWN = "source not recorded"
logger = logging.getLogger("nascence.essay_sources")


def _norm(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", (s or "").lower().replace("'", "").replace("\u2019", "")))


def _known_titles(files: dict) -> list:
    """Every title a note file's 'on:' line or a book file on the shelf holds."""
    titles = set(files.values())
    try:
        from core.library_hand import shelf_books
        titles.update(" ".join(p.stem.replace("_", " ").split()) for p in shelf_books())
    except Exception:
        pass
    return sorted(titles)


def whole_title(tag: str, known: list) -> str:
    """J-6570 (F-7819): the study head stores a book as a 50-character match tag; a model reads the whole title.
    One book may match: several that are not cuts of each other (two volumes) leave the tag as it is. A title the
    library itself cut at its file-name cap is said as reading.display_title says it (whole words). The stored match
    key is never changed."""
    from core.reading import trim_cut_title
    t = _norm(tag)
    hits = {_norm(k): k for k in known if _norm(k).startswith(t)} if len(t) >= 30 else {}
    if t in hits or not hits:
        full = tag
    else:
        longest = max(hits, key=len)
        full = hits[longest] if all(longest.startswith(h) for h in hits) else tag
    if full == tag and len(tag) >= 49:
        logger.warning("[essay] book name not resolved to a whole title: %r", tag)
    return trim_cut_title(full)


def whole_heads(out: list) -> list:
    """The gathered lines with the book named in each head written whole (in the prompt only, never stored)."""
    try:
        from core.study_note import _note_book_tag
        known, lines = _known_titles(_file_books()), []
        for content in out:
            tag = _note_book_tag(content)
            full = whole_title(tag, known) if tag else tag
            lines.append(content.replace("'" + tag + "'", "'" + full + "'", 1) if full != tag else content)
        return lines
    except Exception as exc:
        logger.warning("[essay] book names left as stored: %r", exc)
        return out


def _file_books() -> dict:
    """(note title, first 60 chars of body) -> the 'on:' book of every TAB note file."""
    out: dict = {}
    try:
        from core.study import STUDY_DIR, NOTES_SUBDIR
        from core.study_note import _FILE_ON_RE
        files = list(STUDY_DIR.glob("TAB_*.md")) + (list(NOTES_SUBDIR.glob("*/TAB_*.md")) if NOTES_SUBDIR.exists() else [])
    except Exception:
        return out
    for p in files:
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            m = _FILE_ON_RE.search(txt[:600])   # the title only, not "· subject: ..." after it
            if m:
                body = txt.split("*\n\n", 1)[-1].strip() or txt
                out[(txt.split("\n", 1)[0].lstrip("# ").strip(), " ".join(body.split())[:60])] = m.group(1).strip()
        except Exception:
            continue
    return out


def _book_of(content: str, files: dict) -> str:
    """The book a recalled fragment says it came from, '' when nothing records it."""
    from core.essay_lesson import _STUDY_HEAD
    from core.world_consolidation import _tag_of
    m = _STUDY_HEAD.match(content)
    if m:
        return m.group(2) or files.get((m.group(1).strip(), " ".join(m.group(3).split())[:60]), "")
    return _tag_of(content)


def split_by_source(title: str, out: list, ids: list, cross_ids: list) -> tuple[list, list]:
    """(this book's lines, other books' lines labelled with their book). Only the recalled cross-book ids can be
    another book's; one whose recorded book is this book stays with this book's lines."""
    from core.essay_lesson import _tag_is_this_book
    cross, files, known = set(cross_ids), None, []
    own, other = [], []
    for content, fid in zip(out, ids):
        if fid not in cross:
            own.append(content)
            continue
        if files is None:
            files = _file_books()
            known = _known_titles(files)
        book = _book_of(content, files)
        if book and _tag_is_this_book(title, book):
            own.append(content)
        else:
            other.append(f"- [from {repr(whole_title(book, known)) if book else _UNKNOWN}] {content}")
    return own, other


def notes_block(own: list, other: list) -> str:
    return "\n".join(f"- {c}" for c in own) + ((_HEADER + "\n".join(other)) if other else "")


def split_block(notes: str) -> tuple[str, str]:
    """(notes without the other-books block, the block or '')."""
    cut = notes.find(MARKER)
    return (notes[:cut], notes[cut:]) if cut >= 0 else (notes, "")


def writer_line(title: str, block: str) -> str:
    """The sentence added to a writer's system prompt when the block is in front of it; '' otherwise."""
    if not block:
        return ""
    return ("\nThe notes under FROM OTHER BOOKS are not from '" + title + "'. Never present them as what '" + title
            + "' says or describes; if I use one, I say which book it came from.")
