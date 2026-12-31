"""Recall once on a task-mode human cycle (founder ruling 2026-12-23 in chat, F-7623).

Task mode sets `max_rebind` 0, so the Recall -> Buffer loop in `Orchestrator._run_cycle_impl` never ran and the
Executive received every retrieved memory raw (75,093 chars on 2026-12-23). Here Recall runs once, so the Executive
reads its reconstruction. The Buffer and the re-bind loop stay off: task mode still does not re-examine further.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.task_recall")


async def attempt_recall_without_pass(orch, max_passes: int, stages, cycle_short: str) -> bool:
    """True when Recall was run here. A failure leaves the raw-memory path as it was."""
    from core.profile import NonLiveWriteError
    try:
        if max_passes > 0 or getattr(orch.state, "input_type", None) != "human":
            return False
        if "recall" not in orch.nodes or not orch._should_recall():
            return False
        async with stages.stage("recall"):
            await orch.nodes["recall"].run(orch.state)
        recall = orch.state.recall
        if recall:
            logger.info("[CYCLE %s] recall (task mode, one pass): confidence=%.2f tensions=%d",
                        cycle_short, recall.confidence, len(recall.tensions))
    except NonLiveWriteError:
        raise
    except Exception as exc:
        logger.warning("[task-recall] Recall failed (non-fatal): %s", exc)
        return False
    return True
