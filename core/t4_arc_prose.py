"""D-1594 (J-6003), switch `t4_arc_entry_prose`: the wording of the T4 stage 4 arc_entry line (registry P-0057).

The old line ("one short chapter naming this specific movement") was answered with a bare chapter title in about a
third of authorings. Off, or on any failure, the line is the old one, byte for byte."""
from __future__ import annotations

SWITCH = "t4_arc_entry_prose"
OLD = "arc_entry: one short chapter naming this specific movement (50-120 words)."
PROSE = ("arc_entry: 50-120 words of prose, in full sentences, saying what moved in me and what moved it. "
         "Not a title.")


def arc_entry_line() -> str:
    try:
        from core import flow_switch
        return PROSE if flow_switch.on(SWITCH) else OLD
    except Exception:
        return OLD
