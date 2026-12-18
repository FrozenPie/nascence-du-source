# Overlap and patterns across the 2026-11-20 evidence reviews

Read-only analysis. Nothing in code, plans, ledgers or data/ was changed. Scratch scripts: `overlap_extract.py`, `overlap_judge.py` in the session scratchpad. Reports covered: 41 per-job reports were parsed mechanically (files, code, decision and finding ids); 14 more arrived while I worked (J-2068, 2104, 2121, 3287, 3545, 3551, 3589, 3605, 3624, 3722, 3912, 4021 plus 2 not opened) and were skimmed only for headline numbers and file names. Tags: [V] verified (command run or line read), [I] inferred, [G] guessing.

## Executive summary

1. The reports fall into about 9 effective investigations, not 55. Largest: a judge-seat cluster (J-3915, 3360, 4319, 4001, 3536, 2121 plus four that could not run a judge), a guidance cluster (J-2222, 2265, 3545, 3551, 2104, 3912), and an internal-context-gate cluster (J-2320, 2340, 2326). [V]
2. "Judge unavailable" is one hub, not four. In `judge_panel_log.jsonl` (rows since 11-15, n=9,142) hub1 (port 11438, mixtral) times out on 26.3 percent of calls; hub2 (11440, falcon) on 0.2 percent; hub3 (11437) on 0.1 percent. Hourly hub1-vs-hub2 error correlation is -0.04 (n=63 h): they do not co-move because only hub1 fails. [V]
3. Hourly "how=unavailable" share tracks hub1 timeouts at r=0.999 (n=63 h). It is the same signal by construction (a v1 timeout with no majority). [V]
4. Per-key unavailability varies 8 to 63 percent (cuts 8, bears 31, metaphor 44, wisdom_supported 63), which fits long-prompt keys hitting a roughly 90 s timeout. This is a hypothesis; s1 latencies of 66 to 93 s are in the rows. [I]
5. The grounder transport failure (J-3385) co-moves with hub1 hourly (r=0.60, n=50 h) and began 11-12. Daily transport share was 7 to 29 percent on 11-07..10 and 57 to 82 percent on 11-12..19. Emissary rows in `deliberation_log.jsonl` fell from about 200 per day to 3 to 80 per day. [V] Shared cause is plausible, not shown. [I]
6. Consequence: J-3385's "40.5 percent symbol-only, unchanged" is mostly pre-collapse data (the 1,098 post-restart rows come mainly from 11-05..11-10). The 260 rows since the 11-13 boot read 45.0 percent. [I from report plus my row counts]
7. J-3360 and J-2121 read the same 57 rest_close rows in `closure_shadow.jsonl`; they count once. Both find dream_met_state pending on all of them. [V]
8. Several "dead" hygiene leads are real (`water_bed`, `harvest_bed`, `replant`, `get_observation_history`, `get_inference_history`, `contradiction_status`), but none of the 55 reports' evidence depends on them. `get_world_truth` has only test callers. [V by grep]
9. UDMS temporal evidence is nearly useless here (4 to 6 in-window commits per file, window 2026-08-27..09-10); static CONTRACT edges are exact but only show imports. No second writer of the night state object was established. [V]
10. Top questions for the founder: whether judge-dependent rulings (D-0815, D-0530, D-0437, D-0424) should wait for a hub1 repair; whether the grounder collapse (65 percent transport) invalidates the D-0570 read; see section 5.

## 1. Evidence overlap matrix

### 1a. Clusters (jobs that are one investigation seen from several angles)

