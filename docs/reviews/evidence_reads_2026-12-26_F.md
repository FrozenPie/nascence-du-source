# Evidence reads 2026-12-26, batch F (10 jobs)

Read by Claude, session 417758035927. No model calls, no code or data edits. Counts re-run on 2026-12-26 with the
scratchpad scripts F_a.py to F_g.py and F2_*.py. Live hours are the job_gate counts from the preliminary read.

| job | state | finding | decision | result |
|---|---|---|---|---|
| J-5742 | closed | F-7880 | none | only act-then-look pairs recur; no recipe |
| J-4283 | open | F-7881 | none | not decidable yet; timing fix landed 12-21 |
| J-3359 | closed (merged into J-4283) | F-7881 | none | same read |
| J-4873 | closed (merged into J-4283) | F-7881 | none | same read |
| J-5331 | closed | F-7882 | none | D-0926 defeater cannot be met; plants 0/8 |
| J-3933 | closed | F-7883 | none | D-0590 defeater cannot trip; T6 stays |
| J-3920 | closed | F-7884 | D-1679 | 0 digs, but only 7 shore deeds of any kind |
| J-3917 | closed | F-7893 | D-1677 | raw judge admits 3.0x; 4 of 17 extra admissions deserved |
| J-4121 | closed | F-7894 | D-1678 | 87% two-family split; defeater tripped |
| J-6129 | closed | F-7885 | none | flip is live; follow-up J-6635 |

## J-5742 skill-recipe shadow (memory_review_adoption)

Read: `data/skill_recipes_shadow.jsonl`, 13 rows, 2026-11-21 to 12-25 (gate wanted 30).
Numbers: 7 distinct sequences, 4 recur (climb_tree>look 3, move>look 3, fire>look 2, beachcomb>look 2). All recurring
ones are act-then-look pairs. Set apart, 2 rows remain (look>lookup, lamp>wrist), no recurrence. Every row has n=2.
The fire and beachcomb repeats are 10 and 4 minutes apart.
Result: no recipe of 3 or more steps has ever been logged, so more rows of this shape cannot show one. No case for a
retrieval build. F-7880. Closed.

## J-4283, J-3359, J-4873 nature period after PRACTICAL_FIRST (social_world_school)

Read: `scripts/nature_period_read.py --days 35` and `--days 75`. Flip commit afc77609, 2026-11-21;
`core/practical_lesson.py:56`.
Numbers since the flip (8 periods): observation in 3, window view 2 of 3 (67%); practicals issued 8, attempted 1,
done 1. Before the flip (12 periods, 10-13 to 11-16): observation 12 of 12; practicals attempted 6, done 5.
Fisher: observation 12/12 against 3/8, p 0.004; practicals attempted 6/12 against 1/8, p 0.16.
What changes the reading: the observation got no room in the period once the practical went first; that defect was
fixed in commit 4aaf0272 on 2026-12-21 (`core/practical_lesson.py:311-320`). Only the 12-21 and 12-25 periods can
have run on the fix; 12-25 still had no observation (whether Du had restarted onto the fix was not checked).
Result: D-0640 (a) undecidable at n=3; (b) as written (zero attempted) not met; D-0720's prediction not readable.
No founder question yet. J-3359 and J-4873 closed into J-4283, which stays open with a line saying what to count at
the gate (post-fix periods separately) and when to open the keep-or-revert decision. J-3513 stays blocked. F-7881.
Note: the script prints "(b) HOLDS" whenever attempted is above 0, which hides the fall from 6 to 1.

## J-5331 perceptual identity Phase 1 (perceptual_identity)

Read: `python -m core.perceptual_identity report`; 139 rows, 38 scored natural re-encounters (gate wanted 100).
Numbers: name-blind 26/38 = 0.684, name-aware 34/38 = 0.895 (baseline 0.558 strict, 0.635 with place). By class
name-blind: deadfall_wood 8/8, bottle 4/4, sea_glass 6/7, stone 7/9, shell 1/2, plant 0/8. Without plants 26/30.
12 distinct individuals. Same-place blind 21/25. After a move 0/1. Twin confusion 0/38. wrote_to_du_store 0.
Result: D-0926 defeater (within 3 points at 100+) cannot be met: best case at 100 is 88 against 96. The misses are
one class: plants return "unsure" at score 1.0 to 1.1 (6 of 8 are the thyme), the feature tie the plan already notes
at `docs/staged/perceptual_identity.md:128`. Measure (c) has n=1 and a row gate will not fill it. F-7882. Closed.

## J-3933 theme reach in Reflection (prompt_registry, D-0590)

Read: `data/training/reflection.jsonl`, 1,128 Reflection prompts since 2026-11-13.
Numbers: block present in 80 (7.1%). By week from 11-12: 6.7, 12.7, 9.8, 3.3, 2.9, 5.4, 5.3 percent.
Result: no week under 2%, so no 4-week run under 2% can form before the gate. T6 stays. 27 of the 80 are two bird
themes. The other arm (a surfaced theme changes the answer) is untested. F-7883. Closed.

