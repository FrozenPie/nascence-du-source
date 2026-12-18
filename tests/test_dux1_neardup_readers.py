"""J-5406: the scoring helpers of scripts/dux1/neardup_readers.py (no model call)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1"))

import neardup_readers as R  # noqa: E402


def test_parse():
    assert R.parse('{"same": true}') is True
    assert R.parse('{"same": "False"}') is False
    assert R.parse('{"only_in_a": "x", "same": false') is False   # cut reply, verdict still readable
    assert R.parse("no verdict here") is None


def test_key_ignores_order():
    assert R.key_of("a", "b") == R.key_of("b", "a") != R.key_of("a", "c")


def test_kappa():
    assert R.kappa([True, False], [True, False]) == 1.0
    assert R.kappa([True, False], [False, True]) == -1.0
    assert R.kappa([False, False], [False, False]) is None


def test_surface_measures():
    s = R.surface_measures("The sea, at night.", "the sea at night")
    assert s["same_words"] and s["cut_copy"] and s["seq"] == 1.0
    s = R.surface_measures("I want to go", "I want to go and ask him")
    assert s["cut_copy"] and not s["same_words"]


def test_verdict_needs_both_orders(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "OUT", str(tmp_path))
    rows = [("k1", "ab", True), ("k1", "ba", True), ("k2", "ab", True), ("k2", "ba", False), ("k3", "ab", True)]
    with open(tmp_path / "calls_gemma.jsonl", "w", encoding="utf-8") as f:
        for k, o, s in rows:
            f.write(json.dumps({"key": k, "order": o, "same": s}) + "\n")
    v = R.verdicts("gemma")
    assert v["k1"][:2] == (True, False)
    assert v["k2"][:2] == (False, True)
    assert v["k3"][0] is None
