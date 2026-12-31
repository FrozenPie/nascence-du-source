"""
A kind for the carrier note refusal, FOR INSTRUMENTS ONLY (J-6530, F-7758, D-1647; cut down by J-6538).

core.procedures.refusal_kind tags a refusal already / skill / precond and gives "unknown" to the rest. J-6530 built
this table to name 14 plain sentences it left unknown (49 of 68 graded world refusals in the 14 days to 2026-12-24).
J-6538 moved the 13 precond sentences (J-6599 added 3 cat ones, D-1654) into the live table (core.procedures._PRECOND_SAID, a row of REFUSAL_KINDS), so
there is one source for them. What is left here is the one sentence whose kind the live table does not have.

What this is not:
  * It is not imported by core/ or nodes/. No live path reads it: no rung, no dock, no evidence tag, no shadow row and
    no sentence Du is told changes because of this file.
  * It never overrules the live table. instrument_kind() returns the live kind whenever that is not "unknown", and
    looks here only for the rest.
  * It holds no "skill" and no "precond". Under skill-only docking (D-0804, J-4181) only a skill refusal docks a rung,
    so a skill row needs a ruling; a precond row belongs in core.procedures._PRECOND_SAID, not here.

Kind:
  object   the hand ran, and what was asked of it is not a thing that hand does (the carrier note that names no goods).
           Kept apart from precond on purpose: J-6480 read all 8 of these in the window as the wrong hand chosen
           (docs/reviews/refusal_hand_routing_2026-12-25.md), so counting them as a world precondition would hide
           that. A judgement (decision D-1647), not a measurement. The live table still calls this sentence unknown.

Fragments are literal pieces of the hands' own sentences, per module, in the style of core.procedures._SAID_CENSUS.
A fragment may hold "{}" where the source sentence has an f-string placeholder. scripts/_test_J-6530_refusal_kind_table.py
reads the sentences out of the source and fails if one is reworded.

    python scripts/refusal_kind_table.py     # prints the table size; reads and writes nothing
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401  (before anything else from the tree, so the tree under test is the one imported)
from core.procedures import refusal_kind  # noqa: E402  pure: a word table over the answer text

KINDS = ("object",)

# module -> ((fragment of the sentence that module returns, kind), ...)
INSTRUMENT_KINDS = {
    "supply": (
        ("but nothing on it is a thing the carrier brings", "object"),
    ),
}


def _rx(fragment: str) -> str:
    """The fragment as a pattern: literal text, with each "{}" standing for whatever the hand put there."""
    return r".+?".join(re.escape(p) for p in fragment.split("{}"))


_TABLE = [(kind, re.compile(_rx(frag), re.I)) for frags in INSTRUMENT_KINDS.values() for frag, kind in frags]


def table_kind(answer: str) -> str:
    """The kind this table alone gives the answer, or "unknown". Pure."""
    a = answer or ""
    for kind, rx in _TABLE:
        if rx.search(a):
            return kind
    return "unknown"


def instrument_kind(answer: str) -> str:
    """The kind for a reader of the logs: the live kind when there is one, this table's kind otherwise. Pure."""
    live = refusal_kind(answer)
    return live if live != "unknown" else table_kind(answer)


if __name__ == "__main__":
    n = sum(len(v) for v in INSTRUMENT_KINDS.values())
    print("refusal_kind_table: %d sentences over %d modules; kinds %s" % (n, len(INSTRUMENT_KINDS), ", ".join(KINDS)))
