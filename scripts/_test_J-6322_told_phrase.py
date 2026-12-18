"""J-6322: the told line names the deed clause, not the whole musing sentence (split on a bare ';'). Offline."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core  # noqa: E402,F401
from core import dispatch as D  # noqa: E402

s = "My honey feels heavy enough to keep the sting away; I will gather driftwood to bank the fire here."
p = D._deed_phrase(s, "fire", "fire")
D._flow = lambda name: True
line = D._told_declined(p, "fire", "fire", "")
ok = p == "gather driftwood to bank the fire here" and line == "I could not gather driftwood to bank the fire here."
ok = ok and D._told_declined("light the lamp", "lamp", "lamp", "") == "I could not light the lamp here."
print("ok" if ok else f"FAIL {p!r} {line!r}")
sys.exit(0 if ok else 1)
