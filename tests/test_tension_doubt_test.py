import json
from pathlib import Path

from scripts.tension_doubt_test import doubts, main, pairs, score

DATA = Path(__file__).resolve().parent.parent / "docs" / "lab" / "J-5529_data"


def test_rule():
    assert doubts("Is my hesitation weakness?")
    assert not doubts("The split is a necessity.")
    assert not doubts(None)


def test_recorded_scores():
    load = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))
    assert score(load("replay5.json")) == {"tp": 3, "fp": 1, "fn": 1, "tn": 7}
    assert score(load("heldout.json")) == {"tp": 3, "fp": 0, "fn": 3, "tn": 25}


def test_pairs_empty_root(tmp_path, capsys):
    import sqlite3
    (tmp_path / "data" / "memory").mkdir(parents=True)
    (tmp_path / "data" / "subconscious_state.json").write_text('{"tensions": []}', encoding="utf-8")
    sqlite3.connect(tmp_path / "data" / "memory" / "nascence.db").close()
    assert pairs(tmp_path) == []
    out = tmp_path / "p.json"
    main(["pairs", "--root", str(tmp_path), "--out", str(out)])
    assert json.loads(out.read_text(encoding="utf-8")) == []
