# Three end-to-end loop demonstrations, pre-registered (learning, epistemic, coordination)

> **Status: STAGED 2026-12-10, design only. Nothing is run, nothing is switched on, no flag is added, no live behaviour changes.**
> Plan slug: `three_loop_demos`. Source: idea I-0159 (GPT overall review, T-0143), job J-5478. Linked ideas: I-0160 (confidence per claim category), I-0162 (scaffolded versus self-directed recall, durability window, inconclusive result). Related plans: `teaching_to_synthesis_study` (shelved 2026-12-08), `closure_producer`, `measurement_to_action`, `dosed_coupling`, `transport_manager`.

```plan-state
stage: staged
verified: 2026-12-10
next: Founder reads section 7 (amendment window). Until he rules or lets it stand, no run starts; each demo's first run also needs its own named gate (section 2.5, 3.5, 4.5).
```

## 0. What exists already (searched before writing, per CLAUDE.md)

The record says all three loops are "not demonstrated" (`docs/reviews/nascence_writeup_for_gpt_2026-11-16.md` section 5). Pieces that are built and bear on these demos: the closure producer (live on enforce, then observe-only since 12-06 per its plan-state; its third read J-5285 is not before 12-14), the recall-wager outcomes from a decoupled memory check (built, switch off, per writeup section 8), the transport nudge shadow reader (`core/transport_nudge_shadow.py`, shadow), and the teaching-to-synthesis study (designed, shelved until the :11439 hub is free of Du). This doc does not duplicate any of them. It fixes the acceptance test each one is judged against, using the single recipe that has worked: F-4567 (one carrier, one dose, live, kill criteria fixed beforehand, read after a stated window).

## 1. The recipe, and the rules common to all three

The F-4567 shape, restated so every demo uses the same one:

1. **One carrier.** A named channel through which the effect must travel (a file, a table, a prompt part), identified from the record before the run.
2. **One dose.** A single intervention on that carrier, of one stated size. No second change in the same window.
3. **A prediction and a control.** What must change, and what comparison says the change is not drift (a pre window, a matched day set, or an arm with the carrier off).
4. **Kill criteria.** Written below, before any data for the demo is read. Hitting one reverts the dose and the demo is recorded as failed, not retried with a changed number.
5. **A durability window.** The effect must still hold a stated time after the dose (I-0162). A pass at the end of the dose period only is not a pass.
6. **A pre-registered inconclusive result.** Each demo states what counts as inconclusive. Inconclusive is recorded as inconclusive; it is not rounded to pass, and it does not license a second run with looser numbers.
7. **No readout to Du.** Nothing here shows Du a score or a gauge (D-0434). Success is judged from behaviour in the logs, never from a stored number moving.
8. **Nothing is a fact for Du.** Any teaching, probe or claim used is delivered with source and confidence as the architecture already does; no judge feeds world truth into his chain.
9. **Pass marks are frozen when this file is committed.** If data shows a mark was badly chosen, that is a finding for a new pre-registration, not an edit to this one. The founder may amend before the first run (section 7).

**Hold rule from the review (I-0159):** new module work in the loop area is held until at least one demo passes. That is the founder's to enforce or lift; this doc only records it.

**Cost rule:** every demo is observational on top of data Du already produces, or uses an offline arm. None needs a new live flag. Any demo step that would need a live flip is listed as a gate and is a founder call, not part of this job.

## 2. Demo A, learning loop: store, retrieve by relevance, use

**Question.** With frozen weights, learning means store, retrieve by relevance, use. The retrieve-by-relevance link is the one with no evidence (F-4819: lesson-near rows before Wu Wei thoughts 10.8 percent against a 10.2 percent baseline). Does a teaching that Du has stored come back into a prompt through his ordinary relevance recall, and is it then used?

**2.1 Carrier.** The relevance-driven recall channel into the idle-thought and reply prompts (not the random divergent-seed channel, closed at the 11-14 restart, and not any lens). The carrier is identified per teaching by the retrieval log: which channel put the material in the prompt.

**2.2 Dose.** One new teaching, a single short principle written by the founder in chat (or one already in the guidance store that has not been re-exposed since the random channel closed), recorded with source and confidence. One teaching only; the teaching-to-synthesis study's Part 1 supplies the delivery baseline and the not-retrieved versus stored-in-mismatched-form split (I-0162), so this demo is the end-to-end follow-on, not a substitute.

