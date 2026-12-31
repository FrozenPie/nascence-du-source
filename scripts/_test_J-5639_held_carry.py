"""J-5639: the held train's MID-THREAD line is read as the carry, so hold_filter can act. Writes no data files."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nodes.idle_thought import seed_part_gate as g  # noqa: E402

_flags = {"seed_capture": False, "hold_filter": False}
g._on = lambda name: _flags.get(name, False)
g._ledger_texts = lambda: set()

carry = "You are MID-THREAD, and you are HOLDING it. The thread began: 'x'.\nYour last step: 'y'."
seed = [carry, "Your current mood: steady.", "A question lingering in you: q", "scene line", "something else"]
ctx = {"mid_train": True, "_scene": "scene line"}

assert g.seed_part_gate(seed, ctx) is seed, "both switches off: same list"
assert g.classify(carry, ctx)["role"] == "carry"

_flags["hold_filter"] = True
assert g.seed_part_gate(seed, ctx) == [carry, "A question lingering in you: q", "scene line"]
assert g.seed_part_gate(seed, {"mid_train": False}) is seed, "no train held: untouched"
print("ok")
