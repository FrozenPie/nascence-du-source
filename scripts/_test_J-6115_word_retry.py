"""J-6115: the librarian's word-heading retry. No model, no catalogue, no live store."""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import librarian, library_hand, reading_history  # noqa: E402

assert Path(librarian.__file__).resolve().is_relative_to(ROOT)
ROWS = [
    {"title": "A Bird Book", "author": "a", "language": "['en']", "downloads": "9",
     "subjects": "{'Birds -- North America'}"},
    {"title": "Waterloo", "author": "b", "language": "['en']", "downloads": "99",
     "subjects": "{'Waterloo, Battle of, 1815', 'Cage birds'}"},
]
library_hand._rows = lambda: iter(ROWS)
library_hand.META = Path(__file__)          # only has to exist
library_hand.present_page = lambda rows: None
reading_history.shelf_keys = lambda: set()

words = librarian.word_headings(["Avian behavior", "Water motion"])
assert "birds" in words and "water" in words and "behavior" not in words, words
titles = [r["title"] for r in library_hand.search_by_subjects(words, 8, "distinct", True)]
assert titles == ["A Bird Book"], titles      # not Waterloo, not Cage birds
assert library_hand.search_by_subjects(["water"], 8)[0]["title"] == "Waterloo"   # old rule unchanged


async def _subs(q):
    return ["Avian behavior"]

librarian.subjects_for = _subs
librarian._LOG = Path(tempfile.mkdtemp()) / "librarian_log.jsonl"
os.environ.pop(librarian._WORD_RETRY_ENV, None)
assert "could not find a shelf" in asyncio.run(librarian.ask("q"))
os.environ[librarian._WORD_RETRY_ENV] = "1"
assert "A Bird Book" in asyncio.run(librarian.ask("q"))
bad = {"dampnesss", "qualitys", "ecologicals", "environmentals"}   # J-6635 (F-7885)
made = librarian.word_headings(["Dampness", "Quality", "Ecological", "Environmental"])
assert not bad & set(made) and {"dampness", "qualities"} <= set(made), made
print("OK J-6115")
