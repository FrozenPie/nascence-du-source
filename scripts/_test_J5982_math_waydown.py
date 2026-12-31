"""J-5982 (D-1491): the maths way down. Temp-path stores only; never data/. No model."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import math_drill as md  # noqa: E402
from core import math_waydown as wd  # noqa: E402
import json  # noqa: E402

assert str(Path(md.__file__).resolve()).startswith(str(Path(__file__).resolve().parent.parent)), md.__file__
tmp = Path(tempfile.mkdtemp(prefix="J5982_"))
md._STATE = tmp / "state.json"
md._LOG = tmp / "log.jsonl"
fails = []


def check(name, cond):
    if not cond:
        fails.append(name)


def fresh(level):
    md._STATE.write_text(json.dumps({"level": level}), encoding="utf-8")


def rows():
    return [json.loads(x) for x in md._LOG.read_text(encoding="utf-8").splitlines()] if md._LOG.exists() else []


# OFF: nothing changes
os.environ.pop("NASCENCE_MATH_WAYDOWN", None)
fresh(20)
for _ in range(30):
    md.record(20, False, persistent=True)
check("off never demotes", md._load()["level"] == 20 and not rows() and "waydown" not in md._load())
check("off no layer", wd.layer_now({"text": "2 + 3 * 4"}) == "")

os.environ["NASCENCE_MATH_WAYDOWN"] = "1"
# a single miss never demotes
fresh(20)
md.record(20, False, persistent=True)
check("single miss", md._load()["level"] == 20)

# 20 attempts, 6 persistent misses, <=40%: demotes by one
fresh(20)
pattern = [0] * 6 + [1] * 6 + [0] * 8          # 6 correct of 20 = 30%; 14 misses, mix persistent
for i, c in enumerate(pattern):
    md.record(20, bool(c), persistent=(not c and i < 14))
d = md._load()
check("demotes by one", d["level"] == 19)
check("window clears", d["window"] == [] and d["waydown"]["recent"] == [])
r = [x for x in rows() if x.get("event") == "demote"]
check("log row", len(r) == 1 and r[0]["from"] == 20 and r[0]["to"] == 19)

# a bad day with the re-attempts mostly succeeding does not demote (misses not persistent)
fresh(20)
for i in range(20):
    md.record(20, i % 5 == 0, persistent=False)
check("not persistent no demote", md._load()["level"] == 20)

# 50% accuracy (merely hard) does not demote
fresh(20)
for i in range(40):
    md.record(20, i % 2 == 0, persistent=(i % 2 == 1))
check("hard not demoted", md._load()["level"] == 20)

# no re-entry for 40 attempts
fresh(20)
for i in range(20):
    md.record(20, i < 6, persistent=(i >= 6))
check("setup demoted", md._load()["level"] == 19)
for _ in range(39):
    md.record(19, True)
d = md._load()
check("held at 19 during barrier", d["level"] == 19)
md.record(19, True)
check("window full, barrier spent -> advance", md._load()["level"] == 20)

# never below level 1
fresh(1)
for i in range(25):
    md.record(1, False, persistent=True)
check("floor", md._load()["level"] == 1)

# rung 2 due: 3 misses in last 5
fresh(20)
for c in (1, 0, 0, 1, 0):
    md.record(20, bool(c), persistent=not c)
check("rung2 due", wd.rung2_due(md._load()))
fresh(20)
for c in (1, 1, 0, 1, 0):
    md.record(20, bool(c), persistent=not c)
check("rung2 not due", not wd.rung2_due(md._load()))

# first step: never the answer, correct order
cases = {"2 + 3 \u00d7 4": "3 x 4 = 12", "(2 + 3) \u00d7 4": "2 + 3 = 5", "2 \u00d7 3 + (4 + 5)": "4 + 5 = 9",
         "10 - 2 - 3": "10 - 2 = 8", "2 ^ 3 + 1": "2 ^ 3 = 8", "47 + 36": "", "x + 2 = 5": ""}
for t, want in cases.items():
    got = wd.first_step(t)
    check(f"first_step {t!r} -> {got!r}", got == want)

if fails:
    print("FAIL", fails)
    sys.exit(1)
print("OK J-5982 way down")
