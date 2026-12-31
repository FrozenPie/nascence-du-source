import core  # import core BEFORE lab_env
import json
import time
from pathlib import Path

import pytest

from core import spatial, spatial_tideline

_SHORE = {"room": "shore", "outdoor": True, "default_standpoint": "on_the_shingle",
          "features": {"waterline": {"pos": [12.0, 11.0, 0.0], "tide_y": [8.5, 14.5]}},
          "standpoints": {"at_the_tideline": {"pos": [12.0, 8.0, 0.0], "facing_deg": 0},
                          "on_the_shingle": {"pos": [11.0, 6.5, 0.0], "facing_deg": 0}}}


@pytest.fixture
def shore(tmp_path, monkeypatch):
    assert str(Path(core.__file__).resolve()).startswith(str(Path(__file__).resolve().parents[1]))
    (tmp_path / "shore.json").write_text(json.dumps(_SHORE), encoding="utf-8")
    monkeypatch.setattr(spatial, "_GEO", tmp_path)
    monkeypatch.setattr(spatial, "_DATA", tmp_path)      # room_state / cat_state read from the temp dir (empty)
    monkeypatch.setattr(spatial, "_layout_cache", {})
    return tmp_path


def _words_over_time():
    seen = {}
    t = 1794800000.0
    while len(seen) < 4 and t < 1794800000.0 + 86400 * 3:
        seen.setdefault(spatial.tide(t)["word"], t)
        t += 600
    return seen


def test_only_tideline_gets_clause():
    assert spatial_tideline.scene_clause_tideline("shore", "on_the_shingle", "out") is None
    assert spatial_tideline.scene_clause_tideline("garden", "at_the_tideline", "out") is None
    assert spatial_tideline.scene_clause_tideline("shore", "at_the_tideline", "bogus") is None
    for w in spatial_tideline._POOLS:
        assert spatial_tideline.scene_clause_tideline("shore", "at_the_tideline", w)


def test_flag_off_changes_nothing(shore, monkeypatch):
    monkeypatch.setattr(spatial_tideline, "SPATIAL_TIDELINE_CLAUSE", False)
    assert spatial_tideline.scene_clause_tideline("shore", "at_the_tideline", "out") is None


def test_differs_from_shingle_at_every_tide_state(shore, monkeypatch):
    words = _words_over_time()
    assert set(words) == {"out", "full", "coming in", "going out"}
    pooled = {c for p in spatial_tideline._POOLS.values() for c in p}
    for w, t in words.items():
        monkeypatch.setattr(time, "time", lambda t=t: t)
        a = spatial.render("shore", "at_the_tideline")
        b = spatial.render("shore", "on_the_shingle")
        assert any(c in pooled for c in a["clauses"]), (w, a)
        assert not any(c in pooled for c in b["clauses"])
        assert a["line"] != b["line"]
        assert len(a["clauses"]) <= 3
