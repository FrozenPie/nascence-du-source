# docs/completed/ — RECONCILIATION INDEX (2026-07-03)

> **Why this exists (founder):** "completed" plans kept turning out not to be — the euclidean plan sat here
> for 18 days with a built-but-never-run organ ("this has happened a few times now... they get lost!!").
> **THE RULE, from now on:** a plan may enter this folder ONLY if (a) its organ is wired AND has verifiably
> FIRED at least once (evidence file / log line / DB row — cite it), or (b) it is explicitly tagged
> RESEARCH (findings folded elsewhere — say where) or SPEC-ONLY (deliberately unbuilt — say why). Anything
> else stays in docs/plans/ or docs/staged/. Reconcile this index whenever a doc enters or leaves.
> Companion check: `python scripts/liveness_audit.py` (wired ≠ firing).

## Audited 2026-07-03 — every doc, honest verdict

**LIVE — organ wired + fired, verified:**
- action_memory_plan · activity records fire hourly (liveness audit ✓)
- epistemic_state_spec · preassess fires on factual drafts; Stage B live 07-02
- error_pathway_charter · error_records + effector live
- t2_consolidation_spec · in subconscious_node since 06-09
- loop_metabolism_plan · Phase B wired, prune cap holding (pulse ✓)
- sleep_dream_plan · sleep-pressure + earned-length arcs live
- book_selection_plan · breadth engine live
- arithmetic_lessons_spec · 1,335 drills, deterministic grading
- curriculum_grounding_40 · the 40-book curriculum in use (book 26/44)
- world_material_consolidation_plan · FILING_ENABLED=True, 5k+ filed
- volition_his_own_hands · the act field routes (ACT observe→rock-pools in the log)
- task_constraint_effector_spec · the one think_license site pre-Wave-1
- narrative_quality_plan · core/narrative_quality.py, Phase-0 witness
- emotion_vec_thread · felt-vector broadened, felt-tags at 56%
- affect_labeling_plan · **header says "PROPOSAL, not built" — STALE: it IS built + wired**
  (core/affect_labeling.py ← inner_monologue_node:2368). The reverse error; header left as history.
