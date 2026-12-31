"""J-5321 (F-6235/F-6236): gate for the World Ledger ask nested-instance roll-up. Shadow-only, no consumer.

The roll-up (core.world_ledger_ask._rollup) lifts a class label to its best instance's knowledge. Two defects
measured in the shadow log: a class labelled per_property while no SHOWN instance carried a property (5 plant
rows, the evidencing instance was beyond _MAX_INSTANCES), and a class labelled per_property from ONE
possibly_same_referent_as instance (16 of 93). Gate: per_property is allowed only when at least
MIN_EVIDENCING instances carry earned properties.
J-5463 adds cue_form_would_block for the cue-literal vs metaphorical question (F-6236,
F-6434): logged only, never changes a label; its labels are Claude's, not yet validated by the founder.
"""
import re

MIN_EVIDENCING = 2
_OPENER = re.compile(r"^\W*(if|given|since|when|as)\b", re.IGNORECASE)
# F-6434's lexicon, picked after reading the sample, so its separation there is optimistic.
_METAPHOR_LEX = re.compile(r"\b(fear|yield|calcif|dissol|friction|porous)\w*", re.IGNORECASE)


def gate_rollup_label(best: str, n_with_properties: int) -> tuple[str, str | None]:
    """Return (label, blocked_reason). A per_property roll-up with too few evidencing instances is
    capped at presence_only (the instances did show presence), with the reason kept."""
    if best == "per_property" and n_with_properties < MIN_EVIDENCING:
        return "presence_only", "single_instance" if n_with_properties == 1 else "no_instance_properties"
    return best, None


def order_instances(labels, refs: dict, has_props) -> list:
    """Instance labels sorted so those with earned properties come first (then name), so the shown
    slice contains the evidence a per_property roll-up rests on."""
    def key(l):
        r = refs.get(l)
        return (0 if isinstance(r, dict) and has_props(r) else 1, l)
    return sorted(labels, key=key)


def cue_form_would_block(cue: str) -> list:
    """Which surface features of the whole cue would block a per_property roll-up ([] = none)."""
    reasons = []
    if "?" in cue:
        reasons.append("question")
    if _OPENER.match(cue):
        reasons.append("clause_opener")
    if _METAPHOR_LEX.search(cue):
        reasons.append("metaphor_lex")
    return reasons


def mark_cue_form(row: dict, cue) -> None:
    """Shadow row field, set only when the row holds a per_property record, so rows with [] are the
    denominator. Never raises."""
    try:
        if isinstance(cue, str) and any(r.get("knowledge") == "per_property" for r in row["would_return"]):
            row["cue_form_would_block"] = cue_form_would_block(cue)
    except Exception:
        pass
