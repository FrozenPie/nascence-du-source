# A kind for the plain world refusal sentences, for instruments only (J-6530, 2026-12-25)

Source finding: F-7758. Plan: `docs/staged/result_record.md` design question 5.
Table: `scripts/refusal_kind_table.py`. Test: `scripts/_test_J-6530_refusal_kind_table.py`.
Reader: `scripts/result_record_read.py` (`answer_class` now asks the table where the live kind is unknown).

## What was built

A table of 14 literal fragments of the hands' own sentences over 7 modules (garden, study_life, fieldcraft,
wood_life, shore_life, sensorium, supply), each with a kind. `instrument_kind(answer)` returns the live kind
(`core.procedures.refusal_kind`) whenever that is not unknown, and the table's kind otherwise. It never overrules the
live table and holds no skill kind.

Nothing live reads it. `core/` and `nodes/` are unchanged; the test fails if either ever names the module. No rung,
dock, evidence tag, shadow row or sentence changes, and there is no flag to switch on.

## The kinds given

| Sentence (graded refusals in the window) | Kind |
|---|---|
| The barrel is dry (15) | precond |
| The bed is waterlogged (10) | precond |
| Nothing on the note is a thing the carrier brings (8) | object |
| Need the pail, filled, or sand; neither to hand (4) | precond |
| No dry logs to split (3) | precond |
| Nothing here to saw (3) | precond |
| The lamp is dry (3) | precond |
| Nothing in the grate to bank (2) | precond |
| Not in the dark (1) | precond |

Also named, seen only on ungraded rows: the lantern is dry, the pail not brought, seed out of season, "You cannot see
the X from Y" (all precond).

`object` is a new kind that only instruments use: the hand ran, and what was asked is not a thing that hand does.
The carrier note is kept out of precond because J-6480 read all 8 as the wrong hand chosen
(`docs/reviews/refusal_hand_routing_2026-12-25.md`); the sentence alone cannot prove that, so the kind says only what
the sentence says. This is a judgement (decision recorded under J-6530).

## Result (same window as J-6490: 14 days to 2026-12-24 19:41 UTC, read-only run, twice, identical)

- Graded refusals with no kind: **49 of 68 (72%) before, 0 of 68 after.** Now precond 51, already 9, object 8.
- All rows classed as a refusal (graded or not): unknown 5 of 113 (was 74). The 5 left are not plain refusals: a
  letter text, a butterfly, the cat twice, a bird call. They are answers `is_refusal` flags on a general word.
- F-7709 count 3, refused_precond repeating: **36 of 47** retries (was 4 of 47, with 39 unknown). The other pairs:
  object then object 7, already then already 4.
- J-6476 still reproduces (131 world acts, 68 refused, 49 next tries, 47 refused again). Join checks unchanged.
- Graded ok but the answer reads as a refusal: still 10 (precond 6, already 2, object 2).

The rows file under `docs/lab/J-6490_data/` was not rewritten (`--no-write`); it still holds the old classes until
the reader is next run with writing on.

## Not done, and why

- `core.procedures.REFUSAL_KINDS` was not touched. Putting the precond rows there would change the tag on live
  evidence rows and shadow rows (unknown to precond). It moves no rung under skill-only docking (D-0804), but it is a
  live change and the procedures tests need Du down. Follow-up job spawned.
- No sentence was moved to skill.
- The cat sentence ("slides out from under your hand ... will not be handled") was left unknown: it may be a skill
  kind, which needs a ruling.

## Update 2026-12-25 (J-6538): the precond rows moved into the live table

- The 13 precond fragments now live in `core/procedures.py` `_PRECOND_SAID`, a fifth row of `REFUSAL_KINDS`, placed
  after both skill rows. `scripts/refusal_kind_table.py` keeps one row: the carrier note, kind object.
- Tag only. In `observe_hand`, unknown and precond take the same branch (neither docks, D-0804). The extended
  `scripts/_test_j2578_refusal_kind_shadow.py` holds this: the same fixture row refused by an unknown sentence and by
  a plain precond sentence ends equal in every rung field.
- Replay over the live shadow log (110 rows, read only): 41 rows go unknown to precond, none moves to or from skill or
  already; unknown falls from 54 to 13 (carrier note 8, cat 2, clock 2, shore 1). In `data/procedures.json`, 47 of 55
  evidence rows tagged refused_unknown would be tagged refused_precond if written today. Rows already written keep
  their old tag; the new tag is written from the next start of Du.
- Still open: the cat sentence (skill or not) and the carrier note in the live table. Neither is decided here.
