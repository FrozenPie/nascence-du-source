"""J-6495 (F-7723): the carrier-note hand declines what is not a note for the carrier; a chimney is not a lamp glass.

Hermetic: lab_env.isolate() with a temp NASCENCE_ROOT and an empty database; supply's own files are redirected into
the lab dir. No model call, no live data. Run: python scripts/_test_J-6495_carrier_note_decline.py
"""
import os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_ROOT"] = tempfile.mkdtemp(prefix="J6495_root_")
import core                                                            # import core BEFORE lab_env
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import supply, dispatch, hands

sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env

NOT_A_NOTE = "You write out a note, but nothing on it is a thing the carrier brings"
# the eight refused rows of F-7723 (the sentence the reader handed the hand) and the 12-23 chimney sentence
JOURNAL = [
    "I want to write in my field-journal.",
    "I want to write a new definition of stability.",
    "I want to write the scene of the storm's arrival.",
    "I want to write the storm and silence.",
    "I want to draft the paragraph describing this combined failure now.",
    "I must seek supplies before I can record the storm's end or write my next thought.",
]
CHIMNEY = "I want to write a short passage comparing the coral's living flesh to the swallow's chimney."

with lab_env.isolate(also=[(supply, ["_F", "_LOG"])], db="empty", allow_contention=True) as lab:
    assert str(supply._F).startswith(str(lab)), supply._F
    # 1. not a note for the carrier: None, and nothing is written
    for s in JOURNAL + [CHIMNEY]:
        assert supply.leave_note(s) is None, s
    assert not supply._F.exists() or not supply._load().get("note"), "a declined sentence left a note"
    # 2. a real note with no goods on it keeps the line
    for s in ("I will write a note for the carrier.", "I leave a list in the letterbox.",
              "I want to write a note about the storm.", "I write to the carrier about the weather."):
        a = supply.leave_note(s)
        assert a and a.startswith(NOT_A_NOTE), (s, a)
    assert not supply._F.exists() or not supply._load().get("note")
    # 3. chimney alone is not lamp glass; the lamp named with it is
    assert supply.leave_note("a note: the chimney needs sweeping").startswith(NOT_A_NOTE)
    for s in ("a lamp chimney please", "I write a list: lamp glass", "a new glass for the lamp",
              "a chimney for the lamp, and matches"):
        a = supply.leave_note(s)
        assert a and "lamp glass" in a and "letterbox" in a, (s, a)
        assert "lamp_glass" in supply._load()["note"]["items"], s
    # 4. goods still order as before (no note word needed)
    a = supply.leave_note("matches please")
    assert a and "matches" in a and supply._load()["note"]["items"] == ["matches"], a
    a = supply.leave_note("For the carrier: milk, and tinned fish for the cat, and lamp oil")
    assert set(supply._load()["note"]["items"]) == {"oil", "cat_food", "milk"}, supply._load()["note"]
    # 5. the dispatch hand names why it declined, and stays silent (no world refusal)
    dispatch._DECLINE["why"] = ""; hands.WORLD_REFUSAL["why"] = ""
    assert dispatch._supply_note(JOURNAL[0], "") is None
    assert dispatch._DECLINE["why"] == "not-a-carrier-note" and not hands.WORLD_REFUSAL["why"]
    dispatch._DECLINE["why"] = ""
    assert dispatch._supply_note("I will write a note for the carrier", "").startswith(NOT_A_NOTE)
    assert dispatch._DECLINE["why"] == ""
    # 6. the second caller (core/study_life.py act(), ~line 1175) calls leave_note only behind hands.wants(verbs,
    #    objects): every object there is a GOODS word or "carrier" / "list", so None cannot come back through it.
    objs = ("oil", "match", "matches", "candle", "candles", "tea", "soap", "paper", "ink", "seed", "seeds",
            "string", "carrier", "list")
    for o in objs:
        a = supply.leave_note(f"I will write a list for the {o}")
        assert a is not None, o
        a = supply.leave_note(f"I need to order some {o}")
        assert a is not None, o
    import inspect, re
    src = inspect.getsource(sys.modules["core.study_life"]) if "core.study_life" in sys.modules else \
        (ROOT / "core" / "study_life.py").read_text(encoding="utf-8")
    m = re.search(r'\("oil", "match", "matches", "candle", "candles", "tea", "soap", "paper", "ink",\s*"seed", "seeds", "string", "carrier", "list"\)\):\s*from core import supply as _sup\s*return _sup\.leave_note\(t\)', src)
    assert m, "study_life's own leave_note gate changed: re-check that None cannot reach it"
print("J-6495 carrier note decline: all checks passed")
