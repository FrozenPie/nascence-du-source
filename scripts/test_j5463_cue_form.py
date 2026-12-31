"""J-5463: cue-form would-block feature is log-only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.world_ledger_rollup_gate import cue_form_would_block as f, mark_cue_form

assert f("The stone is cold and wet.") == []
assert f("What does the shell keep?") == ["question"]
assert f('"If the plant waits, it grows.') == ["clause_opener"]
assert f("Ask the stone.") == []
assert f("The bone dissolves into friction.") == ["metaphor_lex"]
row = {"would_return": [{"knowledge": "per_property"}]}
mark_cue_form(row, "a plain stone")
assert row["cue_form_would_block"] == [] and row["would_return"] == [{"knowledge": "per_property"}]
row = {"would_return": [{"knowledge": "presence_only"}]}
mark_cue_form(row, "why?")
assert "cue_form_would_block" not in row
print("OK")
