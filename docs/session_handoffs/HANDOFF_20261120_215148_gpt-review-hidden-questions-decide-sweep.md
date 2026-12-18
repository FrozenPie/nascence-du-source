# GPT architectural review checked, hidden founder questions swept into /decide, 28 rulings

## Session timing
- **Session started:** 2026-11-20 20:56:12 UTC
- **Last message before wrap:** 2026-11-20 21:51:47 UTC
- **Wrapped:** 2026-11-20 21:51:48 UTC

## Summary
Travis pasted a GPT architectural health check of Du (regulatory ecology, shadow-versus-live producer/consumer gaps). I verified its main claims against the live source, mapped Dosed Coupling, fixed the documentation drift it named, and then found that 35 plans carried questions for the founder in prose with no decision logged. Those became decisions D-0945 and D-0946 to D-0974, and a /decide-review ruled 28 of the 31 then open. Follow-up jobs were queued and the code and ledger changes committed as f4cc211e.

## Decisions
All rulings below are by travis, recorded this session through `decide.py rule --by travis`.
- D-0945 flip `follow_line.SETTLE_OVERLAP_SHADOW` to True, log-only (a live gate is a separate later ruling). D-0946 flip gemma4:12b to the live scope_only TIEBREAK seat (option A). D-0947 source free/public-domain audio for the music pieces, and the loose mp3 in docs/ may be used. D-0948 Curiosity Librarian Route downgraded to a reading pointer only.
- D-0949 keep waiting for volume on Phase 1.5 look-recall. D-0950 defer the T4 satisfaction events until the D-0871 shadow rows are read. D-0951 leave identical look-alike items identical. D-0967 identical look wording for confident and unsure matches.
- D-0952 technical positioning audit Phase 1 (reliability) first and Phases 1-6 approved. D-0953 internal only, not a publication. D-0954 lab benchmarks only while Du is down.
- Drawing hand: D-0955 Du learns to shape the prompt dynamically through a school lesson with gradable output (custom answer, logged verbatim); D-0956 hand first but look at the eye now because a model that sees pictures already exists (custom answer); D-0957 no content limits; D-0958 Du may delete his drawings (gone from the study, archived for the founder); D-0959 write our own copy of the PantryManager image pattern with no cross-project imports.
- D-0960 Living Substrate: one more synthetic round with a harder task and a non-ceiling control. D-0968 synthetic-first acceptable. D-0969 free-standing lab.
- D-0961 flip `VALENCE_RANK_SHADOW` at the next restart. D-0962 shelve PG42218 Maori Religion and Mythology as is. D-0963 fetch whatever shelf books are useful for Du without a per-title check (custom answer). D-0964 train fork/prove/disprove/merge step (iv) in the live loop as shadow only.
- D-0965 remove `docs_site/` (Docusaurus) from the repo. D-0966 revert the large-shift Phase 4 re-seed keys to the constructed seed. D-0972 tune the idle freight bus weights. D-0973 deeper benchmark gold banks may run whenever Du is stopped, no approval needed, a job run may trigger it. D-0974 wait for the Phase 0 per-frame check before the real microphone.
- D-0913 approved the model-drafted maths method hints for levels 10-17 as authored.
- Deliberately not ruled: D-0970 (Lane 2 hidden salience lean; Travis wants a dedicated Lane 2 session) and D-0971 (World Ledger ask live consumer; he leans live but wants the consequences first).

## Builds
- Documentation drift fixed, comments and docstrings only, by a background agent and checked by me: `core/homeostasis.py`, `core/stream_drive.py`, `core/drowsy.py`, `core/transport_manager.py`, `core/sound_knowledge.py`, and one comment in `core/orchestrator.py`. `python scripts/function_size_ratchet.py check` stayed green and `prompt_registry.py check` is clean.
- Committed as f4cc211e: those six files plus `docs/decisions.jsonl`, `docs/findings.jsonl`, `docs/job_queue.jsonl`, `docs/session_events.jsonl`. The ledger files also carry other sessions' appends.
- Hidden-question sweep: a script found 35 plans whose `next:` line or Open-questions heading asks the founder something with no open decision. Five read-only agents (workflow wf_c8bac8b1-83e) drafted decide-ready questions; 18 plans turned out to have stale prose only, and 29 questions were drafted. Eighteen clear ones and eleven "unsure" ones were opened by me serially.

