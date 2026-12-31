"""J-5517: scripts/lab_battery.py offline (stubbed HTTP, temp cache). No hub, no core import."""
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import lab_battery as lb  # noqa: E402


def _setup(tmp_path, monkeypatch, cell, reply=lambda payload: {"verdict": True}, **top):
    calls = []

    def fake_urlopen(req, timeout=None):
        payload = json.loads(req.data)
        calls.append(payload)
        return io.BytesIO(json.dumps({"message": {"content": json.dumps(reply(payload))}}).encode())

    monkeypatch.setattr(lb.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(lb, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(lb, "RUNS", tmp_path / "runs")
    (tmp_path / "cases.json").write_text(json.dumps(
        [{"id": "a", "user": "u1", "label": "X"}, {"id": "b", "user": "u2", "label": "Y"}]), encoding="utf-8")
    base = {"id": "c", "hub": "http://127.0.0.1:1", "cases": str(tmp_path / "cases.json"), "system": "s",
            "model": "m", "temperature": 0.0, "num_predict": 5, "timeout": 1, "key": "verdict"}
    man = tmp_path / "manifest.json"
    man.write_text(json.dumps({"cells": [{**base, **cell}], **top}), encoding="utf-8")

    def run(*args):
        monkeypatch.setattr(sys, "argv", ["lab_battery", str(man), *args])
        return lb.main()

    def last():
        return json.loads(sorted((tmp_path / "runs").glob("*.json"))[-1].read_text(encoding="utf-8"))

    return run, last, calls


def test_cache_and_bar(tmp_path, monkeypatch):
    run, last, calls = _setup(tmp_path, monkeypatch, {"bar": {"label_true": {"X": ">=1", "Y": "<=0"}}})
    assert run() == 0 and len(calls) == 2
    assert last()["results"][0]["score"]["passes_bar"] is False
    assert run() == 0 and len(calls) == 2  # second run is all cache


def test_sweep_numeric_threshold_shares_calls(tmp_path, monkeypatch):
    cell = {"kind": "number", "key": "n", "sweep": {"threshold": [3, 8]}}
    run, last, calls = _setup(tmp_path, monkeypatch, cell, reply=lambda p: {"n": 5})
    assert run() == 0 and len(calls) == 2
    got = {r["cell"]: r["score"]["by_label"]["X"]["true"] for r in last()["results"]}
    assert got == {"c|threshold=3": 1, "c|threshold=8": 0}


def test_sweep_temperature_makes_new_calls(tmp_path, monkeypatch):
    run, _, calls = _setup(tmp_path, monkeypatch, {"sweep": {"temperature": [0.0, 0.7]}})
    assert run() == 0 and len(calls) == 4


def test_ramses_refused_and_max_calls(tmp_path, monkeypatch):
    run, _, calls = _setup(tmp_path, monkeypatch, {"hub": "http://LAN-HOST:11434"})
    assert run() == 2 and not calls
    run, last, calls = _setup(tmp_path, monkeypatch, {})
    assert run("--max-calls", "1") == 0 and len(calls) == 1
    assert last()["results"][0]["complete"] is False
