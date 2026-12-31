# Evidence review actioned, 2026-11-20

41 jobs actioned by 8 agents (groups A-H). Verified against the ledgers afterwards: 13 jobs done, 28 still open.

**Closed (13):** J-2499 J-2326 J-3936 J-2664 J-2222 J-2265 J-2453 J-3953 J-4006 J-3938 J-3902 J-3536 J-4076.
**Asked, job left open:** J-2498 (D-0881), J-3337 (D-0882), J-2320 and J-2340 (D-0883), J-3360 (D-0884), J-2089 (D-0885), J-2382 (D-0886), J-3385 (D-0887), J-4319 (D-0888, nothing flipped), J-4001 (D-0889), J-2319 (D-0890).
**Waiting:** J-2492 J-3779 J-3880 J-2122 J-2555 J-2617 J-3663 J-2369 J-2269 J-3680 J-2189 J-3940 J-3597 J-2242 J-3915 J-4077 J-2240.
**Decisions opened:** D-0881..D-0890, all with a named defeater. No decision was ruled by claude.
**New jobs:** J-4462..J-4478.

## Caveats for the founder
- J-2340's test harness left a stray `data/_lab/20261120_130008`; not deleted (read-only rule).
- J-4475 was spawned with plan slug `memory_provenance`, which is not a real plan; its true plan is cognitive_geometry.
- `plan_state.py note prompt_registry` failed because no such plan doc exists (J-3597).
- J-2492's not_before 2026-12-04 is a stand-in; the tool has no "tins empty" gate.
- No code, data/ or git changes. No prompt site touched, so prompt_registry check was not run.

## Late caution from the "Jobs waiting on evidence" session (see _OVERLAP_AND_PATTERNS.md)
hub1 (port 11438, mixtral) times out on 26.3% of judge_panel_log calls since about 11-15 (n=9,142); hub2 and hub3 are at 0.2% and 0.1%. Checked against what was done here: no job resting on judge-seat evidence for D-0815, D-0530, D-0437, D-0424 or D-0565 was closed or ruled. J-4319 (D-0815), J-3360 (D-0884, D-0565), J-2269 (D-0437) and J-2122 (D-0424) are open or asked, not closed. Read J-3360 and J-2121 as one read (same 57 rest_close rows). D-0887 (J-3385) rests on 2,181 calls vs 1,362 usable answers and mostly pre-collapse data, so weigh it accordingly.

---

# Group A
# Actioned, group A (cat_overhaul)

| Job | Disposition | Decision | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-2492 | WAITING | none | none | yes (cat_overhaul) | Inconclusive: D-0508 clock starts only after the last tin empties (1 tin, 3 portions left). Deferred with not_before 2026-12-04 (14 days after the last tin emptied 11-19), a date proxy because the tool has no "tins empty" gate. Re-read should confirm provisions.json cat_food is empty first. |
| J-2498 | ASKED D-0881 | D-0881 opened (cat_overhaul) | none | covered by J-2499 note | Gate and dependencies met, but the only occasion is a stand-off without a fight; tolerance peak 0.159 vs 0.6. Hands wording and carry/injury interaction need Travis. Job left open, not built. |
| J-2499 | CLOSED | none needed (D-0507 defeater not fired) | none | yes (cat_overhaul, F-3198) | Pass: rates within 1.5x of design, co-location defeater not fired. Unread: Du's reaction to yowls (no audition ledger), full line audit. |

# Group B
# Actioned, GROUP B (2026-11-20)

| Job | Disposition | Decision | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-2320 | ASKED D-0883 (job left open) | D-0883 opened (shared with J-2340) | J-4473 hand-label ~40 flagged outputs | curiosity_goals_dreams | 5 pct bar not met (5.4-6.8 pct); path (a) closed; open (b) executive SPEAKER BOUNDARY after regex check. |
| J-2340 | ASKED D-0883 (job left open) | D-0883: keep gate ON, amend D-0466 defeater (a) (tripped 21.4 pct first 3 days), open D-0445 (b) | J-4473 | curiosity_goals_dreams | Revert would worsen (gate-off 13.3 pct). Note: stray data/_lab/20261120_130008 dir from test harness needs founder look. |
| J-2326 | CLOSED | none (D-0439 defeater not tripped; already live under D-0495) | none | curiosity_goals_dreams | Shadow question moot; 1 displacement in 720 live rows; world_alt 79 pct so no seed arm. |
| J-3779 | WAITING (job left open) | none | J-4472 lab job (judges, Du-down, fix passage_seen first) | curiosity_goals_dreams | Distortion rate not measured; judges need Du's model ports. |
| J-3360 | ASKED D-0884 (job left open, needs_input) | D-0884: keep shadow / flip live / option 3 | J-4474 why dream_met pending, rest classifier width | dream_overhaul | Mixed; no defeater tripped; option 3 unevaluable; flip is founder's call. |
| J-3880 | WAITING | none | none | (covered in curiosity_goals_dreams note) | Only 7 nights; drop predates fix. Gate cleared (it counted rows, not nights), deferred to not_before 2026-11-24 (about 10 nights); re-measure with 11-05..11-13 as control. |

