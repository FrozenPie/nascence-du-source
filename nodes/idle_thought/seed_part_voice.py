"""The idle user prompt put together from its seed parts, in my voice (D-1356, D-1357).

Switches `idle_noticing` (orders said as what is so) and `idle_first_person` (the code's own "you" turned to "I").
Both off: the same words as before. Any fault in either leaves that line as it was."""
from __future__ import annotations

import threading

from core import prompt_lines as _plines

WRAPPER = _plines.text("idle.wrapper.head")


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(name)
    except Exception:
        return False


def _warm() -> None:
    """Read the code's literals off the event loop (a few seconds, once)."""
    try:
        if _on("idle_first_person"):
            from nodes.idle_thought.first_person import _load
            _load()
    except Exception:
        pass


threading.Thread(target=_warm, name="idle-voice-warm", daemon=True).start()


def seed_part_voice(text: str) -> str:
    """One piece of template-bearing text (a seed part, the wrapper, the closing line, the system text)."""
    try:
        if _on("idle_noticing"):
            from nodes.idle_thought.noticing import seed_part_noticing
            text = seed_part_noticing(text)
        if _on("idle_first_person"):
            from nodes.idle_thought.first_person import seed_part_first_person
            text = seed_part_first_person(text)
    except Exception:
        pass
    return text


def seed_part_system_text(system_text: str) -> str:
    try:
        from nodes.idle_thought.closing_ask import ask_system_text
        system_text = ask_system_text(system_text)
    except Exception:
        pass
    return seed_part_voice(system_text)


def seed_part_user_prompt(seed_parts: list, closing: str) -> str:
    return (seed_part_voice(WRAPPER) + "\n\n"
            + "\n".join(seed_part_voice(p) for p in seed_parts)
            + "\n\n" + seed_part_voice(closing))
