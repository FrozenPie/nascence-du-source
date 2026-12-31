"""J-6273: a frontier resolution marks the question cycled so the lingering line skips it (flag on). Temp paths only."""
import os, sys, types, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core  # noqa: F401  (before lab_env)
from nodes.idle_thought import seed_part_lingering_question as m
from core import frontier as f

st = types.SimpleNamespace(background_curiosities=["Will the bluebirds take the hole?", "Why do shells spiral?"])
os.environ["NASCENCE_LINGER_SKIP_CYCLED"] = "1"
assert m.seed_part_lingering_question(st) == "Will the bluebirds take the hole?"
f._mark_resolved_lingering("  will the BLUEBIRDS take the hole? ")
assert m.seed_part_lingering_question(st) == "Why do shells spiral?"
f._mark_resolved_lingering(None); f._mark_resolved_lingering(object())  # never raises
os.environ.pop("NASCENCE_LINGER_SKIP_CYCLED")
assert m.seed_part_lingering_question(st) == "Will the bluebirds take the hole?"  # flag off = old behaviour
print("OK")
