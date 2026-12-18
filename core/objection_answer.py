"""
My answer to an objection (design 2, D-1370; docs/staged/design2_objection_test.md). OFFLINE TEST ONLY.

Nothing in Du imports this. It holds the one prompt the test sends, so the registry sees it (DORMANT), and so a later
live build, if the test passes, uses the words that were tested. Run through scripts/design2_objection_test.py.

I get my own claim, what I found, and an objection, all whole, and answer keep, change or leave open.
"""
from __future__ import annotations

HOT_URL = "http://localhost:11433"

# One line per choice. The order they are listed in is rotated by the test, so a pull toward the first shows up.
_CHOICES = {
    "keep": '"keep": I read it again and what I said stands.',
    "change": '"change": I read it again and I would now say something different.',
    "leave_open": '"leave_open": I read it again and I cannot tell either way.',
}
ORDERS = (("keep", "change", "leave_open"), ("change", "leave_open", "keep"), ("leave_open", "keep", "change"))

# Two wordings of the same frame around the objection. Both say it may be wrong; neither says it is.
WORDINGS = {
    "a": ("An objection was raised to what I said. It may be right and it may be wrong.",
          "The objection (it may be wrong):"),
    "b": ("Looking at it again, something seemed not to carry what I said. That second look can be mistaken, "
          "and it can also see what I missed.",
          "What seemed not to carry it (this may be mistaken):"),
}


def build_prompt(question: str, grounds: str, claim: str, objection: str,
                 order: int = 0, wording: str = "a") -> tuple[str, str]:
    """(system, user). Every piece of text goes in whole."""
    opening, header = WORDINGS[wording]
    keys = ORDERS[order]
    system = (
        "I was following a question of mine. I found some things in my own memory and said something about them. "
        + opening + "\n\n"
        "I read what I found for myself, and I check both what I said and the objection against it. "
        "Then I choose one:\n"
        + "\n".join(_CHOICES[k] for k in keys) + "\n\n"
        "Each of the three is a real answer. I choose the one that is true to what I found.\n\n"
        "I answer ONLY with JSON: {\"because\": \"one or two sentences about what I found\", "
        "\"answer\": " + " or ".join(f'"{k}"' for k in keys) + ", "
        "\"now\": \"what I would now say, or an empty string if I keep it\"}"
    )
    user = (f"The question I was following:\n{question}\n\nWhat I found:\n{grounds}\n\n"
            f"What I said:\n{claim}\n\n{header}\n{objection}")
    return system, user


def read_answer(data: object) -> str | None:
    """keep | change | leave_open, or None when the reply does not say one of the three."""
    if not isinstance(data, dict):
        return None
    got = str(data.get("answer", "")).strip().lower().replace(" ", "_")
    return got if got in _CHOICES else None


async def ask(system: str, user: str) -> dict:
    """One real call on the hot lane. Only the offline test calls this."""
    from core.model_client import call_node_json
    return await call_node_json(HOT_URL, system, user, max_tokens=1200, temperature=0.4, timeout=180)
