"""A claim that came out of a book (2026-12-23, F-7621): the claim keeps the name of the book that argued it, and that
book's own passages are not the only thing it is weighed against.

follow_line.run() calls start(ent) once; the generation stops then label the claim through label(), stop 1 asks memory a
second time with the book left out (gather_grounds), and stop 5 looks for objections only in what did not come from the
book (against_grounds). ON = False restores the old behaviour. Restart-gated."""
from __future__ import annotations

import contextvars
import logging

logger = logging.getLogger("nascence.follow_line")

ON = True
_book: contextvars.ContextVar = contextvars.ContextVar("_follow_claim_book", default="")


def start(ent: dict) -> str:
    """Remember which book this run's claim came from ('' = none). Set on every run, so nothing carries over."""
    by = (ent or {}).get("asked_by") or {}
    book = str(by.get("book_title") or "").strip() if ON and (ent or {}).get("source") == "claim" else ""
    _book.set(book)
    return book


def book() -> str:
    return _book.get()


def label(base: str) -> str:
    """"CLAIM" for a book's claim says whose argument it is."""
    b = _book.get()
    if not b or base != "CLAIM":
        return base
    return f"CLAIM (I read this in the book '{b}'; it is the book's argument, not something I have established)"


def is_from(text: str, title: str) -> bool:
    return bool(title) and title.lower() in (text or "").lower()


def arrange(first: list, outside: list) -> list:
    """Grounds from elsewhere first (so stop 5's numbers 1..n are the same numbers in the whole list), then the book's own
    passages, marked from_source. Nothing that stop 1 found from the book is left out."""
    own = [dict(g, from_source=True) for g in (first or []) if is_from(g.get("text", ""), _book.get())]
    return list(outside or []) + own


def against_grounds(cargo: dict) -> list:
    """What an objection may be drawn from: for a book's claim, only what did not come from that book."""
    return [g for g in (cargo.get("grounds") or []) if not g.get("from_source")]
