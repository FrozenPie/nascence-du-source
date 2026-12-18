"""J-5393 / F-6310: the pursuit advance panel (P-0100) keeps Du's originals whole in a sidecar.
Temp paths only: pursuits._DIR is redirected to tmp_path and every register read/write is faked."""
import asyncio
import json
import sys
import time
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

LONG_THOUGHT = "The tide answers the moon, and " + ("the pull is felt twice because the far side lags; " * 12) + "END-OF-THOUGHT"
LONG_STANDING = "The moon pulls the near water. " + ("And the earth is pulled from under the far water. " * 10) + "END-OF-STANDING"


def _fake_mod(monkeypatch, name, **attrs):
    mod = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(mod, k, v)
    monkeypatch.setitem(sys.modules, name, mod)
    pkg, _, leaf = name.rpartition(".")
    if pkg and pkg in sys.modules:
        monkeypatch.setattr(sys.modules[pkg], leaf, mod, raising=False)
    return mod


@pytest.fixture
def pu(tmp_path, monkeypatch):
    from core import pursuits as m
    from core import pursuit_originals as po
    monkeypatch.setattr(m, "_DIR", tmp_path)
    monkeypatch.setattr(m, "_SHADOW", tmp_path / "pursuits_shadow.jsonl")
    monkeypatch.setattr(m, "_save", lambda items: None)
    monkeypatch.setattr(m, "_log", lambda ev: None)
    monkeypatch.setattr(m, "PURSUITS_SAVE_OFFLOOP", False)
    m.tmp = tmp_path
    m.po = po
    return m


def _sweep(pu, monkeypatch, verdict, tries=0):
    assert len(LONG_THOUGHT) > 400 and len(LONG_STANDING) > 400
    p = {"id": "p1", "question": "What moves the tide?", "status": "active", "standing": LONG_STANDING,
         "thoughts": ["step one"], "heat": 0.5,
         "pending": [{"thought": LONG_THOUGHT, "prior_standing": "an older standing", "ts": 1.0, "cycle_id": "c",
                      "tries": tries, "thought_sha": "sha-abc"}]}
    monkeypatch.setattr(pu, "_load", lambda: [p])

    async def rule_detail(system, user, key, **kw):
        return {"verdict": verdict, "how": "agree", "why": "because"}

    async def sweep(items):
        return None
    _fake_mod(monkeypatch, "core.judge_panel", rule_detail=rule_detail)
    _fake_mod(monkeypatch, "core.needle_triage", read=lambda *a, **k: None)
    _fake_mod(monkeypatch, "core.pursuit_close_shadow", sweep=sweep)
    _fake_mod(monkeypatch, "core.follow_line", board=lambda *a, **k: None)
    out = asyncio.run(pu.judge_pending())
    return out, p, pu.po.rows(pu.tmp)


def test_confirm_keeps_thought_and_replaced_standing_whole(pu, monkeypatch):
    out, p, rows = _sweep(pu, monkeypatch, True)
    assert out["confirmed"] == 1 and p["standing"] == LONG_THOUGHT          # panel behaviour unchanged
    assert len(rows) == 1
    r = rows[0]
    assert r["verdict"] == "confirm" and r["pursuit_id"] == "p1" and r["thought_sha"] == "sha-abc"
    assert r["thought"] == LONG_THOUGHT                                     # whole, not a 200-character cut
    assert r["previous_standing"] == LONG_STANDING                          # the standing the confirm replaced
    assert r["new_standing"] == LONG_THOUGHT
    assert r["standing_at_nomination"] == "an older standing"
    assert r["how"] == "agree" and r["why"] == "because" and isinstance(r["ts"], float)


def test_refute_keeps_thought_whole_and_standing_untouched(pu, monkeypatch):
    out, p, rows = _sweep(pu, monkeypatch, False)
    assert out["refuted"] == 1 and p["standing"] == LONG_STANDING and p["pending"] == []
    assert len(rows) == 1 and rows[0]["verdict"] == "refute"
    assert rows[0]["thought"] == LONG_THOUGHT and rows[0]["previous_standing"] == LONG_STANDING
    assert rows[0]["new_standing"] is None


