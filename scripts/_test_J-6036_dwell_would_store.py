"""J-6036: a felt-shift dwell release hands its naming to Item E's would-store sidecar (record only).
Temp-path state and logs only; the judge is a stub. No model call."""
import asyncio, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import affect_labeling as al, sitting as S

assert Path(al.__file__).resolve().is_relative_to(ROOT), (al.__file__, ROOT)
al.AFFECT_LABEL_DWELL_WOULD_STORE = False             # J-6086: each case sets the switch; the shipped value is not asserted

tmp = Path(tempfile.mkdtemp())
S._STATE, S._RELEASE_LOG = tmp / "sit.json", tmp / "release.jsonl"
al._WOULD_STORE_LOG = tmp / "would.jsonl"


def rows():
    p = al._WOULD_STORE_LOG
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


thought = "The lamp is on. I am frustrated. I am afraid. The third page ended where I started."


def run(sit_ts, verdict, priors=("I am stuck.",), dwelt=1):
    S._save({"active": True, "text": "the book looped", "kind": "failure", "ts": sit_ts, "dwelt": dwelt,
             "integrable": False, "namings": list(priors)})

    async def judge(*a, **k):
        return {"clean_clause": True, "concrete": True, "under_arousal": False, **verdict}
    return asyncio.run(S.judge_dwell_release(judge, ["http://stub"], thought, "", "c"))


shift = {"shift": True, "willingness": False, "naming": "I am frustrated."}

# switch off: nothing recorded, release unchanged
r = run(1.0, shift)
assert r["reason"] == "felt_shift" and rows() == [], (r, rows())

al.AFFECT_LABEL_DWELL_WOULD_STORE = True
# willingness release and unreleased judgement record nothing
assert run(2.0, {"shift": False, "willingness": True, "naming": "I am frustrated."})["reason"] == "willingness"
assert run(3.0, {"shift": False, "willingness": False, "naming": "I am frustrated."})["released"] is False
# a naming the judge reworded is never stored as mine
assert run(4.0, {**shift, "naming": "I feel great frustration."})["reason"] == "felt_shift"
assert rows() == []
# D-1676: a naming with no detected feeling dimension writes nothing, and does not use up the sit
assert run(5.0, shift)["reason"] == "felt_shift" and rows() == [], rows()
# felt shift with a detected dimension: one row, my own sentence only, tagged
shift = {**shift, "naming": "I am afraid."}
run(5.0, shift)
w = rows()
assert len(w) == 1 and w[0]["fragment_text"] == "I am afraid." and w[0]["source"] == "dwell", w
assert w[0]["dimension"] == "fear" and w[0]["review_label"] is None
# same sit again: still one
run(5.0, shift)
assert len(rows()) == 1
# safety ceiling records nothing
S._save({"active": True, "text": "x", "ts": 6.0, "dwelt": S.MAX_DWELL_CYCLES - 1, "integrable": False,
         "namings": ["I am stuck."]})
S.dwell_tick()
assert len(rows()) == 1
assert S._RELEASE_LOG.exists(), "release log went to the temp path"
print("OK J-6036")
