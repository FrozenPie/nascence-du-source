# Idea and plan candidates from the evidence review, 2026-11-20

Step 3 of the evidence review. Read-only except for 10 idea-log entries (session `evidence-candidates`, I-0168..I-0177). No decisions opened, no staged drafts written, no plan docs edited. Confidence tags: [V] verified (checked in a file or ledger), [I] inferred, [G] guessing. Sources: `_SYNTHESIS.md`, `_OVERLAP_AND_PATTERNS.md` (incl. V2 addendum), `_UDMS_V2_NEWEST_WINDOW.md`, F-5272..F-5275, F-5176/F-5218, job_queue (open jobs J-4440..J-4491), idea-log.

## A. Candidate table

"Existing" means a decide entry, job or idea already carries the question, so no new item was made.

| Id | Candidate | Area / plan | New vs follow-up | For founder? | Evidence that would answer it |
|---|---|---|---|---|---|
| I-0168 | Is hub1 (11438 mixtral) timing out because long prompts exceed the ~90 s budget? 26.3 percent of 9,142 panel rows [V]; link to prompt size [I] | decoupled_judge_pattern | new discovery | no (read-only test) | per-key `s1` latency vs prompt length and `num_predict` in judge_panel_log; compare J-4466 (consolidation-only) |
| I-0169 | Degraded-epoch ledger: dated seat/hub degradations Du-up reads can exclude (11-12 step change [V]; one ledger is the right fix [I]) | gauge_rethink (I-0087) | new discovery | yes (a standing rule for reads) | ground_outcome daily share, deliberation_log daily rows, panel hourly timeout |
| I-0170 | Tiebreak independence: hub3 tiebreak True on 92 percent of one-way cuts splits [V reported]; one mechanism across J-3915, J-4001, J-4319 [I] | decoupled_judge_pattern, I-0154 | new discovery | yes if it changes judge design | cross-read judge_inputs_log, panel log, consolidation shadow, closure_shadow; labelled reference |
| I-0171 | Re-run register for rulings resting on an unreliable judge seat (D-0815, D-0530, D-0437, D-0424, D-0565) [V that they rest on those judges] | decoupled_judge_pattern, judgement_docket | new discovery | yes (policy) | the five rows; seat rate at ruling time vs after hub1 repair |
| I-0172 | Attractor daily series on one time axis (letter in dreams, reflective mood, symbol-only grounder, modal_share) | I-0119, I-0131 | new discovery | no (founder-side readout) | needs about 20 daily points per series; today n is 5 to 13 so no correlation is possible [V] |
| I-0173 | Unsent-letter stand family as a shared upstream of letter in dreams and the reflective mood cluster [G] | stand_kinds_and_accumulation, layered_goals | new discovery | no | stand ids in the three populations; letter share vs open letter-stands |
| I-0174 | Review coverage by churn. Zero-read hot files: most already have jobs [V]; hud/server.py and procedures.py have no recent read [V] | udms_du_capability_trials | new discovery | no | weekly git-log churn vs last job/finding per file |
| I-0175 | What broke the grounder/emissary on 11-12 (transport 24 to 67 percent, emissary rows down about 80 percent); hub1 correlation r=0.60 only [V] | thought_grounding | new discovery | partly (is 11-12 known and accepted) | which process serves the grounder path; hourly overlap with hub1; machine load at 11-12 |
| I-0176 | Rows-per-unit audit across all shadow logs (8 jobs counted the wrong unit [V]) | measurement_to_action | new discovery | no | one read-only script, distinct units per row per log |
| I-0177 | Carrying-boot stamp and one live-days definition on every shadow-read report (F-5273, F-5274 [V]) | measurement_to_action | follow-up validation of F-5176/F-5218 | yes (convention) | report header fields; re-run of J-2499 and J-2222 on post-boot rows only |

### A1. The 17 decisions D-0881..D-0897

