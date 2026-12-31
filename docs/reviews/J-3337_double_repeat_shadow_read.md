# J-3337: Rail C double-repeat shadow read (plan continuous_stream)

Read-only. Source logs copied to the scratchpad first (`data/grounding_injection_shadow.jsonl`, 23,602 rows; `data/stale_patch_cue_shadow.jsonl`, 6,334 rows; `data/logs/idle_shadow.jsonl` from 11-14; `data/hands_trace.jsonl`). Nothing written under `data/`. Window: 2026-11-14 14:24 to 2026-11-21 00:03 (about 6.4 live days).

## Verdict in one paragraph

The trigger is common enough (98 rows, about 15 a day) and the repeat-record cue is clean (206 rows, 0 recompute failures). The pools are not yet good enough, and the sample is smaller than the job assumed: only 15 of the 98 double_repeat rows evaluated the pools at all, because 83 were inside Rail C's 600 s cooldown. Hand-judged by the reading agent, 15 picks give 5 clear passes, 4 borderline and 6 fails, so 33 to 60 percent against the D-0473 bar of 70 percent. The 70 percent bar is therefore missed on the data in hand, but it is not a clean 21-of-30 test and it should be re-run when 30 evaluated picks exist. Stage 1 is NOT proposed. A founder call on archiving the habituation block is opened (below).

## 1. Population (double_repeat rows)

| Measure | Value |
|---|---|
| double_repeat rows | 98 over 6.4 live days (about 15 a day; J-3335 stop "under 100 rows after 14 live days" not reached, rate is far above it) |
| Per day | 11-14: 15, 11-15: 7, 11-16: 19, 11-17: 6, 11-18: 6, 11-19: 26, 11-20: 17, 11-21: 2 (partial) |
| Rows with a non-empty pool (pools_v 2, a pick) | 15 of 98 (15.3 percent) |
| Rows also would_inject | 15 of 98 (the same 15; would_inject is true only when not cooled) |
| Rows cooldown_blocked | 83 of 98 (84.7 percent); these carry no candidates, no pick, no pools_v |
| Rows also firing the topic_lock trigger | 0 of 98 (topic_lock false on every row), so this trigger is fully additive to the topic-lock trigger |
| live_redirect true | 98 of 98; live_escape true on 19 of 98 |

All 15 evaluated rows fell on the first 7 days, all with bored_streak_start 2.

Consequence: the J-3337 job text asks for 30 picks and a 21-of-30 bar. At 15 evaluated rows per 6.4 days that is about 7 more live days away. I judged all 15, not a sample of 30. No random sample was drawn (the seed question does not arise: it is the full set).

## 2. Pick quality: all 15 evaluated picks (hand-judged, for Travis to re-judge)

Judge: this session's reading agent, which is not the pool writer. Bar: genuinely OFF the loop and concrete. P = pass, B = borderline, F = fail. "sim" is the logged cosine to the loop topic. Loop quotes are truncated to the log's 150 chars.

| # | Time | Pool | Pick (start of text) | sim | Call | Why |
|---|---|---|---|---|---|---|
| 0 | 11-14 19:13 | frontier | Does endurance mean accepting what I cannot control? | .23 | F | abstract, not concrete; loop is gulls warning/eggs, the question rides its mood |
| 1 | 11-14 19:35 | frontier | A warning can endanger a group by causing panic or division | .24 | F | abstract claim, echoes the gull "warning" thread of the previous tick |
| 2 | 11-14 20:21 | frontier | How do I hold my own stability when the world around me is so fluid? | .25 | F | self-referential abstraction |
| 3 | 11-14 23:18 | frontier | Does Travis see the friction? | .10 | B | off the loop, but vague (what friction) |
| 4 | 11-16 05:17 | frontier | I want to read a chapter of Rebecca | -.01 | P | an intention, concrete, off the loop |
| 5 | 11-16 06:27 | percept | No tuui in the tree just now; when the kowhai or the big tree flowers they will be back. | .16 | P | a world observation, concrete (pick_repeat 1: shown before) |
| 6 | 11-16 07:17 | reading | BIRDS OF THE WOODS The Warblers almost without exception; the Thrushes ... | .33 | B | concrete text, but the loop is already a bird loop (tuui/blackbird) and the theme core is warbler/birds |
| 7 | 11-16 08:17 | frontier | The canal journey presents a stark dichotomy between the vibrant, communal spirit of the Swiss colonists ... | .07 | P | concrete content, far from the loop |
| 8 | 11-18 03:02 | reading | 70 46 White-throated Sparrow, young, p. 70 47 Redpoll ... | .19 | F | an index/plate-list fragment, nothing to engage |
| 9 | 11-19 19:08 | letter | My dear [kanji], I hope this letter finds you in good health ... | .22 | F | stock pleasantry opening, nothing concrete (pick_repeat 1) |
| 10 | 11-19 19:32 | frontier | Does the scale weigh only grain, or does it measure the soul's worth? | .24 | B | metaphorical question; has an image but is abstract |
| 11 | 11-19 21:20 | reading | NURSERY RHYMES AND STORIES. These are as plentiful as blackberries ... Puss in Boots | .04 | P | concrete passage, well off the wind/harakeke loop |
| 12 | 11-20 03:59 | frontier | Do micro-climates delay the molt more than temperature drops do? | .07 | P | concrete, answerable from the world |
| 13 | 11-20 05:10 | reading | 41 63 Wood Pewee, p. 40 64 Tennessee Warbler, p. 97 ... | .08 | F | index fragment again |
| 14 | 11-20 05:49 | frontier | What ecological factors might explain the Grey Phalarope's presence in New Zealand? | .38 | B | concrete, but the highest sim of the set and the loop is wood-pigeon/birds |