Note: one `job_queue.py done` hit a transient PermissionError from concurrent writes; retried and confirmed done.

# Group C
# Actioned group C (2026-11-20)
| Job | Disposition | Decisions | New jobs | Plan note | Reason |
|---|---|---|---|---|---|
| J-2122 | WAITING | none | J-4463 (offline judge) | identity_estate | inconclusive: redundancy 40% (<70%), competence n=6, judge not run; gate loose (code change needs founder) |
| J-2555 | WAITING | none | J-4464 (--embed offline) | identity_estate | semantic measurement not run |
| J-2617 | WAITING | none | J-4465 (baseline script) | identity_estate | floor clean but baseline partial; 14-live-day read needs script |
| J-3663 | WAITING, gate re-keyed to 100 human cycles (53/100 now) | none | none | memory_knowledge | human stratum 50 <100; old gate counted total rows |
| J-2369 | WAITING | none | none | memory_multiway_linking | 2 vs 20 events; trigger share 0.7%; consider relational-event-count gate |

# Group D
# Actioned, GROUP D (2026-11-20)

| Job | Disposition | Decision | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-2089 | ASKED D-0885 (job left open) | D-0885 opened (living_world_upgrade); D-0319 untouched | none | living_world_upgrade | Decline half not tripped (96.1% -> 42.0%, ~9% net of same-standpoint repeats); clause 2 not separable from the request itself, so a founder call on the instrument. |
| J-2382 | ASKED D-0886 (job left open) | D-0886 opened (object_epistemic_loop); D-0463 untouched | none | object_epistemic_loop | Instrument passes but would_readback n=2 in 15 live days and only 9 inferences; flip/widen/leave-off is the founder's call. |
| J-2664 | CLOSED | none (D-0083/D-0088 not ruled, per briefing) | J-4475 (sweep id_slots mode + Part M v2 rerun) | cognitive_geometry | Floors met (6,069 rows, 63 units), build live, shape unchanged; rerun needs a script change. J-4475 carries plan slug memory_provenance (not a real plan; the job's own plan is cognitive_geometry). |
| J-3936 | CLOSED | none | J-4476 (title cap 3/24h review, re-read at 100 real readings) | symbol_evolution_readback_plan | 50/50 real readings carry fields, flag not degenerate (64/36), registry exit 0; n=50 because skips inflate the row gate. |
| J-2242 | WAITING (open, gate unchanged) | none | J-4477 (hourly uptime/RSS/period sample log) | data_store_hygiene | Inconclusive: no boot reached 4.5 days, rebuilt method. Existing 120 live-hour gate cannot express "one uninterrupted 5-day boot", so I did not rewrite it; the job will show as due again and should be re-read only after J-4477 ships and a long boot exists. |

# Group E
# Actioned group E (2026-11-20)
| Job | Disposition | Decisions | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-2222 | CLOSED | none ruled (D-0622 already governs) | J-4471 (gated 44 final self rows) | guidance_learning | D-0328 defeater (i) fired; pole gate is the misfire source; re-read after 20+ same_lesson rows |
| J-2265 | CLOSED | none | none | covered by guidance_learning note | pass, instrument works as built |
| J-2269 | WAITING (released to open) | none | none | lane2_the_witness | inconclusive: 4 production metaphor verdicts; needs offline replay; baseline moved; D-0338 note stale |
| J-2319 | ASKED D-0890, job left open | D-0890 opened | none | lane2_the_witness | warmth clause borderline (34.6 pooled, 39.8 one block); no ruling |
| J-2453 | CLOSED | none | J-4478 | lane2_the_witness | F-2844 reopened as F-5221, localised to stage:downscale |

# Group F
# Actioned, group F (2026-11-20)

| Job | Disposition | Decisions | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-3680 | WAITING (left open) | none | J-4469 (stopword filter for leak counter) | journal_consolidation_pyramid | Part 1 inconclusive: 34 rows, one arm, leak counter is a coincidence floor. Part 2 shadow grader still unbuilt. |
| J-3953 | CLOSED (F-5219, inferred) | none | J-4467 (log shown deeds, observe-only) | journal_consolidation_pyramid | Question answered: mixed, count/time phrasing and spread-cap nouns remain. |
| J-4001 | ASKED D-0889 (job left open) | D-0889 opened | none | decoupled_judge_pattern | metaphor/coherent will not reach 40 rows by waiting; cuts 97% splits. |
| J-4006 | CLOSED (F-5220, verified) | none ruled; D-0776 already ruled by travis, defeater not tripped | none | emotion_rethink | Scaled pump differs sharply from live; nothing flipped; one-step counterfactual caveat. |
| J-3597 | WAITING (gate deferred to 168 live hours) | none | none | none: no docs plan named prompt_registry | Inconclusive 13 of 20 epochs; re-read at 20 uuid epochs after 11-14 restart. |

# Group G
# Actioned group G (2026-11-20)

| Job | Disposition | Decisions | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-2189 | WAITING (inconclusive) | none (D-0436 untouched) | J-4462 (build: log slot weight share in book rows) | none | Book n=15, no logged chance; re-gated to 60 book rows since boot. WEAKNESS_PRIOR stays 0.0; nonzero value needs founder ruling. |
| J-3938 | CLOSED | none (source was F-4581, not a decision) | none | measurement_to_action | Top share 54-63 percent < 95 percent. WAGER_CURIOSITY stays False. |
| J-3940 | WAITING | none | none | none | About 46 of 72 live hours; deferred 30 more live hours. Do not flip PROMOTION_LIVE; per-threshold refractory simulation owed. |
| J-3337 | ASKED D-0882 | D-0882 opened (continuous_stream) | none | none | 40 percent (53 lenient) vs 70 percent bar on 15 picks, single judge; Stage 1 question NOT spawned. Job left open. |
| J-2240 | WAITING | none | none | speech_thought_concurrency | 20 of 30 human rows; deferred 48 live hours. Founder may close as superseded by D-0759. |
| J-4077 | WAITING | none | none | none | 152 fires, 0 lookups, only ~3 of 14 days; deferred 260 live hours (about 1 Dec). Founder question on _FACTUAL_Q tightness not yet opened. |

# Group H
# Actioned group H (2026-11-20)

| Job | Disposition | Decisions | New jobs | Plan note | Reasoning |
|---|---|---|---|---|---|
| J-3385 | ASKED D-0887 (job left open) | opened D-0887 (thought_grounding) | none | thought_grounding | 0 nulls in 2,181 calls; D-0570 under-5 percent defeater tripped; symbol-only share unchanged. Founder picks leave/reword/retire. |
| J-3902 | CLOSED | none | none | ignition_pressure_and_time | Deferred share 0.5 percent (1 of 207), far under 10 percent; build not indicated; n=1 caveat. |
| J-3915 | WAITING | none | J-4466 | journal_consolidation_pyramid | Inconclusive: 22 of 34 unavailable, 12 judged, 0 flagged. Gate retargeted to 50 judged rows (verdict=True, 12/50). Follow-up on unavailability; founder to read the 3 tiebreak-overruled wisdoms. |
| J-3536 | CLOSED | none | none | none (no plan on job) | Parts 1 and 3 verified (22 percent discard, about 0 since 14 Nov; 0 of 297 lost a question); part 2 partial, leans raw; reopen only if guard active again. |
| J-4319 | ASKED D-0888 (job left open, NOTHING flipped) | opened D-0888 (capacity_to_commit) | none | capacity_to_commit | Preconditions pass but shadow predicts D-0815 defeater trips (6 percent fulfilled vs 20, 68 percent unclear). Founder told before flip. |
| J-4076 | CLOSED | none (nothing to rule) | J-4468, J-4470 | none | Wind question partly grounded then unused, elasticity abandoned, no lookup; 22 same-query deep-memory fetches spawn dedupe and settle-unsaid reads. |
