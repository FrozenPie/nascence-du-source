# Plan close-out pass: 14 plans closed or corrected, stale blocks repaired, three small builds, hands plan state fixed

## Session timing
- **Session started:** 2026-11-23 03:42:02 UTC
- **Last message before wrap:** 2026-11-23 05:21:41 UTC
- **Wrapped:** 2026-11-23 05:21:42 UTC

## Summary
Travis asked for the plans closest to finished, and we worked through about 40 plans in batches, checking each plan's own `next:` line against the real code, flags, job ledger and data before touching it. Eleven plans were closed (shipped, retired or superseded), ten stale blocks were repaired (including the wrist, code and drawing hands), and three small builds were done in three child sessions. Everything was committed as `ebd602bf`; Du is still down and has not restarted.

## Decisions
No `/decide` rulings were made this session, and nothing was ruled in Travis's name. Two decisions were opened by a child session for him to rule: D-1020 (regulatory loop candidate 1) and D-1021 (candidate 2). Both are OPEN and point at `docs/reviews/regulatory_loop_candidates.md` sections 1 and 2.

## Builds
- J-4745 done: both `scripts/_test_J2988_drill_graders.py` and `scripts/_test_J3357_wave_d_imn_edits.py` now stub `core.activity_memory.record` and `core.competence.record_drill_accuracy`. Verified: both exit 0, no guard refusals, `data/logs/db_fence_shadow.jsonl` still 14 rows, `data/memory/nascence.db` md5 unchanged. `_test_J3357` also had a stale pin (`HINT_AUTHORED_MAX_LEVEL == 9`, raised to 17 by J-4630), fixed to 17.
- `MIX_SHADOW` flipped to `True` in `core/soundscape.py` (D-0870, Travis ruled 2026-11-18 "flip at next restart"; Du was down so it was done before boot). `scripts/_test_j4346_soundscape_mix_shadow.py` updated and passes. UDMS dossier called first: LOW risk, PURE_SCALAR_TWEAK.
- Child session "dreamer-ram-guard" (`local_df918330-218a-434d-94eb-e01ab8ba8eff`): applied `docs/staged/J-4350_dreamer_ram_guard.patch` to `deploy/ramses/nascence_cpu_server.py`, default OFF, plus `scripts/test_ram_guard_before_load.py`. I ran the test: ALL PASS. Follow-up jobs J-4937 (launch dreamer hub in shadow with `--min-ram-load-gb 24 --ram-guard-shadow`) and J-4938 (read the hub log for the D-0761 week) are open.
- Child session "restart-manifest" (`local_71033e6b-7510-468e-ad8a-e1e5a852ca30`): built `scripts/pending_restart_manifest.py` and `scripts/_test_pending_restart_manifest.py`; I ran the test: ALL PASSED. Filed S-0337 (plan-maintain step suggestion) and J-4939 (re-run after the next boot).
- Child session "reg-loop-phase1" (`local_213df4ac-a32c-4385-ae84-65dec2a4f34f`): wrote `docs/reviews/regulatory_loop_candidates.md`, applied the F-5495 correction (Somatic is not live) and opened D-1020 and D-1021.
- New read-only lab scripts: `scripts/_lab_thermal_comfort_heed.py` (F-5602) and `scripts/_lab_valence_rank_review.py` (F-5603).

## Plans closed
- Shipped: `world_store_write_fence`, `channels_programme`, `thermal_causality`, `maths_method_hints_levels_10_17_DRAFT`, `train_courier_cargo_ids`, `chapter_id_repair`, `investigative_action_loop_plan`.
- Retired: `curiosity_librarian_route` (D-0948 downgrade; defeater kept).
- Superseded: `world_shelf_gap_sources_2026-11-18`, `dosed_coupling_matrix_items`, `living_substrate_musings`.
- Jobs closed: J-4521 (stale in_progress), J-4727 (no-op under D-0993 option d), J-4343 (covered by J-4637 / F-5519).

## Findings
- F-5602 (verified counts, inferred rate): in `data/hands_trace.jsonl` there are 60 acted lamp or candle lightings and 7 acted "light the fire" acts, with no lamp in the fire-lit measure. 92 of 923 comfort calls (10.0 percent) were followed by a matching act within 30 minutes: cold_study 9/264 (3 percent), low_fire 0/26. The 30-minute window and act matchers are my heuristic.
- F-5603 (verified counts): the valence rank shadow fails its graduation test. Over 58 rows with |mood| at least 0.3, the top 5 holds 48 congruent vs 5 incongruent valenced items under the live order and 69 vs 36 under the shadow order. Cause is the formula in `core/valence_rank_shadow.py` line 12: bonus is positive for any valenced fragment, even opposite-sign, and zero for the 72 percent without a valence. Small N for positive moods (4 rows). This is Claude's numeric read, not a text read. J-4940 (open) redesigns the bonus; the plan does not graduate.
- The pattern across this whole pass: plan-state `next:` lines are often stale in a specific way, "flip flag X at next restart" when X is already True and committed (follow_line_stricter_settle, common_ground, wood_upgrade, lod, valence) or "build Y" when Y's job is done. A plan-state check that greps whether the named flag is already True and the named job is already done would catch it cheaply. Not filed as a skill suggestion yet.
- The three hands (wrist device, code hand, drawing hand and eye) were built, merged and set live in `Nascence_Control_Panel.ps1` by commit `e0ce97bc` earlier on 2026-11-23, but their plan docs still said "STAGED, design only, nothing built". Corrected to `partial` with the exact built and unbuilt phases. None has run in a live Du process yet (handoff `HANDOFF_20261123_033136_wrap-coverage-check-and-hands-go-live.md` says so).
- error_pathway: `data/logs/reply_discharge_shadow.jsonl` now exists but has 1 row (stale=True) against the 40 J-2577 needs. Not closable until Du runs.

