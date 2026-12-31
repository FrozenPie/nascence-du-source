"""J-4973 (F: J-2611 read): observe-only task-level stall attribution during sleep.

The heartbeat's stall rows name a LABEL, and F-4502 showed the label is often an await, not the code that holds
the loop. This module answers "which asyncio task / callback was running when the loop froze". It is called from
the existing sleep stack-probe daemon thread (core/sleep_phase0.py) and only READS: asyncio.all_tasks(loop), each
task's coroutine state (cr_running marks the one executing right now; its await chain names the innermost frame)
and the loop thread's frame stack (the events.Handle being run). It never schedules anything on the loop, never
enables asyncio debug mode (that would change timing) and never raises.
"""
from __future__ import annotations

import sys


def _chain(coro, depth: int = 8) -> list[str]:
    """Follow cr_await down a coroutine chain; each entry is file:line qualname of that coroutine's frame."""
    out = []
    seen = 0
    while coro is not None and seen < depth:
        seen += 1
        fr = getattr(coro, "cr_frame", None) or getattr(coro, "gi_frame", None)
        name = getattr(coro, "__qualname__", None) or getattr(getattr(coro, "cr_code", None), "co_name", "?")
        if fr is not None:
            fn = fr.f_code.co_filename.replace("\\", "/").split("/")
            out.append("%s:%d %s" % ("/".join(fn[-2:]), fr.f_lineno, name))
        else:
            out.append(str(name))
        coro = getattr(coro, "cr_await", None) or getattr(coro, "gi_yieldfrom", None)
    return out


def _handle_repr(loop_frame, limit: int = 200) -> str:
    """The events.Handle._run frame on the loop thread holds the callback being run (a task step or a plain call)."""
    f = loop_frame
    n = 0
    while f is not None and n < 40:
        n += 1
        if f.f_code.co_name == "_run" and f.f_code.co_filename.replace("\\", "/").endswith("asyncio/events.py"):
            try:
                return repr(f.f_locals.get("self"))[:limit]     # log field, not a model prompt
            except Exception:
                return ""
        f = f.f_back
    return ""


def sample(loop, loop_frame) -> dict:
    """One attribution sample. Keys: running_tasks (tasks whose coroutine is executing now, with name and await
    chain), n_tasks, handle (the callback the loop is inside, if any). Empty dict on any failure."""
    try:
        import asyncio
        tasks = []
        for _ in range(3):                       # cross-thread iteration of a WeakSet can race; retry
            try:
                tasks = list(asyncio.all_tasks(loop))
                break
            except RuntimeError:
                tasks = []
        running = []
        for t in tasks:
            try:
                coro = t.get_coro()
                if getattr(coro, "cr_running", False) or getattr(coro, "gi_running", False):
                    running.append({"name": t.get_name(), "chain": _chain(coro)})
            except Exception:
                continue
        # A RUNNING coroutine has no cr_await, so its chain stops at the task's outer coroutine; the innermost
        # frames are the top of the loop thread's own stack.
        top, f = [], loop_frame
        while f is not None and len(top) < 3:
            fn = f.f_code.co_filename.replace("\\", "/").split("/")
            top.append("%s:%d %s" % ("/".join(fn[-2:]), f.f_lineno, f.f_code.co_name))
            f = f.f_back
        return {"running_tasks": running[:4], "n_tasks": len(tasks), "handle": _handle_repr(loop_frame),
                "loop_top": top}
    except Exception:
        return {}
