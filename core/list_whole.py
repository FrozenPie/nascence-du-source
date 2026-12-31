"""J-5600 (D-1282, D-1283, D-1286, D-1287): lists a model reads are shown whole. Switch `list_whole`, default OFF.

Off: every caller keeps its old first-N / spread. On: all distinct journal deeds, all recalled chapter members, all
members of a T5 cluster and of a new T6 theme cluster. A T5 cluster too big for the background lane is read in several
calls of whole members, then one call joins what they said (D-1286's own fallback). Nothing is cut or left out."""
from __future__ import annotations

SWITCH = "list_whole"
# Background lane :11441 is 4096 tokens, about 12,288 chars, shared by the prompt and a 300-token reply.
T5_PROMPT_CHARS = 12288 - 900

_HEAD = "Entity: {name}\nSeveral past moments of the same kind (input, and how it went):\n"
_ASK = "\n\nWhat is the consistent way you handle this kind of moment? State it as a reusable procedure."
_JOIN_HEAD = ("Entity: {name}\nThe moments of this one kind were too many to read at once. Here is what you stated "
              "after reading each group of them:\n")


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def first_n(items, n: int):
    """All of `items` when the switch is on, else the first `n`."""
    return items if on() else items[:n]


def t5_needs_parts(system_prompt: str, user_prompt: str) -> bool:
    return on() and len(system_prompt) + len(user_prompt) > T5_PROMPT_CHARS


def _pack(lines: list, room: int) -> list | None:
    """Whole lines in order, grouped to fit `room`. None if one line cannot fit by itself."""
    groups: list = []
    size = 0
    for line in lines:
        if len(line) > room:
            return None
        if groups and size + 1 + len(line) <= room:
            groups[-1].append(line)
            size += 1 + len(line)
        else:
            groups.append([line])
            size = len(line)
    return groups


async def t5_in_parts(call_node_json, base_urls, system_prompt: str, cluster: list, spirit_name: str) -> dict:
    """One call per group of whole moments, then one over their answers. Any failed part, or a moment too big for the
    lane, returns {} (no skill is compiled from part of a cluster)."""
    head = _HEAD.format(name=spirit_name)
    lines = [f"  - {(c['content'] or '').replace(chr(10), ' ')}" for c in cluster]
    groups = _pack(lines, T5_PROMPT_CHARS - len(system_prompt) - len(head) - len(_ASK))
    if groups is None:
        return {}
    said = []
    for group in groups:
        data = await call_node_json(base_urls, system_prompt, head + "\n".join(group) + _ASK,
                                    max_tokens=300, temperature=0.5)
        approach = str((data or {}).get("approach", "")).strip()
        if not approach:
            return {}
        said.append(f"  - ({len(group)} moments) {(data or {}).get('trigger_summary', '')}: {approach}")
    if len(said) == 1:
        return data
    return await call_node_json(base_urls, system_prompt,
                                _JOIN_HEAD.format(name=spirit_name) + "\n".join(said) + _ASK,
                                max_tokens=300, temperature=0.5)