def test_drop_after_retries_keeps_thought_whole(pu, monkeypatch):
    out, p, rows = _sweep(pu, monkeypatch, None, tries=pu._JUDGE_RETRIES)
    assert out["dropped"] == 1 and p["pending"] == []
    assert len(rows) == 1 and rows[0]["verdict"] == "drop" and rows[0]["thought"] == LONG_THOUGHT


def test_judge_unavailable_still_pending_writes_nothing(pu, monkeypatch):
    out, p, rows = _sweep(pu, monkeypatch, None, tries=0)
    assert out["kept_pending"] == 1 and len(p["pending"]) == 1 and rows == []


def test_overflow_discard_unjudged_is_kept_whole(pu, monkeypatch):
    now = time.time()
    old = [{"thought": (LONG_THOUGHT if i == 0 else f"old {i}"), "thought_sha": f"s{i}", "ts": float(i)} for i in range(12)]
    p = {"id": "p1", "question": "What moves the tide, and why twice a day?", "status": "active", "heat": 0.5,
         "centroid": [1.0, 0.0], "recent_vecs": [[0.0, 1.0]], "thoughts": ["t"], "last_touched": now, "born": now,
         "standing": LONG_STANDING, "pending": old}
    monkeypatch.setattr(pu, "_load", lambda: [p])
    monkeypatch.setattr(pu, "_last_observe", 0.0)
    monkeypatch.setattr(pu, "_flow_on", lambda name: False)
    pu.observe("a long enough new thought about the tide and the moon", vec=[1.0, 0.0])
    assert len(p["pending"]) == 12 and p["pending"][0]["thought"] == "old 1"          # the cap behaves as before
    rows = pu.po.rows(pu.tmp)
    assert len(rows) == 1 and rows[0]["verdict"] == "discard_unjudged" and rows[0]["thought_sha"] == "s0"
    assert rows[0]["thought"] == LONG_THOUGHT and rows[0]["previous_standing"] == LONG_STANDING


def test_file_is_append_only_and_never_trimmed(pu):
    big = "x" * 4000
    for i in range(400):                                   # ~1.7 MB: far past pursuits_judged's 256 KB trim check
        pu._keep_original({"id": "p", "standing": big}, {"thought": big, "ts": float(i), "thought_sha": f"s{i}"}, "refute")
    lines = (pu.tmp / "pursuits_originals.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 400
    assert json.loads(lines[0])["thought_sha"] == "s0" and len(json.loads(lines[0])["thought"]) == 4000
    assert pu.po.rows(pu.tmp, thought_sha="s399")[0]["thought"] == big


def test_sha_computed_when_item_has_none(pu):
    item = {"thought": "a thought with no stored sha", "ts": 12.5}
    pu._keep_original({"id": "p9", "standing": "s"}, item, "evicted_unjudged")
    r = pu.po.rows(pu.tmp, pursuit_id="p9")[0]
    assert r["thought_sha"] == pu._thought_sha(item["thought"], 12.5) and r["verdict"] == "evicted_unjudged"


def test_fail_open_writer_error_changes_nothing(pu, monkeypatch):
    def boom(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(pu.po, "keep", boom)
    out, p, rows = _sweep(pu, monkeypatch, True)
    assert out["confirmed"] == 1 and p["standing"] == LONG_THOUGHT and rows == []


def test_non_live_refusal_is_swallowed(pu, monkeypatch):
    from core import profile

    def refuse(path):
        raise profile.NonLiveWriteError("refused")
    monkeypatch.setattr(profile, "guard_path", refuse)
    assert pu.po.keep(pu.tmp, {"id": "p"}, {"thought": "t"}, "refute") is False
    assert not (pu.tmp / "pursuits_originals.jsonl").exists()
    out, p, rows = _sweep(pu, monkeypatch, False)
    assert out["refuted"] == 1 and rows == []