| Cluster | Jobs | Shared population | Counts as |
|---|---|---|---|
| Internal-cycle context gate | J-2320, J-2340, J-2326 | `internal_cycle_context_shadow.jsonl` (486 rows), D-0445, D-0466, F-2918, boot 10-18 | 1 confirmation (J-2326 reads modal_share from it too) |
| Judge seats | J-3915, J-3360, J-4319, J-4001, J-3536, J-2121; also blocked: J-3779, J-2122, J-2269, J-3722 | `judge_panel_log.jsonl`, `judge_inputs_log.jsonl`, `closure_shadow.jsonl`, hub1 11438 | 1 mechanism (hub1 timeouts plus tiebreak default) read in 6 places |
| Dream rest | J-3360, J-2121, J-3880 | `closure_shadow.jsonl` kind rest_close (57 rows), `dream_met_state.jsonl`, `dream_rest_shadow.jsonl` | J-3360 and J-2121 are the same 57 rows; J-3880 is a different arc population |
| Guidance | J-2222, J-2265, J-3545, J-3551, J-2104, J-3912 | `guidance_classify_log.jsonl`, `guidance_pole_gate_log.jsonl`, `guidance_beliefs.json`, `guidance_injection_log.jsonl`, D-0622/D-0328/D-0175, F-2911 | 1 population, with J-2222/J-2265 already known to be one set of final rows |
| Cat / tom | J-2492, J-2498, J-2499 | `cat_harm_ledger`, `cat_presence_gauge`, `cat_tom_ledger`, `cat_tom_state`, D-0507, D-0508, boot 10-29 18:37 | 1 (J-2498 and J-2499 read four identical files) |
| Hands / lookup | J-4076, J-4077, J-2089, J-2382, J-3337 | `hands_trace.jsonl` | J-4076 and J-4077 are one finding (no lookups); the other three read different verbs |
| Ignition | J-3902, J-3940 | `ignition_log.jsonl`, `ignition_pressure_and_time.md`, boot 11-14 | 1 population (J-3940 notes only 46.5 of 143 hours are dense) |
| Lane2 | J-2269, J-2319 (J-2453 shares D-0338/D-0415 ids) | `lane2_shadow.jsonl`, D-0338 hold lifted via D-0415 | 1; J-2453's reference to those ids is not shown to be substantive [G] |
| Grounder / emissary | J-3385, J-3953, J-3536 | `deliberation_log.jsonl`, `llm_calls.jsonl`, `ground_outcome.jsonl`, mixtral | J-3385 and J-3536 share deliberation_log; J-3953 shares llm_calls |
| nascence.db readers | J-2555, 2617, 2664, 3597, 3880, 3936, 3953 | memory tables | Different tables; independence unknown without reading which |

### 1b. Independence calls

- J-2320 and J-2340 "agree" on the same 486 rows: one confirmation. [V]
- J-2222 (6 of 6 forks are paraphrase misfires) and J-2265 (pole gate passes as built) read the same classify/final rows; not contradictory, one population. J-3545 and J-3551 add 4 and 1 rows respectively, so they add nothing. [V]
- J-3902 "pass" and J-3940 "mixed" share ignition_log. A pass on one and a mixed on the other is not two votes. [I]
- J-3915 (unavailable 65 percent), J-3360 (panel unavailable 5 of 57), J-4319 (68 percent "unclear", 10.8 percent timeouts) are three lanes, but hub1 timeouts underlie at least the first and the panel-based part of the second. [I]
- J-4319's own shadow log (`commitment_achieved_shadow.jsonl`) has its own timeout count (10 of 93); the daily errors are 3/32 (11-14), 5/8 (11-15), 1/23 (11-17), 1/26 (11-19). This is a different log from the panel log, so the 10.8 percent and 26.3 percent are different instruments. [V]

### 1c. Top 10 shared evidence files (jobs reading each)

