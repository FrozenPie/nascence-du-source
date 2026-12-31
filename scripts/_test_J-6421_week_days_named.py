"""J-6421 / F-7610: the week page's coverage line names the days that have entries. No model, no stores."""
import asyncio
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import journal_rollup as jr  # noqa: E402


def ts(day: int, hour: int = 12) -> float:
    return datetime(2026, 12, day, hour).timestamp()


def label(day: int) -> str:
    return datetime(2026, 12, day).strftime("%a %b %d")


# two entries on one day, given out of order: each day named once, in calendar order
src = [("e", ts(13), "sunday " * 20), ("a", ts(7), "monday " * 20), ("b", ts(8), "tuesday " * 20),
       ("c", ts(11, 9), "friday one " * 20), ("d", ts(11, 20), "friday two " * 20)]
named = ", ".join(label(d) for d in (7, 8, 11, 13))
line = jr._coverage_line(src, src, "2026-W50", "did")
assert f"This week has 5 day-entries, on 4 of its 7 days: {named}." in line, line
assert "only 4 of the 7 days" in line, line

# days are computed from all sources, not only the shown ones
line = jr._coverage_line(src, src[:1], "2026-W50", "saw")
assert named in line and "These 1 are spread" in line, line

# a whole week: all seven named, no warning about missing days
week = [(str(d), ts(d), "x") for d in range(7, 14)]
line = jr._coverage_line(week, week, "2026-W50", "saw")
assert all(label(d) in line for d in range(7, 14)) and "do NOT write" not in line, line

# the line reaches the author's prompt, and every entry is still there whole
seen = []


async def fake_call(urls, sys_p, user, **kw):
    seen.append(user)
    return {"entry": "a page long enough to pass the sixty character floor of the week author, yes."}


jr._all_entries = lambda: False
assert asyncio.run(jr._author(fake_call, None, jr._DID_SYS, "2026-W50", src, "did"))
assert named in seen[0], seen[0]
for _f, _t, text in jr._select_shown(src):
    assert text in seen[0]
print("OK J-6421")
