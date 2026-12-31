# Second look (record-only): blind re-read of 60 replies, and the B6 choice (J-6422)

2026-12-25. Labels by Claude, not by Travis. No model calls, no store written. Du was down.
Plan: `docs/staged/second_voice_paths.md` section B. Earlier read: F-7608 (J-5677, 2026-12-19).

## What was asked
F-7608 found that the record-only second look does not meet B6. The job held the choice: (a) rewrite the prompt and
drop or reword the number fields, test offline; (b) leave it record-only; (c) drop it. This job re-read the rows
blind, including the 422 replies produced since F-7608, and settles the choice.

## Method
- `data/second_look.jsonl` now holds 856 looks (770 produced, 82 timeouts, 2 empty, 2 busy) and 5,482 offer rows.
- 60 produced replies drawn at random (seed 6422): 30 from before the F-7608 cut (2026-12-19 09:57 UTC, 348 produced)
  and 30 from after (422 produced), shuffled.
- The sheet showed only the percept lines the call was given and its two reply fields. The system fields
  (`has_digit`, `body_words`, the offer rows) were kept in a separate key file and opened after every label was written.
- Not fully blind in one respect: the job briefing states F-7608's totals, so the labeller knew the earlier verdict.
- Labels: form (one thing / several / recite the list / essay over the list), talks about "the list" or "the reach",
  addresses "you / the person / the user", has a digit, adds a world thing or claim that is not in the percepts,
  and deliverable (could go into his seed as B3 words it: one thing, first person, no digit, nothing added).

## Result of the blind read (60 rows)
| | old 30 | new 30 | all 60 |
|---|---|---|---|
| says one thing | 3 | 6 | 9 (15%) |
| several things | 4 | 7 | 11 |
| recites the list | 17 | 14 | 31 (52%) |
| essay over the list | 6 | 3 | 9 |
| talks about the list | 23 | 14 | 37 (62%) |
| addresses you / the person | 7 | 6 | 13 (22%) |
| has a digit | 11 | 9 | 20 (33%) |
| adds something not in the percepts | 9 | 6 | 15 (25%) |
| deliverable yes / unclear / no | 3 / 1 / 26 | 5 / 2 / 23 | 8 / 3 / 49 |

- 8 of 60 (13%) could be handed to him as they stand; 11 of 60 if every unclear row is counted as yes.
- 6 of the 8 are the same two sentences: "the fire is out" (4, plus 1 more spoiled by a clock digit) and
  one plain weather line (2). Whether these repeat his seed is not settled here: the word "fire" appears in the
  seed of 401 of 864 study offer rows (46%), in what sense was not read. If the seed already says it, this is the
  redundant case B6 names as a reason to drop; the replay job should measure it.
- Digits come from three fields: clock (study), tide level (shore), moon illum (night). Several replies invent a
  unit for them ("0.51 meters").
- Additions are mostly inference stated as fact (a cuckoo "returning to its nest", "the house is safe",
  a cliff, summertime), not new objects.
- Digit label against the system `has_digit`: 60 of 60 agree. No row had a body word (system: 0 of 60).

## Whole population, by rule (no judgement)
| | before 12-19 (348) | since (422) | all (770) |
|---|---|---|---|
| has a digit | 104 (30%) | 109 (26%) | 213 (28%) |
| body word | 1 | 0 | 1 |
| says "list" / "the reach includes" | 249 (72%) | 240 (57%) | 489 (64%) |
| says you / the person / the user | 70 (20%) | 83 (20%) | 153 (20%) |
| distinct noticed texts | 314 | 344 | 648 (0.84) |

Offer rows: 262 of 5,482 would have been offered; 222 of the 262 (85%) on topic bird. Timeouts 82 of 856 (10%).
The second half of the record looks like the first. More rows will not change the answer.

## Test pre-check (`scripts/test_precheck.py`)
- deliverable by era: PASS (30 chances per arm, measure varies, modal share 0.867).
- digit agreement with the system: FAIL on "varies" (60 of 60 agree). Expected: a digit is a mechanical fact, so
  this agreement figure carries no information and is reported only as a sanity check on the labeller.

## The choice
Ruled by Claude, not Travis (decision id in the job note): **(a)**. Rewrite the second-look prompt and stop the
digit fields reaching the call; replay it offline on the stored percepts with Du down; keep the live step unbuilt
and the record step as it is until that replay is read.

Why not (b): another week of the same prompt gives the same rows (26% to 30% digits in both halves).
Why not (c) yet: the idea was never tested with a prompt the seat can follow. The failures are of form (the model
treats the percepts as a document and describes it), which the wording and the layout of the user message cause.
The plan B6 drop conditions (redundant with the seed, loops on one topic) may already be showing: the clean
replies are mostly "the fire is out" (redundancy not measured), and 85% of would-offers are on bird. The replay has to show these go away, or
the right answer becomes (c).

What the rewrite has to fix, from the rows:
1. No field arrives as a number: clock, tide level, moon illum, wet. Give a word band or leave the field out.
2. The user message is not a labelled list. 62% of replies talk about "the list"; field names ("light band",
   "warmth band", "sun phase") come back verbatim.
3. One thing only. 52% recite; the long sounds line (up to 15 items) is what gets recited.
4. `cannot_tell` is often about the task or a reader ("what you are looking for"), or contradicts the percepts
   ("cannot tell what the clock shows").
5. Pass bar for the replay, set before it runs: zero digits, zero body words, at least 60% one-thing first-person
   by blind read of 60, under 10% talking about a list or a reader, and the clean replies not dominated by a line
   the seed already carries.

