# Inventory of shelved tuple / geometry work, for a predictive-model node (J-4708, I-0189)

Read-only analysis, 2026-11-21. Nothing built, no flag touched, Du not started. Every claim below was checked
against the plan doc, the code file or a ledger row named beside it.

## The one correction to I-0189's framing

I-0189 calls all six items "shelved". They are not equally shelved. Two are live and already feed the prediction
loop; one is live as an instrument only; one is a built offline sidecar; one is a partly built staged plan; one is a
design with no build. The word "shelved" is accurate only for the ghost MEMORY index, the geometry tuple index
beyond P1, and tuples-in-a-new-light.

## Table

| Item | Plan doc / code | State (verified) | Why it stopped (id) | Newer consumers or evidence | Recommendation |
|---|---|---|---|---|---|
| Experienced tuple | core/experienced_tuple.py (149 lines, zero LLM); plan text sits in cognitive_geometry.md | LIVE. Callers: core/lane2.py, core/felt_recall.py, core/memory/store.py, core/memory_edges.py, core/smell.py, core/study_life.py. Lane 2 RUN 2 is "tuple-only" (lane2.py line 790) | Not shelved. Its value as a ranking signal was measured and was weak: 0 of 10 coordinates beat MiniLM text distance (F-3365), all 10 are labels (F-3366), the clock confound explains most of the above-chance win rate (F-3368); blind spot noted (F-3369, inferred) | Already the input to the Witness prediction loop (lane2.py PREDICT_HORIZON_TICKS, HORIZONS next/hour/day). It is the natural state vector for a predictive node: the world as Du was rendered it, with an honest "unknown" for the unrendered | Revive as the INPUT layer, not as a recall ranker. Needs no new build to be read by a prediction node |
| Geometry tuples / geometry census | core/geometry_census.py (481 lines); data/geometry_tuples.jsonl; plan docs/plans/cognitive_geometry.md (umbrella, SHADOW) | LIVE, observe-only. Callers include core/orchestrator.py, sensorium.py, felt_recall.py, lane2.py, inner_monologue_node.py | Not shelved. Open data-quality caveats: 72.5 percent of idle cycles have a stamp twin row (F-4361, F-4094); D-0688 ruled B (mark the stamp row); first 634 rows of 07-05 have null place flags | Gives a per-event state sequence, so a next-state predictor can be fitted and scored offline. D-0196 already ruled a characterisation job on pre-onset tangent velocity | Stay as is. Before any predictor trains on it, apply the D-0688 stamp-row mark and the J-3468 twin-row reader audit |
| Ghost tuples, WORLD index | core/ghost_tuples.py (290 lines) | LIVE: rebuilt every 10 min from core/world_manifest.py | n/a | Schedule descriptors per factory are exactly the "what comes next and when" a predictor needs for world events | Revive as a prediction prior (cheap, zero LLM, already fresh) |
| Ghost tuples, MEMORY index (empty MemoryIndex) | same file, plus core/memory_edges.py register_stamped_tuple | INERT in the live process: rebuild() has one caller, a test script; the stamp-time register returns early at size 0 (F-3901, verified; confirmed again in the module docstring) | chord_echo was never built because nothing owned it (F-3897). Replay failed its pre-registered bar: whole-chord matching predicts valence and arousal worse than single-key matching and than the shuffled null (F-4782, F-3898). D-0636: do not wire, do not retire. D-0669: no removal without a further founder call even if the replay fails | Whole-chord similarity as a predictor of the next moment's affect has now been measured and lost. A predictive node should not rebuild it on that premise | Stay shelved. F-4782 says retire chord_echo as a build; the namespace itself needs the founder call D-0669 requires. Raise that as a decide entry (see follow-ups), not a build |
| Tuple index (geometry_tuple_index) | docs/staged/geometry_tuple_index.md (126 KB); scripts/geometry_tuple_p1_run_transition_index.py | P1 BUILT 2026-09-02 as an offline script, not on any live path (D-0107). P2 consumer survey run once (F-1749). Plan-state next: J-3775 natural-traffic check before any helper | D-0042: no indexing strategy until more than 3 to 4 dimensions are attached and an all-dimensions query is measured (kept waiting). D-0043: per-fact interval tagging waits for a real validity conflict. D-0060 and D-0107 authorised only P1. F-0251: the real consumer baseline found 6 plans using fixed scores where a tuple signal could sit | The D-0042 defeater is closer: moment_ts is now stamped (D-0634; 99.98 percent lag1 per F-4596) and a predictor is a real all-dimensions query consumer | Fold into the predictive-node plan if one is written. Its run-transition P1 index is already the data structure "state at t to state at t+1". Do not revive the cascaded or per-band sections (parking lot) |
| Strings and sheets (I-0080) | docs/staged/strings_and_sheets.md; core/sound_string_shadow.py, core/soundscape.py mix shadow, core/transport_cause_shadow | Partly built, all shadow: Phase 1 live (SOUND_STRING_SHADOW True), Phase 2 cause-as-object released by D-0891 with wingbeat unvalidated, Phase 3 mix shadow built but MIX_SHADOW False pending a restart, Phase 4 recordings re-seed done, D-0966 reverts large-shift keys | Not shelved. Phase 4 failed its first bar (D-0476) and was re-seeded; by-ear check led to D-0966 | A string is a smooth per-sound trajectory over time, i.e. a built-in short-horizon predictor for sound events; fragment_carries_the_string is LIVE and stores string anchors on sound fragments (F-5078) | Stay on its own track (D-0374 keeps the mix inside this plan). A predictive node should consume the strings once the 7-day Phase 2 re-read is in, not before |
| Tuples in a new light | docs/staged/tuples_in_a_new_light.md (DESIGNED, nothing built) | Five lenses: colour, box, compress, weave, ghost revival. D-0510 ruled the colour triple (origin M/R/I/G/absent, availability, nullable confidence); D-0512 ruled place-session as the first box grain; D-0511 keeps the weave door closed. Only J-2590 (ride rows carry cue_hash) built | Lens 4 blocked by D-0511 pending J-3309 and J-3307; J-3307 has now read and failed (F-4782) | Lens 1 (per-coordinate provenance) is the cleanest fit to a predictive node: it separates what was measured from what was inferred, which a predictor needs to score its own error honestly | Fold Lens 1 and Lens 2 into the predictive-node plan. Lens 4 stays closed. Lens 5 (ghost revival) is superseded by F-4782 |