All 17 are open, all were opened by the review itself, none ruled. Each is a question for the founder, not an idea, so none was duplicated into the idea-log. Cross-links to open jobs where they exist:

| Decision | Plan | Existing coverage | New angle found |
|---|---|---|---|
| D-0881 litter event | cat_overhaul | J-4490 re-read of cat/tom on post-flip rows | none; F-5273 says the J-2499 base mostly predates the flip [V] |
| D-0882 Rail C double_repeat | continuous_stream | decide only | none |
| D-0883 internal-cycle address gate | curiosity_goals_dreams | J-4473 hand-label 40 outputs | none |
| D-0884 rest shadow to live | dream_overhaul | J-4474 why dream_met_state pending | the closure gate went to enforce 11-16 after the rows began, so "pending on all 57" describes the shadow era [V, V2 5c] |
| D-0885 standpoint move | living_world_upgrade | decide only | none |
| D-0886 object read-back | object_epistemic_loop | J-4451, J-4452 | none |
| D-0887 grounder null defeater | thought_grounding | decide; F-5275 | I-0175 (the denominators differ, usable answers 1,134 before vs 214 after) |
| D-0888 achieved-judge flip | capacity_to_commit | decide only | I-0170, I-0171 (68 percent unclear, hub1 26 percent) |
| D-0889 judge reference set | decoupled_judge_pattern | decide only | I-0170 (cuts 97 percent splits) |
| D-0890 push_hint warmth | lane2_the_witness | decide only | none |
| D-0891 strings and sheets | strings_and_sheets | decide only | none |
| D-0892 JUDGE_RETRY_ON_TIMEOUT | lane2_the_witness | decide only | I-0168 (a retry may fail the same way if latency is the cause) [I] |
| D-0893 deep-memory feed | curiosity_goals_dreams | J-4468 | none |
| D-0894 Critic rejections | identity_estate | J-4465 | none |
| D-0895 dated-recall set | the_consciousness_program | decide only | none |
| D-0896 study chunking | study_upgrade | J-4472 | none |
| D-0897 seeded AI judge | decoupled_judge_pattern | decide only | I-0170 |

### A2. Other open questions, checked against existing items

| Question | Result |
|---|---|
| hub1 26.3 percent timeouts | partly existing: J-4466 (consolidation judge only, 65 percent) and J-4481 (dreamer hub :11442). No item for the hub1 seat across all keys, so I-0168 |
| gates count the wrong unit | no existing job; F-5176/F-5218 only fixed gate anchoring. I-0176, I-0177, and plan outline P1 below |
| attractors without a time axis | I-0119 (persistence taxonomy) and I-0131 (quality-diversity) are the same family but are not a series; I-0172 |
| hot files, zero reads: goals, goal_offer | existing: J-4432 (open), J-4430 (goal_offer shadow outcome) |
| tension_ledger | existing: J-4446, J-4447 |
| closure_producer | existing: J-4275 done (first live reads) |
| stand_deed_link | existing: J-4449, J-4450 |
| follow_line | existing: J-4443, J-4470, J-4171-era plan follow_line_stricter_settle |
| commitment_ledger | existing via D-0888 and J-0047 era reads |
| hud/server.py, procedures.py | no recent read; I-0174 |
| instruments that never fire (null log, audition ledger, hypothesis_readback, same_lesson) | existing: plan-liveness NEVER-FIRED family; J-4471 covers same_lesson; no new item |
| stray `data/_lab/20261120_130008` from J-2340 | housekeeping, not logged; founder-side cleanup per the overlap doc [I that it still exists] |
| J-4319 predicted-trip on record before the flip | covered in D-0888 text |

## B. Grouping

### B1. Ideas logged (10, idea-log)

I-0168 hub1 latency vs prompt length; I-0169 degraded-epoch ledger; I-0170 tiebreak independence; I-0171 re-run register; I-0172 attractor daily series; I-0173 unsent-letter upstream; I-0174 review coverage by churn; I-0175 11-12 grounder/emissary break; I-0176 rows-per-unit audit; I-0177 carrying-boot stamp.

