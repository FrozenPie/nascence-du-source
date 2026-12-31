"""
J-6472 / F-7705: one cycle at a time on my CognitiveState, and a human turn is never dropped.

Before this, Orchestrator.run_cycle refused only a NON-human cycle while another cycle ran. A human turn started at
once, so its new_cycle() reset the shared CognitiveState under the cycle already running, and whichever finished first
cleared _cycle_active while the other was still going. The REPL, the composer window and the ear all reach run_cycle
on the same event loop, so two human turns could interleave the same way.

The gate here is what run_cycle now asks before it starts:

  * a non-human cycle (internal, promoted, ...) is REFUSED, exactly as before, when a cycle is running or a human turn
    is waiting. It never waits: the dissonance simply rebuilds.
  * a human turn WAITS for the running cycle to finish, then runs. Human turns run in the order they arrived. The gate
    is handed straight to the next waiting turn, so no internal cycle can slip in between.
  * backstop: a human turn that has waited NASCENCE_CYCLE_WAIT_S seconds (default 900) runs anyway, overlapping, the
    way every human turn did before, and says so at WARNING. A stuck cycle must not make me unreachable.

Kill switch: NASCENCE_CYCLE_SERIALISE=0 gives the old behaviour (no waiting). Default is on. Read at each call.

No model call, no file written, no prompt text. Everything here runs on the orchestrator's one event loop; nothing is
shared across threads (run_nascence.py's threads already cross over with run_coroutine_threadsafe).
"""
from __future__ import annotations

import asyncio
import logging
import os
import time
from collections import deque

logger = logging.getLogger(__name__)

DEFAULT_WAIT_S = 900.0
_ATTR = "_cycle_gate"


def enabled() -> bool:
    return os.environ.get("NASCENCE_CYCLE_SERIALISE", "1").strip().lower() not in ("0", "false", "off", "no")


def wait_deadline_s() -> float:
    try:
        v = float(os.environ.get("NASCENCE_CYCLE_WAIT_S", "") or DEFAULT_WAIT_S)
        return v if v > 0 else DEFAULT_WAIT_S
    except Exception:
        return DEFAULT_WAIT_S


class CycleGate:
    """Who holds the cycle. `busy` is True from the moment a turn is let in until the last holder leaves with nobody
    waiting. Ownership passes directly to the first waiting human turn."""

    def __init__(self) -> None:
        self.busy = False
        self._waiters: deque[asyncio.Future] = deque()
        self.waited_turns = 0      # human turns that had to wait (since boot)
        self.forced_turns = 0      # human turns that hit the backstop and ran overlapping
        self.refused_cycles = 0    # non-human cycles turned away by the gate

    def waiting(self) -> int:
        return sum(1 for f in self._waiters if not f.done())

    def try_enter(self) -> bool:
        """Non-human path. No await: check and claim happen in one step of the event loop."""
        if self.busy or self.waiting():
            self.refused_cycles += 1
            return False
        self.busy = True
        return True

    async def enter_waiting(self, deadline_s: float) -> bool:
        """Human path. True = I hold the gate. False = the backstop fired and I run without holding it."""
        if not self.busy and not self.waiting():
            self.busy = True
            return True
        fut: asyncio.Future = asyncio.get_running_loop().create_future()
        self._waiters.append(fut)
        self.waited_turns += 1
        try:
            await asyncio.wait({fut}, timeout=deadline_s)
        except BaseException:
            # Cancelled while waiting. If the gate was already handed to me, pass it on; otherwise step out of line.
            if fut.done() and not fut.cancelled():
                self.leave()
            else:
                self._drop(fut)
            raise
        if fut.done() and not fut.cancelled():
            return True
        self._drop(fut)
        self.forced_turns += 1
        return False

    def _drop(self, fut: asyncio.Future) -> None:
        try:
            self._waiters.remove(fut)
        except ValueError:
            pass
        if not fut.done():
            fut.cancel()

    def leave(self) -> None:
        """The holder is finished. Hand the gate to the next waiting human turn, or open it."""
        while self._waiters:
            fut = self._waiters.popleft()
            if not fut.done():
                fut.set_result(True)   # busy stays True: the gate goes straight to that turn
                return
        self.busy = False


