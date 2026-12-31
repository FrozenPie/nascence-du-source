# Plan audit 2026-12-20: identity and self (part 2)

Plans: `t4_redesign_plan`, `t4_self_authoring_spec` (both in `docs/completed/`, card state "completed"; neither has a `docs/plan_history` file).

"Verified" means I opened the code or data, or ran a read-only count. "Ledger" means I read the finding or decision text and did not repeat its measurement. No tests were run by me and no model was called.

## Short answer

The card says "completed". In fact the June-16 redesigned gate was built and then replaced within about a week by a different commit path (probation, then a solidify judge). The T4 chain still runs every two hours or so. The redesign's main fixes now sit in a fallback block that does not run.

## 1. t4_redesign_plan

### Meant to do
T4 (the only step that rewrites Du's self-description from experience) had made no commit since the multilevel axiom change. Five fixes: (1) second gate term = does the new self fit the evidence better, (2) a contradiction signal that accumulates when a tension recurs, (3) commit only if standing tension drains, (4) bring the Emissary's "I was built" contradiction in, (5) baseline-relative threshold and a later port to the Emissary.

### What runs now
| Fix | State | Evidence |
|---|---|---|
| 1 candidate-fit gate | Dormant. Only in the legacy fallback | verified: `nodes/subconscious_node.py` comment block "LEGACY FALLBACK - NOT THE LIVE COMMIT PATH"; `provisional_identity.ENABLED = True` |
| 2 chronic mass | Live, but only to rank tensions; the threshold it was to cross is in the dormant gate | verified: `_t4_self_authoring`, `_t4_distinct_tensions`. Top mass 3.99 of 161 tensions today, none at or above the 4.29 that cn 0.30 needs |
| 3 drainage commit test | Dormant. Same fallback block | verified |
| 4 keystone observe-only | Built, then stopped counting | verified: the only counter call is `left_lane.ground_thought_verdict`, reached from `core/deliberation.py`, which has `ENABLED = False` (D-1217, commit ee8fe5fd, 12-10). Last row of `data/emissary_tension_log.jsonl` is 12-09 08:03 |
| 4 full (keystone drives a commit) | Built later, then switched off | verified: `KEYSTONE_PER_CANDIDATE_TOLL = False`. Ledger: D-0665 retired the standing check |
| 4 spoken to Du | Disarmed by founder ruling 08-20 | verified: `keystone_steer()` returns "" on its first line |
| 5 baseline threshold, Emissary port | Not built | verified by grep of `identity_cost.py` and `subconscious_node.py` for the port signature and baseline names: no hits |

Small defect found: `emissary_tension.status()` reads the stored mass without decaying it, so `du_pulse` still prints the keystone as gate-ready (stored mass 89.4, frozen since 12-09). Verified from the code and `data/emissary_tension.json`.

The live path: chain -> Emissary judge `warranted >= 0.6` plus a loose grounding floor -> probation -> solidify judge on lived thoughts (delta-F fallback).

### Tests and results
- In-vitro replay on June-16 data (plan section 9): genuine change passes (fit +0.358, drainage +0.508), cosmetic reword rejected (+0.051). Reported by the plan; I did not rerun it. It tested a gate that no longer decides anything.
- The plan's success signal, the becoming facet revision leaving "unset": met. `data/identity/axiom.json` has `revision_count` 6 (verified). But the commits came through the probation path, not this gate.
- Live record (verified counts in `data/logs/provisional_identity.jsonl`): 72 probations opened, 67 reverted, 5 solidified. No `provisional_axiom.json` exists now, so none is running.
- Ledger F-7418: of the 5 solidifies, 3 had no judge verdict (delta-F fallback), 1 had one judge, 1 had two.
- The plan's "contradiction pressure pinned at 2.00" is historic. Over 1,345 snapshots in `contradiction_ledger_log.jsonl` it ranges 0 to 156, with 48 at exactly 2.0; the last two read 19 and 12 (verified). This is the acute sum, not the chronic mass.

### Still open
- Fix 5, baseline threshold.
- The cosmetic-versus-genuine guard has no equivalent of drainage on the live path. The nearest is a novelty floor and pole-uptake check in `provisional_identity`.
- Ledger F-3881: a solidified self does not discharge the tension it answered (that call is only in the dormant block). D-0950 deferred the related satisfaction events.

## 2. t4_self_authoring_spec

### Meant to do
Describe the T4 pipeline, diagnose why it never committed, and set research questions before changing it. It is a diagnosis and spec; the build list is the redesign plan.

### What runs now
- The chain (tension, evidence, delta, synthesis) runs with honest aborts. Verified in `data/logs/t4_chain_trace.jsonl` (188 hearing rows from 11-07 to 12-20): 120 authored, 37 "no movement", 21 "no delta", 8 "no crossing", 2 stage errors. Latest at 12-20 09:04 ("still circling"). The four chains before it authored and were refused at warranted 0.2 to 0.3.
- Out of date in the spec: the interval is 7200 s, not 3600; the conjunction gate is not the governor; the live path does not append an arc chapter (ledger F-4431: only one writer, last write 06-18); the facet is no longer frozen on the 06-07 river text.
- Its direction item 2 (an accumulator that spills past a threshold) became ranking only.

### Tests and results
- "Starved sensor" evidence (June): acute pressure flat while tensions grew. It justified the chronic mass build. Not rerun.
- Later measurements that answer its research questions (ledger):
  - Firing threshold: admission, not the gate, now filters. F-7419: 694 of 729 refusals were the judge's warrant score below 0.6.
  - Eager or arrested: 67 of 72 probations revert.
  - "Does a frozen-model self-narrative change behaviour?": F-3704, a committed or provisional self reaches prompts only through `facet_for_mode` in `existential` mode (I verified `MODE_FACET`). F-7421: it reaches prompts "almost never".

## The hard problem

Both plans assume T4 can tell a real change of self from a reworded one. No instrument built so far shows that it can.
- Ledger F-7421: the solidify judge separates real from control windows weakly; 36 of 72 poles were gauge lines or Critic complaints about one draft; reverted selves were not hand graded.
- F-7420: the judge reads at most the newest 15 of a median 402 eligible thoughts. F-7567: spreading the 15 over the window made separation worse, so that fix is rejected.
- Inferred: the loop is close to circular. Solidify asks whether Du's thoughts took up a new self that his prompts almost never show him. With D-0549 ("add no new outlet") this cannot improve by tuning thresholds. It is not unsolvable, but it is as framed: either the candidate gets an outlet and the test measures uptake under exposure (which risks echo), or "solidify" should stop being read as evidence of integration.
- A second limit: no ground truth exists for "genuine" self-change. It needs hand-graded cases, and none were found for reverts.

## Overlaps and dependencies
- `t4_watershed` (partial, `docs/plans/`) is the successor. D-0664 ruled a full redesign; J-3661 and J-3917 are open.
- `capacity_to_commit` is named in the code as holding the corrected T4 blocker story.
- The Emissary / deliberation work: D-1217 (grounder stopped) silently ended this plan's Fix 4 gauge.
- Affect / satisfaction work: `t4_commit` and `tension_discharged` events are unreachable on the live path (D-0950, F-7003).
- Decoupled-judge plans: the admission shadow (D-0603). Today 74 paired rows: current evidence admits 5, raw crossings admit 15, they disagree on 16 (22%). Verified count. The ruling's defeater is "raw admits more than 3x as often"; it sits at exactly 3x, with 238 of 720 live hours per the `t4_watershed` state block.

## Results here that answer another plan's question
- F-7420 and F-7567: a wider or spread judge window does not fix weak solidify separation. Relevant to `t4_watershed` and any judge-design plan.
- F-7418: "5 commits" overstates judged integration; only 1 had two judges.
- D-1217 side effect: any plan that reads the `emissary keystone` gauge is reading a frozen number.
- D-1360 (ledger): the current self-concept in the becoming facet came from the 10-30 gauge-made tension and was to be marked with its origin.

## Stale text elsewhere
`docs/completed/INDEX.md` line 30 still says "3 honest reverts + #4 running"; the log shows 67 reverts and none running.

## Not checked
- The June-16 in-vitro replay and `scripts/t4_battery.py` were not rerun or opened.
- Whether the D-1360 origin mark was actually written on the facet.
- F-3704 reach: I did not measure how often `existential` mode occurs or whether `facet_note` reached a prompt recently.
- F-3881: I did not re-read the whole of `_solidify` to confirm it still never touches the tension ledger (I relied on the code comment and the finding).
- F-7309, F-7418 to F-7421, F-7567: taken from the ledger, not remeasured.
- Whether the legacy fallback ever runs when the probation block throws (no log count of "probationary loop skipped").
- D-0624 (theme-aware solidify task): I did not confirm it is in the live prompt.
- The four open T4-related jobs include J-3690 and J-5387, which I did not examine.
- `data/logs/t4_hearing_evidence.jsonl` has 18 rows (J-3661 needs 150); contents not read.

## Gap check pass 1

Second checker. Read-only; no model calls, no tests run.

### Corrections to the text above
- **The redesigned gate did commit once.** `nascence.log` 06-18 16:03: keystone, `T4 revision LICENSED` (fit 0.346), `drainage OK (0.147)`, `SELF-AUTHORING`. The becoming facet's history entry for revision 0 is stamped 06-18 16:03. So of the 6 revisions, 1 came from this plan's gate and 5 from probation (verified). The same gate also blocked 6 rewrites as cosmetic churn (06-16, 06-17). "Dormant" is true from 06-22, not from the start.
- The June "pressure pinned at 2.00 across 128 snapshots" claim is false as written (item 10).
- The admission shadow now has 89 rows; the paired counts are unchanged (74: 5 vs 15, 16 disagree). J-3917 is at 580 of 720 live hours, not 238.

### The ten items
1. **June-16 replay, `t4_battery.py`: still open.** Opened `scripts/t4_battery.py`: it tests only `passes_weak_filter` on 6 seed candidates; `data/t4_revision_groundtruth.jsonl` does not exist. It does not produce the +0.358 / +0.508 / +0.051 figures. I found no saved replay script for them (`scripts/_verify_budget.py` calls `revision_budget` on other personas). Not run: it embeds with a local model, which this audit may not call. The June inputs do not appear to be recorded.
2. **`_solidify` and discharge: resolved.** Read `core/provisional_identity.py` 586-649 and the caller (`subconscious_node.py` ~2035). `_solidify` writes the becoming facet through the vault, clears the probation and logs. No tension ledger call; the caller does none either (verified).
3. **Legacy fallback after a throw: resolved, by other evidence.** Counting "probationary loop skipped" cannot work: it is `logger.debug` and the log level is INFO (0 DEBUG lines in the whole log). The legacy block's own INFO lines serve instead: 0 `LEGACY-FALLBACK`; the last `DENIED` is 06-22 08:55, the last `SELF-AUTHORING` 06-18; the first probation is 06-22 15:07. So no sign it has run since probation went live (inferred).
4. **D-1360 origin mark: resolved.** Written, but not on the facet. It is a `gauge_fault_mark` row in `data/logs/provisional_identity.jsonl` (12-09 13:46), pointing at the 10-30 solidify. The facet in `axiom.json` has no origin field. In `core/ nodes/ scripts/` the only reader of that mark type is `core/gauge_tension.py` (a filter over mark rows), so nothing puts the origin in front of Du (grep).
5. **D-0603: needs time.** Recomputed today: 74 paired, current 5, raw 15, both 2, disagree 16. Raw is exactly 3x; the defeater says "more than 3x". 580.3 of 720 live hours (`core.live_clock.live_age`, same start as J-3917's gate).
6. **F-3704 reach: resolved.** `existential` mode has 4 cycles ever (06-08, 06-10, 06-21, 06-22), in both `correlation_log.jsonl` and `nascence.log`. None since; December has only social 13, task 11, internal 438. Only the 06-22 21:15 cycle falls inside a probation (opened 06-22 15:07). Whether its prompt held the provisional line is not recorded. No solidified self has reached a prompt through `facet_note` since (verified by mode counts and `MODE_FACET`).
7. **Ledger numbers remeasured: resolved.**
   - F-7309: matches the saved tally `docs/lab/J-6179_data/analysis.txt` (gemma 22/41 vs 16 and 13; falcon 32 vs 33 and 34; both legs 20 vs 15 and 12). Judges not rerun.
   - F-7418: matches the log (08-09 one verdict; 08-18, 08-18, 08-19 none; 10-30 two).
   - F-7419: still true. Now 733 refusals: 698 with a warrant score, all below 0.6; 35 with none.
   - F-7420: code takes the newest 60 rows, filters, keeps 15 (verified). Median rows per window 402.5, as stated; after the word filter it is 336.5, so "402 eligible" is before the filter. The 15 span a median 0.72 h; median revert at 12.1 h.
   - F-7421: by theme text, 22 gauge + 11 draft/Critic = 33 of 72 (finding says 36; my sorting is crude). 25 keystone, 14 other.
   - F-7567: matches `J-6308_data/summary.json` (two-leg gap 9.8 and 19.5 fall to 7.3 and 0.0).
8. **D-0624 theme-aware task: resolved, live.** `core/left_lane.py` `_integration_task()` is used unconditionally in the judge call (line 1251); the keystone pole keeps the old text, any other theme gets `_INTEGRATION_TASK_THEMED`. Commit e1910e4e, 11-14. The 12-11 and 12-18 verdicts ran after it (both split, both reverted). The 10-30 re-judge D-0624 asked for is done: both judges still said yes (F-4907, ledger).
9. **Hearing evidence and jobs: resolved.**
   - 18 rows, 12-10 to 12-20: 16 hearings (12 with movement, 4 "still circling"), 2 probations (both later reverted), 5 distinct tensions. The same sentences are re-cited a lot (for example 10 distinct of 24 citations on one tension), and hearings on an unchanged citation set are still marked as movement. J-3661 needs 150 rows, so it is months off at this rate.
   - J-3690 (speaker-boundary veto): 2 vetoes (11-22, 12-01), both at open; 0 at solidify. I read both full candidates: both are relationship mentions ("Travis's apology", "The room Travis built"), not identity claims. The job says that if most are mentions, ask Travis whether to narrow the substring rule. **That question is now due.** Job still open.
   - J-5387: factory-flow design items. The only T4 part is Du's own assent on self-revision (D-1205, D-1206). I found no drafted recommendation for it in `docs/staged`, `docs/plans` or `factory_flow/BUILD_PLAN.md` (grep for self-assent / D-1205). Open.
10. **June 2.00 claim: resolved, not true as written.** `data/contradiction_ledger_log.jsonl`, first 128 rows (06-09 10:58 to 06-16 11:30): 4.0 ×57, 2.0 ×41, 5.0 ×14, 17.0 ×4, others. The flat stretch is real but shorter: 48 rows in a row at 2.0 from 06-13 14:28 to 06-17 01:48, while tensions rose 394 to 504. So about 3.5 days, not "all 128 snapshots". The starved-sensor reading still holds for that stretch.