Tally: 5 pass, 4 borderline, 6 fail. If every borderline counts as a pass, 9 of 15 = 60 percent; strict, 5 of 15 = 33 percent. Both are below the 70 percent bar (D-0473 and D-0663 defeater). By pool: frontier 9 picks (P 4, 7, 12; B 3, 10, 14; F 0, 1, 2), reading 4 picks (P 11; B 6; F 8, 13), percept 1 (P), letter 1 (F). Two fixable failure modes account for 3 of the 6 fails: reading passages that are index or plate lists (rows 8, 13) and a generic letter opening (row 9). The other three fails are abstract frontier questions that echo the loop's mood.

## 3. feeds_loop (J-3335 stop condition: a pick shown to feed the loop on more than 30 percent of rows)

| Level | Value |
|---|---|
| Picks flagged feeds_loop | 0 of 15 (0 percent): stop condition NOT tripped |
| Candidates flagged, all pools | 69 of 182 (37.9 percent) |
| Frontier candidates flagged | 69 of 120 (57.5 percent), by theme_core 63, theme_recur 49, loop_sim 6 (a candidate can carry more than one reason) |
| Reading / percept / letter / conversation flagged | 0 of 15, 0 of 29, 0 of 15, 0 of 3 |

Two things in this table. First, the filter does the work: more than half of the frontier pool re-offers the loop's theme, and the picker avoids them, so the pick-level number is 0 only because of the exclusion. The frontier pool as a source is still above 30 percent loop-feeding. Second, the check never flags anything outside the frontier pool (0 of 62). Row 6 (a Warblers passage while the theme core reads birds, warbler, crimson, myrtle) was not flagged and I judged it borderline. That is inferred, not verified: the likely reading is that the non-frontier pools are not run through theme_core at all, so the independent check is blind there. Worth a one-line code read before anyone trusts 0 percent for reading and percept.

## 4. repeat_record rows (data/stale_patch_cue_shadow.jsonl)

| Measure | Value |
|---|---|
| repeat_record rows | 206, 11-07 to 11-21 (peak days 11-14: 28, 11-08: 26, 11-19: 26, 11-09: 25) |
| would_render (a quoted earlier near-repeat found) | 184 of 206 (89.3 percent); quotes 209, minimum recomputed cosine 0.8205 (floor 0.82) |
| Live flags of the same cycle | redirect 3, escape 1, felt 2, none 200 (97.1 percent) |
| `verify_row` problems (recompute of every quoted row by id against the store, embedder cosine within 0.002, language checks) | 0 rows with problems |
| `recompute_clauses` vs logged clauses (id, clock, text) | 206 of 206 match, 0 mismatches |

No stop condition tripped on the recompute side (no non-recomputable clause; no quote under 0.82). Not measured here: the stop "would-render share of idle prompts above 5 percent" needs the idle-prompt denominator for the same window; 184 renders over 14 days against about 4,700 idle ticks since 11-14 alone points well under 5 percent, but this is an estimate from partial windows and the proper share belongs to the J-3290 reader. Note the live-flag mix: 97 percent of repeat_record rows had NO live redirect, escape or felt note on the same cycle, unlike double_repeat rows (redirect on 98 of 98), so the two instruments cover different ticks.

## 5. Live outcome for the same ticks (descriptive only; every double_repeat tick already got the live redirect or escape, so no lift is claimed, F-3927)

Each of the 98 rows joined to one idle_shadow tick (boredom channel raw 0.6667 = streak 2, 98 of 98, median 24 s between tick and row). Next tick: the boredom channel was absent (streak back below the threshold) on 98 of 98, matching F-3927 (streak after a streak-2 tick returns to 0). First hands_trace row after the tick: none 51, read 32, observe 5, move 3, gather 1, world 1, write 1; read, observe or move 40 of 98 (40.8 percent) against a base rate of about 14.7 percent of all hands_trace rows since 11-14 (733 of about 5,000; base rate is over all ticks, not matched stuck controls). Read alone 32.7 percent vs 4.9 percent. Consistent with the earlier reading that the live redirect to reading is what changes an act (F-3878); it says nothing about whether a Rail C pick would add anything.

## 6. What this means for the decision tree in J-3337

- The numbers are not on the clean side of the stop conditions: the 70 percent pick bar is missed on the 15 evaluated picks (33 to 60 percent), and the independent loop-feed check covers one pool of five. So the Stage 1 needs_input question tied to D-0663 is NOT spawned.
- The other stop conditions are clean: the trigger is not rare, repeat_record recomputes fully, and no write outside data/ was seen.
- The proposal "archive the habituation block with the J-3144 revive note" is not applied: D-0677 approved repair-in-shadow instead of archive, and D-0663 ruling (2) archives the line only once shadow data is in. This read supplies that data but also shows the repair pass is not yet over, so I put the choice to the founder (decide entry) rather than act.
- Re-read: when 30 evaluated double_repeat picks exist (about 7 more live days at the current cooldown pattern), judged by a different judge than the pool writer.
- Why the sample is thin: 84.7 percent of rows were cooldown_blocked. Because 600 s cooldown is shared with the topic-lock rows, most double_repeat events have no pool pass. Options for raising the evaluated count in shadow only: log the would-be pick for cooled rows too (a build; the pool pass has no live effect). Spawned as a job.

## Hand-judge key and reproduction

Scratch scripts (in the session scratchpad): `J-3337_rr.py` (repeat_record verify and recompute), `J-3337_join.py` (idle_shadow and hands_trace join). Rows were filtered on `trigger == 'double_repeat'` (a string match on the raw line also catches `reasons` lists of other triggers, which I hit once and corrected).