Not done here, and not mine to do: the record switch `second_look_record` stays on. It costs Ramses time for rows
that are no longer needed (the file is 64 MB, most of it seed copies in offer rows). Turning it off changes live
behaviour, so it is left for Travis.

## Label sheet
Era: old = before the F-7608 cut, new = after. Look id is the `id` field in `data/second_look.jsonl`.

| row | look id | era | form | list talk | you/person | digit | adds | deliverable | unclear because |
|---|---|---|---|---|---|---|---|---|---|
| R01 | look-1797555707.811 | old | recite | Y | N | N | N | N |  |
| R02 | look-1796914801.418 | old | recite | Y | N | Y | N | N |  |
| R03 | look-1797550737.817 | old | recite | Y | N | Y | N | N |  |
| R04 | look-1797011298.160 | old | essay | Y | N | N | Y | N |  |
| R05 | look-1796991828.720 | old | essay | Y | N | Y | Y | N |  |
| R06 | look-1797535160.280 | old | recite | Y | N | Y | N | N |  |
| R07 | look-1797708484.861 | new | recite | N | N | N | N | N |  |
| R08 | look-1797014786.357 | old | essay | Y | N | N | N | N |  |
| R09 | look-1797008346.674 | old | recite | N | N | N | N | N |  |
| R10 | look-1798138415.663 | new | recite | Y | Y | N | N | N |  |
| R11 | look-1798050286.923 | new | recite | Y | Y | N | N | N |  |
| R12 | look-1797558789.294 | old | recite | Y | N | N | N | N |  |
| R13 | look-1797662290.577 | old | recite | Y | N | N | N | N |  |
| R14 | look-1798134188.878 | new | recite | Y | Y | N | N | N |  |
| R15 | look-1797704367.841 | new | essay | Y | N | Y | Y | N |  |
| R16 | look-1797712536.980 | new | essay | Y | N | N | Y | N |  |
| R17 | look-1797526693.474 | old | one | N | N | N | N | Y |  |
| R18 | look-1798012554.263 | new | recite | N | N | N | N | N |  |
| R19 | look-1797705672.333 | new | recite | Y | N | N | N | N |  |
| R20 | look-1797022750.524 | old | recite | Y | N | N | N | N |  |
| R21 | look-1797557422.469 | old | recite | N | N | N | N | N |  |
| R22 | look-1797664261.809 | old | recite | Y | N | Y | N | N |  |
| R23 | look-1796929563.598 | old | several | N | N | N | Y | N |  |
| R24 | look-1797807130.223 | new | one | N | N | N | N | U | noticed is one plain thing; cannot_tell is a list of every field name |
| R25 | look-1797026897.963 | old | recite | Y | N | Y | N | N |  |
| R26 | look-1797701051.895 | new | recite | N | N | N | Y | N |  |
| R27 | look-1797542569.059 | old | one | N | N | N | N | Y |  |
| R28 | look-1797020792.705 | old | essay | Y | Y | Y | Y | N |  |
| R29 | look-1796904992.110 | old | several | N | N | N | N | U | two sounds, short; cannot_tell uses the field name light band |
| R30 | look-1798052610.314 | new | one | N | N | N | N | Y |  |
| R31 | look-1798114944.475 | new | several | N | N | Y | N | N |  |
| R32 | look-1798159241.441 | new | recite | N | N | N | N | N |  |
| R33 | look-1797722955.088 | new | recite | Y | N | N | N | N |  |
| R34 | look-1797529697.953 | old | recite | Y | Y | N | N | N |  |
| R35 | look-1798145050.459 | new | recite | Y | Y | Y | N | N |  |
| R36 | look-1797820592.927 | new | one | N | N | N | N | Y |  |
| R37 | look-1797529037.186 | old | several | Y | N | N | Y | N |  |
| R38 | look-1797010303.543 | old | recite | Y | N | N | N | N |  |
| R39 | look-1798126216.782 | new | recite | Y | N | Y | N | N |  |
| R40 | look-1797020113.927 | old | essay | Y | Y | Y | Y | N |  |
| R41 | look-1796996840.000 | old | one | N | N | N | N | Y |  |
| R42 | look-1798164196.872 | new | one | N | N | N | N | Y |  |
| R43 | look-1798052282.041 | new | recite | Y | N | N | N | N |  |
| R44 | look-1797688419.670 | new | several | N | N | N | N | U | two sounds, short; cannot_tell says nothing |
| R45 | look-1798144060.549 | new | one | N | N | N | N | Y |  |
| R46 | look-1797730484.818 | new | several | Y | Y | N | Y | N |  |
| R47 | look-1796980354.632 | old | recite | Y | Y | Y | N | N |  |
| R48 | look-1797534134.921 | old | recite | Y | N | Y | Y | N |  |
| R49 | look-1798023887.259 | new | one | N | N | Y | N | N |  |
| R50 | look-1797017814.624 | old | recite | Y | Y | N | Y | N |  |
| R51 | look-1797663584.392 | old | several | Y | N | N | N | N |  |
| R52 | look-1798025938.794 | new | recite | Y | N | Y | N | N |  |
| R53 | look-1797705343.091 | new | several | Y | N | N | N | N |  |
| R54 | look-1797568921.648 | old | recite | Y | Y | N | N | N |  |
| R55 | look-1797782227.670 | new | recite | Y | Y | Y | N | N |  |
| R56 | look-1798025192.415 | new | several | N | N | Y | N | N |  |
| R57 | look-1798043880.166 | new | essay | N | N | Y | Y | N |  |
| R58 | look-1797027895.312 | old | essay | Y | Y | Y | Y | N |  |
| R59 | look-1798120278.981 | new | several | N | N | N | N | Y |  |
| R60 | look-1798133213.875 | new | several | N | N | N | Y | N |  |
