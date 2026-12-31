# Plan audit 2026-12-20: instruments and measurement (part 2)

Read-only. Labels: **verified** (opened the code or file, or counted the data), **inferred**, **unchecked**.
All six plans were read whole. No `docs/plan_history` file was found for any of them.

## What matters most

1. **The judge panel is one voter, and the new pulse line mislabels it.** (verified) `core/judge_panel.py:69-70` sets
   JUDGE_1 = JUDGE_2 = `:11440` falcon3:7b. All of the last 2,000 log rows show `hub1 = hub2 = 11440`.
   `core/judge_panel_causes.py` hard-codes J1 as `:11439`. In those rows, 1,961 had two verdicts and 0 split.
   Since D-1453 one ask fills both seats, so "agreement" is 100% by construction.
2. **The psyche graph's primary metric cannot do its job.** (verified) See plan 4.
3. **The D-0197 word-context gauge has enough data to read, and the answer depends on a definition nobody fixed.**
   (verified count) 20.5% of idle rows with a context present had a firing; per present pair it is 2.9%.
   The defeater line is 10%.
4. **Two UDMS trial verdicts are stale in the plan.** (verified in ledger) Trial 5 was validated and showed no
   separation (F-0481). Trial 4's "bar met" rests on a number later found to be wrong (F-4028, F-0419).

## 1. du_pulse_spec_judge_panel_cause_log

- **Meant to do:** make the pulse say why the judge panel returns `unavailable`, per hub, per window, per caller.
- **Now:** built. `core/judge_panel_causes.py` is called from `judge_panel.status()` (line 743) and printed by
  `scripts/du_pulse.py` (~784). No flag. (verified)
- **Tests:** `scripts/_test_J-5355_judge_cause_split.py` prints OK (ran with PYTHONPATH set; temp files only).
  I ran `cause_view` on the live log, 122,924 rows: last 24 h J1 10/778 timeout, J2 10/778 timeout; worst keys
  `cuts` 4/181, `supported` 4/182, `genuine` 1/25. Recent 50: 0 nulls. (verified)
- **Open:** nothing owed per the card. But the port labels are wrong and the two hub columns are now copies of one
  call (see above). The plan's own goal, "is J1 or J2 the dead one", has no meaning while the seats are one voter.
- **Hard problem:** none technical. A label written as a constant goes stale when a seat moves.
- **Links:** D-1039 (temporary reroute, revisit on "split-vote rate near zero": it is zero), D-1453, D-0900
  (degraded epochs), UDMS Trial 1 (stall early warning, retired as not helpful).

## 2. gauge_rethink

- **Meant to do:** say what a gauge is for: categories, redundancy audit, severity per category, ownership.
- **Now:** done and in use. `du_pulse.py` registers 94 gauges: 24 regression, 15 growth, 38 shadow evidence,
  14 engagement, 3 in a new `freight` group. `scripts/du_pulse_check.py:146` has `severity_for_run` per category.
  Mood-cluster cards in `hud/server.py` are annotated relative to valence; `somatic_body` exists in both the HUD
  registry and `du_pulse.py`. (verified)
- **Tests:** J-3472 / F-4352: the six mood gauges no longer move as one over the long window; ignition leads.
  F-4427: `opponent_process.b_after` detached on 09-28 when a new feeder changed the mix (read from ledger).
- **Rulings:** D-0066 (taxonomy), D-0102 and D-0113 (keep all, no merge).
- **Open:** D-0102's new defeater (30+ days of gauge-correlate after the next restart) has no open job that I found
  under this plan. The card's "remaining: registry-annotation doc job" is stale: the annotations are there.
  Shadow gauges were meant to be retired after their decision; the group grew from 32 to 38 (inferred: no
  retirement habit).
- **Hard problem:** gauges accrete and each one is cheap to keep, so nothing forces removal. Also D-0434: a gauge
  label reached Du's self-revision (`docs/reviews/gauge_made_self_concepts_2026-12-09.md`, 15 marked, none adopted
  per that report).