### B2. Plan candidates deserving a `docs/staged/<slug>.md` draft (not written)

**P1 `evidence_gate_hygiene`** (new; sources I-0176, I-0177, F-5176, F-5218, F-5273, F-5274). Confidence: the wrong-unit pattern is verified in 8 reads; the cure is inferred.
1. Problem: 8 reads counted rows not units; 3 live-day definitions; restart-gated changes straddled by 95 percent of rows in two closed jobs.
2. Phase 0: read-only rows-per-unit script over every shadow log (I-0176); publish the list of burst logs.
3. Phase 1: job_gate gains a declared unit-of-count and a carrying-boot (`after_commit`) check; reads quote both.
4. Phase 2: one live-days definition (dense hours, with gaps removed) used by all gates; re-gate the open jobs once.
5. Defeater: if Phase 0 finds fewer than 3 further burst logs, drop to a report-header convention only.

**P2 `judge_seat_reliability`** (new, or fold into `decoupled_judge_pattern`; sources I-0168, I-0169, I-0170, I-0171, D-0815, D-0889, D-0897). Confidence: hub1 rate verified; the shared mechanism inferred.
1. Problem: one seat (11438) is unavailable 26.3 percent, and five rulings rest on seats like it.
2. Phase 0: per-key latency vs prompt length from the panel log; one decision (timeout budget or move seat).
3. Phase 1: tiebreak independence rule and a labelled reference check before a tiebreak may override a one-way split.
4. Phase 2: re-run register for the five judge-dependent rulings once the seat is under 10 percent unavailable.
5. Defeater: if hub1 is repaired by restart or hardware alone and unavailability stays under 10 percent for 7 days, close Phases 0 and 1 as moot.

Not mature enough for a draft: attractor series (I-0172, needs the founder's call on whether a founder-side series is wanted at all), unsent-letter upstream (guess), churn coverage (small tool, a job not a plan).

### B3. Proposed `decide open` entries (not opened)

1. **Plan:** decoupled_judge_pattern. Question: should a ruling that rests on a judge seat with more than 25 percent unavailable be blocked until the seat recovers, or only carry a footnote of the rate? (Affects D-0815, D-0530, D-0437, D-0424, D-0565.) Defeater: revisit if hub1 stays under 10 percent unavailable for 14 days, or if a footnoted ruling is later overturned by a re-run. [I]
2. **Plan:** gauge_rethink. Question: should the 11-12 grounder/emissary degradation and the hub1 timeouts from about 11-15 be recorded as a degraded epoch that every Du-up read excludes or annotates? Defeater: revisit if the cause is found and fixed and a clean 7-day window follows. [I]
3. **Plan:** decoupled_judge_pattern. Question: should a tiebreak judge be forbidden from overriding a one-directional v1/v2 split until it passes a labelled reference set? Defeater: revisit if the 519/519 cuts split proves to be a prompt artefact fixed by an option-order counterbalance (JUDGE_ORDER_SHADOW). [I]
4. **Plan:** measurement_to_action (or new `evidence_gate_hygiene`). Question: should every shadow-read gate declare its unit of count and carrying boot, and use one live-days definition? Defeater: revisit if the rows-per-unit audit finds fewer than 3 further burst logs. [V that the cases exist; I on the cure]
5. **Plan:** the_consciousness_program (or gauge_rethink). Question: do you want a founder-side daily attractor series (letter, reflective mood, symbol-only, modal_share), given the no-readout rule? Defeater: revisit if the series shows no co-movement over 20 days. [G]

## C. Caveats

- Idea texts were written from the review documents and ledger lookups, not from new data reads; no numbers were recomputed [I].
- `D-0881..D-0897` full question text was read only to the first lines. Per-decision coverage above is from plan slug and job titles, not the whole question.
- "Existing" job coverage is by title match against open jobs J-4440..J-4491 and a keyword pass; a job under different wording may be missed.
