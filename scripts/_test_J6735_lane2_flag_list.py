"""J-6735 (F-8020): the Lane 2 keyword flag lists. Pure functions, no stores, no model calls.
Run: python scripts/_test_J6735_lane2_flag_list.py      (exit 0 = every check passed)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
_s.path.insert(0, str(ROOT))
import core  # noqa: E402
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
from core import lane2  # noqa: E402


def m(t):
    return lane2._metaphor_flags({"notice": t})


def f(t):
    return lane2._figurative_flags({"notice": t})


assert m("it sounds like a cat purring") == []
assert m("as if the river knew") == ["river", "as if"]
assert f("golden light and a warm glow from the fire") == []
for t in ("the cicada chorus", "a dawn chorus", "the dawn's chorus", "the dawn\u2019s chorus", "Dawn  Chorus",
          "two dawn choruses"):
    assert f(t) == [], t
assert f("a chorus of light") == ["chorus"]
assert f("the dawn chorus, then a chorus of shadows") == ["chorus"]
assert f("a symphony during the dawn chorus") == ["symphony"]
print("ok")
