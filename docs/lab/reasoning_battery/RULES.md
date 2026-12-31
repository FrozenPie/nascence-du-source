# Reasoning battery: frozen rules (J-5579, 2026-12-08, written by Claude before any arm was run)

Plan: `docs/staged/reasoning_battery.md`. Ruling: D-1166 (cheap arm first: Du's loop against a matched memoryless loop).

## Bank
- 60 items: `multi_step`, `belief_revision`, `source_evaluation`, 20 each, three options, chance 1/3.
- `items.jsonl` is all an arm sees. `keys.jsonl` is for the scorer only and never enters a prompt.
- Keys are computed, not judged: brute force over truth assignments (`multi_step`, `belief_revision`) or summed log-odds over
  independent witnesses (`source_evaluation`). The revision and weighting principles are stated or implied in each item.
- All kinds and names are invented strings. None appeared in the 2026-11-30 store snapshot (`check_novelty.py`).
- Frozen by `MANIFEST.json`. Changing an item after any arm has run makes a new bank version, and old results do not carry over.

## Running (for the arm-run job)
- Before a run: `python -m pytest test_bank.py`, then `check_novelty.py` on the exact snapshot arm 3 uses. Both must pass.
- Each item is sent whole, alone, in a fresh context. Nothing is written back between items, so no item can teach the next.
- Arms 2 and 3 use the same model, sampling settings, prompt shell and cycle length. They differ only in the store.
- Arm 3 works on a copy of the snapshot. Nothing writes to `data/`.
- 5 samples per item per arm. Settings are recorded with the rows. A failed call is re-run, never scored.
- Rows: `{"item_id", "arm", "sample", "text"}` with arm in `arm1`, `arm2`, `arm3`.

## Scoring (`score.py`, no model, blind to arm)
- A reply's answer is its last line of the form `ANSWER: X`. No such line counts as wrong and is reported as unparsed.
- An item is correct for an arm when at least 3 of its 5 samples are correct.
- Per category: exact two-sided McNemar on discordant items, arm 3 against arm 2, threshold 0.05/3.
  This needs at least 7 discordant items all one way, so small gains will read as null.
- If arm 2 gets 17 or more of 20 and the difference is not significant, the category is reported as uninformative.
- Arm 1 against arm 2 is descriptive only.

## Claims allowed
- "Arm 3 beats (or is worse than) arm 2 on category X on this bank". Never "Du reasons like a human".
- A null is reported at the same size as a positive result.

## Limits
- The items are self-contained logic puzzles. They test whether Du's loop and store change reasoning on them, not whether he
  uses what he was taught. The teaching ablation (plan section 1B) needs its own items and is not covered here.
- Items are template-built (few surface forms), so they are not 20 independent kinds of problem per category.
- In `belief_revision` the note to give up is always second from the bottom of the trust order.
- No human reference rates exist for these items.
- Lab-only prompts: not Du prompt sites, so not in `docs/prompt_registry.jsonl`.