## Open
1. Restart Du from the Control Panel (F-0704) and watch the first hours. This unblocks about a dozen read jobs. Next action: restart, then `job_queue.py list` for READY gated jobs and run `python scripts/pending_restart_manifest.py` for the boot manifest.
2. `affect_drives_item_d_satisfaction_normalisation`: its env var `NASCENCE_SATISFACTION_NORM_SHADOW` (`core/satisfaction.py:211`) is not set by any launcher, so it will log nothing at the next boot. Blocked on Travis's OK to add it to `Nascence_Control_Panel.ps1` (D-0871 ruled shadow-only). Next action: ask, then add one line.
3. D-1020 and D-1021 open for Travis; the plan `regulatory_loop_closure` ends when he rules them.
4. Read jobs waiting on live time or rows: J-4931 (wind-on-skin, flip `WIND_SKIN_SHADOW` at restart, read after 14 live days), J-4932 (look graduation, tended share was 0.47 against a 0.50 defeater), J-4933 (hand-grade 30 settle_overlap rows, 19 now, needs a reader other than Claude), J-4934 (wood ledger after about 14 live days), J-4935 (mix shadow at 200 rows), J-2562 (common ground at 7 rows, 3 now), J-2577 (error pathway at 40 rows), J-4278 (lod blind judge, needs model hubs, then a decide).
5. J-4936 (design a non-topic-circular freight usage metric, no restart needed), J-4940 (redesign the valence bonus, no restart needed), J-4937 and J-4938 (dreamer RAM guard shadow launch and read), J-4939 (manifest re-run after boot).
6. Ideas filed, no plan yet: I-0207 (sight refit, deferred by design) and I-0208 (about 105 gists and 2,114 fragments left by F-2093).
7. Candidates looked at and not done: `ambiguity_window` (needs a founder ruling plus a flip-and-read job), `cat_overhaul_litter_wording_DRAFT` (J-4523 can be closed, but the four lines need Travis to approve), `prompt_program` (its `next` and section 4 are stale; fix via `plan_state.py note`), `conversational_redirect` (Travis must choose: build Phase 1 per D-0440 or park), plus the not-closable-today set (perceptual_identity, real_hearing, prompt_seat_routing, prompt_writer_llm, literal_will, prompt_manager, pre_speech_pipeline_latency, emissary_lane2, nature_observation, affect_drives_item_e).
8. The hands' known issues from the earlier handoff still stand: false wakes restart the wrist interview, drawing under hub contention is unmeasured (J-4730, J-4725), and D-1005 (CPU budget) is open.

## Warnings
- The commit `ebd602bf` deliberately excluded: `public_repo` (nested repo, push is J-4929 and needs Travis), the regenerated `docs/reviews/plan_*` audit reports and `docs/plan_snapshots.jsonl` (generated by earlier `plan-maintain` runs, not this session), three untracked handoffs from earlier sessions (`HANDOFF_20261122_200326...`, `..._200607...`, `..._200939...`), and the `.bak` files. They are still uncommitted.
- The ledger files committed (`docs/job_queue.jsonl`, `findings.jsonl`, `decisions.jsonl`, `ideas.jsonl`, `session_events.jsonl`, `skill_suggestions.jsonl`) also carried other sessions' earlier uncommitted appends.
- The rollup in this session only shows events logged with `--session`; J-4940 (spawned from F-5603), the three child sessions' jobs and decisions (J-4937..J-4939, S-0337, D-1020, D-1021) were created without this session id, so they are described here from direct checks, not from the rollup.
- Two plans were closed on scope calls Travis may want to veto: `channels_programme` (closed on its Phase 1 scope while wind-on-skin is built but flag-off, tracked as J-4931) and `thermal_causality` (closed although the comfort-call heed rate is only 10 percent, which is a finding about the channel, not a build gap). Setting either back to `partial` is one `plan_state.py set` call.
- The valence shadow instrument is already running as built; changing its formula (J-4940) restarts its evidence.
- Subagent reports were spot-checked, not fully trusted: I confirmed flags, job and decision states, the 19 settle_overlap rows and the J-4343/J-4637 title match myself, but did not re-verify every line they reported. The agent's "A-opening share" check for `sleep_dream_redesign` could not be computed [OPEN].

## Pointers
- `docs/reviews/pending_restart.md` and `scripts/pending_restart_manifest.py` (what the next restart carries).
- `docs/reviews/regulatory_loop_candidates.md` (for D-1020 and D-1021).
- `docs/session_handoffs/HANDOFF_20261123_033136_wrap-coverage-check-and-hands-go-live.md` (the hands go-live state).
- `scripts/_lab_valence_rank_review.py` and `scripts/_lab_thermal_comfort_heed.py` (re-runnable evidence).
- Commit `ebd602bf`.
