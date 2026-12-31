"""J-5539: the follow-line grounds shadow counts, and changes nothing. Temp log dir only."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import follow_grounds_filter as f  # noqa: E402

eps = [{"fragment_id": 1, "origin": "study", "content": "[My study note: x] a"},
       {"fragment_id": 2, "origin": "journal", "content": "(my journal) I"},
       {"fragment_id": 3, "origin": "journal_week", "content": "[the world's week] b"},
       {"fragment_id": 4, "origin": "journal_week", "content": "[my week] c"},
       {"fragment_id": 5, "origin": "reading", "content": "[From 'b'] d"}]
before = json.dumps(eps)
with tempfile.TemporaryDirectory() as d:
    assert f.shadow(eps, "route2", None, 1.0, d) is None
    assert not (Path(d) / f.LOG_NAME).exists()
    row = f.shadow(eps, "follow_line", "t", 1.0, d)
    assert (row["n_study_note"], row["n_own_writing"], row["n_ground"]) == (1, 2, 2), row
    assert not row["would_be_ungrounded"]
    assert f.shadow(eps[:2], "follow_line", "t", 2.0, d)["would_be_ungrounded"]
    assert not f.shadow([], "follow_line", "t", 3.0, d)["would_be_ungrounded"]
    assert len((Path(d) / f.LOG_NAME).read_text(encoding="utf-8").splitlines()) == 3
assert f.shadow(eps, "follow_line", None, 1.0, "Z:/no/such/dir") is None
assert json.dumps(eps) == before
print("OK")
