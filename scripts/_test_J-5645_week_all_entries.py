"""J-5645 / D-1301: week author reads every entry (switch week_all_entries). No model, temp switch file."""
import asyncio
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, journal_rollup as jr, model_client

flow_switch._SWITCH_F = Path(tempfile.mkdtemp()) / "flow_switches.json"


def switch(on):
    flow_switch._SWITCH_F.write_text('{"week_all_entries": %s}' % ("true" if on else "false"), encoding="utf-8")
    flow_switch._cache.update(ts=0.0, path=None, v={})


src = [(f"f{i}", time.mktime(datetime(2026, 10, 19 + i % 7, 6, i % 60).timetuple()), f"obs{i}. " + "w" * 400 + f" end{i}.")
       for i in range(83)]
src.sort(key=lambda x: x[1])
calls = []


async def cj(urls, sysp, user, **kw):
    calls.append(user)
    return {"entry": f"page {len(calls)} " + "e" * 80}


def run(s=src):
    calls.clear()
    return asyncio.run(jr._author(cj, ["http://127.0.0.1:11433"], jr._SAW_SYS, "2026-W43", s, "saw"))


switch(False)
run()
assert len(calls) == 1 and sum(t in calls[0] for _f, _s, t in src) == 14 and "These 14" in calls[0]
assert len(jr._shown_for_author(src)) == 14

switch(True)
out = run()
assert len(calls) == 1 and all(t in calls[0] for _f, _s, t in src), "all 83, whole, one call on the hot window"
assert "These " not in calls[0] and "part 1" not in calls[0] and out.startswith("page 1")
assert len(jr._shown_for_author(src)) == 83

model_client._num_ctx_for = lambda url: 6000
out = run()
assert len(calls) > 1 and out.count("\n\n") == len(calls) - 1
joined = "".join(calls)
assert all(joined.count(t) == 1 for _f, _s, t in src), "every entry once, whole"
assert all(f"part {i} of {len(calls)}" in c for i, c in enumerate(calls, 1))
assert all(len(jr._SAW_SYS) + len(c) <= (6000 - 800) * 3 for c in calls)


async def second_fails(urls, sysp, user, **kw):
    return {"entry": "e" * 80} if "part 1 of" in user else {}


assert asyncio.run(jr._author(second_fails, "u", jr._SAW_SYS, "2026-W43", src, "saw")) is None
assert run([("big", src[0][1], "x" * 40000)]) is None and not calls, "oversize entry: no call, no cut"
print("PASS")
