"""J-6137 (F-7131): a claim-test with one judge missing is not a verdict. claim_test_panel returns None and
watershed_promote.scan() leaves the candidate unjudged, so the next scan asks again. No model, no hub: both judge
legs and the classifier are stubbed; all watershed paths point at a temp dir."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789: no write to the tree's data/
import asyncio
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402  -- before anything else, must be THIS checkout

assert Path(core.__file__).resolve().is_relative_to(HERE), core.__file__

from core import left_lane as ll, watershed_promote as wp  # noqa: E402

YES = {"genuine": True, "confidence": 0.9, "reason": "y"}
NO = {"genuine": False, "confidence": 0.6, "reason": "n"}
legs = {}


async def _ask(url, *a, **k):
    v = legs["j1" if url == ll.BASE_URL else "j2"]
    return dict(v) if v else None


ll._ask_claim_test = _ask


def panel(j1, j2):
    legs.update(j1=j1, j2=j2)
    return asyncio.run(ll.claim_test_panel(["a thought"]))


# panel
for j1, j2 in [(None, None), (YES, None), (None, YES), (NO, None), (None, NO)]:
    assert panel(j1, j2) is None, (j1, j2)
assert panel(YES, YES)["genuine"] is True
assert panel(YES, NO)["genuine"] is False and panel(NO, YES)["genuine"] is False

# scan
tmp = Path(tempfile.mkdtemp(prefix="J-6137_"))
wp._WATERSHED_STATE, wp._PROMOTE_STATE, wp._LOG = tmp / "w.json", tmp / "p.json", tmp / "log.jsonl"
wp._WATERSHED_STATE.write_text(json.dumps({"candidates": [
    {"id": "c1", "born": True, "n": 9, "days": [1, 2], "sample_thoughts": ["the river is what I am"]}]}), "utf-8")
wp._already_true_claims = lambda: []
wp._priming_record = lambda samples: {"checked": False, "primed_only": False}


async def _cls(*a, **k):
    return {"classification": "additive", "confidence": 0.9}


async def _control(candidates, now):
    return {"kind": "claim_control", "available": True, "evidence_valid": True}


ll.classify_additive_vs_replacing = _cls
wp.run_claim_control = _control


def scan(j1, j2):
    legs.update(j1=j1, j2=j2)
    out = asyncio.run(wp.scan(cooldown=False))
    judged = json.loads(wp._PROMOTE_STATE.read_text("utf-8"))["judged"]
    return out, judged


for j1, j2 in [(YES, None), (None, YES), (NO, None)]:
    out, judged = scan(j1, j2)
    assert len(out) == 1 and out[0]["claim_test"] is None and judged == {}, (j1, j2, judged)
kinds = [json.loads(l)["kind"] for l in wp._LOG.read_text("utf-8").splitlines()]
assert kinds == ["claim_test_unavailable"] * 3, kinds

# the same candidate is judged normally once both legs answer
out, judged = scan(YES, NO)
assert judged["c1"]["outcome"] == "additive_but_not_genuine", judged
print("J-6137 test OK: one-leg verdicts stay unjudged")