**2.3 Success criterion.**
- Probe set: 20 situations written before the dose, 10 where the teaching applies and 10 matched controls where it does not, fixed in a file hashed into the finding at registration.
- Over a 14-day window after the dose, with the lens off: in at least 6 of the 10 applicable situations the teaching surfaces in the prompt through the ordinary relevance channel (verified from the retrieval log, not inferred from his wording), and in at least 4 of those his output uses it (judged by two judges blind to arm, a decoupled judge plus the founder's hand grade of a 10-row sample, agreement reported).
- In the 10 controls the teaching surfaces in no more than 2 (rules out a recall that is merely indiscriminate).
- **Durability:** the same retrieval-and-use rates, within 2 rows, in a second window beginning 14 days after the first ends, with no re-exposure by the founder in between.

**2.4 Kill criteria (any one stops and reverts the dose; the demo is recorded failed).**
1. Delivery is at baseline: surfacing in applicable situations is within 3 percentage points of the surfacing rate for matched non-teaching material in the same window. This is a clean miss and routes to the not-retrieved versus mismatched-form split (I-0162).
2. The only surfacing traced is through a random or divergent channel or the founder re-stating the teaching.
3. Controls surface at or above the applicable rate (indiscriminate).
4. Any prompt-registered prompt text other than the recall window changed during the dose (contamination; the demo is void, not failed).

**2.5 Gate to first run.** The gemma hub on :11439 free of Du (the same gate that shelved the teaching-to-synthesis study), the Du restart and a live run window the founder has allowed. Nothing in this job starts it.

**2.6 Inconclusive.** Fewer than 12 of the 20 probe situations actually arise in 14 days; or Du is down more than 3 of the 14 days; or the judges disagree on more than 30 percent of the sample. Recorded as inconclusive; one extension of the window to 28 days is allowed only if declared before reading any outcome.

**2.7 What a pass would license.** Only the claim "a stored teaching reached him through ordinary recall and was used, durably". It would not license a recall lens; if one is later built it is reported as scaffolded delivery and judged by whether a synthesis made under it later returns with the lens off (I-0162).

## 3. Demo B, epistemic loop: hold a belief, be wrong, abandon it

**Question.** Can a wrong belief be abandoned because being wrong cost something, without Du ever seeing a score? Current state: object-test firing 1 in 18,097 thoughts (F-4490); self-confidence is a stored constant; no code path lets a drill result move belief; closure was graded, never produced (F-4811). The recall-wager outcomes (I-0160) are the built carrier candidate.

**3.1 Carrier.** The per-category wager record: claim, evidence held, stated confidence, success condition and outcome, keyed by claim type and evidence source, read only through behaviour (the next commitment of that type needs a verification step first), never as a number shown to Du. This is the carrier because it is the one place a lost bet can change what he does next inside D-0434.

**3.2 Dose.** One claim category only, chosen before the run from the categories the existing wager log already has at least 30 settled rows for (the category is named and hashed at registration). The dose is the consequence rule for that category alone: after a lost wager of that type, the next commitment of that type is preceded by one verification step. All other categories run with no consequence (the within-run control).

**3.3 Success criterion.**
- In the dosed category, over a 21-day window, among wagers that are lost, the rate at which the next same-category commitment is preceded by a verification step is at least 0.8 (the rule fires), and the rate of repeating the same wrong claim (same claim text or same evidence source producing the same wrong result) falls by at least one third against that category's own pre-window repeat rate.
- In the control categories the repeat rate does not fall by more than a sixth (the effect is category-local, as I-0160 specifies: a lost bet costs only in its category).
- At least one documented abandonment: a belief with stated confidence held, contradicted by a settled outcome, then no longer asserted in the window that follows, traced from logs.
- **Durability:** the dosed-category repeat rate in the 14 days after the consequence rule is removed stays at least a third below pre-window, to separate a changed habit from a standing gate.

**3.4 Kill criteria.**
1. Verification steps rise in categories that were not dosed (leakage, so the rule is not category-local).
2. The dosed category's commitment volume falls by more than half (the rule is just suppressing commitments, not improving them; the closure plan's parking-after-four-tries history shows this failure mode).
3. Any score, confidence figure or gauge appears in any prompt text (breaks D-0434).
4. A judge supplies world truth into Du's chain to decide what was wrong (judges never feed world into Du); outcomes come only from the decoupled memory check or settled in-world events.

**3.5 Gate to first run.** The recall-wager switch is built and off. Turning it on is a restart-gated founder flip; this job does not flip it. Also: the closure producer's third read (J-5285, not before 12-14) should be read first, because its observe-only change on 12-06 changes what counts as a settled claim; the demo's category and settled-row counts are taken from the data after that read.

