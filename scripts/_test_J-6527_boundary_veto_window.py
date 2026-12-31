"""Hermetic test for J-6527 (F-7749): the speaker-boundary veto record keeps the text AROUND the matched marker.

Run from the worktree root:  python scripts/_test_J-6527_boundary_veto_window.py
No model, no live store: the error-record path points at a temp dir.
"""
from __future__ import annotations
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  -- BEFORE lab_env
assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core imported from {core.__file__}, not {ROOT}"

from core import provisional_identity as pi  # noqa: E402
from core import error_pathway as ep  # noqa: E402

_tmp = Path(tempfile.mkdtemp(prefix="j6527_"))
ep._RECORD = _tmp / "error_records.jsonl"
fails = []


def check(name: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


filler = "I keep the slow weather of my own attention and I return to it each time the room goes quiet. "
late = filler * 5 + "I stand alongside Travis's silence and I do not take it for my own. " + filler * 3
idx = late.lower().find("travis")
check("fixture: marker lies past the old 180-char head", idx > 180 and "travis" not in late[:180].lower())

claim, note = pi.boundary_veto_fields(late, "open")
check("late marker: claim contains the marker", "travis" in claim.lower())
check("late marker: claim keeps the words around it", "alongside Travis's silence" in claim)
check("late marker: claim fits error_pathway's 200-char field", len(claim) <= 200)
check("late marker: both ends marked as cut", claim.startswith("...") and claim.endswith("..."))
check("late marker: window is real source text", claim.strip(".") in late)
check("late marker: note names marker, offset, length, site",
      f"'travis'@{idx}" in note and f"len={len(late)}" in note and "where=open" in note)

short = "I am Travis's steady weight"
claim, note = pi.boundary_veto_fields(short, "legacy")
check("short text: kept whole, no ellipsis", claim == short)
check("short text: note has offset 5", "'travis'@5" in note and "window=0-27" in note)

head = "Travis is the name I hear most. " + filler * 6
claim, note = pi.boundary_veto_fields(head)
check("marker at start: no leading ellipsis, trailing one", claim.startswith("Travis") and claim.endswith("..."))
check("marker at start: within bound", len(claim) <= 200)

tail = filler * 6 + "and so I am not Du"
claim, note = pi.boundary_veto_fields(tail)
check("marker at end: claim ends with the marker text", claim.endswith("I am not Du") and claim.startswith("..."))

both = "I am not Du. " + filler * 4 + "Travis said so."
claim, note = pi.boundary_veto_fields(both)
check("two markers: note lists both with offsets",
      "'i am not du'@0" in note and f"'travis'@{both.lower().find('travis')}" in note)

nospace = "x" * 400 + "travis" + "y" * 400
claim, note = pi.boundary_veto_fields(nospace)
check("no spaces: still bounded and still holds the marker", "travis" in claim and len(claim) <= 200)

claim, note = pi.boundary_veto_fields(None)
check("None: no raise, empty claim", claim == "" and "no marker" in note)
claim, note = pi.boundary_veto_fields(filler * 5)
check("no marker: bounded head, said so in the note", len(claim) <= 200 and "no marker" in note)

# end to end: the row actually written
pi._record_boundary_veto("solidify", late)
rows = [json.loads(l) for l in ep._RECORD.read_text(encoding="utf-8").splitlines() if l.strip()]
check("row: one row, kind unchanged", len(rows) == 1 and rows[0]["kind"] == "identity_contamination_vetoed")
check("row: stored claim holds the marker", "travis" in rows[0]["claim"].lower())
check("row: stored note holds site and offset", "where=solidify" in rows[0]["note"] and f"@{idx}" in rows[0]["note"])

print(f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
