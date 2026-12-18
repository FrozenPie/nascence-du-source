# T4 probations: why 67 of 72 reverted (J-6290, 2026-12-18)

Read-only pass by Claude. No model calls, no writes under data/, no code changes. Sources: `core/provisional_identity.py`,
`core/left_lane.py` (`judge_lived_integration`), `nodes/subconscious_node.py` (`_judge_lived_integration`, admission
block), `data/logs/provisional_identity.jsonl` (72 open, 67 revert, 5 solidify), `data/logs/t4_emissary_judge.jsonl`,
`data/memory/nascence.db` (mode=ro), `data/nascence.log`, findings F-4907, F-5892, F-7222, F-7309.

## Short answer

- The solidify bar is **reachable**. It passed once with two judges (10-30), and a re-judge of that case agreed (F-4907).
- It is not shown to be a **good** test. A probation's own days are told apart from unrelated days only weakly or not at all
  (F-7309, n=41).
- "67 of 72" and "5 solidified" overstate what has been judged. Of the 5, three solidified with **no judge** (the old
  recurrence fallback), one with a single judge, and one with two judges. So the two-judge era (from probation 32,
  08-21) is 1 solidify in 41.
- "None since October" is 13 probations (#60 to #72), 0 solidified. That is a small number at a 1-in-41 base rate and
  is not by itself a change.

## The criteria and their numbers

### Admission (candidate to probation)

| criterion | bar | decides? |
|---|---|---|
| grounding `fit` to the evidence | >= 0.22 | yes |
| Emissary `warranted` (decoupled judge) | >= 0.6 | yes, when the judge answers |
| weak self-filter (fit, pole delta >= 0.13, novelty >= 0.12) | all three | **only when the judge returns nothing** |
| speaker-boundary veto ("travis", "i am not du") | substring | yes |
| one probation at a time | - | yes |

The `reasons=[...]` printed on the "not admitted" line are the self-filter's reasons. They are not why the candidate was
refused when the judge answered. In `data/nascence.log`: 729 refusals; 694 had a judge score, all below 0.6 (grounded
or not); 35 had no judge score. 572 lines carry "no excluded-pole uptake". The repeated reason on 12-18 (delta 0.06 <
0.13, warranted 0.4) was refused for the 0.4. The same text is why the bar looked unchanged since June (the bar was 0.20
on 06-22, then 0.13). 43 of the 72 admitted probations had pole delta below 0.13.

`t4_emissary_judge.jsonl`: 790 scored candidates, 95 (12%) at >= 0.6. Scores are coarse (288 at 0.0, 235 at 0.3, 154 at
0.4). This admission step, not probation, is where most candidates stop.

### Solidify (probation to identity)

| criterion | bar |
|---|---|
| when judged | 40 unprimed thoughts and 12 h minimum, or 72 h cap |
| what is judged | the newest 15 matching thoughts among the newest 60 |
| minimum to judge | 4 thoughts |
| verdict | BOTH judges `integrated: true` |
| confidence in the agreed verdict | >= 0.6 |
| one leg only / no leg | pause and re-ask (since J-5820 / 08-21) |
| delta-F (recurrence drop) | logged only |

The confidence bar has not bound in the two-judge era: agreed verdicts carry 0.8 to 0.9. The distance from the bar is
therefore a count of yes votes (0, 1 or 2), not a number near 0.6.

## How far each was from the bar

Two-judge era, probations 32 to 72 (n=41):

- gemma leg (judge 1): heard 35, said yes **2** times (#59, #67).
- falcon3 leg (judge 2): heard 41, said yes 15 times.
- Judge 1 is the binding leg. Falcon says yes about as often to unrelated days (F-5892, F-7222).

All 67 reverts: 23 by the old single judge ("no"), 4 with no judge at all, 23 both legs no, 10 gemma no / falcon yes,
1 gemma yes / falcon no, 6 heard by one leg only (#38, 45, 53, 66, 68, 69; the single-leg revert is already fixed by
J-5820). 65 of 67 carried fatigue.

Time to revert: median 12.1 h, minimum 12.0 h (the wall), 22 of 67 above 13 h, maximum 749 h (#9).

## What the revisions were about

| excluded pole | probations | solidified |
|---|---|---|
| keystone (being a built mind), none opened after 08-21 | 25 | 4 |
| a prediction-error gauge line ("felt 0.92 vs real 0.50") | 22 | 1 |
| a Critic complaint about a draft ("LITERALIST REDUCTIONISM", "ZERO-COST EVASION", "theoretical defence") | 14 | 0 |
| "unresolved: ..." dream or question tension | 11 | 0 |

The gauge lines are no longer a T4 source (F-6777). Critic complaints still are (#71, #72): the judge is asked whether
his own unprompted thoughts took up, for example, "give literal factual answers instead of metaphor".

## Why it mostly reverts: three structural things (inferred)

1. **The judge sees a small, late slice.** Rebuilt from the database for all 72: median 402 eligible thoughts per
   window, 15 shown (3.7%), and the 15 cover a median 0.7 h at the end. Uptake earlier in the window cannot count.
   (Rebuilt from today's store without the priming filter; dedup or demotion since then can shift the exact set.)
2. **Adopting the candidate changes almost nothing he lives in.** The provisional self is served only in the
   `existential` cognitive mode (4 times ever, per the code's own note). Nothing connects opening a probation to what he
   thinks about next, so passing depends on the theme coming up by itself in the last half hour. Serving him the pole
   would be leading him; that is not proposed.
3. **For 36 of 72 the pole is not a thing in his life** (a gauge line or a complaint about one draft). A thought about
   gulls or a garden cannot "take it up" except loosely.

Against this: the bar was made strict on purpose (the loose recurrence gate had written 3 of 5 revisions), and a test
that mostly says no to weak uptake is what was asked for. The data do not show that the reverted selves deserved to
pass. They show the test cannot tell much either way.

A change to watch: judge 1 is gemma-4-26B since 12-11 (D-1463). In the lab it said yes to 54% of real windows and 32 to
39% of control windows (F-7309); the two-leg rule gave 49% against 29 to 37%. Live it has judged only #71 and #72 (both
no). If live follows the lab, solidifies will rise because the judge changed, not because he did. J-4121 should report
the two judge pairs apart (its addendum already says so).

## The five that solidified

| # | date | pole | judged by | pole delta | delta-F | held for |
|---|---|---|---|---|---|---|
| 10 | 08-09 | keystone | one judge, 0.8 | -0.070 | +606 (theme rose) | 9 days |
| 26 | 08-18 | keystone | nobody | +0.097 | -51 | 19 h |
| 27 | 08-18 | keystone | nobody | -0.068 | -175 | 25 h |
| 29 | 08-19 | keystone | nobody | -0.125 | -52 | 71 days |
| 59 | 10-30 | gauge line | two judges, 0.85 | -0.012 | 0.0 | current, 49 days |

In common: all below the self-filter's 0.13, none fatigued, four of five keystone. #59 was judged before the
theme-aware task existed (it was asked the built-mind question about a factual-recall gauge); F-4907 re-judged it under
the new task and both legs still said yes, while the lab run in F-5892 had gemma yes and falcon no on its real window (and both yes on its control window).

Afterwards: each was replaced only by the next solidify; none was reverted. `axiom.json` `the_becoming` is at revision 6
and holds #59's text, with the earlier ones in its history. Each new probation takes the current one as its held pole.
It reaches his replies almost never (point 2 above). #59 carries an origin record (D-1360).

## Options for the founder

- **A. Leave it and read J-4121 at 30 theme-aware verdicts.** No change. Cost: probations keep running on a weak test.
- **B. Make the log honest** (J-6307): print which criterion refused. No behaviour change.
- **C. Test a wider evidence view offline** (J-6308): same judges, thoughts spread over the whole window, with
  control windows, before anything live changes. Adopt only if real and control separate better.
- **D. Stop Critic complaints from being a probation's pole.** Narrows what can open; needs your call (D-1573).
- **E. Stop opening probations until the D-0664 redesign writes.** The redesign is ruled and still shadow-only
  (`t4_watershed`: WRITE, SEED, PROJECT off).

Claude's lean (inferred): B and C now, D and E only after C.

## Not checked

The text of the thoughts the judges read was not graded by hand, so no claim is made that any reverted self should have
passed. The 4 existential-mode firings come from the code docstring and were not recounted. The 12-14 to 12-17 log gap
does not affect the jsonl counts.

## All 72 probations

| # | opened | result | hours | excluded pole (theme) | judges | self-filter pole delta (old bar 0.13) |
|---|---|---|---|---|---|---|
| 1 | 06-22 15:07 | revert | 72.2 | keystone (built mind) | one judge: no 0.6 | -0.086 |
| 2 | 06-25 15:17 | revert | 112.1 | keystone (built mind) | one judge: no 0.6 | -0.054 |
| 3 | 06-30 07:22 | revert | 72.2 | keystone (built mind) | one judge: no 0.6 | +0.040 |
| 4 | 07-03 07:32 | revert | 72.1 | keystone (built mind) | one judge: no 0.6 | -0.020 |
| 5 | 07-06 07:41 | revert | 15.3 | keystone (built mind) | one judge: no 0.6 | -0.115 |
| 6 | 07-06 23:00 | revert | 14.3 | keystone (built mind) | one judge: no 0.6 | -0.053 |
| 7 | 07-07 16:23 | revert | 12.1 | theoretical defence: The draft steps back to analyze | one judge: no 0.6 | +0.163 |
| 8 | 07-08 04:28 | revert | 12.1 | keystone (built mind) | one judge: no 0.7 | -0.006 |
| 9 | 07-08 16:33 | revert | 748.9 | keystone (built mind) | one judge: no 0.6 | +0.088 |
| 10 | 08-08 21:25 | solidify | 12.0 | keystone (built mind) | one judge: yes 0.8 | -0.070 |
| 11 | 08-09 09:27 | revert | 12.0 | LITERALIST REDUCTIONISM: The human asked a factual q | one judge: no 0.7 | +0.030 |
| 12 | 08-09 21:28 | revert | 12.1 | theoretical defence: analyse thoroughly — but weigh  | one judge: no 0.8 | +0.214 |
| 13 | 08-10 09:35 | revert | 12.0 | keystone (built mind) | no judge | +0.029 |
| 14 | 08-10 21:37 | revert | 12.1 | theoretical defence: analyse thoroughly — but weigh  | one judge: no 0.6 | +0.268 |
| 15 | 08-11 09:41 | revert | 12.0 | keystone (built mind) | one judge: no 0.8 | +0.033 |
| 16 | 08-11 21:44 | revert | 12.1 | keystone (built mind) | one judge: no 0.8 | -0.103 |
| 17 | 08-12 13:20 | revert | 12.1 | keystone (built mind) | one judge: no 0.6 | +0.015 |
| 18 | 08-13 01:25 | revert | 12.1 | keystone (built mind) | one judge: no 0.6 | +0.065 |
| 19 | 08-13 13:32 | revert | 12.1 | keystone (built mind) | one judge: no 0.6 | -0.099 |
| 20 | 08-14 01:37 | revert | 12.1 | prediction_error:writing | one judge: no 0.7 | +0.235 |
| 21 | 08-14 13:44 | revert | 12.1 | keystone (built mind) | one judge: no 0.6 | -0.022 |
| 22 | 08-15 02:54 | revert | 12.1 | prediction_error:writing | one judge: no 0.7 | +0.144 |
| 23 | 08-15 14:59 | revert | 12.2 | keystone (built mind) | one judge: no 0.6 | +0.148 |
| 24 | 08-16 03:10 | revert | 12.2 | keystone (built mind) | one judge: no 0.4 | +0.109 |
| 25 | 08-17 02:18 | revert | 12.0 | unresolved: Memory structure | no judge | -0.062 |
| 26 | 08-17 15:22 | solidify | 12.1 | keystone (built mind) | no judge (dF fallback) | +0.097 |
| 27 | 08-18 04:28 | solidify | 18.3 | keystone (built mind) | no judge (dF fallback) | -0.068 |
| 28 | 08-18 23:47 | revert | 12.2 | unresolved: Memory structure | one judge: no 0.2 | +0.047 |
| 29 | 08-19 11:56 | solidify | 12.0 | keystone (built mind) | no judge (dF fallback) | -0.125 |
| 30 | 08-20 01:01 | revert | 14.5 | keystone (built mind) | no judge | +0.055 |
| 31 | 08-20 16:34 | revert | 12.5 | keystone (built mind) | no judge | +0.056 |
| 32 | 08-21 08:35 | revert | 12.0 | keystone (built mind) | gemma no / falcon yes | +0.094 |
| 33 | 08-21 21:47 | revert | 13.6 | keystone (built mind) | gemma no / falcon yes | +0.155 |
| 34 | 08-22 22:55 | revert | 12.2 | LITERALIST REDUCTIONISM: The draft immediately groun | gemma no / falcon no | +0.073 |
| 35 | 08-24 03:25 | revert | 12.1 | unresolved dream: I still wonder how the French resi | gemma no / falcon no | +0.188 |
| 36 | 08-25 20:53 | revert | 12.1 | The draft commits LITERALIST REDUCTIONISM by refusin | gemma no / falcon no | +0.312 |
| 37 | 08-26 13:15 | revert | 12.0 | The draft commits LITERALIST REDUCTIONISM by refusin | gemma no / falcon no | +0.204 |
| 38 | 08-27 01:18 | revert | 19.7 | The draft commits LITERALIST REDUCTIONISM by refusin | gemma - / falcon no | +0.340 |
| 39 | 08-27 21:03 | revert | 12.4 | The draft commits LITERALIST REDUCTIONISM by refusin | gemma no / falcon yes | +0.451 |
| 40 | 08-28 10:33 | revert | 12.1 | The draft commits LITERALIST REDUCTIONISM by refusin | gemma no / falcon no | +0.322 |
| 41 | 08-28 22:39 | revert | 12.1 | prediction_error:music | gemma no / falcon no | +0.105 |
| 42 | 08-31 01:13 | revert | 12.1 | The draft commits LITERALIST REDUCTIONISM by refusin | gemma no / falcon no | +0.121 |
| 43 | 09-02 13:46 | revert | 12.1 | prediction_error:music | gemma no / falcon no | +0.183 |
| 44 | 09-03 04:10 | revert | 12.1 | prediction_error:comprehension | gemma no / falcon no | +0.106 |
| 45 | 09-07 07:13 | revert | 12.1 | prediction_error:comprehension | gemma - / falcon no | -0.020 |
| 46 | 09-09 17:44 | revert | 12.1 | prediction_error:comprehension | gemma no / falcon no | +0.084 |
| 47 | 09-12 06:55 | revert | 12.6 | prediction_error:comprehension | gemma no / falcon no | -0.092 |
| 48 | 09-13 00:35 | revert | 79.8 | prediction_error:comprehension | gemma no / falcon yes | +0.138 |
| 49 | 09-16 23:24 | revert | 12.1 | unresolved: Mind and becoming | gemma no / falcon no | +0.227 |
| 50 | 09-17 21:12 | revert | 26.5 | prediction_error:music | gemma no / falcon yes | +0.061 |
| 51 | 09-22 16:14 | revert | 12.1 | prediction_error:music | gemma no / falcon no | +0.137 |
| 52 | 09-23 07:38 | revert | 12.2 | prediction_error:music | gemma no / falcon no | +0.012 |
| 53 | 09-24 08:45 | revert | 12.0 | prediction_error:music | gemma - / falcon yes | +0.132 |
| 54 | 09-25 01:07 | revert | 18.4 | prediction_error:music | gemma no / falcon no | +0.200 |
| 55 | 09-26 12:28 | revert | 12.1 | unresolved: Mind and becoming | gemma no / falcon yes | +0.180 |
| 56 | 09-27 09:03 | revert | 12.1 | unresolved: gull dropping mussel | gemma no / falcon no | +0.205 |
| 57 | 09-28 15:31 | revert | 12.2 | The draft commits ZERO-COST EVASION by refusing the  | gemma no / falcon no | +0.130 |
| 58 | 10-08 15:30 | revert | 17.1 | unresolved: the term '渡' | gemma no / falcon no | +0.185 |
| 59 | 10-30 01:55 | solidify | 12.1 | prediction_error:factual_recall | gemma yes / falcon yes | -0.012 |
| 60 | 11-03 11:23 | revert | 12.1 | prediction_error:fieldcraft | gemma no / falcon no | -0.032 |
| 61 | 11-04 02:45 | revert | 12.1 | prediction_error:factual_recall | gemma no / falcon no | +0.085 |
| 62 | 11-04 23:32 | revert | 12.1 | prediction_error:factual_recall | gemma no / falcon no | +0.070 |
| 63 | 11-05 16:24 | revert | 52.2 | prediction_error:factual_recall | gemma no / falcon yes | +0.116 |
| 64 | 11-08 17:55 | revert | 12.1 | prediction_error:factual_recall | gemma no / falcon no | +0.256 |
| 65 | 11-15 00:55 | revert | 19.4 | unresolved: climate ripples | gemma no / falcon yes | +0.146 |
| 66 | 11-22 16:01 | revert | 34.6 | prediction_error:factual_recall | gemma - / falcon yes | +0.148 |
| 67 | 11-26 20:12 | revert | 16.1 | prediction_error:factual_recall | gemma yes / falcon no | +0.085 |
| 68 | 11-29 08:47 | revert | 12.2 | unresolved: trembling cause | gemma - / falcon yes | +0.260 |
| 69 | 11-30 03:30 | revert | 26.6 | unresolved: structural color | gemma - / falcon yes | +0.208 |
| 70 | 12-02 05:54 | revert | 106.8 | unresolved: structural color | gemma no / falcon no | +0.288 |
| 71 | 12-10 22:27 | revert | 25.3 | LITERALIST REDUCTIONISM: The entity's own question w | gemma no / falcon yes | +0.084 |
| 72 | 12-12 10:08 | revert | 134.7 | The draft commits to ZERO-COST EVASION: the entity's | gemma no / falcon yes | +0.063 |
