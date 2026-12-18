"""J-6306: the library log and the selection log say which route a book came by. Temp paths, no network."""
import json, logging, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import library_hand as lh, book_selection as bs, content_risk as cr

tmp = Path(tempfile.mkdtemp())
(tmp / "meta.csv").write_text("x", encoding="utf-8")
lh.META, lh.BOOKS = tmp / "meta.csv", tmp
bs.LOG, bs.COVERAGE = tmp / "sel.jsonl", tmp / "cov.json"
cr.shadow_check = lambda *a, **k: None
lh._set_current = lambda p: None
lh._load_last_fetch = lambda: 0.0
lh._save_last_fetch = lambda t: None
lh._FETCH_COOLDOWN_S = 0
ROW = {"id": "PG1", "title": "Tide Pools", "author": "A", "subjects": "", "downloads": "5"}
(tmp / "Tide_Pools.txt").write_text("t", encoding="utf-8")      # already on disk, so nothing is downloaded
lh._search = lambda topic: dict(ROW)
seen = []
lh.logger.info = lambda msg, *a: seen.append(msg % a)

lh.present_page([ROW]);            pile = lh.pick_from_browse("the tide pools book")
lh._last_browse, lh._last_browse_ts = [{**ROW, "route": "browse_page"}], __import__("time").time()
page = lh.pick_from_browse("tide pools")
for topic, row in [(None, dict(ROW)), (None, pile), (None, page), ("the sea", None), (None, None)]:
    assert lh.request_book(topic, row), (topic, row)
recs = [json.loads(l) for l in (tmp / "sel.jsonl").read_text(encoding="utf-8").splitlines()]
assert [r["route"] for r in recs] == ["engine", "librarian_pile", "browse_page", "topic", "serendipity"], recs
assert [r["reason"] for r in recs] == ["browse_pick", "browse_pick", "browse_pick", "topic", "explore"], recs
asked = [s for s in seen if "ASKED FOR A BOOK" in s]
assert asked[0] == "[library] he ASKED FOR A BOOK (serendipity): 'Tide Pools' by A [route=engine]", asked[0]
assert "route" not in ROW
print("ALL PASS")
