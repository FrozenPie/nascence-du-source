"""J-6802 / F-8116: composed text (a letter, work, essay, study note) is offered as an 'achieved' deed only to a stand
whose own words name that writing. Retirements on composed text proposed by shared words alone were wrong 37 of 40,
right 0. Action and journal deeds are not touched, and the judge prompt (P-0125) is not touched.

NASCENCE_COMMIT_COMPOSED_NAMED=1 (config/du_switches.env) switches it on; unset or off = every deed is offered as before."""
from __future__ import annotations

import os
import re

COMPOSED_ORIGINS = frozenset(("letter", "my_letter", "peer", "essay", "study", "work", "composition"))
_NAMES_WRITING = re.compile(
    r"\b(?:(?:re)?write|(?:re)?writes|(?:re)?writing|(?:re)?written|(?:re)?wrote|letters?|essays?|study|studies|studying)\b",
    re.IGNORECASE)


def on() -> bool:
    return os.environ.get("NASCENCE_COMMIT_COMPOSED_NAMED", "").strip().lower() in ("1", "true", "on", "live")


def offered(statement: str, origin: str | None) -> bool:
    """May a deed of this origin be proposed as fulfilling a stand with this statement?"""
    if not on() or origin not in COMPOSED_ORIGINS:
        return True
    return bool(_NAMES_WRITING.search(statement or ""))