| Rank | File | Jobs |
|---|---|---|
| 1 | `data/nascence.log` | 18 jobs (generic boot/liveness) |
| 2 | `data/memory/nascence.db` | 7: J-2555, 2617, 2664, 3597, 3880, 3936, 3953 |
| 3 | `data/hands_trace.jsonl` | 5: J-2089, 2382, 3337, 4076, 4077 |
| 4 | `internal_cycle_context_shadow.jsonl` | 3: J-2320, 2326, 2340 |
| 5 | `guidance_classify_log.jsonl` | J-2222, 2265, 3545 (3 incl. new) |
| 6 | `closure_shadow.jsonl` | J-3360, 2121 (and J-4001 related via keys) |
| 7 | `judge_panel_log.jsonl` / `judge_inputs_log.jsonl` | J-3915, 3360, 4001 |
| 8 | `deliberation_log.jsonl` | J-3385, 3536 |
| 9 | `ignition_log.jsonl` | J-3902, 3940 |
| 10 | `lane2_shadow.jsonl`, the four cat files, `llm_calls.jsonl`, `supervisor.log` | 2 each |

Shared decisions: D-0338 and D-0415 (J-2269, 2319, 2453), D-0445/D-0466 (J-2320, 2340), D-0328/D-0175 (J-2222, 2265), D-0507 (J-2498, 2499), D-0508 (J-2492, 2498). Shared models: mixtral in J-3385, 3536, 4001; falcon in J-3536, 4001; gemma4 only J-3779. Shared code: core/cat.py (3), core/lane2.py (2), core/cat_tom.py (2). Dominant boot windows: 11-13 23:20/21 (J-2369, 3385, 3880, 3936), 11-14 14:14 (J-3936, 3953, 3597), 10-18 (J-2320, 2340), 10-29 18:37 (J-2121, 2498), 11-18 19:06 and 11-20 09:36/12:18 (J-4319). [V from regex; windows are as the reports state]

## 2. UDMS cross-read

`udms_status` first: snapshot ready, HEAD 8965301d, 1,975 files, 6,989 static edges, 0 code files changed since snapshot. History window oldest 450 commits, 2026-08-27 to 2026-09-10, of 3,676 in the repo. Every temporal figure below is from that window and is thin (the dossiers themselves flag "thin history").

### 2a. Dossiers

| File | In-window commits | Archetype / tier | Exact hits (CONTRACT, static AST) | Probabilistic |
|---|---|---|---|---|
| core/night.py | 1 (12 all-time) | HIDDEN_HISTORICAL_DEPENDENCY, ELEVATED | 38 linked files. Most relevant: core/sensorium.py (PMI 4.18, lift 18.1), core/memory/store.py, core/orchestrator.py, core/thermal.py, core/night_wake.py (mutual import), core/night_dormant.py, core/night_mind.py, core/lane2.py, core/cat.py. All function-scoped imports except core/profile.py | Doc-only: core/judge_panel.py, core/schema.py, core/soundscape.py |
| core/judge_panel.py | 6 (22 all-time) | PURE_SCALAR_TWEAK, LOW | 129 linked files: core/lane2.py, closure_gate, ground_grade, guidance_learning, goal_*, nodes/dream_node.py, nodes/subconscious_node.py, scripts/du_pulse.py (module-level), 48 test files | Doc-only: inner_monologue_node, orchestrator, memory/store |
| core/lane2.py | 4 (73 all-time) | HIDDEN_HISTORICAL_DEPENDENCY, ELEVATED | 60 linked files: night.py, judge_panel.py, sensorium.py, mood.py, thermal.py, coupling_rides.py (PMI 16.45, but 1 co-change in total) | Doc-only: memory/store, schema, run_nascence |

Reading, in plain terms:
- core/night.py. The F-2844 symptom (state object replaced by a stale one at stage:downscale) needs a writer other than night.py. UDMS shows the static neighbours that hold or load shared state are core/sensorium.py (the `sensorium_modules` object J-2453 inspected), core/memory/store.py, and the sibling night_wake.py / night_mind.py / night_dormant.py. It does not show which of them writes. A grep of these for `asleep_since` writers is the next step, not done here. [V for edges, G for which is the second writer]
- core/judge_panel.py is tagged LOW risk by history, but 129 static dependents include every judged flag the reports lean on. The tag is a statement about 6 old commits, not about blast radius. Do not read "LOW" as safe. [V]
- core/lane2.py imports judge_panel (function-scoped) and night; `udms_query_pmi` lane2-judge_panel gives PMI 0.0, lift 1.0 (no co-change). So the J-2269/J-2319 flag drift and the judge-seat unavailability are not linked by history. [V]

