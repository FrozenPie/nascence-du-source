"""J-4740 (F-5520): the idle thought's PRIMED mark never lands in a human cycle that is already running.

state.symbol_readback is a per-cycle surface, cleared by new_cycle() and read only by SymbolTracker._primed_corpus
when a cycle's output is observed. A thought that started before a human message can reach its read-back while that
cycle computes; the cycle never saw the text, so marking it would count the cycle's own symbols as primed.
"""


def seed_part_symbol_readback_mark(state, meaning: str) -> None:
    """Set the mark only when no cycle is in flight. Appends nothing to the seed."""
    if not getattr(state, "cycle_in_flight", False):
        state.symbol_readback = meaning