## Findings
- F-5439 (verified): GPT's main claims hold. Idle Allocator `shadow_tick` is fed only boredom streak, dissonance and arousal and never the actual choice (`nodes/inner_monologue_node.py:3042`). `TRANSPORT_LIVE = False` and `orchestrator.py:3606` calls `dispatch_tick()`, which only logs. Lane 2 does not call `frontier.note_question()` (`core/lane2.py:286`). `AST_CONTROL` gates both arms in one flag (`core/attention_schema_loop.py:267`) but J-4421 already logs each arm's contribution separately. Ghost MemoryIndex being empty in the live process was already documented (`core/ghost_tuples.py:18-20`, J-3306). Prism does seed Frontier (`core/curiosity_queue.py:285`).
- F-5441 (verified): Dosed Coupling map. Only two paths deliver to cognition: Witness cup into the idle thought seed and Witness bucket into Climate. The climate/ledgers/hub probes and `si_would_ride` return nothing, and stream, deliberation and follow publish with no reader. Of 17,453 Witness cup reads in `data/coupling_rides.jsonl` only 27 carried a value, and none on any day from 11-14 to 11-21. The cause is not established; J-4626 investigates.
- F-5445 (verified): the stricter-settle replay reproduces (threshold 0.15 rejects 21 of 23 hand-no closures and keeps 12 of 14 hand-yes) but is in-sample with a narrow 0.13-0.16 band, rejects 36% of "partly", and flipping the flag only logs; no code keeps a line open. Only 4 closures exist after the 48 graded.
- The decision ledger had only 2 open decisions while 35 plans held prose questions, which is why reviews felt like more hidden questions kept appearing.

## Open
1. J-4626: why the Witness cup is empty since 11-14 (read-only analysis). Next action: run it; also check Du uptime, since Du's log stopped around 08:21 on 11-21.
2. D-0971 stays open. J-4629 analyses the consequences of making the World Ledger ask a live Memory Service consumer. Next action: read its report, then rule.
3. D-0970 stays open; J-4645 prepares a Lane 2 connection session agenda. Next action: run a window dedicated to Lane 2.
4. Follow-up jobs from the rulings, all queued this session: J-4630 (copy approved maths hints into `core/math_drill.py`, raise `HINT_AUTHORED_MAX_LEVEL` 9 to 17), J-4631 (settle flag), J-4632 (valence rank flag), J-4633 (gemma tiebreak seat), J-4634 (music audio), J-4635 (drawing hand Phase 1 design), J-4636 (drawing eye audit), J-4637 (second shelf fill), J-4638 (remove `docs_site/`; archive a zip first), J-4639 (revert re-seed keys), J-4640 (freight bus weight tuning), J-4641 (benchmark gold banks, only with Du down), J-4642 (train step iv live shadow), J-4643 (audit Phase 1 reliability), J-4644 (Living Substrate synthetic round). Next action: `job_queue.py next` or `/job-run`.
5. Idea I-0189: revisit shelved tuple, geometry and ghost-tuple work as raw material for a predictive-modeling node. Next action: an inventory of what was shelved and why (plan files `geometry_tuple_index`, `cognitive_geometry`, `strings_and_sheets`, `tuples_in_a_new_light`).
6. The check that fails when a plan's `next:` line asks the founder something with no open decision is not built. Next action: add it to plan-state lint or `/plan-maintain`.
7. Eighteen plans have stale founder-flavoured `next:` lines for questions already ruled (for example `t4_watershed`, `prompt_seat_routing`, `jsondu`, `tuples_in_a_new_light`, `dosed_coupling_raised_dose`). Next action: a plan-state cleanup pass.
8. Not checked from the GPT brief: the Memory Service multi-slot retrieval use, the Prism question-to-resolution chain, Ignition Promotion, and the regulatory interaction audit (Climate, Homeostasis, Arousal, Somatic, Stream Drive, Attention Vector, Idle Allocator). The agent that fixed docs did not open `arousal.py` before writing that Arousal reads the protoself; that line in the homeostasis note is unverified.

## Warnings
- The shared tree has about 50 uncommitted modified files from other sessions. I committed only my own files by explicit path and ran no git stash, reset or checkout.
- The first rule for the music job: `docs/06. Just the Way You Are.mp3` is commercial music. Travis allowed using it, but keep it out of any public repo.
- Rulings are recorded only. No flag has been flipped and no restart done; every flag-flip job is restart-gated.
- Findings F-5439 and thought T-0168 were logged early without the full session pass-through and may be missing from the rollup. One `decide open` (D-0968) failed its memory-edges sync with a PermissionError but the decision was created; a `/plan-maintain --session` pass was run afterwards.
- Du's `data/nascence.log` last line was 08:21 on 11-21 while the clock read 10:01, so Du may be down; check before reading recent Lane 2 counts.

## Pointers
- Ledgers: `docs/decisions.jsonl`, `docs/findings.jsonl`, `docs/job_queue.jsonl`, `docs/ideas.jsonl`, `docs/thoughts.jsonl` (T-0168).
- GPT source brief: the handoff text pasted at the start of this session (not saved as a file).
- Draft questions and held lists were written to this session's scratchpad (drafts0.json to drafts4.json, held_unsure.json, hidden_q2.json) and may be cleared.
- Plans touched: `docs/staged/follow_line_stricter_settle.md`, `docs/plans/emissary_lane2.md`, `docs/staged/drawing_hand.md`, `docs/staged/living_substrate.md`.
