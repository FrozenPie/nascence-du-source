"""J-5816 (founder ruling 2026-12-09): count limits on what a model reads are lifted. Switch `count_limits_off`.

Off: the old first-N / last-N, unchanged. On: every item of a list the builder already holds, each whole. These helpers
are for finite lists only; a ranked search or a store with no natural "all" is a per-prompt question, not a use of this.
Either way the shown and held counts are noted for the next model call's latency row (key `it`). A prompt that grows
past its lane is not trimmed: core.model_client._cap_prompt logs PROMPT OVER BUDGET."""
from __future__ import annotations

SWITCH = "count_limits_off"


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def _note(site: str, shown: int, held: int) -> None:
    try:
        from core import telemetry
        telemetry.note_items(site, shown, held)
    except Exception:
        pass


def first(items, n: int, site: str):
    """All of `items` when the switch is on, else the first `n`."""
    out = items if on() else items[:n]
    _note(site, len(out), len(items))
    return out


def last(items, n: int, site: str):
    """All of `items` when the switch is on, else the last `n`."""
    out = items if on() else items[-n:]
    _note(site, len(out), len(items))
    return out
