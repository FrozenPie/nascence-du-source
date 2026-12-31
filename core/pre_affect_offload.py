"""J-5799 (F-6757): run the pre-affect memory scan off the asyncio loop.

Only emotional_prior_best (embed + corpus scan) goes to a worker thread; everything that touches the cycle's state
stays on the loop, inside Orchestrator._emotional_pre_retrieval.
"""
from __future__ import annotations

import asyncio


async def pre_retrieval(orch) -> None:
    if not orch.state.raw_input.strip():
        return
    from core.orchestrator import memory_store
    echo, best, error = None, None, None
    try:
        echo = orch._pre_affect_self_echo_ctx()
        kwargs = {} if echo is None else {"self_echo": echo}
        best = await asyncio.to_thread(memory_store.emotional_prior_best, orch.state.raw_input, **kwargs)
    except Exception as exc:
        error = exc
    orch._emotional_pre_retrieval((echo, best, error))