**3.6 Inconclusive.** Fewer than 15 lost wagers in the dosed category in the window; or the pre-window repeat rate is below 0.15 (nothing to reduce); or the wager log changed schema mid-window. Recorded as inconclusive.

**3.7 Link to I-0160.** This demo is I-0160's acceptance test: it judges the per-category consequence by later behaviour in that category, as that idea requires.

## 4. Demo C, coordination loop: publish, get read, change what is done

**Question.** Does anything one part publishes get read by another part and change its output? Current state: publishing live since September (45.8k rows) with one shadow reader; 11,006 of 12,139 rides empty and no coalition passed (F-3305); the two gates agree on 97.9 percent of moments (F-2925); the transport manager is steps 1 to 3 of 5, shadow only; the nudge reader logs what it would say and delivers nothing.

**4.1 Carrier.** The transport nudge reader (`core/transport_nudge_shadow.py`): a filtered, capped, diegetic noticing line about a surprising freight event. It is the one designed reader, so it is the carrier; the demo asks whether delivering it changes a downstream output.

**4.2 Dose.** One reader, one freight type, delivered live at the capped rate the nudge design already sets (not raised), for 14 days, alternating by day in an A-B-A-B pattern (delivery on, off, on, off) so each day is its own control. The freight type is the one with the most shadow "would have said" rows, named and hashed at registration.

**4.3 Success criterion.**
- On delivery days, the receiving part's output (the first pre-named downstream field: the next thought's topic or the next action choice) shows the nudged item more often than on off days: at least 1.5 times the off-day rate, over at least 40 delivered nudges.
- At least 5 traced chains where the published freight event, the nudge line, and a later output that references the event are all present in the logs, with the chain confirmed by a reader who did not select it.
- **Durability:** in the 7 days after the last delivery day, the nudged item does not drop back to the off-day rate within 2 days of delivery stopping (distinguishes a change from an echo); if it does drop back, the result is recorded as "echo, not change".

**4.4 Kill criteria.**
1. Nudged-topic share on delivery days exceeds 0.5 of thoughts on any day (a new runaway; the F-4567 damping lesson applies in reverse; revert immediately).
2. Empty-ride behaviour: more than 90 percent of delivered nudges on a delivery day are not referenced at all (the F-3305 null reproduced live; stop at day 6 and record failed).
3. Any rise in repetition or topic perseveration gauge (`topic_perseveration`) above its pre-window 90th percentile on two successive days (pre-window taken as the 14 days before the dose).
4. The nudge line carries a world fact rather than a noticing (breaks the diegetic design).

**4.5 Gate to first run.** Founder flip of the nudge reader from shadow to delivery, restart-gated; not part of this job. Also needs the shadow log to hold at least 100 would-have-said rows for the chosen freight type, counted before the choice is hashed.

**4.6 Inconclusive.** Fewer than 40 nudges delivered; or Du down on more than 3 of the 14 days; or the off-day rate is zero so no ratio exists. Recorded as inconclusive.

## 5. How the three relate, and what to do in what order

They are independent. Cheapest to start first is B only after the J-5285 read; A needs the hub free; C needs the founder's flip. None is run overnight, none is started by this job. If more than one is ever running, their carriers must not overlap in the same window (A and C both touch prompt parts), and each run records which other demos were live.

## 6. Reporting

Each demo, when it runs, produces: a finding with `--confidence verified` only for numbers read from cited logs, the frozen probe or category file hash, a pass, fail or inconclusive verdict by the criteria above, and the durability read. A fail is a finding, not a reason to edit this file.

## 7. Founder amendment window and open choices

These are choices Claude made while drafting; none is a ruling.
- The numeric marks (6 of 10, 14 days, one third, 1.5 times, 40 nudges) are proposals set from the existing baselines in the record, not tuned on data. Amend before the first run or they stand.
- Demo B depends on the closure producer's read and on the wager switch; if the founder prefers a different epistemic carrier, supersede section 3 before running.
- The hold rule on new loop-area module work is the founder's call.

## 8. Not covered

No code, flag, prompt or live store is touched by this plan. No prompt is added, so the prompt registry is unaffected. The relatedness benchmark and Du's restart are untouched.

## Current State — verified 2026-12-12

Design only, nothing run. Waits on the founder amendment window (section 7); each demo needs its own named gate before a first run.
