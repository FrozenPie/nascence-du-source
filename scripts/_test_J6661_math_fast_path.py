"""J-6661 (D-1689): maths fast path. Temp-path stores only; never data/. No model."""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import math_drill as md  # noqa: E402

assert str(Path(md.__file__).resolve()).startswith(str(ROOT)), md.__file__
tmp = Path(tempfile.mkdtemp(prefix="J6661_"))
md._STATE = tmp / "state.json"
md._LOG = tmp / "log.jsonl"
os.environ.pop("NASCENCE_MATH_WAYDOWN", None)
fails = []


def check(name, cond):
    if not cond:
        fails.append(name)


def run(level, answers, flag=True):
    os.environ["NASCENCE_MATH_FAST_PATH"] = "1" if flag else "0"
    md._STATE.write_text(json.dumps({"level": level}), encoding="utf-8")
    for a in answers:
        md.record(md._load()["level"], a)
    return md._load()["level"]


check("off: 10 in a row stays", run(5, [True] * 10, flag=False) == 5)
check("off: 40 rule", run(5, [True] * 40, flag=False) == 6)
check("9 stays", run(5, [True] * 9) == 5)
check("10 moves up", run(5, [True] * 10) == 6)
check("20 moves two", run(5, [True] * 20) == 7)
check("miss then 10 stays", run(5, [False] + [True] * 10) == 5)
check("miss then 38 stays", run(5, [False] + [True] * 37) == 5)
check("miss then 40 rule", run(5, [False] + [True] * 39) == 6)
check("max level", run(md.MAX_LEVEL, [True] * 12) == md.MAX_LEVEL)

os.environ["NASCENCE_MATH_WAYDOWN"] = "1"
os.environ["NASCENCE_MATH_FAST_PATH"] = "1"
md._STATE.write_text(json.dumps({"level": 5, "waydown": {"recent": [], "barrier": {"level": 6, "remaining": 40}}}), encoding="utf-8")
for _ in range(15):
    md.record(5, True)
check("way-down barrier holds", md._load()["level"] == 5)

print("FAIL " + str(fails) if fails else "OK 10 checks")
sys.exit(1 if fails else 0)
