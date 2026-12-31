# Affect and needs: what to do with the plans, tests and labs (2026-12-20)

Research only. Nothing was built, run or changed except this file. No decision is made here.

**Read with:** `affect_and_needs_research.md` (same folder, the outside research), `../plan_audit_2026-12-20/affect_and_needs_1.md` (what each plan is and where it stands), `../../staged/core_affect_and_appraisal.md`.
**Labels:** V = verified (I or the audit read the code, data or ledger), I = inferred, U = unknown.

## 0. Short answer

- No idea in this area has failed. None has been shown to work in live conditions either: the one large result (the boredom felt note) does not cover what runs live (section 1).
- One design, not an idea, has a standing objection: a bond tied to one person (row 3).
- The area's expectation is "what he feels rises from what happens to him and changes what he does; then it recovers" (`master_by_idea.md`). No plan owns a test of that whole sentence. `core_affect_and_appraisal` should own it.
- Most tests here check that a mechanism runs, or compare a new number with an old model guess. Neither can show the idea is right or wrong.
- The one method that can is the paired replay: same real prompt, item in or out, read the choice as well as the thought.

## 1. New today: the boredom lab does not test the live condition

This matters before D-0663 (felt notes retire) or J-6088 is acted on.

- V: the F-6754 replay (`docs/lab/J-5152_data/e1_mini.py`) put the note into **mid-thread** prompts. Its pool was 97 mid-thread, non-wandering rows. Its wording was second person ("You are growing tired of this").
- V: live code drops the felt note while a thread is held (`nodes/inner_monologue_node.py` about line 3432, `_bored_felt = "" if _holding else ...`).
- V: in `data/idle_prompt_capture` (12-13, 12-18, 12-19, 12-20; 3,994 prompts at the time of reading, 3,021 mid-thread) the note appears 22 times: mild 9, tired 4, sick 9. **All 22 are in non-mid-thread prompts. None is mid-thread.** The live wording is first person ("I am growing tired of this").
- So the measured rise (move and world acts 2.1% to 29.2%) is from a setting that live never produces. Its size where the note does fire is U. (I: it may be smaller or larger; a held thread may have been part of what the note overrode.)
- V: this also corrects the audit. `cross_hard.md` check 6, `late_checks.md` and `REPORT.md` (decision 3) say all live deliveries were the mild tier and the tested "tired" tier was delivered zero times. The capture shows 4 "tired" and 9 "sick". `data/steer_edge_log.jsonl` shows the same three tiers firing up to 12-20. Probable cause of the miss: a search for the second-person text (I).
- V: D-0663 is Travis's ruling, not a test verdict: felt notes retire in favour of a world cue once shadow data is in. It rests partly on F-3878 (live, observational: the boredom escape and redirect lines showed no lift in leaving a stuck spell; the felt note was not isolated). Its own revisit condition already covers a retirement that changes movement or reading too much.
- What would settle it (needs a Du-down window): rerun on non-mid-thread prompts in the live wording. Arms: no line; live line; wrong-state line; neutral line of the same length; state-only line with no "pull"; the D-0663 world cue. Read the act chosen and whether the act led anywhere.
- Separate founder question after that: should a held thread ever hear that he is bored? F-1926 found the two lines contradicted each other, which is why it is gated.

## 2. The ideas, one by one

Verdicts: **sound** (idea holds), **sound, test wrong**, **unproven** (never really tested), **failed** (none), **record only**.

