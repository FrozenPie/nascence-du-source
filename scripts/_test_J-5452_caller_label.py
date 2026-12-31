"""J-5452 / F-6399: judge-panel latency rows must name the real caller across a task boundary.
No hub call, no store write: _rule_detail_impl is replaced by a stub that reports the label in force."""
import asyncio
import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import judge_panel as jp          # noqa: E402
from core import telemetry as tel           # noqa: E402

SEEN = []


async def _stub(*args, **kwargs):
    async def child():                       # the impl asks its judges inside gather() child tasks
        SEEN.append(tel.RAW_HTTP_CALLER.get())
    await asyncio.gather(child())
    return {"verdict": True}


jp.rule_detail = jp._name_caller(_stub)      # same wrapper the real rule_detail gets
jp.rule_detail.__name__ = "rule_detail"


def line() -> int:
    return sys._getframe(1).f_lineno


async def direct(fn):
    n = line(); await fn("s", "u", "k")
    return n


async def task(fn):
    n = line(); t = asyncio.create_task(fn("s", "u", "k"))
    await t
    return n


async def gathered(fn):
    n = line(); await asyncio.gather(*(fn("s", "u", "k") for _ in range(3)))
    return n


async def waited(fn):
    n = line(); await asyncio.wait_for(fn("s", "u", "k"), 5)
    return n


def main() -> int:
    bad = 0
    for fn in (jp.rule_detail, jp.rule):
        assert inspect.iscoroutinefunction(fn), fn
        for case in (direct, task, gathered, waited):
            SEEN.clear()
            n = asyncio.run(case(fn))
            ok = bool(SEEN) and all(s and s[0] == f"__main__:{n}" for s in SEEN)
            bad += not ok
            print("ok  " if ok else "FAIL", fn.__name__, case.__name__, f"want __main__:{n}", "got", SEEN[:1])
    # asyncio.run directly on the panel coroutine (a sync thread caller)
    for fn in (jp.rule_detail, jp.rule):
        SEEN.clear()
        n = line(); asyncio.run(fn("s", "u", "k"))
        ok = bool(SEEN) and SEEN[0] is not None and SEEN[0][0] == f"__main__:{n}"
        bad += not ok
        print("ok  " if ok else "FAIL", fn.__name__, "asyncio.run", "got", SEEN[:1])
    assert tel.RAW_HTTP_CALLER.get() is None
    print("failed:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
