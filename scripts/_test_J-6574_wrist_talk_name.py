"""J-6574: the device's own name, or a naming sentence, is not an answer to the talk question. Pure parse, no store is touched.
Run: python scripts/_test_J-6574_wrist_talk_name.py"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401

assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import wrist_interview as wi  # noqa: E402

N = "Tide-Mark"
CASES = [("Tide-Mark", ""), ("'Tide-Mark'.", ""), ("hello, Tide Mark", ""),
         ("I will give it the name 'Tide-Mark,' signifying the pause", ""), ("your name is Tide-Mark", ""),
         ("Tide-Mark, be quiet", "quiet"), ("Tide-Mark, chatty", "chatty"), ("normal", "normal"),
         ("whatever suits the hour, Tide-Mark", "normal"), ("whatever suits you", "normal")]
bad = [(s, want, wi.parse_talk(s, True, N)) for s, want in CASES if wi.parse_talk(s, True, N) != want]
print("ok %d/%d" % (len(CASES) - len(bad), len(CASES)), bad or "")
sys.exit(1 if bad else 0)