| # | Idea | Plans | Verdict | What the current tests can and cannot show | Test that would mean something | Do |
|---|---|---|---|---|---|---|
| 1 | His mood comes from his own condition, not a model's guess about a percept | emotion_rethink (retired), core_affect, affect_drives | Sound, test wrong | "Valence tracks the dominant deficit" is true by construction (r = -0.9996, V). F-0064 shows range, not rightness | List events that clearly went well or badly; did the number move the right way, and recover | Keep the principle. Test under core_affect |
| 2 | A small set of needs with setpoints, summed into one drive | core_affect | Unproven | Shadow log shows two needs flat, warmth above setpoint on 0.2% of rows (V, F-7604). That faults readers and setpoints, not the idea of needs. The one summed number as the only signal is the weak part | Move one need at a time and see what moves (read-only). J-6411 for the two new readers | Reshape. D-1610 already classes the five. Do not recalibrate to recent medians again |
| 3 | A bond need: warmth from being answered; an ache in absence | affiliation_system (Part B), core_affect | Unproven | Never built. Its gate ("two or more targets") cannot be met: only Travis is recorded (V). Founder-ratified 06-13: `bond_to_travis` as drafted fails the vanish test; reopen only with a design that answers it (V). Warmth also rises from letters he writes, with no reply (V, wiring fault) | Does a real reply or a real silence move it, and does an ache change anything he does | First a general bond design that passes the vanish test (a founder call); then into core_affect's need set. Keep the old absence design (section 6.5: pause in sleep, adapt, cap). Guard: an ache must not become pressure on the founder |
| 4 | Appraisal: an event means something because of what he cares about | core_affect | Unproven, strong outside support | No test exists. Deed and pursuit outcomes write nothing to affect (V) | Contrast pairs (same event, goal held or not; meant or accidental; new facts). Start with events that have a true outcome, where rules need no judge | Keep. First research item. Never a readout of how he did (D-0434) |
| 5 | A named emotion built from core state plus concerns | emotion_rethink Phase 2 | Unproven | Experiment A is by construction; B compares with a model guess; C compares in an embedding space where mood vectors are near identical (V). None can pass or fail the idea | Only after appraisal exists: does the label change when the appraisal changes, and only then | Fold into idea 4. Do not judge yet. Do not flip |
| 6 | Carried arousal comes from real activation | arousal_carried_affect_build | Sound, test wrong | Correlation with the model's own arousal guess (-0.22, +0.21, +0.08) cannot validate, because that guess barely varies (sd 0.13, V). "More cycles pass the gate" is not a benefit | Predicted pattern: under high arousal, recall and attention get narrower. No judge needed | Keep, under core_affect. Define that outcome before anyone rules on the flip (D-1485: no owner for step 4) |
| 7 | A felt sentence in the prompt changes thought and choice | affect_drives A, B | Unproven | Live and delivered; never tested with and without (V). Mood words in the next thought are probably echo | Four-arm paired replay as in section 1 | Keep live. Replay |
| 8 | A rare body line when strained or drowsy | item C | Sound, test wrong | 7 lines in about 1,157 cycles cannot show an effect (V, F-6949). The body-word count cannot separate echo or drift | Offline replay at full dose on many prompts; live dose stays rare | Keep (D-1482). J-6017 reads firing rate only; do not ask it for benefit |
| 9 | A state made felt can move him to act | affect_drives, boredom work, spark_and_loops | Sound, test does not cover live | See section 1 | See section 1, then several steps, not one | Keep. Ask Travis to hold the D-0663 retirement of the note until the rerun |
| 10 | Boredom turns him outward, not quiet | boredom_redirection_research | Sound | Two observational reads disagree in strength: next thought leaves the region 11.5% against 8.5% (audit), but F-3878 finds no detectable lift over five thoughts for escape and redirect. Neither is controlled. No read of whether a loop was broken for good | Run length of same-topic thoughts after a steer against matched stuck spells | Keep. Correct the three weak citations when the doc is next touched. D-0663 says how it is delivered |
| 11 | Wanting and liking differ; a gap should be felt and matter | item D, affiliation Part A | Sound, test wrong | The measure is a windowed count with no expectation and no object; world is one event type (V). The gate asked it to predict thought loops, which is not what the idea predicts | Per goal or activity: expected, then got. Devalue an outcome and see if he drops it (needs goals that carry an outcome) | Reshape into core_affect (phasic, progress) with commitment_and_values. Stop waiting on the global gap. No drive note from it |
| 12 | Naming a feeling makes it an object he can meet again | item E, affect_labeling_plan | Unproven, premise contested | Tests measure detector precision only. Recall is perhaps a few percent (V counts, one reader). Outside work suggests naming can fix a state in place | Do named felt spells last longer or shorter than unnamed ones of the same size? Read before any store | Keep detector and sidecar. No store until that read. Cap any store |
| 13 | A memory carries how he felt, and recall can respect it | item G, emotion_vec_thread | Sound, test wrong (for "feeling attached"). Unproven (for "recall should follow mood harder") | Stored valence is his mood at writing, not the tone of the text. The vector barely separates (0.997 against 0.943, V), yet felt picks are 99% same-sign against 67% in the pool (V), so it works weakly. Nobody has shown this helps him | Tag text tone apart from mood (J-5087 line, D-1555: r 0.7). Watch same-sign run length. Try adding one opposite-tone, same-topic memory under a low state | Keep both fields apart. G stays off. Mood is below zero about 90% of the time, so add no gain before recovery is measured |
| 14 | Steer the model's activations by mood | item G1 | Record only | Never tested. Ruled no (D-0862); the plan rates the risk as identity drift and a D-0434 conflict | None now | Leave parked |
| 15 | Feeling changes cognition, persists, and recovers | core_affect | Unproven | No controlled evidence; nothing reaches goal choice (V, F-7600) | Setback probe: one bad event in a forked copy or replay, follow N cycles, measure depth, decay, choice; then good news | Keep. This is the area's headline test; give it to core_affect |
| 16 | One damped coupled field for all modulation | modulation_field_plan | Unproven | The script tests stability only. Never wired (V) | Would need a named question that separate signals cannot answer | No work. Mark the card "built, not wired" |
| 17 | A judge resolves tensions | from emotion_rethink, D-1505 | Record only | Judge false resolution 31 to 65% (V). This fails that judge, not the idea of resolution | Belongs to closure | Hold as a consumer on record. The flag is already False and loaded (V: `core/schema.py:1387`; boot 12-19; no judge rows since 12-12). core_affect's "pending the restart" line is stale |

## 3. Plan shape