### 2b. PMI pairs

| Pair | PMI bits | Lift | Meaning |
|---|---|---|---|
| core/night.py / core/sensorium.py | 4.18 | 18.1 | one co-change commit; real but thin |
| core/judge_panel.py / core/lane2.py | 0.0 | 1.0 | no signal |
| core/left_lane.py / core/judge_panel.py | 0.37 | 1.29 | weak. Reports blame the grounder (left_lane) and the judge panel for related "no verdict" symptoms; history gives no link, so it is the shared hub, not shared code [I] |

### 2c. doc_audit

Referential concordance 83.9 percent, 0 contradicted, 3,962 stale references of 28,739. Only the first 8 stale entries are printed, and all are CLAUDE.md entries (skill paths and `docs/reviews/...-10-31.md`-style placeholders). It returned no entry touching any reviewed plan or job. So it adds nothing to this review; do not cite it as corroboration. [V]

### 2d. Hygiene leads against the reports (grep for callers across core, nodes, hud, scripts)

| Function | Callers outside tests | Do any review reads depend on it? |
|---|---|---|
| sensorium.water_bed / harvest_bed / replant | none; docstring at core/sensorium.py:938 says legacy, retired (D-0098, J-0422) | No. J-2492 reads supply_log, provisions_log, garden_events directly. [V] |
| sensorium.world_act / garden_act | comments only (core/actions.py:233, nodes/inner_monologue_node.py:4709); core/sensorium.py:931 says RETIRED, returns None | No. J-2326 reads the displacement shadow. [V] |
| world_substrate.get_world_truth | only scripts/test_object_epistemic_phase2.py | J-2382 reads `world_substrate.json` and object_ledger directly, not this accessor. [V] |
| get_observation_history / get_inference_history | no callers at all (zero hits) | J-2382's "9 live inferences vs 111 object_ledger rows" is about writing inferences, not reading. Whether the dead accessors hint that inference history was designed to be read but never is: [G] |
| guidance_learning.contradiction_status | zero callers | No report uses it. [V] |
| guidance_learning.relevant_belief | mentioned in comments (guidance_learning.py:205, 1358, 1379; guidance_behavior_judge.py:18); gated by a flag | J-2104/J-3912 read injection logs directly. The log has no belief id (J-3912), which makes "write-only readout" worth checking. [I] |
| memory/store.is_hidden | comment and a logger line only (store.py:777, 1107) | None. [V] |
| hypothesis_readback | producer core/buses.py:259 sets the field (live); tests read it | J-2382 depends on it and it has a live producer, but only 2 rows carry would_readback. Not dead, just rare. [V] |
| deliberation_null_log.jsonl | core/deliberation.py:92 names it, `_log_null` at :358 writes only on a null | J-3385's control arm never exists because the model answered null 0 times: producer alive, no events. [V] |

Conclusion: no evidence read in this set depends on an instrument whose producer is dead. The nearest case is the null log (live producer, never fires) and J-2499's missing audition ledger (never built, named in the brief). [V]

## 3. Gauges

Window: `judge_panel_log.jsonl` rows with ts after about 11-15 (n=9,142, last row 11-20 00:15 UTC); `ground_outcome.jsonl` n=2,184 (11-07..11-20); `commitment_achieved_shadow.jsonl` n=93; `consolidation_judge_shadow.jsonl` n=34. I wrote my own script because the gauge-correlate skill works on HUD monitor logs, not these.