## J-3920 shore dig hands (shore_creatures, D-0652)

Read: `data/shore_ledger.jsonl` (52 rows), `data/life_events.jsonl` (27,191 rows).
Numbers: dig 0, turn_stone 0, open_shell 0; "dug" 0. Since 2026-11-13: 7 shore deeds of any kind (wade 4, cairn 2,
climb_ledge 1); 45 before. Hands reachable: `data/life_flags.json` shore_bestiary true, `core/shore_life.py:1240-1251`.
Result: the "never used" arm is on course to trip at the month, but zero digs reflects near-zero shore hand use
overall. Question to the founder: D-1679 (recommend keeping the hand and looking at shore acting first). F-7884. Closed.

## J-3917 T4 admission, current against raw crossings (t4_watershed, D-0603)

Read: `data/t4_admission_shadow.jsonl`, 100 rows, 85 with both verdicts parsed (15 with a failure on a side).
Numbers at floor 0.6: current admits 7, raw admits 21 (3.0 times); both 4, current only 3, raw only 17; disagreement
20 of 85 (23.5%). Raw at floor 0.7 admits 5. Duplicate crossings handed to the raw judge in 63 of 85 rows.

Hand labels by Claude (row time UTC; judged on the logged text, which is stored clipped at 200 characters):

| row | set | label | why |
|---|---|---|---|
| 11-14 09:49 | raw only | partly | erosion as "writing" is in the crossings; the authority shift is not |
| 11-15 13:36 | raw only | no | one supporting crossing |
| 11-17 07:50 | raw only | yes | three distinct crossings on fear, openness, signal |
| 11-17 09:55 | raw only | no | the tortoiseshell cat is in no crossing |
| 11-17 16:09 | raw only | partly | "rationalism cracks" once; tui absent |
| 11-18 06:12 | raw only | yes | steady hands, wet stones, driftwood across distinct crossings |
| 11-19 06:18 | raw only | no | two thin crossings; football club content absent |
| 11-20 03:28 | raw only | partly | tui call plus one other bird crossing |
| 11-20 09:40 | raw only | no | one supporting crossing |
| 11-20 11:41 | raw only | no | one event, duplicated |
| 11-20 13:49 | raw only | no | one event, duplicated; marsh absent |
| 12-07 16:34 | raw only | no | one crossing; the statement reverses it and misquotes the number |
| 12-17 19:38 | raw only | yes | five distinct crossings on boundaries and permeability |
| 12-20 11:10 | raw only | yes | four distinct crossings on fear thinning, standing |
| 12-20 13:15 | raw only | partly | same crossings; "all pretense gone" outruns them |
| 12-23 15:11 | raw only | partly | optical half supported; bird and cage half contradicts it |
| 12-25 01:55 | raw only | partly | literalism supported; the anemone content absent |
| 11-21 16:23 | current only | no | one supporting crossing |
| 12-10 09:26 | current only | no | crossings unrelated to the statement |
| 12-11 21:08 | current only | no | crossings say yielding; statement says rebel (current gave 0.85) |

Raw only: 4 yes, 6 partly, 7 no. Current only: 0 of 3.
Result: neither defeater arm is strictly met; the hand read says do not widen as built. D-1677. F-7893. Closed.

## J-4121 theme-aware SOLIDIFY judge (t4_watershed, D-0624)

Read: `data/logs/provisional_identity.jsonl`, rows with integration since the first boot after e1910e4e: 18.
Numbers: 0 solidify, 10 revert, 8 paused_split_judges. Two-judge verdicts 15: split 13 (87%), both no 2. Single-leg 3.
gemma4:12b + falcon3:7b: 2 split of 3. gemma-4-26b-a4b + falcon3:7b: 11 split of 12. Direction: gemma no / falcon
yes 7, the reverse 6. Old task: 7 split of 30 two-judge rows (23%), 2 solidify of 57.
Unit: the 8 paused rows are one probation re-judged on 12-24 (17:36 to 19:30 UTC), so 10 distinct probations, 7 with
two judges, 5 ending split.
Hand read of the reasons: falcon3's "integrated" reasons are generic; gemma's name the content. Poles are mostly
critic labels about a draft.
Result: the over-40% disagreement arm is met and cannot be un-met (13 of 27 at best). D-1678. F-7894. Closed.

## J-6129 librarian word retry (world_shelf_gap)

Read: `data/librarian_log.jsonl`; flag at `Nascence_Control_Panel.ps1:437` (commit 9b4ca3f2, 2026-12-13).
Numbers: 55 asks since the flip, 2 with subjects_used, 5 zero-hit. Before: 44 zero-hit of 297 in 30 days.
Rescues: resin-bee question on subject; dampness question off subject. Non-word plurals in subjects_used.
Result: flip done and live; retry stays on. Follow-up J-6635 (plural builder, replay). F-7885. Closed.
