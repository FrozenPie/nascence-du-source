# Gemini's six "SOTA" ideas checked against the code: five already handled, one lab queued

## Session timing
- **Session started:** 2026-11-20 23:19:02 UTC
- **Last message before wrap:** 2026-11-21 00:04:03 UTC
- **Wrapped:** 2026-11-21 00:04:03 UTC

## Summary
The founder pasted a Gemini side review proposing six engineering tricks and asked to explore all of them, with hybrid or forked variants allowed. Each was checked against the real code, logs and plans. Five turned out to be already solved in the codebase or too small to matter; the one that survived is sampler-layer control on the Ramses hub, now queued as J-4657. Nothing in the repo was changed except the ledgers.

## Findings
- **Sampler control (idea 1), the only live one.** The F-5309 wonder-avoid fault (92 percent empty `{}` replies with the prompt-side avoid line, n=172, vs 44 percent without) is real. The Ramses hub `deploy/ramses/nascence_cpu_server.py` is llama-cpp-python behind FastAPI, but `_gen_kwargs` (lines 354-362) forwards only `temperature`, `top_p`, `num_predict` and `format=json` (as `response_format json_object`, which allows `{}`). So `logit_bias`, penalties and a schema-constrained response cannot reach the model today: F-5464 (verified). Job J-4657 holds the full lab plan: hub patch in the repo copy, token map, arms A to E, kill rule. `WONDER_AVOID_LIST` stays False in `core/lane2.py:422`.
- **KV-cache prefix order (idea 2), dropped.** The idle user prompt shares a median 3.5 percent of its leading text with the previous tick (first part, the mid-thread carry and the rotating opener phrasing, differs on 277 of 278 pairs): F-5465 (inferred). Rebuilt the four real system prompts in an isolated lab. Moving the mid_thread schema and wandering line behind the static rules would save at most 0.3 to 0.4 s per idle tick, under J-2676's 0.5 s kill line: F-5466 (inferred).
- **Router mining (idea 6), no gap.** The "pet in petals" class is already fixed with word-edged regexes (`_resolve_hint_topic`, F-1940; `_dest_cues`, J-0833; `_TEND_RX`). Of 9,402 move rows in `data/hands_trace.jsonl`, 2,517 (27 percent) have no `_dest_cues` hit but are answered by the world as often as cue rows (unanswered 16 percent vs 20 percent): F-5467 (verified). A learned probe also conflicts with the rule that the world answers and never leads.
- **Speculative retrieval (idea 3), low value.** `core.pipeline_stage_shadow` (18 human cycles, below the plan's 30 gate) shows retrieve_memory median 5.0 s of a 67.6 s median wait; bigger stages are recall 11.5 s, reflection 9.9, executive 8.8, wave2 7.9. The live query uses `perception.summary` and the memory router's keys, both LLM outputs, so a prefetch at the thalamic gate is a different query: F-5468 (inferred).
- **Vector index (idea 5), moot.** F-5470 (an isolated lab timing of about 1.1 s for `retrieve`) is superseded: the lab fell back to the legacy path. The live probe `data/retrieve_latency_probe.jsonl` shows 805 of 819 recent rows on `fast+delta` (cached matrix): median 280 ms, p90 962 ms, max 12 s, 53 percent over the 250 ms budget: F-5471 (verified). About 6 calls a day exceed 962 ms and the logged phases do not explain them. Live `retrieve()` is about 0.3 s, so about 4.7 s of the 5.0 s stage is elsewhere (trail 0.41 s in the lab, deep-recall balance, contention) and was not timed live.
- **SQLite telemetry (idea 4), moot.** Every scan Gemini named is bounded: Lane 2 `status()` and `_wonder_asks_today` use `tail_rows(…, 2000)` (12 to 16 ms on a 24.3 MB log), `_deed_ledger_grounded` reads tiny ledgers (1.1 ms), `_update_emotional_signature` and `_load_recurring_patterns` read newest-first. The Windows `os.replace` PermissionError already has a retry in `nodes/subconscious_node.py` (J-2381). Real issue is disk volume (moments.jsonl 708 MB, transport_habituation_shadow 275 MB, geometry_tuples 268 MB, sound_strings_shadow 210 MB), which belongs to `docs/plans/data_store_hygiene.md`: F-5473 (verified).
- Gemini's three framing patterns were partly wrong: the "JSONL gravity well" and "polling over disk" claims are mostly already handled.

## Builds
- J-4657 spawned from F-5464 (lab_experiment, urgency 3). Thought T-0175 logged for this session. No repo code changed.

## Open
1. J-4657 (the Ramses sampler lab). Next action: patch `_gen_kwargs` in `deploy/ramses/nascence_cpu_server.py` with an opt-in whitelist, then the founder copies the folder to Ramses and restarts the hub (not edited in place). Percept texts are not stored in `data/lane2_would_ask.jsonl`, so they must be rebuilt or fresh.
2. The unexplained about 4.7 s inside the live `retrieve_memory` stage. Next action: time `_deep_recall_balance` and the associative trail on the live path (the isolated lab cannot see contention).
3. The 14 legacy-path retrieve calls and the roughly 6 per day over-962 ms tail on `fast+delta` have no established cause (F-5471).
4. [OPEN] Whether the four 200 to 700 MB logs are ever read end to end. Next action: grep readers of `moments.jsonl` (core/buses.py, core/moment.py, core/memory/store.py, core/grounding_injection.py, nodes/inner_monologue_node.py) before any retention change.

## Warnings
- F-5470 is superseded by F-5471; do not quote its 1.1 s retrieve figure as a live number.
- Several uncommitted changes in the tree belong to other sessions (decisions.jsonl, plan_snapshots.jsonl, scripts/_lab_gemini_geometry.py, docs/skill_*); this session did not touch them.
- Lab directories `data/_lab/20261121_123601` and `data/_lab/20261121_124531` were left on disk by `lab_env`.
- Finding IDs F-5469 and F-5472 belong to other sessions.

## Pointers
- J-4657 briefing: `python C:/Users/USER/.claude/skills/job-queue/job_queue.py show J-4657`
- `deploy/ramses/nascence_cpu_server.py:354`, `core/lane2.py:1521` and `:422`, `core/model_client.py:353-371`
- `docs/lab/witness_tick_drop_J-4561_2026-11-20.md` (F-5309 evidence), `docs/lab/hot_lane_prefix_cache_lab_2026-11-18.md` (J-2676)
- `data/retrieve_latency_probe.jsonl`, `python -m core.pipeline_stage_shadow`, `data/idle_prompt_samples.jsonl`
- Plans: `docs/staged/jsondu.md`, `docs/staged/pre_speech_pipeline_latency.md`, `docs/plans/data_store_hygiene.md`
