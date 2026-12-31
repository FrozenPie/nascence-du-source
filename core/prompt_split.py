"""J-6430 / F-7620, STOPGAP (founder: "split the oversize into multiple prompts for the time being"; a real fix
comes later). An oversized call becomes several calls on WHOLE items that together carry all the text; nothing is cut,
sliced or left out. A prompt inside the budget is sent exactly as before, in one call.

No model call is made from here by name: each caller passes its own `ask`, so its prompt site stays where it is.
An item larger than a part's room forms a part by itself and is sent whole (model_client then logs it)."""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.prompt_split")


def cap_chars(base_urls) -> int:
    """The user-prompt budget model_client._cap_prompt warns at, for the first lane in the chain."""
    from core.model_client import _num_ctx_for
    url = (base_urls[0] if base_urls else "") if isinstance(base_urls, (list, tuple)) else base_urls
    return int(_num_ctx_for(url) * 3.0)


def pack(items: list, room: int, sep: int) -> list[list]:
    """Whole items, in order, grouped so each group's text plus separators stays within `room`."""
    groups: list[list] = []
    size = 0
    for item in items:
        n = len(item) + sep
        if groups and size + n <= room:
            groups[-1].append(item)
            size += n
        else:
            groups.append([item])
            size = n
    return groups


async def day_entries(ask, user: str, *, limit: int, reserve: int, lead: str, deeds: list[str], extras: str,
                      close: str) -> list:
    """The diary replies for `user`, one per part of the day. Within `limit`: one call, as it is. Over it: one call
    per part of the day's deeds, each a day-book entry of its own, never merged (D-1630). The rest of the day's
    material (`extras`) goes once, with the last part. `reserve` = characters kept free for the system prompt and
    the reply. [] when any part gives no entry, so no part of the day goes missing unnoticed (the day is not marked
    written and is tried again)."""
    if len(user) <= limit:
        return [await ask(user)]
    bullet = "\n  - "
    items = [d.strip() for d in deeds]
    room = limit - reserve - len(lead) - len(extras) - len(close) - 2
    groups = pack(items, room, len(bullet))
    logger.info("[prompt-split] diary: %d chars > %d, %d items in %d parts", len(user), limit, len(items), len(groups))
    replies = []
    for i, group in enumerate(groups):
        tail = extras if i == len(groups) - 1 else ""
        data = await ask(lead + bullet + bullet.join(group) + tail + "\n\n" + close)
        entry = (data or {}).get("entry", "")
        if not (" ".join(str(x) for x in entry) if isinstance(entry, list) else str(entry)).strip():
            return []
        replies.append(data)
    return replies


async def choose(ask, blocks: dict[int, str], *, limit: int, reserve: int = 2000):
    """One number out of `blocks` ({number: whole text}). `ask(user, numbers)` returns a number or None. Over `limit`:
    one choice per part, then a choice among the chosen, each still whole. None as soon as a choice fails."""
    numbers = list(blocks)
    while True:
        user = "\n\n".join(blocks[n] for n in numbers)
        if len(user) <= limit:
            return await ask(user, set(numbers))
        parts: list[list[int]] = []
        size = 0
        for n in numbers:
            length = len(blocks[n]) + 2
            if parts and size + length <= limit - reserve:
                parts[-1].append(n)
                size += length
            else:
                parts.append([n])
                size = length
        if len(parts) <= 1 or len(parts) >= len(numbers):     # parts cannot narrow it: send it whole, as before
            return await ask(user, set(numbers))
        logger.info("[prompt-split] choice: %d chars > %d, %d items in %d parts", len(user), limit, len(numbers),
                    len(parts))
        winners = []
        for part in parts:
            if len(part) == 1:
                winners.append(part[0])
                continue
            won = await ask("\n\n".join(blocks[n] for n in part), set(part))
            if won is None:
                return None
            winners.append(won)
        numbers = winners