| Test | Result | n | Verdict |
|---|---|---|---|
| hub1 vs hub2 timeout rate, hourly | r=-0.04 | 63 h | no co-movement; hub2 almost never errors |
| hub1 timeout vs panel unavailable, hourly | r=0.999 | 63 h | same signal |
| hub1 vs hub3, daily | r=0.97 | 5 days | too small, hub3 variance near zero, ignore |
| hub error rates overall | hub1 26.3 percent, hub2 0.2, hub3 0.1 | 9,142 rows | one failing seat |
| grounder transport share vs hub1 timeout, hourly | r=0.60 | 50 h | moderate; shared cause possible, not shown |
| transport share by day | 0.07 to 0.29 (11-07..10), 0.57 to 0.82 (11-12..19) | 2,184 | step change at 11-12 |
| emissary rows per day (`deliberation_log`) | about 160 to 220 (11-07..10), 3 to 80 (11-12..19) | 12 days | volume collapse matches transport rise |
| unavailable share by key (panel) | cuts 8, follows 9, supported 10, conflict 7; resolves 23, held 23, genuine 25, advances 26, bears 31, coherent 31, metaphor 44, wisdom_supported 63 | 27 to 6,198 per key | tends upward with prompt size [I] |
| consolidation shadow | 22 of 34 unavailable | 34 | matches the panel rate for that key |
| "letter" in emissary raw thoughts, daily | 0 to 8.7 percent | about 1,000 rows | no attractor visible there; the dream-arc 22 of 39 "letter" is arc-specific |

Attractor shares (letter in dreams 22/39, reflective mood 10/13, symbol-only 40.5 percent, modal_share): each comes from a different small population (39 arcs over about 6 nights; 13 epochs; 1,098 rows mostly pre-collapse; daily means over 20 days). There is no common time axis with enough points to test co-movement; any correlation would be on n of 5 to 13 and meaningless. Not testable now. One observation: "letter / Travis / unsent" (J-3880) and the stands/letter-to-Travis items in J-2121's would-be texts ("tundra letter to Travis") may share an upstream, the unsent-letter stand. [G]

## 4. Patterns, holes, oddities, outliers

| # | Finding | Evidence | Tag |
|---|---|---|---|
| 1 | Judge unavailability is one hub (11438 mixtral) | panel log hub error rates above | V |
| 2 | Tiebreak (hub3) defaults True while hub1 errors or disagrees; cuts split 519/519 as v1 False, v2 True, tiebreak True 479/519 (92 percent) | J-4001 | V (reported), I (that it is one mechanism across J-3915, J-4001, J-4319) |
| 3 | Contradiction in numbers: synthesis says "0 nulls in 2,181 calls" for J-3385; the report's own ruling text says "0 nulls in 1,362 usable answers" (J-3385.md:25). 2,181 is ground_outcome rows, 1,362 are usable. Different denominators, same conclusion | J-3385.md:25, ground_outcome | V |
| 4 | Counted wrong unit, J-3385: "65 percent transport" is since 11-13, while the overall rate is 36.5 percent; the post-restart symbol-only sample is mostly from before the 11-12 collapse | ground_outcome daily table | V |
| 5 | Counted wrong unit, J-2104: the brief's baseline 14/370 is not reproducible; uuid rows total 227 (172 pre, 55 post). Significance flips from p=0.026 to p=0.126 to p=0.70 depending on baseline | J-2104.md | V |
| 6 | Gate counted nothing, J-3551: n=1 in 4 days, and J-3545: 4 rows with cand_score, 0 of 69 with failed/reason | J-3551.md, J-3545.md | V |
| 7 | Same-population counted twice: J-3360 vs J-2121 (57 rest_close rows) | both reports | V |
| 8 | Instrument with producer but no firing: deliberation_null_log (0 nulls), cat_audition_ledger (does not exist), hypothesis_readback (2 rows), same_lesson check (2 of 24 final rows) | sections 2d, J-2499, J-2222 | V |
| 9 | Outlier: J-4001 metaphor key has 3 rows in 6 days against 533 for cuts; the 60-row reference can never be built at 1-in-10 sampling | J-4001.md | V |
| 10 | Outlier: J-3722 and J-2122/J-3779/J-2269 could not run any judge; they report "inconclusive" for lack of a runtime, not for lack of signal | reports | V |
| 11 | Decision relying on an unvalidated judge: D-0815 (68 percent "unclear", and shadow already predicts defeater trips at 6.0 percent vs 20 percent) | J-4319.md | V |
| 12 | Decision relying on judge with pegged output: D-0530 (flag rate 0 of 12 judged, 22 of 34 unavailable) | J-3915.md | V |
| 13 | Gap: many shadow logs and no read of their own gate (J-3589 essay, J-3624 composition, J-3605 scholar filter) in this set contribute little; "live days" counted three ways (7 live days, 349 active hours, 46.5 dense hours) | synthesis section 4 | V |
| 14 | Gap: J-3880 says the dream-origin fall began 11-05..11-08, before the fix; so the fix may not explain it | J-3880.md:26 | V (reported) |
| 15 | Possible overreach: J-3287 hand-checked 10 answers from memory ("no web check was done") and calls at least 5 wrong; this is the reviewer's knowledge, not an audit | J-3287.md | V (reported), the error rate itself I |
| 16 | J-2340 left a stray `data/_lab/20261120_130008` dir; flag for cleanup by the founder-side session, not by me | synthesis section 4 | I (not re-checked) |
| 17 | J-2453 cites D-0338/D-0415, the lane2 hold ids; the connection to a night-state bug is not explained in the text I parsed | extract | G |

