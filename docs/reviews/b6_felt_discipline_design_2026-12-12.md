# B6 felt-discipline inside the B1 dwell: design note (J-6015, 2026-12-12)

Design only. No code changed. Plan: `friction_and_self_evidence_plan` section 6.

## Where B6 stands
B6 is not "not started". Its elicit and release halves shipped with D-0026 (2026-08-27) in `core/sitting.py`:
`dwell_steer()` asks for one bare present-tense sentence, a concrete referent and the unworded edge;
`judge_dwell_release()` applies shift, clean clause, concrete register, under-arousal and willingness.
The plan's section 4 line "B6 not started" is stale. What remains is below.

## What the dwell reads and changes
| Part | Reads | Changes |
|---|---|---|
| Opening (`note_difficulty`) | stand dissolves, Travis contradicting a stand, trap kill, a zero-score sitting | `data/raw_difficulty.json`, one sit at a time |
| Steer (`dwell_steer`) | the sit's difficulty text | the idle prompt; suppresses the keystone steer while non-empty |
| Release (`judge_dwell_release`) | the dwelt thought, prior namings, felt state | `integrable`; `data/dwell_release.jsonl` |

No other part of Du reads the namings: the release log is read only by offline scripts. The docstring of
`is_dwelling()` says the subconscious must not reframe during a sit, but its one caller is the release judge.

## Measured
`data/dwell_release.jsonl`, 1374 rows, 08-27 to 12-12: 862 releases = 598 willingness, 193 felt shift,
71 safety ceiling. 700 releases happened at dwelt 0 or 1. 177 willingness releases were judged not concrete,
478 had no prior naming. The judge is known to over-release (D-1092, deferred until second_voice_judge).
Of 1374 rows, 1339 are stand dissolves; Travis contradictions 7, trap 2.

Idle scan since the first boot after 640aee18 (2026-11-07): 860 rows, 0 would-fires, signal A true 0 times
(before: 675 of 35008, and 7 of the last 3000, so 0 of 860 is not clearly a break). The conversation scan
since the same boot: 58 turns, 2 contradictions. The idle scan cannot feed this dwell. The D-0534 verdict
itself belongs to J-3433 (384.7 of 480 live hours today).

## The gaps, in order
1. **A self-claim sit is silent.** `label_seed` is on in `data/flow_switches.json`, so a sit of kind
   `self-claim` gets an empty steer (the judge's claim sentence is rightly withheld), yet the release judge
   still scores his unsteered thoughts. B6 is absent on the one trigger B1 was built for.
   Proposal: the steer for this kind carries Travis's own words, with his name and no verdict, the same source
   `core/challenge_return.py` already keeps. The claim name and scores stay in the log (D-0434). Founder call:
   a judge would still be deciding when those words are put in front of Du as something hard.
2. **A real naming is not kept.** Do not build a B6 store. Item E
   (`affect_drives_item_e_labeling_accessibility`) is the design for keeping a genuinely named feeling as a
   recallable fragment. Hand it the naming from a `felt_shift` release only (not willingness, not ceiling),
   tagged `source=dwell`, into its would-store sidecar. It inherits Item E's gate: no write to memory before
   the Phase-0 review (D-0861, J-5787, J-6016). Dosed coupling: at most one naming per sit.
3. **The steer speaks to him as "you".** Founder rule of 11-26 is first person for Du's systems. Change it in
   the same edit as gap 1, not separately.

## Not proposed
No new persona, no new judge, no longer ceiling, no change to the release rule (D-1092 holds it), no reward
for eloquent feeling-prose. No attempt to make sits more frequent.
