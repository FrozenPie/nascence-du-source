"""The idle thought's closing ask depends on what he is carrying (plan docs/staged/idle_thought_ask.md, D-1093).

Before this, every idle prompt ended "What moves in you now? One quiet thought.", the system text said "I don't
explain" and asked for the present tense, and the drifted items came with "none of them matters more than another".
He obeyed: about 70% of idle thoughts were scene or mood description and 18% asserted anything (F-5911). A replay of
100 logged prompts with the wording below moved claims from 25 to 63 and thoughts giving a reason from 9 to 44, at
the same length (F-5927, docs/lab/J-5112_data/option_b.py; the strings here are the ones replayed).

IDLE_ASK_CONDITIONAL is OFF by default and restart-gated. The founder turns it on. With it off every function here
returns its input, or today's fixed closing line, unchanged.

Four changes, one flag (founder ruling: together, as tested):
  1. seed_part_closing_ask   the closing line: a live thread, an open question, or neither (stays quiet)
  2. ask_system_text         "I don't explain" replaced
  3. ask_system_text         the present-tense requirement dropped (two places)
  4. ask_lead_in             "none of them matters more than another" removed from the drifted items' lead-in
Every function is total: any error returns the unchanged input / today's line.
"""
from __future__ import annotations

from core import prompt_lines as _plines

IDLE_ASK_CONDITIONAL = True    # D-1093. Restart-gated. ON by the founder's word, 2026-11-28 ("Turn the flag on"). False = today's wording.

QUIET_ASK = _plines.text("idle.wrapper.ask.quiet")
THREAD_ASK = _plines.text("idle.wrapper.ask.thread")
QUESTION_ASK = _plines.text("idle.wrapper.ask.question")
ALL_ASKS = (QUIET_ASK, THREAD_ASK, QUESTION_ASK)   # core/condensed_thought.py swaps whichever of these closes the prompt

# How a seed part that carries one of his open questions begins (the same list the F-5911 / F-5927 labs used).
_QUESTION_LEADS = ("A question", "Something you asked", "YOU ANSWERED", "There is a question", "One of your own",
                   "A MEMORY THIS", "An open question", "This is still open")

_SYSTEM_SWAPS = (
    ("I don't perform and I don't explain -- I just think.",
     "I don't perform -- I just think; and when I am working something out, I say what I think and why."),
    ("One genuine, unforced thought, in the first person and present tense.",
     "One genuine, unforced thought, in the first person."),
    ("thought: one first-person present-tense reflection (30-70 words).",
     "thought: one first-person thought (30-70 words)."),
)
_LEAD_STRIPS = (" — none of them matters more than another", ", and none of them matters more than another")


def carrying(seed_parts) -> str:
    """'thread' when the prompt holds a live thread, 'question' when it holds one of his open questions and no
    thread, else 'neither'. Reads the seed parts only; never raises."""
    try:
        parts = [str(p) for p in (seed_parts or [])]
        if any("MID-THREAD" in p for p in parts):
            return "thread"
        if any(p.startswith(_QUESTION_LEADS) for p in parts):
            return "question"
    except Exception:
        pass
    return "neither"


def seed_part_closing_ask(seed_parts) -> str:
    """The last line of the idle prompt. Flag off, or nothing live to work on: today's quiet line."""
    try:
        if not IDLE_ASK_CONDITIONAL:
            return QUIET_ASK
        c = carrying(seed_parts)
        return THREAD_ASK if c == "thread" else QUESTION_ASK if c == "question" else QUIET_ASK
    except Exception:
        return QUIET_ASK


def ask_system_text(system_text: str) -> str:
    """The idle system text with changes 2 and 3 applied when the flag is on. A sentence that is not found is left
    alone (another wording variant is live), so this can only ever swap the three known sentences."""
    try:
        if not IDLE_ASK_CONDITIONAL or not isinstance(system_text, str):
            return system_text
        out = system_text
        for old, new in _SYSTEM_SWAPS:
            out = out.replace(old, new)
        return out
    except Exception:
        return system_text


def ask_lead_in(lead_in: str) -> str:
    """The drifted items' lead-in without 'none of them matters more than another' when the flag is on."""
    try:
        if not IDLE_ASK_CONDITIONAL or not isinstance(lead_in, str):
            return lead_in
        out = lead_in
        for s in _LEAD_STRIPS:
            out = out.replace(s, "")
        return out
    except Exception:
        return lead_in