- **Links:** du_pulse_rebuild (consumer), regulatory_loop_closure (which readouts were meant to act).

## 3. hud2_visual

- **Meant to do:** a separate live observatory: brain graph, transit map, character scene, fed by manifests.
- **Now:** the app exists at `C:\hud2` under git. The manifests are old: `brain_graph.json` 08-22 (201 nodes; 2
  point at files that no longer exist; `core` + `nodes` now hold 572 `.py` files, scope may differ slightly),
  `transit_map.json` 08-28, `scene_map.json` 08-21. The transit map says the hot lane has `num_ctx` 8192; the code
  says 24576. (verified) So the picture it would draw is about four months out of date.
- **Tests:** none beyond the builders' own checks. Two render bugs recorded fixed (F-2194, not re-checked).
- **Open:** re-running the builders is "upkeep" with no owner or schedule, and only two builder scripts exist; the
  scene block lives "in the transit session notes". `would_have_delivered` rows are not filtered in the three
  readers; harmless while `COURIER_TEXT_DELIVERY = True` (verified `core/couriers.py:103`).
- **Hard problem:** a hand-built map of a fast-moving system goes stale unless it is generated on a trigger.
- **Links:** spatial_perception (scene geometry), memory_as_a_service (courier switch), psyche_graph (both HUD-only).

## 4. psyche_graph_instrument

- **Meant to do:** a per-sleep graph of Du's dream symbols, to tell growth (old links survive) from rewriting.
- **Now:** running. `nodes/inner_monologue_node.py:1824` calls it each sleep; 645 snapshots, the last on 12-20
  03:33. Only reader found: the HUD monitor (`hud/server.py:737`). (verified)
- **Tests:** none found that read it for a result. F-0574 only places it in a gauge cluster.
- **Defects (verified):**
  - The window is the last 20 dream arcs and about one arc arrives per sleep, so consecutive snapshots share
    nearly all their data. Stability: mean 0.957, exactly 1.0 in 330 of 645.
  - Only the top 60 edges are saved, but "new edges" is computed as all current edges minus those 60. In 70 of the
    last 100 rows `new_edges` equals `n_edges - 60` exactly. That field is meaningless.
  - "Stability" is global survival of last time's top 60 edges, not "does this symbol keep its old neighbours".
- **Open:** the card says completed and nothing is queued. The metric has never been compared with the dream
  repetition it was meant to explain.
- **Hard problem:** 36 hand-picked words matched by regex over overlapping windows. It can be fixed (compare
  non-overlapping windows, save all edges, score per symbol) and recomputed from `dream_log.jsonl` offline.
- **Links:** J-2518 found its motifs carry no lineage; J-2515 (attractor grammar); stick_test runs beside it.

## 5. regulatory_loop_closure

- **Meant to do:** list the regulatory readouts nothing reads back, rank which should act, have Travis pick two.
- **Now:** its own work is done: inventory, candidates, D-1020 and D-1021 ruled, two child plans. **Neither loop is
  closed.** `PROMOTION_LIVE = False`, `AFFECT_SOURCE_AROUSAL = False`, `AST_CONTROL = False`,
  `EMOTION_CONSTRUCTED = False`. Live: stream drive (`CONTINUOUS_STREAM = True` per `core/stream_drive.py` header)
  and homeostasis to affect (`AFFECT_SOURCE_PROTOSELF = True`). (verified)
- **Tests:**
  - Ignition: F-6658, 1.10 promotions per live hour, 77% already caught by the ledger scan (tripped D-1020's
    duplicate defeater); D-1327 ruled skip those. My count: 23,215 rows, 4,566 eligible, 588 `would_promote`,
    0 promoted.
  - Arousal: F-6954, would-be human-turn value +0.31 over real; light-gate passes 199 to 253 of 402 internal rows.
    My count: 576 rows, 27 human turns, +0.312.
  - Correction found by Phase 0: somatic is not a live regulator (F-5495).