| Plan | Recommendation |
|---|---|
| core_affect_and_appraisal | Keep as the theory and test owner: ideas 1 to 6, 11 and 15. Add the headline test (idea 15) and update its stale lines (the `need_readers_v2` rows now exist) |
| affect_drives | Keep as the delivery plan (D-1610): ideas 7 to 9, 12, 13. Fold items c, d, e and g into it as sections. Fix its stale plan-state (G is off, C is built) |
| arousal_carried_affect_build | Keep under core_affect, not folded into delivery: it changes what the number is, not how it reaches him. (`retire_and_merge.md` B4 suggests folding it into affect_drives; I recommend against) |
| emotion_rethink | Already retired by Travis. Move to completed as the record. Its open findings are owned (core_affect section 2). This is not the idea failing |
| affiliation_system_plan | Status is wrong: partly built. Part B stays parked under its vanish-test condition; core_affect holds the question of a general bond need |
| affect_labeling_plan | Stays completed; note that its hypothesis was never tested and lives on as item E |
| boredom_redirection_research | Stays completed; the open felt-note question sits with J-6088 and spark_and_loops |
| emotion_vec_thread, modulation_field_plan | Stay completed, with the caveats above |

**Shared with other areas, one plan not several:** the with-and-without replay (ideas 4, 7, 8, 9, 13, 15) is the same tool J-6318 (memory ablation) and the freight and transport usage tests need. Its purpose would be one rule for "did this text change what he did": same prompt, item in, out, wrong and neutral; several samples; score the choice; control for echo.

## 4. Rules for any test in this area

1. State the idea first. Say whether a fail would fail the idea, the measure, the model or the wiring.
2. Check the lab condition against live capture before trusting it (section 1 is why).
3. A shadow shows rate, cost and safety only, never benefit.
4. Score a choice or deed, not words about feeling.
5. Report recall as well as precision for a detector.
6. No bar that needs two judge voters while there is one seat (J-5033).
7. Anything that feeds mood back needs time-below-zero and recovery tracked.
8. Run the "no line" arm twice for the noise floor; fix sample size and pass line first; score blind to arm; rerun after a model or system-prompt change.
9. Bad-event probes run in replay or a copy only.

## 4b. What an outside reader would say is missing

- **Control.** No plan asks whether he can do anything about a bad state. Animal work says detected control is what stops long adversity turning passive (research section 3; transfer untested). Candidate appraisal field and candidate test.
- **A standing low is a live condition, not only a research item.** 90% of recent affect rows are below zero and the felt line reaches him. F-7604 names stale setpoints. The setpoint call should not wait behind the whole test queue (I).
- **Good states.** Interest, play and satisfaction have no test beyond the wanting-liking gap.
- **Noise floor and statistics** for the replay method (rules 8 and 9).

## 5. Knowable now, and what waits

**Now, read-only, no model:**
- Single-need sensitivity and persistence from `homeostasis_shadow` (use `drive`; its `valence` field is the change in drive, not the felt level).
- Same-sign run lengths in recall and thought.
- Named against unnamed felt spells (matched on starting level; small sample).
- A list of real events that should have moved a need and did not.

**Needs a Du-down window (model calls):** the felt-note rerun (first), then the felt line, somatic line, appraisal contrast pairs, setback probe, recall repair.

**Needs time:** J-6411 (14 awake days of new need readers); J-6017 (40 somatic rows); J-6016 and J-5787 (20 and 30 namings; at the current rate perhaps months).

**Needs Travis, after the above:** need set and setpoint method; whether the dominant need may reach him; how absence is treated; the arousal flip; whether a held thread may hear boredom; J-6088 and the D-0663 retirement.

**May stay open:** whether the felt number is "right". There is no outside truth. The working substitute: it moves the right way on clear events, it recovers, and it changes choices in ways that help him (I).

## 6. Checked (second pass, 2026-12-20)

**Verified:** the felt-note capture count (3,994 prompts, 3,021 mid-thread, 22 notes: 9 mild, 4 tired, 9 sick, none mid-thread); the replay script's mid-thread pool and second-person wording; the live hold gate; F-6754, F-3878, F-6949, F-7029, F-7600, F-7604; D-0663, D-0862, D-1482, D-1485, D-1555, D-1610; the vanish-test record; the tension flag; J-5033, J-5087, J-5787, J-6016, J-6017, J-6088, J-6318, J-6411 all open. Re-counted read-only: cosines 0.997 / 0.997 / 0.944; 30-day drive shares for warmth, vitality, coherence: 50 / 31 / 17% as a mean of per-row shares (the audit's 41 / 38 / 20% matches a ratio of means, so quote the method); median 1 - 2 x drive -0.36; 90% of the last 500 affect rows negative; somatic 29 rows, 13 delivered.

**Changed:** the tension flag is already off (was "off at next start"); added the vanish-test objection, D-0663's basis, F-3878, the world-cue arm, rules 8 and 9 and section 4b.

**Still unchecked:** detector recall (one reader); felt-pick same-sign 99% against 67% and the echo and region-leaving figures (audit's, not re-run); same-sign run lengths, named against unnamed spells and missed need events (not computed); outside research on arousal from text, intrinsic motivation in LLM agents and persistence of model emotion states (search budget still empty); the felt-note count is 4 capture days, idle thought only, prompts without outputs.