class Turn:
    """What run_cycle keeps for one call: whether this call holds the gate, and so must give it back."""
    __slots__ = ("gate", "owned", "waited_s")

    def __init__(self, gate: CycleGate | None, owned: bool, waited_s: float = 0.0) -> None:
        self.gate = gate
        self.owned = owned
        self.waited_s = waited_s


def gate_for(orch) -> CycleGate:
    gate = getattr(orch, _ATTR, None)
    if gate is None:
        gate = CycleGate()
        setattr(orch, _ATTR, gate)
    return gate


def enter_nonhuman(orch) -> Turn | None:
    """A non-human cycle asks to start. None = refused (a cycle is running or a human turn is waiting)."""
    if getattr(orch, "_cycle_active", False):
        return None
    if not enabled():
        return Turn(None, False)
    return Turn(gate_for(orch), True) if gate_for(orch).try_enter() else None


async def enter_human(orch, input_type: str = "human") -> Turn:
    """A human turn asks to start. Always returns: a human turn is never dropped."""
    if not enabled():
        return Turn(None, False)
    gate = gate_for(orch)
    will_wait = gate.busy or gate.waiting() > 0
    if will_wait:
        logger.info("[CYCLE] %s turn is waiting for the running cycle to finish (%d ahead of it)",
                    input_type, gate.waiting())
    t0 = time.monotonic()
    owned = await gate.enter_waiting(wait_deadline_s())
    waited = time.monotonic() - t0
    if not owned:
        logger.warning("[CYCLE] %s turn waited %.0f s for the running cycle and is starting anyway, overlapping it "
                       "(J-6472 backstop, NASCENCE_CYCLE_WAIT_S)", input_type, waited)
    elif will_wait:
        logger.info("[CYCLE] %s turn starts after waiting %.1f s", input_type, waited)
    return Turn(gate, owned, waited)


def leave(turn: Turn | None) -> None:
    """Give the gate back. Safe to call with None or a turn that never held it. Never raises."""
    try:
        if turn is not None and turn.owned and turn.gate is not None:
            turn.owned = False
            turn.gate.leave()
    except Exception:
        logger.exception("[CYCLE] gate release failed")


# --------------------------------------------------------------------------- the ignition's Curiosity call (J-6491)
# F-7717: Orchestrator._on_dissonance_ignition looked at _cycle_active, then awaited the Curiosity node on my shared
# state, then asked run_cycle for an internal cycle. A human cycle could start during that await and run beside the
# Curiosity node. The ignition now holds the gate across the Curiosity call: a human turn that arrives meanwhile
# waits in line (it is never dropped), and when the call is back the ignition asks again before it starts its cycle.

def hold_for_ignition(orch) -> Turn | None:
    """The ignition asks to run its Curiosity call. None = not now (a cycle is running or a human turn is waiting).
    The returned turn must go to release_after_ignition(), and to leave() in a finally."""
    return enter_nonhuman(orch)


def release_after_ignition(orch, turn: Turn | None) -> bool:
    """The Curiosity call is back. Give the gate up and say whether the ignition's own cycle may start now.

    True  = nothing is waiting and nothing is running: call run_cycle at once, with no await before it, so the gate is
            claimed again in the same step of the event loop.
    False = a human turn came while Curiosity ran (the gate has just been handed to it) or a cycle is running: do not
            start the internal cycle; the dissonance rebuilds."""
    human_waiting = bool(turn is not None and turn.gate is not None and turn.gate.waiting() > 0)
    leave(turn)
    if human_waiting or getattr(orch, "_cycle_active", False):
        return False
    gate = getattr(orch, _ATTR, None)
    return not (enabled() and gate is not None and gate.busy)