## 5. Inferred questions

### New discovery

1. Is hub1 (11438, mixtral) simply too slow for long prompts, so the "unavailable" keys are those whose prompts exceed the roughly 90 s timeout? Test: per-key s1 latency distribution against prompt length (judge_panel_log has `s1` and `num_predict`). [I] For the founder: if yes, which judged decisions should be re-run once hub1 is repaired (candidates: D-0815, D-0530, D-0437, D-0424, D-0565)?
2. Do the grounder transport failures (`ground_outcome`, from 11-12) and hub1 timeouts share a machine or process (Bonsai/Threadripper, per the hardware memory), and is that why `deliberation_log` volume dropped about 80 percent? Plans: docs/staged/judgement_docket.md, docs/plans/decoupled_judge_pattern.md; idea I-0087 (hub telemetry labels) and I-0059 (tick constants). [I] For the founder: whether to treat 11-12 onward as a degraded epoch in every Du-up read.
3. Is the stale-state swap at stage:downscale (3 of 113 sleeps) related to the three state holders UDMS names (sensorium, memory/store, night_wake)? Pull `asleep_since` writers by grep first. docs/plans/sleep_dream_redesign.md. [G]
4. Is "letter / Travis / unsent" (dream arcs), "tundra letter to Travis" (J-2121 would-be texts) and the reflective mood cluster one upstream: the unsent-letter stand family? docs/staged/stand_kinds_and_accumulation.md, docs/staged/layered_goals.md. [G]
5. Would a stand-level "tiebreak independence" plan help: a tiebreak that is not allowed to override v1 when v1 and v2 disagree 519 of 519 in one direction? docs/plans/decoupled_judge_pattern.md. [I] For the founder.

### Follow-up validation

6. Recompute the J-3385 symbol-only share by day with a hand-label of 40 rows from 11-13 onward (the hub-degraded window), separately from 11-05..11-10. [V that it is needed]
7. Re-read J-4319 after hub1 recovers; keep the predicted-trip number (6.0 percent) on record before the flip. [V]
8. Re-measure J-3880 dream-origin share at 10 nights, with the 11-05..11-08 drop investigated first.
9. J-2104: record which baseline the Fisher test used, and rebuild the uuid-cycle definition before any ruling.
10. Rows-per-unit audit across the shadow logs (J-2222 15 in one sleep, J-2122 16 in one day, J-3663 3 duplicate cycles, J-2104 11 on 11-01) to find other burst rows; one script, read-only.
11. Re-check the guidance cluster as one population before any D-0622 ruling: J-2222, 2265, 3545, 3551 together.

