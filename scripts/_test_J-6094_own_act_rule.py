"""J-6094: the own-act link match rule. No model, no network, nothing written."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from nodes.idle_thought import after_thought_own_act_link as L   # noqa: E402

assert str(ROOT) in str(Path(L.__file__).resolve())
fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


thought = "The wrist device's nameless state lingers. It asks for a deed-word, a name."
check("echo: could not", L._is_echo("I could not name the wrist device here.", thought))
check("echo: meant to, hands busy",
      L._is_echo("I meant to name the wrist device; my hands were busy with the harvest.", thought))
check("a failed deed about something else stays a meeting", not L._is_echo("I could not light the lamp here.", thought))
check("a percept is never an echo", not L._is_echo("The wrist device has a name.", thought))

stance = {"deed": "the bird's stance", "answer": "You look around the shore: shingle and rock, the sea in front."}
check("deed phrase alone does not match", "the bird's stance" not in L._deed_world(stance))
check("answer sentences still match", L._deed_world(stance))
ants = {"deed": "the ants", "answer": "No road of ants on the edge just now."}
check("deed phrase kept when the answer is about it", "the ants" in L._deed_world(ants))

print("FAILED: " + "; ".join(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