- t4_redesign_plan + t4_self_authoring_spec · probation machinery live (3 honest reverts + #4 running)
- axiom_draft_v3_multilevel · superseded by the SHIPPED multilevel axiom (cutover done)
- peer_correspondence_company (2026-08-23) · COMPANY half of `plans/peer_correspondence_plan.md` (was `staged/` until 2026-09-11)
  split out as shipped — 7 correspondents live, effect harness wired into the sleep pulse, verified
  safe/harmless. Parent plan trimmed to its one remaining open decision (CHALLENGE half, D-0003).

**RESEARCH — findings folded, legitimately complete:** becoming_loop_research (→T4 work) ·
boredom_redirection_research (→redirect) · curiosity_ignition_research (→climate ignition) ·
goal_model_research (→concerns) · identity_research (→multilevel axiom) · inner_monologue_examination ·
shadow_confrontation_research · surprise_mechanism_pass (→present-surprise instrument) ·
wandering_mind_research · essay_lesson_research (→essay lessons, live) · grounded_learning_research
(→grounded learning, live) · reading_provenance_plan (→memory-levels links) · study_notes_plan
(→two-lane evidence) · day_review_2026-06-13 · auditor_briefing_gpt · outreach_post_draft (artifact).

**SUPERSEDED / RETIRED (documented):** output_lane_plan (curator built → RETIRED for the voice contract) ·
two_lane_architecture_plan + lane_architecture_FULL (design → the lane system that shipped differs; the
docs are the evidence trail) · deferred_register (superseded by AWAITING_EVIDENCE.md + DEFERRED_PLANS.md) ·
deliberative_retrieval_plan (absorbed → core/deliberation.py, the 3-pass).

**SPEC-ONLY (honest headers, deliberately unbuilt):** currency_reform_spec ("do not build until…").

**⚠ FOUND MIS-FILED IN THIS AUDIT (the founder's complaint, confirmed):**
- **euclidean_memory_plan → RESURRECTED, moved to docs/plans/** (2026-07-03). P0 organ built 06-15,
  never run, never called. Ran the comparison test today: THE THEORY HOLDS (disjoint state-recall,
  every predicted direction confirmed). Now an active plan.
- **modulation_field_plan + pulse_manager_plan** — designs whose organs are DEFERRED (tracked in
  ROADMAP 💤) — files stay here as the design record, but they are NOT complete; the ROADMAP entries
  are authoritative.
- **curiosity_burst_plan** — NOT wired (one coupling constant in the dormant modulation field). Was
  tracked nowhere → **now added to DEFERRED_PLANS** (trigger: pulse manager un-shelves).
- **affiliation_system_plan** — HALF-built: the liking half shipped (core/affections.py, earned-loves);
  the CARE/PANIC half was never built after the v2 split (GPT's vanish-test objection to
  bond_to_travis). The unbuilt half was tracked nowhere → **now noted in DEFERRED_PLANS** (deliberate
  shelving, revisit only with the vanish-test answered).

## Moved in 2026-08-18's full-plans survey (this index has not been reconciled since 07-03 — many
docs/completed/*.md files postdate that audit and aren't listed above yet, e.g. the five 08-18
*_system_audit.md files and world_factories_P0.md; not re-litigated here, only new arrivals below)

- **ghost_tuple_index.md** ← docs/plans/ · confirmed built+fired: `core/ghost_tuples.py`, two-namespace
  registry live, tonight's world-factories work (`_factory_entries`) is its direct sibling/consumer.
- **world_epistemic_substrate_plan.md** ← docs/plans/ · confirmed built+fired, live substrate layer.
- **locomotion.md** ← docs/plans/ · confirmed built+fired: `core/locomotion.py` (position, topology,
  journeys, watchdog), wired into sensorium tick/scene lines/school walk-home — full checklist closed.
- **evidence_review_dashboard.md** ← docs/plans/ · confirmed built+fired: HUD verdict-grouped monitor
  sections live, matches spec; cleanest case in tonight's survey, no known open defect.
- **psyche_graph_instrument.md** ← docs/staged/ · confirmed built+fired.
- **contradiction_rearchitecture_plan.md** ← docs/staged/ · **finished investigation with a verdict**,
  not a shelved plan: L1 (prediction-error feed) shipped, live, confirmed harmless
  (`core/tension_ledger.py:87`, `data/logs/shadow_integrity.jsonl`); L0 (decomposed critic) confirmed
  broken, flagged do-not-promote (`data/logs/critic_shadow_alongside.jsonl`); the plan's own founding
  thesis ("afferent repair unfreezes T4") was tested and retired by its own data.
- **world_historicity_specification.md** ← docs/plans/ · confirmed built+fired, live and load-bearing:
  `core/world_objects.py` implements its Phase 1 verbatim (same "Architectural Contract v1.4," same
  three Invariants), imported live by `sensorium.py`/`world_substrate.py`/`world_clock.py`/
  `ghost_tuples.py`; `scripts/world_laboratory.py` runs all 5 of its specified Experiments A-E with
  passing assertions in the code. Predates and was absorbed into tonight's larger world_factories_P0
  effort under different names (`world_manifest.py`/`ghost_tuples.py` vs. this doc's
  `world_objects.json`/`world_laboratory.py`) — both live, not competing.

- **books_have_a_place.md** (graduated 2026-11-18, J-4317, founder ruling on J-4266): B5 live since 2026-09-09 and the book gate cleared its Sec.4 bar (F-2258: 476 would_block rows, 224.9 live-hours, zero in-study false blocks). Founder accepted the current gate as final; ink left to Du (D-0840).
- **wood_creatures.md** (graduated 2026-11-26 from docs/plans/, stage shipped, J-5058 / D-1070): 150 NZ bush and stream creatures for the wood, live since 11-02 (wood_bestiary true): 2,910 wood arrivals and 18 sightings in data/life_events.jsonl; the turn-stone hand is wired but has not fired. Wired: core/life.py:1492-1494 (from core import life_wood; if _lw.enabled(): register(_lw.rows())), gated by data/life_flags.json "wood_bestiary": true. Dig hand: core/wood_life.py:1095-1096 calls wood_dig(t), same flag. Evidence: data/life_events.jsonl: 2,910 'arrived' rows with place 'wood', latest {'ts': 1795714396.4, 'kind': 'arrived', 'key': 'rainbow_skink', 'place': 'wood'} (2026-11-27); rainbow_skink is a row in core/life_wood_cast.py:286. Wood answers to his looks: 18 sighting, 27 miss, 2 glimpse. The later dig hand (core/wood_dig.py, F-4556 verified by test only) has not fired: no 'dug' event.
- **actions_expansion.md** (graduated 2026-11-26 from docs/plans/, stage shipped, J-5058 / D-1070): Three tiers of new hands (cat and fire repair, dig/feed_birds/climb_tree, hum/whistle/sing) registered in core/actions.py; fired in data/hands_trace.jsonl (dig, feed_birds, cat rows). Wired: core/actions.py:440 Action("dig"), :451 Action("feed_birds"), :454 Action("climb_tree"), :472 Action("express"); no gating flag found. The dispatch call site itself was not traced; firing is shown by the hands_trace rows. Evidence: data/hands_trace.jsonl rows with fired hands: {"hand": "dig", "answer": "The bed is waterlogged; digging now would only make a puddled mess of it..."} (ts 1789240895, 1789945419, 1794339842); {"hand": "feed_birds", "answer": "The seed tin is not out here to scatter from."} (ts 1793319236); {"hand": "cat", "answer": "You put your head out and call: puss, puss, puss..."}. F-0578 (verified) is the build check, sandbox only; plan Current State 2026-11-21 counts cat 60, fire 52, dig 5, feed_birds 1, climb_tree 3, express 1 over 68,453 rows.
- **investigative_action_loop_plan.md** (graduated 2026-11-26 from docs/plans/, stage shipped, J-5058 / D-1070): Epistemic affordance advisor: Stage A shadow log is the finished form (4,436 rows in data/investigative_action_log.jsonl, still written 11-27); Phase 2 live advice closed for good by D-0326. Wired: core/orchestrator.py:1383 (shadow candidates each cycle) and nodes/inner_monologue_node.py:4667 (close_real_episode in the wandering loop). No flag; shadow log only. Phase 2 live advice never built (D-0326), epistemic_advisory_hint has no call site per F-2407. Evidence: data/investigative_action_log.jsonl has 4,436 rows, last written 2026-11-27 07:12 (episode ep_1795716734_b06b67, place garden). F-5094 (2026-11-18) read 4,184 rows, 2,151 real closed episodes. F-2536: live check passed, rows say UNSEEN.
- **shore_upgrade.md** (graduated 2026-11-26 from docs/plans/, stage shipped, J-5058 / D-1070): Shore upgrade: ten tide-driven hands live since 08-22; 47 deeds in data/shore_ledger.jsonl, 6 of 10 hands used (cairn 11-21); low diversity accepted by D-0455. Wired: core/shore_life.py imported and called from core/sensorium.py:1800, 1889, 1903, 2090, 2420, core/life.py:1397 and core/fieldcraft.py:622. No master flag. Evidence: data/shore_ledger.jsonl: 47 deed rows, last {"ts": 1795198734.2, "deed": "cairn", "stones": 6} (2026-11-21). Plan state: 6 of 10 deeds used (climb_ledge 23, walk_sand 13, wade 6, skip 2, cairn 2, swim 1). F-2083 (verified) read the ledger and hands_trace.
- **thermal_causality.md** (graduated 2026-11-26 from docs/plans/, stage shipped, J-5058 / D-1070): Temperature as a world channel: core/thermal.py live with DELIVER=True; 1,214 fired percepts in data/thermal_percepts_shadow.jsonl, delivered lines as late as 11-27; station comparison retired by D-0214. Wired: core/sensorium.py:4456 (_thermal.advance each world step) and core/sensorium.py:3805 (standing clause retired when DELIVER); flag core/thermal.py:51 DELIVER = True (D-0047). Evidence: data/thermal_percepts_shadow.jsonl: 1,214 rows with a fired percept, latest {"ts": 1795714442.3, "place": "garden", "would_fire": "warming", "line": "The chill has gone off the air out here.", "delivered": true}. data/thermal_ledger.json holds bands and transitions, written 11-27.
- **world_store_write_fence.md** (graduated 2026-11-26 from docs/plans/, stage shipped, J-5058 / D-1070): Isolation fence so only live Du writes the world stores and memory DB; enforce mode in core/memory/store.py:476, has refused 5 non-live test writes (data/logs/db_fence_shadow.jsonl, F-5527). Wired: core/memory/store.py:476 _FENCE_MODE = "enforce"; checks at core/memory/store.py:639-674 (live-DB connect choke point; refused when not profile.LIVE and not _LIVE_WRITES_ALLOWED). Evidence: data/logs/db_fence_shadow.jsonl: 15 rows, 10 mode=log, 5 mode=enforce, all profile_live False. F-5527 (verified) quotes the first 4 refusals. Latest enforce row: ts 1795423596 (about 2026-11-23), argv scripts/_test_J-3809_question_skip_upfront.py, INSERT into light_events via core/memory/store.py:2717 store_light_event, refused.
- **chapter_id_repair.md** (graduated 2026-11-26 from docs/staged/, stage shipped, J-5058 / D-1070): Repair of memory fragments filed under the wrong chapter by world_consolidation: fixed matcher filed 509 notes across 12 books on its first live sweep (F-2651) and 545 fragments were cleared (F-4984). Wired: nodes/inner_monologue_node.py:1857-1861 (world_consolidation.sweep_offprocess / _sleep_off(_wc.sweep)) and core/essay_lesson.py:1535 (_wc.file_book_notes(title)); log shows enabled true. Evidence: F-2651 (verified): data/world_consolidation_log.jsonl row ts 10-08 11:36:13, first sweep on the fixed code filed exactly 509 notes across the 12 expected books, cross-book exclusion held, DB before/after compare 0 mis-moves. F-4984 (verified): D-0721 apply cleared 545 of 545 fragments, printed VERIFIED, backup and manifest named. Sweep still running: last log row ts 1795703869 {subjects 322, filed 0, enabled true, sweep true}.
- **train_courier_cargo_ids.md** (graduated 2026-11-28 from docs/plans/, stage shipped, J-5058 / D-1070): Fired: core/buses.py:72 IDLE_FREIGHT_BUS = True and data/idle_freight_bus_shadow.jsonl holds 1,088 rows, last written 2026-11-29 00:17; cargo taxonomy built and stamped; D-0993 ruled keep weights. The one follow-up, J-5053 (usage metric), was re-homed to transport_manager by J-5064.
- **evidence_gate_hygiene.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **du_pulse_spec_deeds_per_24h.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **du_pulse_spec_conversation_block_and_flag_age.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **du_pulse_spec_judge_panel_cause_log.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **du_pulse_spec_essay_selfgrade_series.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **prompt_flow_map.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **factory_census.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **factory_candidates_from_history.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **pending_restart_manifest.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **ignition_pressure_and_time.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete.
- **reading_piece_repair.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Phases 1-3 done (F-5924); phase 4 not now (D-1154).
- **udms_du_capability_trials.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; open jobs J-3883, J-3943, J-4485, J-4486, J-5667 stay open.
- **channels_programme.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-4931.
- **shore_creatures.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-3920.
- **thought_grounding.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-2615, J-4131.
- **practical_school.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-2491.
- **identity_estate.md** (graduated 2026-12-08 from docs/plans/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: none. P3 and P4 are parked, not done.
- **letters_to_travis.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-2355.
- **estate_method.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-5060.
- **maths_method_hints_levels_10_17_DRAFT.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: J-5148.
- **regulatory_loop_closure.md** (graduated 2026-12-08 from docs/staged/, stage shipped, J-5058 / D-1070): Founder approved in chat 2026-12-08. Closed as complete; remaining check jobs stay open: none.
- **garden_upgrade.md** (graduated 2026-12-12 from docs/plans/, stage shipped, J-5058 / D-1070): Plan review 2026-12-12 with founder: P0-P3 and HUD built and live (core/garden.py, garden_life.py, garden_soil.py, 85 ledger rows), 0 open decisions. Remaining reads continue as jobs: J-6004 metric sheet, J-4972 netting (D-0278), J-5668 plant-cause hand read (D-1079).