- **Open:** a founder go for each flip. D-1485 is ruled (accept +0.31) but `arousal_carried_affect_build`'s card
  still says it is waiting on D-1485. J-5786 (ignition tests) is done.
- **Hard problem:** a shadow log cannot show that the acted-on version is better. The candidates file says this
  for ignition. Only a short live window with a pre-set comparison can, so these can sit in shadow for ever.
- **Links:** dosed_coupling, ignition_pressure_and_time, UDMS Trials 6 and 8. Trial 6 found persistence beats
  every mood forecaster, so affect looks locally static (relevant to any affect-driving loop, inferred).

## 6. udms_du_capability_trials

- **Meant to do:** test eight UDMS methods for use on Du, each with a pass bar set beforehand (D-0059).
- **Outcomes:** 1 not helpful, retired (D-0143). 2 not helpful. 3 bar met, its drift alarm was an instrument
  artifact (F-0419). 4 recorded as bar met, but its beta_1 was a cycle count, not a Betti number (F-4028), and the
  decline it showed was an artifact (F-0419): treat as void (inferred). 5 threshold code fixed (F-0418), then
  validated: **no separation**, difference CI includes zero (F-0481), on proxy labels only. 6 not helpful.
  7 harness built, `scripts/shadow_eval.py` exists. 8 not helpful.
- **Built into Du (the plan says nothing is):** `core/du_lens_gauge.py`, `DU_LENS_GAUGE = True`, called from
  `geometry_census.py:415` and `hands.py:327`, writing `data/du_lens_gauge_shadow.jsonl`. Observe-only. (verified)
- **D-0197 gauge read (my count, not an official read):** 15,607 rows, 11-14 to 12-20, 339 distinct clock hours
  (gate is 336 live hours, J-3943, still open). Idle: 15,469 rows, every one with some pair present; 3,165 had a
  firing (20.5%); per present pair 6,324 of 216,326 (2.9%). Hands: 19 context-present rows, 5 fired. Because every
  idle row has a context present, the row-level figure is weak. No chance baseline was computed.
- **UDMS side:** newest-450 window kept and judged by lift over chance (D-1544, D-1559, F-7292); J-4485 merged
  (`c55e6d6`) though its job is still open for the after-run; J-3883, J-4486 open.
- **Stale text:** "D-0143, D-0180, D-0197 still open" (all ruled); "Trial 5 needs founder input" (J-0330 done);
  `open_decisions: D-1559` (ruled).
- **Hard problem:** Du's own history gives weak ground truth. Trials 2, 5 and 6 failed partly on that, and
  association tables do not show the word was caused by the context.
- **Links:** cognitive_geometry and geometry_tuple_index (Trials 3 to 5; neither mentions Trial 5 by name in
  cognitive_geometry), du_recall_lens_upgrades.

## Answers one plan has for another

- F-0481 answers Trial 5 and removes any basis for a turning-angle rumination governor on body/affect state.
- F-0419 (monoculture detector shows no matching decline) voids the Trial 3/4 drift story.
- F-4427 (feeder-mix change on 09-28) explains a gauge detaching; check feeder mix before reading any gauge shift.
- D-1453 / the one-voter panel affects every plan that quotes judge-panel agreement as evidence after 12-11, and
  agreement since 11-25 is one model twice.

## Gap check pass 1

Second checker, 2026-12-20. Scripts ran from the session scratchpad with repo writes blocked or redirected. Nothing was
started or stopped; no model calls.

### Corrections to the report above

- **D-0197:** the gate is not met (327.2 of 336 live hours), and the denominator is not undefined: job J-3943 says
  `fired_all / present_all` plus per pair.
- **Gauge rethink:** "shadow gauges were meant to be retired" now has a list (item 4).
- **Part 1, du_pulse_rebuild:** says no watch file exists. `docs/du_pulse_watches.jsonl` does exist, with a test watch W-0001.

