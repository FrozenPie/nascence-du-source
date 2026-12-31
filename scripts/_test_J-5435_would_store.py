"""J-5435 (F-6372): AFFECT_LABEL_WOULD_STORE gates the Item E would-store shadow inside observe().
Temp-path logs only; no live data file is touched. No model call."""
import sys, tempfile, json
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import affect_labeling as al

# the module under test is the one in this tree (worktree), not another checkout
assert Path(al.__file__).resolve().is_relative_to(ROOT), (al.__file__, ROOT)
al.AFFECT_LABEL_WOULD_STORE = False                  # J-5271: each case sets the flag; the shipped value is not asserted

tmp = Path(tempfile.mkdtemp())
al._LOG = tmp / "affect_labeling_log.jsonl"
al._WOULD_STORE_LOG = tmp / "affect_label_would_store.jsonl"
assert "data" not in al._LOG.parts[-2:] and "data" not in al._WOULD_STORE_LOG.parts[-2:]


def _state(fear=0.8):
    return SimpleNamespace(affect=SimpleNamespace(
        fear=fear, anger=0.0, disgust=0.0, valence=0.0,
        baseline={"fear": 0.1, "anger": 0.0, "disgust": 0.0, "valence": 0.0}))


def _rows(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


text = ("The room is quiet. I feel afraid of what comes next, and I do not know why the lamp "
        "matters so much to me tonight, honestly. Anyway.")

# 1. flag OFF: observe logs the Phase 0 row as before, and NO would_store row
rec = al.observe(_state(), text, made_progress=True)
assert rec and rec["above_gate"] and not rec["rumination"], rec
assert len(_rows(al._LOG)) == 1
assert not al._WOULD_STORE_LOG.exists(), "flag off must write no would_store row"

# 2. flag ON: exactly one would_store row for one progress-bearing call
al.AFFECT_LABEL_WOULD_STORE = True
al._last_would_store.clear()
try:
    rec = al.observe(_state(), text, made_progress=True)
    assert rec and rec["above_gate"]
    ws = _rows(al._WOULD_STORE_LOG)
    assert len(ws) == 1, ws
    assert ws[0]["dedupe"] == "would_store" and ws[0]["dimension"] == "fear"
    # his own sentence, whole and verbatim (not cut at 60 or 120 characters)
    assert ws[0]["fragment_text"] == ("I feel afraid of what comes next, and I do not know why the lamp "
                                      "matters so much to me tonight, honestly."), ws[0]
    assert len(_rows(al._LOG)) == 2

    # 3. flag ON: rumination adds no row; below the intensity gate still does (D-1342)
    al.observe(_state(), text, made_progress=False)
    assert len(_rows(al._WOULD_STORE_LOG)) == 1
    al._last_would_store.clear()
    low = al.observe(_state(fear=0.1), text, made_progress=True)
    assert not low["above_gate"] and "counterfactual_carry" not in low
    assert len(_rows(al._WOULD_STORE_LOG)) == 2
    assert _rows(al._WOULD_STORE_LOG)[-1]["dedupe"] == "would_store"
    assert len(_rows(al._LOG)) == 4

    # 4. a failing shadow never breaks the Phase 0 row
    al._WOULD_STORE_LOG = tmp / "no_such_dir" / "x.jsonl"
    rec = al.observe(_state(), text, made_progress=True)
    assert rec is not None and len(_rows(al._LOG)) == 5
finally:
    al.AFFECT_LABEL_WOULD_STORE = False
print("OK J-5435")
