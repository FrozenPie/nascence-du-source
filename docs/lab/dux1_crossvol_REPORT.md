# DuX1 links across volumes: lab build (J-5384, jsondu sec 3.4b, D-1192)

2026-12-01. Lab code only (`scripts/dux1/`, `tests/`). Checked first: nothing under `core/` or `nodes/` imports
`scripts.dux1` or `dux1` (Grep, no match). No model call, nothing under `data/` written, no ledger touched.

## What was built (all verified by running the tests below)

- **Rule 2, owning volume per kind.** A `KIND_OWNER/1` record in the schema volume names the one volume that may
  write a payload type. `validate.py:101` (`kind_owners`), refusal as new rule **V17** at `validate.py:236-240`.
  A type with no owner record is not checked, so older folders are unaffected.
- **Rule 3, revision pin.** A relation may carry `to_rev`. `journal.py:437,509-511` keeps every revision line in
  `View.revs`; `projection.py:78-81,141,150-158` adds `to_rev`, `to_vol` to `edge` and a new `rev_ix` table.
  `door.py:162` (`_resolve`) serves the pinned revision; `door.py:359` (`follow`) and `evidence_for`
  (`door.py:312-357`) return it. No projection version bump: an old projection is read as "no pins".
- **Rule 4, reasons.** `door.py:48` `REASONS`. A lab door gets the reason from `follow` (also `as_reader="du"`)
  and an `unreachable` list from `evidence_for`. Reader `du` gets one answer for every reason, the same as for a
  link that does not exist; not even "volume missing" is named.
- **Rule 5, unresolved.** `validate.py:293-313`: a link whose `to_vol` names another volume and whose target (or
  pinned revision) is not written goes to `Report.unresolved`; inside one volume it stays V06.
- **Rule 7.** V11 extended (`validate.py:314-317`): a link Du may read may not pin a hidden revision. The door
  also requires the pinned revision and the current record both to be `du`.
- **Situation.** `door.py:395` (`situation`): every bracket a record is in, returned whole.
- **Fixture.** `scripts/dux1/crossvol_cat.py`: five volumes, one writer each (schema, cat, tom, du_percepts,
  observer), built from copies in `docs/lab/dux1_crossvol_data/src` (cat_state.json and .prev, tom and found
  ledgers whole, first 400 lines of cat_referent_ledger).

## Tests

- Existing suite (`scripts/dux1/run_phase0_tests.py`): **118 of 118 before, 118 of 118 after.**
- New: `tests/test_dux1_crossvol_j5384.py`, **11 of 11 pass** (pytest). `cut_census.py --check` green.

## What the rules needed that the plan did not foresee

1. **A link must name its target's volume (`to_vol`).** Without it the validator cannot tell "another writer has
   not written yet" (rule 5) from a dangling reference, and the door cannot tell "volume unavailable" from "never
   existed" (rule 4). Rule 2 does not give this: an id alone does not say its kind. A wrong `to_vol` is V06.
2. **In a valid folder, "hidden" is always the link, never only the target.** V11 refuses a Du-readable link to a
   hidden record, so the cat's own account (by world, hidden) can only be reached by a hidden link.
3. **A fifth reason exists: withdrawn (tombstoned).** Added to `REASONS`; not ruled.
4. **An undone revision turns a valid pin into an unresolved one**, not an error (tested).
5. **Kind ownership cannot be repaired by revising**: the wrong-volume line stays in the journal and stays refused.
6. **"Byte-identical for du" holds for the answer minus `args`** (the echo of the question asked).

## Not done, not verified

- `get`, `evidence_for`, `situation` for reader `du` still name a missing volume (`door.py:73-95`, older
  behaviour, existing tests rely on it). Only `follow` gives Du the single answer. This is a rule 4 gap.
- Bracket members in a volume not yet written are still V06 (a member record has no `to_vol`).
- "Kind" was read as payload type (`t`), not record kind (`k`). Inferred, not ruled.
- Visibility `du` on CAT_EVENT and TOM_EVENT is the fixture's choice, not a ruling.
- Rule 6 (no global clock) and rule 8 were not built or tested here.
