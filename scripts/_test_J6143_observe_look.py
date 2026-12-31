"""J-6143: the look hand's verb gate takes "observe" (a look-family verb in core/actions.py).
No model, no live store: the sensorium is a stub that records what was looked at."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import actions, dispatch, literal_will as lw  # noqa: E402

assert Path(dispatch.__file__).resolve().is_relative_to(ROOT)
seen: list = []


class _Stub:
    state = {"location": "study"}

    def look(self, target="room", raw=""):
        seen.append(target)
        return "You look."


dispatch._sens = lambda: _Stub()

# the classifier and the hand now agree on the verb
text = "I will observe the light hitting the desk before I write again."
assert any(r["family"] == "look" and r["verdict"] == "DEED" for r in lw.classify(text))
assert dispatch._look(text, "")
assert dispatch._look("I will observe the letterbox.", "") and seen[-1] == "letterbox"
assert dispatch._look("", "I want to observe the fire.")

# still no hand: the noun "observation" is not the verb, a negated verb is not a will, no verb at all
n = len(seen)
for t in ("I redraw my lines based on this observation.", "I will not observe the fire.", "The fire is warm."):
    assert dispatch._look(t, "") is None, t
assert len(seen) == n

# every verb of the look row passes the hand's gate
row = next(a for a in actions.bound_actions() if a.family == "look")
for v in row.verbs:
    assert dispatch._look(f"I will {v} the desk.", ""), v
print("OK J-6143 observe look gate")
