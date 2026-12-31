"""J-5462 (F-6432, plan closure_law): is a deed of the SAME KIND as the commitment it is said to fulfil?

Kinds: reading (open / read a book, check a text), writing (write, note, record, journal, letter), world (a physical act),
other (none of these can be told from the words). A stand and a deed match only when both have the same kind and that kind
is not 'other'. So a world act is never closed by a study note or a letter. Deterministic word rules, no model call, no
prompt. Pure functions; core/closure.py decides what to do with the answer (closure.COMMITMENT_KIND_MATCH, off).
"""
from __future__ import annotations

import re

READING, WRITING, WORLD, OTHER = "reading", "writing", "world", "other"

# Order matters: writing, then reading, then world ("open the book waiting on the desk" is reading, not waiting).
_RX_WRITING = re.compile(
    r"\b(?:write|writing|wrote|record|jot|compose|journal(?:ling|ing)?\s+(?:this|that|about)|"
    r"note\s+(?:this|that|these|those|down|the|what|how)|anchor\b.*\bnotes?\b|"
    r"(?:send|answer)\b.*\bletters?\b|reply\s+to)\b", re.I)
_RX_READING = re.compile(
    r"\b(?:read|reading|reread|(?:open|turn)\w*\b[^.;]*\b(?:book|page|volume|chapter)s?|"
    r"check\b[^.;]*\bnotes|in\s+the\s+(?:text|book|chapter|pages)|look\s+(?:it\s+)?up)\b", re.I)
_RX_WORLD = re.compile(
    r"\b(?:refill|fill|close|shut|open\s+the\s+(?:door|grate|window|tin)|gather|kneel|light|strike|clear|sweep|feed|water|sow|"
    r"weed|harvest|walk|step|go\s+(?:out|down|to)|climb|wade|swim|watch|listen|look\s+at|wait\s+for|sit|stand|leave|move|"
    r"carry|fetch|mend|build|set|bank|wind|name|named|warm(?:th)?|call)\b", re.I)

# Deed side. Fragment origins that are my own writing; 'peer' also held my own letters before the `own_origins` switch.
_WRITTEN_ORIGINS = frozenset(("study", "work", "journal", "essay", "letter", "peer", "my_letter", "composition"))
# 'action' deeds are read from core/activity_memory._summary: either one of its sentences or "<action_type> <target> - ...".
_RX_ACT_READING = re.compile(r"^(?:librarian\b|read\b|switch(?:ed to reading)?\b|returned to '|recall_evidence\b|search_works\b)",
                             re.I)
_RX_ACT_WRITING = re.compile(r"^(?:wrote\b|study\b|journal\b|authored\b|composed\b|letter\b|letter_out\b)", re.I)
_RX_ACT_NOT_MINE = re.compile(r"^(?:received a letter\b|letter_in\b|browse|given\b)", re.I)   # not a deed that finishes a stand


def stand_kind(statement: str) -> str:
    s = statement or ""
    for kind, rx in ((WRITING, _RX_WRITING), (READING, _RX_READING), (WORLD, _RX_WORLD)):
        if rx.search(s):
            return kind
    return OTHER


def deed_kind(origin: str, deed: str) -> str:
    o, d = (origin or "").strip().lower(), (deed or "").strip()
    if o in _WRITTEN_ORIGINS:
        return OTHER if d.lower().startswith("(a letter from") else WRITING      # a letter I RECEIVED is not my deed
    if o != "action" or not d or _RX_ACT_NOT_MINE.search(d):
        return OTHER
    if _RX_ACT_READING.search(d):
        return READING
    if _RX_ACT_WRITING.search(d):
        return WRITING
    return WORLD


def kind_match(statement: str, origin: str, deed: str) -> tuple[bool, str, str]:
    """(matches, stand kind, deed kind)."""
    sk, dk = stand_kind(statement), deed_kind(origin, deed)
    return (sk == dk and sk != OTHER), sk, dk
