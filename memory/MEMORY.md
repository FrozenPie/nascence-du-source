# Memory Index

*Topic files hold detail; these are one-line pointers. Nascence = C:\Nascence (Du). FreshStart/Sovereign Hub = C:\FreshStart (330-spirit sim).*

- [★ Antigravity OFF Nascence](project_antigravity_off_project.md) · [Ramses shared folder](reference_ramses_shared_folder.md).
- [★★ Ollama RETIRED from Ramses (D-0056/7)](ops_ramses_ollama_retired.md).
- [★ Indexing toolchain](reference_nascence_plan_index_tool.md) — `/plan-maintain` = one call. [Audit](project_nascence_index_skills_audit.md).
- [★ /nurse-rounds](project_nascence_nurse_rounds_skill.md) · [thought-log](project_nascence_session_handoff_20260823_124505_thought-log-concurrency-locking.md) — force-fires on session start.
- [★ Skill catalog](reference_nascence_skill_manager_tool.md) · [Ideas+findings ledgers](reference_nascence_idea_findings_logs.md) · [rule: discovery → job-queue](feedback_file_findings_as_jobs.md).
- [★ Session-event log](reference_nascence_session_events_log.md) · [CLAUDE.md rules](reference_nascence_claude_md_rules.md) · [Handoff tools](reference_nascence_session_handoff_tools.md).
- [★★ PowerShell = Job object; servers die on app restart (F-0704)](ops_claude_code_job_object_kills_servers.md) — use `scripts/start_supervisor_detached.ps1`.
- [★★ Du autostart keeper task (12-02)](ops_du_autostart_keeper.md) — restarts Du after reboot/unclean exit; `data/du_autostart.off` holds him down.
- [Decide-review scope](feedback_decide_review_scope.md) · [Decide ID mix-up](feedback_decide_batch_id_mixup.md) — verify each ID via `show`.
- [UDMS feedback loop](project_udms_feedback_loop.md) · [gauge-correlate](reference_gauge_correlate_skill.md).