## What consumers exist now that the old designs lacked

All verified present in code or plan docs on 2026-11-21:

- Lane 2 prediction loop: core/lane2.py (predict, wait for horizon, judge the gap), LIVE since the 10-29 boot (D-0497). Input is already the experienced tuple.
- core/prediction_error.py: routes a recurring predicted-versus-measured gap through the contradiction gate; Phase 0 observe-first.
- Dosed Coupling: LIVE standing law (D-0149). Any predictive node that reads another loop's state needs the section 5 Coupling block.
- Memory edges: core/memory_edges.py already reads experienced-tuple and ghost registration.
- Object hypotheses: docs/staged/object_epistemic_loop.md is STAGED, not built. Code mentions of object_hypoth exist in core/follow_line.py, world_substrate.py, buses.py and the inner monologue node, so some groundwork is there, but the plan itself is not ruled.

## Recommendation for I-0189 as a whole

1. The raw material is mostly not shelved; the useful part is the experienced tuple plus the geometry census, which already feed Lane 2. A predictive node does not need old tuple designs revived to get its input.
2. What the old work contributes that is genuinely new: the P1 run-transition index (state-to-next-state lookup), the string trajectories for sound, and the Lens 1 provenance triple for honest self-scoring.
3. What not to revive: whole-chord matching and the empty memory index as a predictor (F-4782 measured it and it lost).
4. Before any training or fitting on geometry_tuples.jsonl, resolve the stamp-twin duplicate (D-0688 option B) so a predictor does not learn from doubled rows.
5. The honest limit of the evidence: the J-2535 and J-3898 results measure recall ranking and next-moment valence, not next-state prediction of the world. Nobody has yet measured whether the experienced tuple predicts the next tuple. That is the one cheap offline read that would decide whether a predictive node has anything to stand on.

## Caveats

- I did not re-open every Current State entry of the 126 KB geometry_tuple_index plan; the table rests on its status block, plan-state block and the decisions D-0042, D-0043, D-0060, D-0107, D-0634, D-0688.
- Where the idea text says "shelved", I used the plan doc and ledger state, not the founder's intent; the founder may mean "no longer on the active spine".
