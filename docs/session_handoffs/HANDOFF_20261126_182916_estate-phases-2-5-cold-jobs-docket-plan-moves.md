# Estate method phases 2 to 5 built: reader changes, cold job files, idea and thought docket, plan moves

## Session timing
- **Session started:** 2026-11-26 09:58:10 UTC
- **Last message before wrap:** 2026-11-26 18:29:16 UTC
- **Wrapped:** 2026-11-26 18:29:16 UTC

## Continue with
Goal: finish the estate method (plan `docs/staged/estate_method.md`; read it with `estate.py get estate_method`). First action: `estate.py brief J-5064` (the 10 finished-looking plans that were NOT moved) or `estate.py brief J-5059` (generate the status parts of the three big map files, ruled D-1071). Do NOT redo: the four rulings D-1068..D-1071 are recorded; the 177-item docket is fully worked (do not re-judge it); the 10 moved plans are done. Do NOT change a stage word on the 10 held plans without re-checking code, because the per-plan agent files were in a scratchpad that may be gone. Continuation of `HANDOFF_20261126_101820_estate-method-front-door-cards-map`.

## Summary
The founder answered the four estate questions by questionnaire, then asked for phases 2, 3, 4 and 5 in turn. All four are built, tested and run. Two commits hold the repo side (`ddcefbf0` phases 1 to 3, `d6fb33d1` phases 4 and 5); the tool changes live in the skills folder outside the repo.

## Decisions
- D-1068 (travis): done jobs older than 30 days move to monthly cold files; findings and decisions stay.
- D-1069 (travis): an agent drops the plainly absorbed or plainly not-idea items with a reason; unclear ones go to the founder.
- D-1070 (travis): build the plan move command, test on one plan, then move the 20.
- D-1071 (travis): generate the status parts of ROADMAP, AWAITING_EVIDENCE and skill_index; prose stays as cold reference.
- The four defeaters on those rulings were written by Claude, not the founder.
- Questionnaire answers during Phase 4 (not separate ledger rulings, recorded in F-5816): close I-0071, T-0049, T-0065 as done; keep the 42 real Du ideas and mark them looked at; "I want the dig to reopen eventually" for the 13 archaeology questions (kept open; memory note updated); the 28 maths-batch ideas (I-0026 to I-0053) were double checked first, then 27 dropped and I-0037 kept as job J-5063.
- Design choices made by Claude: `job_queue.py show` keeps the whole row by default (F-5814); no stub is left at a moved plan's old path and links are rewritten in live documents only (F-5817). The founder was told about both and has not objected or confirmed.

## Builds
- Phase 2 (J-5043 done, F-5814): job-run and nurse-rounds briefs start with `estate.py brief J-NNNN`; `findings_log.py show` and `decide.py show` default to a card with `--full` for the row; every ledger list takes `--limit` and `--since` (bare findings and decisions lists show the newest 50); `findings_log.py record` prints one line; `idea_log.py add`, `thought_log.py add`, `plan_state.py init` take `--line` for the card; session-wrap gained the map and check step.
- Phase 3 (J-5056 done, F-5815): `job_queue.py archive` (dry run; `--write --session ID`). 2,321 done jobs moved to `docs/archive/ledgers/job_queue_2026-08|09|10.jsonl`, live file 12.0 MB to 5.2 MB, 0 rows lost. `job_queue_cold_index.json` holds the highest archived id so ids are never reused. Ten readers patched to read cold files too (plan-ledger, plan-compact, plan-state, build_edges, estate, and `scripts/` ledger_id_citation_audit, retention, pending_restart_manifest, scan_nascence).
- Phase 4 (J-5057 done, F-5816): 177 items read whole by six agents. 64 dropped as not ideas, 12 dropped as absorbed, 15 promoted to their plan, 3 closed as done, 27 maths-batch dropped, 56 kept and marked looked at. Open thoughts 138 to 59, open ideas 167 to 124, triage 341 to 120 nominations. New command `estate.py cards look ID.. --note ".." --session ID` restarts an item's age timer.
- Phase 5 (J-5058 done, F-5817): `estate.py move SLUG --to completed|archive|shelf --why ".." [--write --session ID]`. Moved to `docs/completed/`: wood_creatures, actions_expansion, investigative_action_loop_plan, shore_upgrade, thermal_causality, world_store_write_fence, chapter_id_repair. Moved to `docs/archive/`: curiosity_librarian_route, habituation_seed_line_archived, world_shelf_gap_sources_2026-11-18. Moves are logged in `docs/estate_moves.jsonl`; `estate.py get old/path.md` resolves any old path by slug.

