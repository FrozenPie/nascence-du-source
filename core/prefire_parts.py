"""Curiosity pre-fire (P-0118, record-only): material too big for the judge window is judged in several calls.

D-1461 (founder, 2026-12-11): "Several calls". Between them the calls carry ALL the material whole. A split falls only
on an item boundary, never inside an item; nothing is dropped or summarised. Pure functions: no model call, no store.

How the material is spread (plan_parts):
  - it fits one call: one call, the same text as before;
  - the outside material (the only evidence) takes at most half the room: EVERY call carries all of it, and my own
    thoughts are shared out between the calls;
  - otherwise the outside items are shared out between the calls, about half a window each, and my own items go
    beside them. An own item too long to sit beside any of them goes in a call without outside material, which has no
    vote (combine).

THE COMBINE RULE (combine):
  - answerable        = true if ANY call found it answerable (the evidence it needs may sit in one part only);
  - unsupported_link  = true only if EVERY call that carried outside material said so (a link that any part of the
                        evidence supports is supported);
  - score             = int(answerable) + int(not unsupported_link), as before;
  - any call failed   = no score for that candidate (a verdict over part of the material is not a verdict).
Both halves lean generous as the number of parts grows. Every part's own verdict is logged so this can be re-checked
against a whole read on a bigger seat (D-1461's defeater).
"""
from __future__ import annotations

import re

CHARS_PER_TOKEN = 3          # the repo's own estimate (core.model_client._cap_prompt); a count, never a cut
TEMPLATE_TOKENS = 100        # room for the chat template's own tokens
_DEFAULT_CTX = 8192

# Item starts in the older (non-flow) prompt: a bullet line, or a section heading after a blank line.
_OLD_ITEM_RE = re.compile(r"\n(?=  - )|\n[ \t]*\n(?=(?:Recently|What I recently|Unresolved|Recent themes|My recent))")


def window_chars(url: str, num_predict: int) -> int:
    """Characters of prompt (system + user) the judge seat at `url` can read with room left to answer."""
    try:
        from core import model_client as _mc
        ctx = int(_mc._num_ctx_for(url))
    except Exception:
        ctx = _DEFAULT_CTX
    return max(0, ctx - num_predict - TEMPLATE_TOKENS) * CHARS_PER_TOKEN


def old_items(block: str) -> list[str]:
    """An older-format block as its items, every character kept apart from the newlines between items."""
    return [p for p in _OLD_ITEM_RE.split(block or "") if p.strip()]


def _size(items: list, sep: str) -> int:
    return sum(len(x) for x in items) + len(sep) * max(0, len(items) - 1)


def plan_parts(world: list, own: list, room: int, sep: str = "\n\n") -> "tuple[list, list]":
    """(parts, too_big). parts = [(world_items, own_items)], each pair fitting `room` characters. too_big =
    [(block, item)] for items that alone exceed the room; when it is not empty there are no parts (a judgement
    without that item would not be over all the material)."""
    if _size(world, sep) + _size(own, sep) <= room:
        return [(list(world), list(own))], []
    too_big = [(name, x) for name, items in (("world", world), ("own", own)) for x in items if len(x) > room]
    if too_big:
        return [], too_big

    w_size = _size(world, sep)
    if world and w_size <= room // 2 and all(w_size + len(x) <= room for x in own):
        parts, chunk = [], []
        for x in own:
            if chunk and w_size + _size(chunk + [x], sep) > room:
                parts.append((list(world), chunk))
                chunk = []
            chunk.append(x)
        parts.append((list(world), chunk))
        return parts, []

    chunks: list = [[]]
    for x in world:
        if chunks[-1] and _size(chunks[-1] + [x], sep) > room // 2:
            chunks.append([])
        chunks[-1].append(x)
    parts = [(c, []) for c in chunks]
    at, extra = 0, 0
    for x in own:
        while at < len(parts) and _size(parts[at][0], sep) + _size(parts[at][1] + [x], sep) > room:
            at += 1
        if at == len(parts):
            # a further call: give it a stretch of the evidence again if the item fits beside one
            turn = chunks[extra % len(chunks):] + chunks[:extra % len(chunks)]
            extra += 1
            parts.append((next((list(w) for w in turn if _size(w, sep) + len(x) <= room), []), []))
        parts[at][1].append(x)
    return parts, []


def combine(parts: list) -> dict:
    """One candidate's verdict from its per-part rows (see THE COMBINE RULE above)."""
    out = {"answerable": None, "unsupported_link": None, "score": None, "support_ok": None, "why": None, "err": None}
    failed = [p for p in parts if p.get("err")]
    voters = [p for p in parts if p.get("has_world", True)] or parts
    if failed or not parts:
        out["err"] = failed[0]["err"] if failed else "parse"
        return out
    yes = [p for p in voters if p.get("answerable")]
    clean = [p for p in voters if not p.get("unsupported_link")]
    out["answerable"] = bool(yes)
    out["unsupported_link"] = not clean
    out["support_ok"] = any(p.get("support_ok") for p in voters)
    out["score"] = int(out["answerable"]) + int(not out["unsupported_link"])
    out["why"] = (yes or clean or voters)[0].get("why")
    return out