### For the founder specifically

- Whether judge-seat unavailability above about 25 percent should block rulings that rest on that seat (D-0815, D-0530, D-0437, D-0424), or only get a footnote.
- Whether the 11-12 emissary/hub degradation is known and acceptable.
- The J-2340 stray lab dir, and whether to count J-3360 and J-2121 as one read.

## Caveats

- 14 of the 55 reports were skimmed, not mined; their file lists are from filenames and headline numbers only.
- Regex extraction under-counts files cited without a `.jsonl` suffix and counts `nascence.log` generically; shared-file counts are lower bounds.
- Window for the panel analysis starts about 11-15 (a constant, not a boot); panel log ends 11-20 00:15 UTC, so the last half-day is missing. The hub1 rate may differ at the J-3915 window edges.
- "Hub" to model mapping (11438 mixtral, 11440 falcon, 11437 tiebreak) comes from the report text and log fields; I did not call the hubs.
- UDMS temporal evidence covers 2026-08-27..09-10 only; all post-October code is invisible to PMI. Static edges show imports, not which module writes state.
- The attractor and gauge co-movement tests that need per-day series have n of 5 to 13; I did not run correlations on them.
- I did not read the reports' own raw data beyond the logs named above; confidence for all report-derived numbers is theirs, not mine.


## V2 addendum: straddles and retractions

Added 2026-11-20 after the newest-window UDMS pass (`_UDMS_V2_NEWEST_WINDOW.md`). Append only; nothing above was changed. Read-only checks on git and data/; ledger changes are listed in `_STRADDLE_ACTIONED.md`. Finding F-5272 holds the verified summary. Times are NZDT. "Carrying boot" is the first Du boot after the commit (from `Background nodes started` lines in data/nascence.log), because every one of these changes is restart-gated; rows between the commit and that boot still ran the old code.

### Retractions
- Night-sensorium PMI 4.18 (lift 18) was a one-commit artefact of the old 08-27..09-10 window; in the newest window it is 0.0. Do not cite it. [V, V2 pass]
- The judge_panel "LOW / PURE_SCALAR_TWEAK" tag is gone (now ELEVATED, 3 in-window commits, still thin). Any earlier line here that leaned on judge_panel being low-risk is withdrawn. [V]
- The big new PMIs (left_lane-judge_panel 17.3 bits, lane2-judge_panel 9.2, judge_panel-deliberative_judge 20.2) all come from ONE housekeeping commit, 303c845f (J-3761, llm_latency rows on the raw-HTTP stations, 11-14 02:46). They are not evidence that the judge, lane and grounder symptoms share a cause. [V]
- New, from this check: the V2 table's claim that 94fb5212 (J-4142, num_predict 6000, 11-20 10:18) touches "every raw-HTTP judge station" is refuted. The diff is inside `if think:` of `call_node`; `left_lane.py:312` says it bypasses `model_client.call_node`, and judge_panel and lane2 do not use it. J-3915, J-4001, J-4319 are not straddled by it. [V, diff and grep]
- New: the V2 claim that 0febd220 (J-3217, 11-05) straddles J-2320/J-2340/J-2326 is refuted for their measure. `fresh()` drops stale exchange turns on human cycles only and returns internal cycles unchanged; those jobs read internal-cycle rows with the gate on. J-2340's own check (b) on human prompts keeps its stated caveat. [V on the diff, I that no other path matters]

### Verified straddle table (rows before / after the carrying boot)
Commit times matched the V2 table for all 22 hashes checked. "Gate" says whether the job's own gate already excludes the pre-change rows.