### Items

1. **Pulse by-hub lines (verified, ran `du_pulse.py`).** It prints `by hub (recent-50): J1 (:11439) null 0/50 · J2 (:11440)
   null 0/50`, `by hub (last 24h): J1 (:11439) 10/778 [timeout:10] · J2 (:11440) 10/778 [timeout:10]`,
   `worst keys (24h): cuts 4/181 · supported 4/182 · genuine 1/25`. The `:11439` label is wrong on screen.
2. **Single ask writes copies (verified).** `rule_detail` sends one ask and unpacks `answers[0], answers[-1]`. In the log,
   2,381 rows carry `one_call`; all 2,381 have identical v, why, err, s and hub for both seats.
3. **D-0102 defeater (verified, re-run of `gauge_correlate.py`, hourly levels).** Not fired. Last 30 days and last 39 days
   both give 6 of 15 pairs at |r| 0.6 or more, in three groups: valence family (divergence, drives, felt valence, lane2
   threshold, |r| 0.85 to 0.99), ignition alone (|r| up to 0.29), b_after alone (up to 0.31). Same shape as F-4352.
4. **The 38 shadow-evidence gauges** (flags read in code, rulings read in `decisions.jsonl`, values from the pulse run;
   the grouping is my judgement).
   - **Reads something stopped or finished, retire or park (9):** deliberation_pulse (last row 12-02; D-1217),
     ground_grade (0 calls; D-1217), voice_contract (0 since restart; `judge_off_voice_fidelity`),
     curiosity_worthwhileness (0 of 54 graded; `judge_off_curiosity_worth`), decomposed_critic (D-1458 paused),
     symbolic_lens (D-1037 paused), watershed_promote (D-0605, D-1263 parked), curator_shadow (0 rows; D-0674 holds the
     module to 2027-01-01), told_delivery (one-off, delivered).
   - **No longer shadow, the thing is live, so it belongs in another group (14):** protoself, bound_moments,
     memory_levels, memory_edges, co_recall, train_working_state, earned_length_trains, train_registry,
     l1_prediction_error, l2_meta_awareness, curiosity_flesh_out_queue, curiosity_lp_agenda, symbol_evolution,
     becoming_facet_rev.
   - **Still waiting, or no retiring decision found (14):** affective_retrieval (D-0776 gate), symbol_tier2_wouldinject
     (D-0117's read gate is met by count: 808 events over 108 days; no Phase B call found), arousal_regime_shadow,
     self_implication_conv, deep_recall_demand, emissary_keystone, t4_chronic_mass, t4_probation, t4_emissary_judge,
     t4_last_outcome, sleep_dream_probe, idle_executive (D-0011 held), pulse_lifecycle, waiting_on_evidence.
   - **One broken (1): watershed_harvest.** The pulse shows `observes 0, births 0`. The log is live (written today,
     86,106 lines). Line 75,601 is NUL bytes, and `core/watershed.py status()` parses the whole file inside one `try`,
     so one bad line returns zeros for ever. (verified)
5. **12-09 self-concept report (verified).** Recovered all 15 marked texts by hash; a substring of each was searched in
   `data/**/*.json` (not lab or training folders) and 913,017 rows of `nascence.db`: no hit. "None adopted" holds for the
   15. **The same report also says one older gauge-born concept is part of him, and the report above left that out:**
   `data/identity/axiom.json` facet `the_becoming` is the text solidified 10-30 from theme
   `prediction_error:factual_recall (felt 0.92 vs real 0.50)` (checked in `axiom.json` and `provisional_identity.jsonl`).
6. **du_pulse_check snapshots (verified): not taken.** `docs/du_pulse_checks.jsonl` has one row, dated 08-29.
7. **hud2 (part).** Both fixes are in source: the server's asleep check no longer uses `position.json`, and
   `CharacterWorld3D.jsx` flags a stale caption; the built bundle (09-28) holds the caption text. `dist` and server
   dependencies are present, `server/index.js` passes a syntax check, port 8085 is not listening. Whether it runs is
   not tested: that needs starting it.
8. **Scene-block builder (verified): none found** in `scripts/`, in git history of any `.py` naming `scene_map.json`, or in
   `C:\hud2`. `scene_map.json` cannot be rebuilt from the repo.
9. **J-1628 (verified):** done 2026-10-01 (`docs/archive/ledgers/job_queue_2026-10.jsonl`). `C:\hud2` has commit 8ddeaa5,
   tree clean.
10. **Dream symbol neighbourhoods (verified, offline recompute over 895 arcs).** Non-overlapping windows of 20 arcs: 41% of
    edges survive to the next window; shuffling arc order gives 43% (1,000 shuffles). Windows of 40: 52% against 56%.
    **Neighbourhoods persist no better than symbol frequency explains, in fact slightly worse** (which points to the
    symbol mix drifting over time). The plan's 0.957 stability is the window overlap.
11. **Ignition promotion (verified, re-ran `J-5255_ignition_promotion_read.py`, now 149 live hours).** At 0.8: 1.17 per
    live hour, 71% already caught by the ledger scan, net added cycles 6.8%. With D-1327's skip: 0.74 per hour, 4.1%.
    Log: 23,218 lines, 588 `would_promote`, 0 promoted. `PROMOTION_LIVE = False`. **No open decision exists** for the flip
    (no unruled decision in the ledger at all).
12. **Idle allocator, Witness cup, climate (verified).** Allocator: `shadow_tick` only, feeds nothing. J-4626 is done; its
    answer F-5516 is that Lane 2 almost never judges a prediction broken. Still so: 8 of 3,786 Witness cup reads carried
    a value in 30 days, 0 of 767 in 7 days. **The climate row is stale:** `COUPLING_RAISED_DOSE = True`, the
    completion_tension cup is live, 111 cups taken in 30 days (F-5441 had climate as returning nothing).
13. **Arousal gate counts (verified, recomputed at floor 0.515).** F-6954 reproduces exactly on its 426 rows (199 to 253 of
    402 internal, 54 up, 0 down). Now 576 rows: 237 to 298 of 549, 61 up, 0 down; 27 human turns, +0.312.
14. **D-0197 gauge (verified).** 15,609 rows. Per present pair 2.92% (6,329 of 216,437); 41 pairs with 30 or more
    presences, 5 of them at 10% or more. Per idle context 20.5%. **Chance baseline** (thought texts shuffled within the
    same day, 200 times): 1.13% per pair, 8.6% per context. So pairs fire about 2.6 times more than chance and still
    under 10% on the job's definition: **the defeater would fire at the gate, about 9 live hours from now.** The lift may
    come from the place or sound words being in the prompt (inferred).
15. **Trials 3, 2, 6, 8 (verified by search).** `geometry_tuple_index` (now in `docs/shelf/`) holds no Trial 3 verdict by
    name, though the trials plan says it lands there. Trials 2, 6, 8 changed nothing: `weekly_miss_taxonomy.py`,
    `koopman_mood_forecast.py`, `conformal_replay.py` are offline scripts that no `core/` or `nodes/` file imports.
16. **UDMS audit files (verified).** 12-14 run: reads 5.29% vs 6.28% baseline (n 133), edits 1.69% vs 3.71% (n 107), so
    the raw defeater fired; lift over chance reads 1.94 vs 2.05, edits 2.28/2.29 vs 1.66. D-1559 floors: reads 1.85,
    edits 2.06. J-4485 after-run: no score file found.
17. **J-4485 is being served (verified/inferred).** `c55e6d6` is in `C:\UDMS` HEAD; all five running `udms.py mcp`
    processes started after the 12-15 merge (12-18, 12-20); recent Nascence dossiers carry DOCUMENTED entries. That a
    cache-hit start in particular restores them was not reproduced.
