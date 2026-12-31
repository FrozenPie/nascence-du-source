"""After a thought: if it is my answer to my teacher, keep it for a person to decide (D-1225, D-1348; switch `teacher_grade`). No model."""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.teacher_answer")


def after_thought_teacher_answer(thought, system_note: bool = False) -> None:
    try:
        if system_note:
            return
        from core import teacher
        line = teacher.note_answer(thought)
        if line:
            from core import wandering
            wandering.perceive(line, asked=False, family="teacher")
    except Exception as e:
        logger.warning("[teacher] my answer was not kept: %s", e)
