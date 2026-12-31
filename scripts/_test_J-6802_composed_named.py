"""J-6802: with NASCENCE_COMMIT_COMPOSED_NAMED on, composed text is offered only to a stand that names that writing;
action and journal deeds are unchanged; queued composed items for other stands are set aside, not judged or applied.
Hermetic: temp dir, no model call. Run from the worktree: python scripts/_test_J-6802_composed_named.py"""
import asyncio, os, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core.commitment_ledger as cl            # noqa: E402
assert Path(cl.__file__).resolve().is_relative_to(ROOT), cl.__file__
TMP = Path(tempfile.mkdtemp(prefix="J6802_")); D = TMP / "data"; D.mkdir()
cl._DIR = D
cl._dw_text = lambda cid: ""
from core import achieved_composed, achieved_night, profile   # noqa: E402
achieved_night.NIGHT_DIR = D / "commitment_night"
profile.guard_path = lambda p: p
achieved_night._asleep_for_judging = lambda: True
cl._load_active = lambda: [{"id": "S1"}, {"id": "S2"}]

BODY = "garden river stones gathering quiet morning"
def deed(origin): return [{"origin": origin, "content": BODY, "ts": 5}]
def stand(text): return {"id": "S1", "statement": text, "scope": "", "held_since": 0}
QUIET = "I will keep the garden river stones"
NAMED = "I will write about the garden river stones"

os.environ.pop("NASCENCE_COMMIT_COMPOSED_NAMED", None)
assert cl._achieved_by(stand(QUIET), deed("study")), "off: as before"
os.environ["NASCENCE_COMMIT_COMPOSED_NAMED"] = "1"
for o in sorted(achieved_composed.COMPOSED_ORIGINS):
    assert cl._achieved_by(stand(QUIET), deed(o)) is None and cl._achieved_detail(stand(QUIET), deed(o)) == {}, o
    assert cl._achieved_by(stand(NAMED), deed(o)), o
for o in ("action", "journal"):
    assert cl._achieved_by(stand(QUIET), deed(o)), o
assert cl._achieved_detail(stand(QUIET), deed("study") + deed("action"))["origin"] == "action", "later deed still found"
for text in ("I will write it", "a letter", "my essays", "I am studying", "I have written it"):
    assert achieved_composed.offered(text, "study"), text
for text in ("I will sit in the studio", "I will be steady"):
    assert not achieved_composed.offered(text, "study"), text

def put(sid, text, origin, stage):
    row = {"stand_id": sid, "deed_key": BODY, "deed_origin": origin, "gated": True}
    assert achieved_night.queue(row, {"statement": text, "deed": BODY, "evidence": BODY})
    if stage == "ready":
        p = sorted(achieved_night.NIGHT_DIR.glob("*.wait.json"))[-1]
        p.rename(p.with_name(p.name.replace(".wait.json", ".ready.json")))
put("S1", QUIET, "study", "ready")
assert achieved_night.fulfilled({"S1", "S2"}) == {}, "ready composed item is not applied"
assert len(list(achieved_night.NIGHT_DIR.glob("*.gone.json"))) == 1 and not list(achieved_night.NIGHT_DIR.glob("*.ready.json"))
put("S2", QUIET, "work", "wait")
async def boom(row): raise AssertionError("judged")
cl._achieved_shadow = boom
assert asyncio.run(achieved_night.drain()) == 0
assert len(list(achieved_night.NIGHT_DIR.glob("*.gone.json"))) == 2 and not list(achieved_night.NIGHT_DIR.glob("*.wait.json"))
print("PASS J-6802")