## Fixes
- `C:\Users\USER\.claude\skills\estate\estate.py`: `--section 6` used to match any heading containing a 6 and return the wrong section; a number now means the section number only.

## Findings
- F-5814: the text a reader came for is most of a ledger row (briefing 83% of a job row), so short `show` views save little; the big saving is capped lists.
- F-5815, F-5816, F-5817: evidence for phases 3, 4, 5.
- The first card pass (previous handoff) was wrong on about 25 nominations: "absorbed" items were plan origins, "not an idea" items were real questions.
- The maths-batch scripts that "do not exist" do exist in `C:/UDMS/core/math` and `C:/UDMS/scripts`; they were audited in `C:/UDMS/docs/plans/udms_lens_atlas.md`.

## Open
1. The 10 held plans. Blocked on nothing. Next: J-5064 (2 wrong stage words: decoupled_judge_pattern, udms_du_capability_trials; 3 with an open job: train_courier_cargo_ids J-5053, channels_programme J-4931, living_substrate_musings J-4628; 5 unconfirmed: shore_creatures, factory_candidates_from_history, garden_upgrade, maths_method_hints_levels_10_17_DRAFT, dosed_coupling_matrix_items).
2. Big maps generation. Ruled D-1071. Next: J-5059, design section first.
3. Phase 6 (handoffs and reviews index). Next: J-5044, design first.
4. Timescale test from I-0037. Next: J-5063 (isolation required).
5. Transcript rescan against the 37.2% baseline. Gated to 2026-12-11. Next: J-5060.
6. Skill suggestions S-0339 (plan-maintain should report the archive dry run; job-run ledger commits should include `docs/archive/ledgers/`) and S-0340 (estate `find` matches cards only; three plans have no card; dates are UTC). J-5045 (estate skill registration gap) is still open.
7. `/plan-maintain` and the plan index were not run after the plan moves or at any point this session.
8. [OPEN] Whether the founder wants stubs at old plan paths after all. Resolved by his answer.

## Warnings
- `docs/plans/curiosity_goals_dreams.md` holds one uncommitted link rewrite from the plan moves, left out of the commit because another session's edits are in the same file.
- Bare `findings_log.py list` and `decide.py list` now print the newest 50, with a footer. `job_queue.py load()` returns live rows only; anything that needs every job must add `common.cold_job_files()`.
- Never hand-edit `docs/archive/ledgers/*`, `docs/estate_moves.jsonl`, `docs/estate_cards.jsonl` or `docs/map/*`.
- Code comments and ledger rows still cite the moved plans at their old paths, by design.
- The estate, job-queue, findings-log, decide, idea-log, thought-log, plan-state, plan-ledger, plan-compact, build_edges and common.py changes have no test files in the skills folder; the tests ran from a session scratchpad. Backups sit beside each file (`.bak_estate_p2_20261127`, `.bak_estate_p3_20261127`, `.bak_p5_20261127`).
- A job-run has not been run since the brief change in job-run's SKILL.md.
- In this Bash harness a heredoc containing apostrophes or `\\` can fail or be mangled: write scripts with the Write tool.

## Pointers
- `docs/staged/estate_method.md`
- `docs/guidelines/estate_method.md`
- `docs/map/MAP.md`
- `docs/map/triage.md`
- `docs/estate_moves.jsonl`
- `docs/archive/ledgers/`
- `docs/reviews/estate_docket_founder_list_2026-11-27.md`
- `C:\Users\USER\.claude\skills\estate\estate.py`