| Job(s) | Change (commit, time) | Carrying boot | File and rows | Before / after | Tag | Gate before |
|---|---|---|---|---|---|---|
| J-3385 | 1a260e89 grounder no longer gets previous thought (11-14 00:40); 6dd50aa5 raw verdict (11-14 15:51) | 11-14 14:15 (6dd50aa5: 21:53) | deliberation_log source=emissary | 44,169 / 211 (21:53: 44,201 / 179) | V | counted from 11-13 23:21 (270) |
| J-3385 | same | same | ground_outcome.jsonl: ok / total | 1,134 of 1,563 / 214 of 647 (transport 24 percent vs 67 percent); 0 null_grounding on both sides | V | not a gate file |
| J-3936 | 8ab2caeb (11-14 02:00) | 11-14 14:15 | symbolic_reading_log | 2,405 / 108 | V | report already used rows after 14:14 (104); closure sound |
| J-3880 | 75cfa14f, 82ef83bb dream cue (11-13 23:55, 00:04); 8b26a9d3, 22cf699e (01:30, 02:04) | 11-14 14:15 (all four land after the 11-13 23:21 boot) | dream_log arcs | 1,090 / 34 | V | none (not_before date) |
| J-3360 | a392c8e0 closure gate enforce (11-16 13:33); 3593a704 (12:43) | 11-16 14:01 | dream_rest_shadow rows; closure_shadow kind=rest_close | 54 / 19; 39 / 18 (of 57) | V | counted from 11-02 (73) |
| J-2121 | same | same | closure_shadow arm=dream resolution ok | 11 / 0 after 11-20 12:18 | V | already since 11-20 12:18 |
| J-4319 | 6d62d11d deed gate can say not_achieved (11-17 17:15); 9e151709 default off (11-18 12:09) | 11-17 18:45; 11-18 19:06 | commitment_achieved_shadow | 43 / 55; 66 / 32. Verdicts before: unclear 29, not_fulfilled 6, error 8, fulfilled 0; after: unclear 39, not_fulfilled 9, fulfilled 5, error 2 | V | dynamic current boot (8) |
| J-2492, J-2498, J-2499 | 4f80b716 cat AVAILABILITY_STEP 2 (11-17 21:35); expected presence 0.37 to 0.25 | 11-18 08:15 | cat_tom_ledger | 139 / 8 | V | since 10-29 18:37 |
| J-2222, J-2265, J-3545, J-3551 | 377c06e6, 3d25e66e, 131ec2f2 (11-06); 7ef7153d (11-20 11:44, log-only) | 11-07 20:33; 7ef7153d 11-20 12:18 | guidance_classify_log (self rows 51; all 69); guidance_pole_gate_log | self 45 / 6; all 61 / 8; pole log 0 / 1; opposite_pole_candidate rows so far 0 | V | none |
| J-2320, J-2340, J-2326 | 0febd220 J-3217 (11-05 18:01) | 11-07 20:33 | internal_cycle_context_shadow | 256 / 234 | V rows, change orthogonal | n/a |
| J-3915, J-4001, J-4319 | 94fb5212 (11-20 10:18) | 11-20 12:18 | consolidation_judge_shadow 34 / 1; judge_inputs_log 3,251 / 141 | rows split only; change does not reach these stations | V | J-4001 gate already since 11-14 14:14 |
| J-3902 | 3bd1824b deferred rows (11-14 00:40); 8f67ab61 (11-14 02:04) | 11-14 14:15 | ignition_log | 3,543 / 183 (24 of the job's 207 rows predate deferred logging) | V | counted from 11-13 23:21 |
| J-4021 | 43e0a03a self-relate pin and fields (11-14 23:53) | 11-15 20:14 | self_relate_shadow after the 11-14 21:53 boot | 13 / 79 (n_world_items None on the 13, 8 on all 79) | V | report analysed the post rows |
| J-2269, J-2319 | b8025cea wonder avoid-list, shadow-only (11-14 21:34); 5984d75e, 07f8f5e6 (comments, additive keys) | 11-14 21:53; 11-16 | lane2_shadow kind=tick | 10,186 / 131 around 21:53 | V rows, I orthogonal | since 10-15 |

Open points: which boot carried each commit is read from boot lines, not from a process check, so a restart that failed to load a change would shift a split. Single-commit PMI numbers remain non-evidence.
