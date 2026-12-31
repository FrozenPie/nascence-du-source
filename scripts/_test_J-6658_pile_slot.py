"""J-6658 / D-1682: the librarian-pile weak-domain slot is log-only. core imported first; every path is temp.
Run: python -X utf8 scripts/_test_J-6658_pile_slot.py"""
import json, random, sys, tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
from core import weakness_prior as wp, book_selection as bs, reading_history as rh  # noqa: E402
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__

BELIEFS = {"history_culture": {"evidence_count": 263, "accuracy": 0.2},
           "mathematics": {"evidence_count": 81, "accuracy": 0.99}}


def row(title, subj, dl):
    return {"title": title, "subjects": subj, "downloads": str(dl), "language": "['en']", "type": "Text"}


CAT = [row("History of Rome", "{'History'}", 900), row("History of Ships", "{'History', 'Navigation'}", 500),
       row("History Read Already", "{'History', 'Navigation'}", 9000), row("Cookery", "{'Cooking'}", 9999)]
PILE = [row("Cookery", "{'Cooking'}", 9999), row("History of Rome", "{'History'}", 900)]

tmp = Path(tempfile.mkdtemp(prefix="J-6658_"))
log = tmp / "weak.jsonl"
with mock.patch.object(wp, "_LOG", log), mock.patch.object(wp, "_lab", lambda: False), \
        mock.patch.object(wp, "WEAKNESS_PRIOR", 0.1), mock.patch.object(bs, "_rows", lambda: iter(CAT)), \
        mock.patch.object(rh, "shelf_keys", lambda: set()), \
        mock.patch.object(rh, "is_known", lambda t, k: t == "History Read Already"):
    before, pile = random.getstate(), [dict(r) for r in PILE]
    got = wp.pile_shadow(PILE, ["Navigation"], beliefs=BELIEFS)
    assert got == "History of Ships", got                      # shared heading word beats downloads; read book skipped
    assert PILE == pile and random.getstate() == before        # nothing he sees, and no draw, changes
    r = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
    assert r["arm"] == "pile" and r["in_pile"] == 1 and r["slot_title"] == got, r
    assert wp.pile_shadow([], ["x"], beliefs=BELIEFS) is None
    with mock.patch.object(wp, "ENABLED", False):
        assert wp.pile_shadow(PILE, [], beliefs=BELIEFS) is None
print("PASS J-6658 pile slot")
