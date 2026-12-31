"""J-5018: the lingering seed line skips questions the cycle has finished (flag NASCENCE_LINGER_SKIP_CYCLED)."""
import os, sys, types
sys.path.insert(0, os.getcwd())
import core
assert os.getcwd().lower() in os.path.abspath(core.__file__).lower(), core.__file__
from nodes.idle_thought import seed_part_lingering_question as m

st = types.SimpleNamespace(background_curiosities=["What is a tide?", "Why do shells spiral?", "  what IS a tide? "])
os.environ.pop("NASCENCE_LINGER_SKIP_CYCLED", None)
m.mark_cycled("What is a tide?")
assert m.seed_part_lingering_question(st) == "What is a tide?", "flag off = old behaviour"
os.environ["NASCENCE_LINGER_SKIP_CYCLED"] = "1"
assert m.seed_part_lingering_question(st) == "Why do shells spiral?", "skips the cycled one (case/space-insensitive)"
m.mark_cycled("Why do shells spiral?")
assert m.seed_part_lingering_question(st) == "", "all cycled -> no line"
st.background_curiosities = ["A brand new question?"]
assert m.seed_part_lingering_question(st) == "A brand new question?", "a new Curiosity run shows again"
assert m.seed_part_lingering_question(types.SimpleNamespace(background_curiosities=[])) == ""
assert m.seed_part_lingering_question(None) == ""
for i in range(200):
    m.mark_cycled(f"q{i}")
assert len(m._cycled) <= m._MAX_MARKS
print("OK")