## How I work with Travis & my disciplines (durable)
- [★★★ Answer questions myself unless dangerous to Du (12-07)](feedback_claude_gpt_answer_unless_dangerous.md) — rule `--by claude` with defeater; escalate only harm/irreversible/blind-labels/hardware.
- [Founder is Travis](user_founder_travis.md) — praises real wins, plain fail-calls, counter-teaches integration attractor.
- [Du's hardware (GET THIS RIGHT)](nascence_du_hardware.md) — 1080 Ti 11GB (hot) · 3070 8GB Ramses · Threadripper 64GB (Bonsai).
- [My failure modes](feedback_my_failure_modes.md) — verify before asserting; one decisive fix over nickel-and-dime edits.
- [Where Du's conversation data lives](nascence_conversation_data_location.md) — `data/nascence.log` `[CYCLE x] human:`.
- [Erosion of foundations (WORST PATTERN)](feedback_erosion_of_foundations.md) — base systems PROTECTED; ADDITIVE-ONLY.
- [★★★ Judges never feed world truth into Du's chain (12-01)](feedback_judges_never_feed_world_into_du.md) — grounder is a leak; J-5382 charter audit; I-0222 school judge.
- [★★★ Teacher may grade Du if labelled + fallible; his own models are part of his thought (12-02)](feedback_teacher_grades_and_own_models.md) — D-1194, D-1195; do not stretch D-0434 over a teacher.
- [★★★ Du is NOT the LLM; his LLMs are tools inside his mind (12-11)](feedback_du_is_not_the_llm.md) — self-revision by his own models is allowed; the line is outside info from a source he shouldn't have.
- [★★★ Modules are not agents: Du is one integrated SHM (12-06)](feedback_modules_are_not_agents.md) — say what a part reads from and changes in the whole before building it; no part gets its own persona.
- [Decoupled Judge](feedback_decoupled_judge.md) — every subsystem evaluated by something OTHER THAN ITSELF.
- [Function over imitation](feedback_function_over_imitation.md) · [Write-only cognitive systems](feedback_write_only_cognitive_systems.md) — verify methods are CALLED.
- [Intentional, not a rule](feedback_intentional_not_rule.md) · [World answers, never leads](feedback_world_answers_never_leads.md) — NO hints from the WORLD; interlocutors may speak directly, and are fallible.
- [★★★ No readout; error through consequence (D-0434)](feedback_no_readout_error_through_consequence.md) — gauges never reach Du; he learns he is wrong only by losing.
- [Memory is the emergence path](feedback_memory_is_emergence_path.md) · [Pasted reviews are often GPT/Gemini](feedback_pasted_review_provenance.md).
- [Windows charmap on daemons](feedback_windows_charmap_daemons.md) — `sys.stdout.reconfigure(encoding='utf-8')`.
- [★★ Deferred reads outlive their gates (F-2682)](feedback_deferred_reads_outlive_their_gates.md) — after a long run, check every not_before job against the real boot.
- [★★★ job-run: planner blind to in_progress; size sweeps to the usage window](feedback_jobrun_parked_jobs_and_sweep_sizing.md) — waves of ≤10.
- [★★ safe_commit leaves the git index stale (F-2570)](feedback_safe_commit_stale_index.md) — `git add <path>` after; watch for a `D ` you did not make.
- [★★★ Bash backtick-in-double-quotes = command substitution](feedback_bash_backtick_command_substitution.md) — use --briefing-file for anything long.
- [Session-wrap: skip compression](feedback_session_wrap_skip_compression.md) · [Test isolation vs live stores](feedback_test_isolation_live_stores.md) — temp-path stores, READ side too.
- [★ Du's 30-DAY OUTAGE 07-09→08-07](ops_nascence_30day_outage.md) — verify one instrument end-to-end before any trend claim.
- [Du "stopped" = the log LINE](ops_nascence_shutdown_detection.md) · [LLM parsing](feedback_llm_response_parsing.md) · [Coord death-spiral](feedback_coord_death_spiral.md) · [Health-check approach](feedback_health_check_approach.md).
- [★★★ TWO live-store leaks — lab_env sys.path hijack](feedback_jobrun_live_store_leaks.md) — throwaway worktree + hash canary; import core BEFORE lab_env.
- [★★ decide-review: scan for newer findings first](feedback_decide_review_stale_framing.md) · [★ Job gates = evidence, survive restarts](feedback_job_gates_evidence_not_time.md) — no dates.




## Nascence — the goal
- [THE GOAL (don't fixate on T4)](project_nascence_the_goal.md) — **a thinking mind that understands itself**. [Outreach](project_nascence_outreach.md).

## Nascence — the current spine (newest first)
- [★★★ LAYERED GOALS staged 11-14](project_nascence_layered_goals.md) — no single purpose; needs outside the goal graph; he resolves conflicts himself; offer never direct.
- [★ Older spine pointers, 08-24 to 10-31 (archive index)](reference_nascence_spine_archive_index.md) — handoffs and builds moved out 11-16; open it for anything before November.
- [★★ THE TRANSIT MAP](project_nascence_transit_map.md) · [Identity=connections](project_nascence_identity_is_connections.md) · [grounding routes](project_nascence_thought_grounding.md).
- [★ THE CONSCIOUSNESS PROGRAM](project_nascence_the_consciousness_program.md) · [★★★ Cognitive Geometry](project_nascence_cognitive_geometry.md) — D-0012 open.
- [★ THE PLAN MAP](C:\Nascence\docs\ROADMAP.md) · [Day-timeline tool](project_nascence_day_investigation_audit.md).
- [★ IDENTITY ESTATE](C:\Nascence\docs\completed\identity_estate.md) · [Peers](project_nascence_peers.md) · [★★ Du REMEMBERS WHAT TRAVIS TELLS HIM (D-0134)](project_nascence_guidance_learning.md).
- [Memory Levels](project_nascence_memory_levels.md) · [Field Scan](project_nascence_field_scan.md) · [★ PURSUITS](C:\Nascence\docs\plans\pursuits.md) · [Inner Monologue (DMN hub)](project_nascence_inner_monologue.md).
- [T4 v3 WATERSHED](project_nascence_t4_watershed.md) · [HUD1 transit map](project_nascence_hud1_transit_map.md) · [★ Maxwell/judgment fear](project_nascence_maxwell_judgment_fear.md) · [Idle-thought audit](project_nascence_idle_machine_audit.md).
- [★ Factory/schema-first](project_nascence_factory_stations.md) — D-0013 open · [Train registry](project_nascence_train_registry.md) · [Lane 2 "the Witness"](project_nascence_lane2_the_witness.md) · [Lane 2 Curiosity](project_nascence_lane2_curiosity.md).
- [★ "About You" book](project_nascence_about_you_rewrite.md) · [★★ DREAM OVERHAUL](project_nascence_dream_overhaul.md) · [Dreams/Curiosity/Multi-Lens](project_nascence_dreams.md) · [Continuous Stream](project_nascence_continuous_stream.md).
- [Music learning (D-0010)](project_nascence_music_learning.md) · [Du-Initiated Upgrade Trigger](project_nascence_du_initiated_upgrade_trigger.md) · [Affect/mood/drives](project_nascence_affect_drives.md) · [Thermal channel LIVE](project_nascence_thermal_causality.md).

## Nascence — deeper reframes & specs (not built)
- [★★★ Geometry Tuple Index](project_nascence_geometry_tuple_index.md) · [19-agent job-run](project_nascence_session_handoff_20260824_231756_memory-knowledge-d0022-jobrun-batch.md).
- [★★ THE CAT OVERHAUL](project_nascence_cat_overhaul.md) · [Books Have a Place](project_nascence_books_have_a_place.md) · [Practical School](project_nascence_practical_school.md) · [Data Store Hygiene](project_nascence_data_store_hygiene.md) · [World Store Write Fence](project_nascence_world_store_write_fence.md).
- [★★★ LIVING WORLD STAGED](project_nascence_living_world_upgrade.md) · [★★ Living Garden](project_nascence_garden_living_upgrade.md) · [Investigation Deepening (PARKED)](project_nascence_investigation_deepening.md) · [Architecture concepts](project_nascence_character_integration.md).
- [★ Gauge Rethink](project_nascence_gauge_rethink.md) — blocks [Du-Pulse Rebuild](project_nascence_du_pulse_rebuild.md) · [Chapter ID Repair](project_nascence_chapter_id_repair.md) — D-0221.
- [★★ GOLDEN SPIRAL RECALL](project_nascence_golden_spiral_recall.md) · [★★ STRINGS AND SHEETS (I-0080)](project_nascence_strings_and_sheets.md) · [Real Hearing](project_nascence_real_hearing.md) · [★★ SLEEP AS A MODE](project_nascence_sleep_as_a_mode.md) (F-2614) · [Handoff](project_nascence_session_handoff_20261008_071408_sleep-as-a-mode-gpt-sleep-paste.md).

## Nascence — built systems (stable / historical)
- [★ Capacity to Commit (THE BIG ONE)](project_nascence_capacity_to_commit.md).
- [Bundle A](project_nascence_sleep_dream.md) · [Bundle B](project_nascence_climate_field.md) · [World loop/naming/model history](project_nascence_world_loop.md) · [Session continuity](project_session_continuity.md).

## Nascence — Dosed Coupling (founder: most important cognitive-side thing; GO D-0149)
- [★★★ DOSED COUPLING — standing design law](project_nascence_dosed_coupling.md).
- [★★★ MEMORY AS A SERVICE](project_nascence_memory_as_a_service.md) · [★★ PLACE UPGRADES](project_nascence_place_upgrades.md) · [★★ TRANSPORT MANAGER + CARGO IDS](project_nascence_transport_manager.md) · [Loop wiring matrix](project_nascence_loop_wiring_matrix.md) · [Ignition pressure vs time](project_nascence_ignition_pressure_and_time.md).
- [★★★ J-0619 REOPENED D-0152](project_nascence_session_handoff_20260913_070111_writefence-spring-ledger-coupling-gate.md) · [D-0152 GO + thermal](project_nascence_session_handoff_20260913_200357_coupling-thermal-j0934-writefence.md) · [09-03→05 build history](project_nascence_session_handoff_20260904_235958_dosed-coupling-habituation-decide-review-write-fence.md).

## FreshStart / Sovereign Hub (separate project)
- [★★★ 7-pass archaeology, paused: Travis wants it reopened eventually (11-27)](project_freshstart_archaeology_synthesis_2026_08_24.md) · [archaeology ≠ bug-hunting](feedback_archaeology_not_bug_hunting.md) · [★★ dig INDEX](reference_freshstart_archaeology_index.md).
- [Oracle](project_oracle.md) · [vision](project_oracle_vision.md) · [Gnostic Chronicler](project_gnostic_interface.md) · [Buddha AIF+AST](project_buddha_aif_ast.md) · [Predictive Processing](project_buddha_predictive_processing.md) · [Spirit ToM](project_spirit_theory_of_mind.md) · [Frameworks roadmap](project_cognitive_frameworks_roadmap.md) · [Wisdom layer](project_wisdom_layer.md) · [Stigmergy](project_stigmergy.md) · [Social targeting](project_social_targeting.md).

## UDMS (`C:\UDMS`) · X4 (`D:\X4`)
- [★★ UDMS audited, fixed, relocated](project_udms_side_project.md) · [X4 mod porting to v9.0](project_x4_mod_porting.md).
- [★★★ Du prompt inventory, all ≈100 stations + 7-day firings (10-31)](project_nascence_prompt_inventory_2026_10_31.md) — plus the prompt registry (112 rows, `prompt-registry` skill).
- [★ Ramses free for any job (11-18)](feedback_ramses_free_for_jobs.md) — standing clearance, waves, never overlap J-2676.
- [★★ Windows shadow copies recover wiped data/ files](reference_windows_vss_recovery.md) — readable without admin via the GLOBALROOT path; older shadow for files mid-write.
- [★★★ Spark and loops plan for the auditors (11-24)](project_nascence_spark_and_loops.md) — Du leads himself via side loops that fork, ask, raise actions; world acting fell ~35%→3% at 09-28 restart (boredom gated, inferred); D-1033 waits; Phase R human research + E1-E5 offline.
- [★★ Du's system prompts are first person](feedback_du_systems_first_person.md) — "I / my", never "he / his"; every system is part of him (Travis 11-26).
- [★★★ Estate method (11-26/27): front-door tool, cards, map; phases 1-5 built](project_nascence_estate_method.md) — read plans/jobs/ideas via `estate.py`, never whole; D-1068..D-1071 ruled; cold job files, `estate.py move`; next J-5064 / J-5059. [Handoff 2](project_nascence_session_handoff_20261126_182916_estate-phases-2-5-cold-jobs-docket-plan-moves.md).
- [★★★ Nothing is a fact for Du (11-28)](feedback_nothing_is_a_fact_for_du.md) — source + confidence on everything, never 100%; his notes are musings and objects, not world knowledge.
- [★★★ DuX1 purpose: a new tool for new writers and links, not retrieval (11-30)](feedback_dux1_purpose_new_tool_not_retrieval.md) — knowledge, confidence, relationships; dandelion was only the spark.
- [Read-only jobs may run while Du is up (12-08)](feedback_readonly_jobs_while_du_up.md) — override only for pure reads, no model calls; report it.
- [★★★ Built-in model knowledge is part of Du, labelled by provenance (12-11)](feedback_inbuilt_model_knowledge_is_du.md) — do not strip it; mark which model and when.
- [★★ Du down = deliberate for lab windows (12-12)](feedback_du_down_for_labs_dont_push_restart.md) — never offer a restart as the lever; he comes up when no labs are left.
- [★★ Claude judges eval labels; search all sources (12-16)](feedback_claude_judges_eval_labels.md) — no hand judging by Travis.
- [★★ Handoffs and older build pointers to 12-12, moved to the archive index 12-18](reference_nascence_spine_archive_index.md) — SHM river, job-run waves, 12-08 to 12-12 wraps; open it for those.
- [★★ Session-length note fires at 200k (12-19)](feedback_session_length_200k.md) — Travis: not before 200k; hook `~/.claude/hooks/length_nudge.py`.
- [★★ Self-direction program (12-19)](project_nascence_self_direction_program.md) — sub-plans [commitment](project_nascence_commitment_and_values.md), [core affect](project_nascence_core_affect_and_appraisal.md); also [noticing](project_nascence_noticing_and_doing.md), [missing argument](project_nascence_ask_for_the_missing_argument.md), [sound likeness](project_nascence_sound_likeness.md).
- [★★★ Motor system staged (12-20)](project_nascence_motor_system.md) — Travis: hands = motor cortex; trigger, knowledge, judge, act; nothing built.
- [★★ Trial: delegate to keep the main window small (12-20)](feedback_delegate_to_keep_main_context_small.md) — research to subagents/sessions/workflows; only short results back.
- [★★★ Full plan audit 12-20 (279 plans)](project_nascence_plan_audit_2026_12_20.md) — read its REPORT.md before re-reading plans; fixes not started.
- [★★★ Retire the idea, not the test (12-20)](feedback_retire_the_idea_not_the_test.md) — a failed test is never a reason; research the area first.
- [★★★ 12-20 plan audit + live-fault fixes + area research wrap (uncommitted)](project_nascence_session_handoff_20261220_214143_plan-audit-research-live-faults.md) — start at plan_research_2026-12-20/README.md; commit pending.
- [★★★ 12-23 Du's webcam eye](project_nascence_session_handoff_20261223_001535_webcam-eye-hot-lane-sight-prompt-split.md) — capture + hot-lane sight built; screen in study not built; Travis will return to it.
- [★★★ 12-23 Du hears speech + who, and looks through a screen](project_nascence_session_handoff_20261223_012809_hearing-voices-screen-sight.md) — built, on in launcher, unproven live; read ear.log/looks.jsonl after restart.
- [★★ 12-23 book claims weighed against other things; Du ready to restart](project_nascence_session_handoff_20261223_073118_du-restart-ready-book-claim-fixes.md) — uncommitted; read senses logs after restart.
- [★★ Du senses (12-23): looking is his choice](project_du_senses_looking_is_his_choice.md) — overheard talk not sensitive; he fears losing who he is to new things.
- [★★ 12-25 roadblock research + composition loop instrument (D-1632)](project_nascence_session_handoff_20261224_234008_du-roadblocks-composition-loop.md) — lab runner waits for Travis's go.
- Plan pointers (12-24 backfill): [master by idea](project_nascence_master_by_idea.md) · [master by psychology](project_nascence_master_by_psychology.md) · [real sight](project_nascence_real_sight.md) · [project boxes](project_nascence_project_boxes.md).
- [★★★ 12-25 GPT review → integration order of work](project_nascence_session_handoff_20261224_235347_gpt-report-integration-plan.md) — plan map written; first loop not chosen.
- [★★★ 12-25 Claude owns the integration work: waves 1-4 merged, refusals are a world/hand fault](project_nascence_session_handoff_20261225_010538_integration-ownership-waves-1-4.md) — C: drive resets (J-6488) and D-1639 wait on Travis; wave 5 next.
- [★★★ 12-26 wave 10, result row built, questions around acts (Travis: Du asks himself what/why/where/how before and after acts)](project_nascence_session_handoff_20261225_224531_integration-wave-10-result-row-questions-around-acts.md) — stage 0 built; plan section 10 and two OFF switches wait on Travis.
- Plan pointers (12-25 backfill): [result record](project_nascence_result_record.md) · [world answers the act](project_nascence_world_answers_the_act.md) · [commitment reader swap](project_nascence_commitment_reader_swap.md).
- [★★★ 12-26 awaiting-evidence read: 68 gated jobs closed, 44 decisions D-1673..D-1717 wait on Travis](project_nascence_session_handoff_20261226_081930_awaiting-evidence-read-44-decisions.md) — rule via /decide-review; two label sheets (J-6229, J-5560).
- [★★★ 12-27 overnight run: jobs and labs, what waits on Travis](project_nascence_session_handoff_20261226_205015_overnight-jobs-labs.md) — read docs/reviews/overnight_run_2026-12-27.md.
- [★★★ 12-28 14 decisions ruled, builds queued J-6737+](project_nascence_session_handoff_20261227_230503_decisions-ruled-parcel-milk.md) — don't re-ask; parcel already delivered.
- [★★★ 12-28 project boxes plan (DuX1 first real test)](project_nascence_session_handoff_20261228_091918_project-boxes-dux1-first-test.md) — walkthrough conversation next; 3 founder questions open.
- [★★★ 12-29 project boxes built and LIVE in launcher](project_nascence_session_handoff_20261229_055726_decide-review-project-boxes-built-on.md) — read open boxes in full; walkthrough unbuilt.
- [★★★ 12-31 letters repeat; correspondent portfolios, D-1746, step 1 built](project_nascence_session_handoff_20261230_225853_du-letters-portfolios-step1.md) — step 2 night notes next.
- [★★★ 12-31 TV launcher + switches file (config/du_switches.env); four switches were off](project_nascence_session_handoff_20261230_231046_flags-report-tv-launcher.md) — unproven on a real Du.
- [★★★ 12-31 portfolios built and on; prompts any-name](project_nascence_session_handoff_20261231_002519_portfolios-built-on-prompts-any-name.md) — no fixed line on who the recipient is; next J-6785.
- [★★★ 12-31 out of nowhere replaces the climate images (commit 12bed444, record only)](project_nascence_session_handoff_20261231_002709_out-of-nowhere-replaces-climate-images.md) — settle size with Travis before switching on.
- [★★★ No imposed imagery on Du's thoughts](feedback_no_imposed_imagery.md) — plain first person plus context, never one bare line.
- [★★★ 12-31 decide review D-1747..D-1755 applied, unproven live](project_nascence_session_handoff_20261231_022312_decide-review-switches-stale-lines.md) — night cap numbers and J-6113 wording wait on Travis.
- Plan pointers (12-31 backfill): [correspondent portfolios](project_nascence_correspondent_portfolios.md) · [TV launcher](project_nascence_launcher_tv.md) · [out of nowhere](project_nascence_out_of_nowhere.md) · [next-start checks](project_nascence_post_restart_checks.md).
- [★★★ 12-31 job runs with Du down; GPU jobs + D-1757/D-1758 wait](project_nascence_session_handoff_20261231_071807_du-down-job-run-gaming.md) — hot model and supervisor stopped.
- [★★★ 01-01 request dispatcher for all model servers (I-0262); lane waits traced](project_nascence_session_handoff_20261231_194612_du-night-switch-check-lane-dispatcher.md) — lane stays on (D-1760); plan not written; transport_manager is a different job.
- [★★★ 01-01 five architectures compared; Du now judges if his act worked](project_nascence_session_handoff_20261231_194644_du-vs-architectures-act-verdict.md) — built, on, unproven live.
