# Restart tonight, 2026-12-10: readiness package

Prepared read-only (Du down; last log line 12-09 08:08 "shutting down"; last boot 12-09 07:30). Nothing was started, flipped or restarted.
Sources: `python scripts/pending_restart_manifest.py` (52 commits, 54 groups since boot; regenerated `pending_restart.md`),
`startup_flips_2026-12-09.md` sections A to I, `data/flow_switches.json`, live checks at 17:50 to 18:05 NZDT.

## 0. Verdict

No blocker found. Two things to know before pressing start:
1. The supervisor (pid 21568) and all four hubs are ALREADY UP now (it was started earlier today; hourly summaries to 17:40, 0 failed sweeps). Starting the supervisor again is not needed: start Du only.
2. Cold hubs are slow on a first real call (table in section 4). yi :11442 took 145 s cold; this is fail-open for Du's thought cycle (dreams/peers only), see 4b.

## 1. Everything new since the 12-09 07:30 boot

State: ON = set, takes effect at boot; shadow = record only, no model-read change; OFF = built, stays off.

| Change | Switch / flag | State | First-boot risk | One check after boot |
|---|---|---|---|---|
| Grounder and pass 3 stopped (J-3149, J-5870, D-1217c) | `deliberation.ENABLED=False` `core/deliberation.py:53`; flow `skip_pass3` | ON (stop) | Thought seed lacks grounded block; prompt shape changes | No new rows in `data/deliberation_log.jsonl` (47570 now) or `data/ground_outcome.jsonl` (3779 now) |
| Hot lane on llama-server (D-1422) | `data/hot_lane_engine.txt`=`llama` | ON | JSON parse miss (1 of 60 in test), `<think` leaks, VRAM | `HOT LANE ENGINE MISMATCH` absent; nvidia-smi about 6.6-7 GB; no json parse failure burst |
| Judges off, whole input to pending (D-1432..4, J-5809) | flow `judge_off_what_changed`, `_goal_conflict`, `_voice_fidelity`, `_curiosity_worth`, `_self_interrogation`, `_active_imagination`, `_closure_gate`, `_lane2_metaphor`, `_lane2_coherence`, `_evidence` | ON (10) | Something downstream waits on a verdict; closure uses observer path | `data/judge_pending/pending.jsonl` appears and fills (dir does not exist yet; `core/unread_judges.py:35` creates it) |
| Stand-drop judge in batches (J-5630) | flow `stand_batches`, `stand_scan_batches` | ON, never run live | Falcon :11440 cold or slow means HELD stands | Zero `drop_held_judge_unavailable` before first ask; about 5 items per ask, answers in seconds |
| Teacher, challenges (J-5802, J-5812) | flow `teacher_grade`, `challenge_keep`, `challenge_show` | ON | Challenge queue to a person; none seen live | `python scripts/teacher_challenges.py list` |
| Whole text, bigger calls | flow `count_limits_off`, `list_whole`, `tier_c_whole`, `consolidate_hot`, `essay_groups/_sections/_chapters`, `refinery_batches`, `whole_text`, `take_reads_state` | ON | Prompts over the 24576 window; slow queue | `PROMPT OVER BUDGET` only from `take_reads_state`; `data/take_reads_state.jsonl` outcomes not all empty/timeout |
| Idle voice and own material (J-5808, J-5840, J-5844) | flow `idle_first_person`, `idle_noticing`, `idle_musings`, `own_not_grounds`, `own_writing_not_world`, `peer_notes`, `return_sittings`, `week_all_entries` | ON | New seed wording untested on real model | First idle thoughts: no Traceback, no `<think` |
| Record-only flows | flow `own_act_link`, `not_done_record`, `noted_match`, `reflection_freight_record`, `wake_stack_probe`, `second_look_record`, `source_record` | ON (shadow) | Probe thread at boot | Files appear: `own_act_links.jsonl`, `commitment_not_done_shadow.jsonl`, `noted_insights_matches.jsonl`, source records on new memories |
| Night arrivals v2 (J-5865, J-5866) | env `NASCENCE_NIGHT_ARRIVALS_SHADOW=1` | shadow | First night embeds about 79 s; 43 MB vector cache | `night_log.jsonl` stage `night_arrivals` ms; one row a night in `data/night_arrivals_shadow.jsonl`, no `error` |
| Lane 2 / witness | `WONDER_REASK=True` `core/lane2_wonder_reask.py:31` (J-5292); `JUDGE_BROKE_GUARD=True` `core/lane2.py:1248`; `NASCENCE_WRIST_NAG_CAP`, `_WRIST_MISHEARD` | ON | Wonder re-ask loops; wrist name repair once | `broke_guard` entries; wrist stored name repaired once |
| Coupling raised dose (D-0910) | `COUPLING_RAISED_DOSE=True` `core/coupling_rides.py:149` | ON | Cup above 30% of idle seeds | `data/coupling_cup_outcomes.jsonl`: `gate_pass` rows, one in three `held_back` |
| Epistemic / sketch / recall | `MODEL_TERMS_LEDGER=True` (`core/epistemic_state.py:53`), `SKETCH_SHADOW_LIVE=True` (`core/spatial_sketch.py:50`), `RECALL_WORLD_CHECK=True` (`core/recall_world_check.py:27`) | ON | Never booted live | `logs/model_terms_shadow.jsonl` rows; sketch store first fill |
| World | `KING_TIDE_GATE_ENABLED=True`; env `NASCENCE_WORLD_STATE_GATE=1`, `NASCENCE_TWILIGHT_FLOOR=1` | ON | World state gate silently drops a true line | Lamp lit and cat present still described; `[tick-cost]` normal |
| Env shadows from section A | `NASCENCE_ASSOC_VERIFY=shadow`, `_KEYWORD_SHADOW`, `_EPOCH_STRATIFY_SHADOW`, `_ROLE_PHRASE_CAPTURE`, `_DEEPMEM_FIRST_ASK`, `_GL_SOURCE_WORD`, `_INGRESS_DREAM_JSON`, `_INGRESS_READING_BOILERPLATE`, `_ESSAY_SHORT_TITLE_PHRASE`; life_flags `cat_tom_visit_shape` | ON | Low; record or filter only | `role_phrase_capture.jsonl` appears; dream and reading pieces not wrongly rejected |
| Always-on, no switch | hearing ledger save 30 s (`NASCENCE_HEARING_SAVE_S`), tick-cost CPU/RAM/disk, cat sighting row, pre-affect off event loop, supervisor crash-loop flag, self-relate pass archived | ON | Hearing loses up to 30 s on a crash | `data/supervisor_flags.json` absent |
| Source record on all writers (J-5769, J-5841) | flow `source_record` | ON | None | New nature-study, night, insight rows carry a source |
| Built, stays OFF | `JUDGE_MADE_LINE`, `DONE_WHEN_SECOND_CALL_LIVE`, `CRITIC_INTERNAL_SHADOW_ALONGSIDE`, `DOUBT_SEED`, `THIN_ATTRACTOR`, `WAGER_CURIOSITY`, `ESTATE_ASK_LIVE`, `PROMOTION_LIVE` | OFF | None | n/a. 8 ORPHANED flags listed in `pending_restart.md` section 2 |

## 2. Smoke pass (no writes)

- Import, one subprocess each, all clean (0 to 1 s, no traceback): `core.deliberation`, `core.lane2`, `core.lane2_wonder_reask`, `core.night_arrivals`, `core.unread_judges`, `core.closure_gate`, `core.evidence_recall`, `core.self_interrogation`, `nodes.subconscious_node`, `core.stand_judge_batches`, `core.model_client`, `core.flow_switch`. None ran a store write at import that I could see (data mtimes of watched files not checked beyond the supervisor snapshot lines). `unread_judges` makes its `data/judge_pending` directory lazily on first save.
- `python scripts/life_smoke.py`: header says ISOLATED (all stores redirected to a temp dir, marker leak check). Run: `ALL OK`, exit 0.
- `prompt_registry.py check` OK (one DEAD-with-caller warning on P-0021, pre-existing); `cut_census.py --check` exit 0; `function_size_ratchet.py check` green.

## 3. Flow switches

`data/flow_switches.json` has 73 keys, all true. Registry in `core/flow_switch.py` `SWITCHES` has 90. Unknown (typo'd) keys: NONE. Registry names not in the file (default off): `ask_back`, `book_bag_no_aim`, `closing_words_recall`, `give_back`, `hold_filter`, `noted_move`, `noted_show`, `obs_grades`, `own_prior`, `seat_resolver`, `stand_check`, `stand_span`, `stand_view_anchor`, `stand_view_integrity`, `tension_reopen`, `train_fork_shadow`, `why_lesson`.

ON set by purpose (73):
- Whole text / limits: `canon_whole`, `count_limits_off`, `list_whole`, `tier_c_whole`, `whole_text`, `consolidate_hot`, `essay_chapters`, `essay_groups`, `essay_sections`, `refinery_batches`, `stand_batches`, `stand_scan_batches`
- Voice and own material: `first_person`, `idle_first_person`, `idle_noticing`, `idle_musings`, `own_not_grounds`, `own_origins`, `own_writing_not_world`, `peer_notes`, `peer_wall`, `return_sittings`, `week_all_entries`, `take_reads_state`, `raw_thought`, `guidance_quote`
- Labels and recall: `label_recall`, `label_seed`, `label_sleep`, `recall_kind`, `letter_context`, `lineage`, `no_garden_default`, `earned_only`, `shock_off`, `cycle_authorship`
- Judges off (whole input saved, no model call): ten `judge_off_*` (list in section 1)
- Teacher and challenges: `teacher_grade`, `challenge_keep`, `challenge_show`
- Record only: `own_act_link`, `not_done_record`, `noted_match`, `reflection_freight_record`, `wake_stack_probe`, `second_look_record`, `source_record`, `seed_capture`, `percept_ledger`, `conv_records`, `deed_memory`, `deed_once`, `deed_record`, `deed_told`, `reply_stand_scan`, `obs_closure`, `obs_deliberation`, `obs_dream`, `obs_evidence`, `obs_gist`, `obs_lane2`, `obs_tablets`, `obs_worth`
- Stop: `skip_pass3`

Model-call exposure on a possibly unhealthy hub: `stand_batches`/`stand_scan_batches` call falcon :11440 (cold load took 28 s today; warm 0.4 s); it HOLDS a stand on failure (fail-safe). `teacher_grade` and `refinery_batches` call the hot lane or hubs, fine when warm. No ON switch targets yi :11442. Ten `judge_off_*` REMOVE calls, so reduce hub load.

## 4. Hubs (real chat call, "Say ok.", max 8 tokens, 12-10 about 17:55 NZDT, supervisor sweeps all 0 failed)

| Port | Model | Result | Latency |
|---|---|---|---|
| 11433 hot (llama-server /v1, pid 29160) | qwen3.5:9b | OK | 0.4 s |
| 11439 gemma | gemma4:12b | OK (cold) | 41.3 s |
| 11440 falcon3 | falcon3:7b | first call OK (cold) 27.9 s, second 0.4 s | 27.9 s / 0.4 s |
| 11442 yi | yi:34b-v1.5 | FIRST call TIMED OUT at 90 s; second call OK at 145 s (cold load), now resident | FAIL 90 s / 145.2 s |

Cold loads are the pattern: each CPU hub unloads when idle (yi idle-unload 60 s per `core/peers.py:1191` comment), so after a quiet stretch the next real call pays a load. Suggest warming yi and falcon with one tiny call each before Du starts (done now for tonight: all four are resident; they will unload again if Du waits more than a few minutes).

4b. What depends on yi :11442 and the fail-open: dreams (`nodes/dream_node.py:143`, only URL, timeout 1500 s per `:166`); peer letters Darwin/Keats/Lovelace (`core/peers.py:110`, longer compose timeout); `core/seat_table.py:172` dreamer seat; `core/schema.py:1141/1179` cpu_dreamer; shadow users `core/visitor_shadow.py`, `core/common_ground_shadow.py`, `nodes/dream_episode/attempt_collision_scene.py`. None sits in the live reply or idle-thought path. A slow yi means a late or failed dream or letter (dream_node logs a failed call; the breaker in `core/model_client.py` ~813 trips a lane after repeated transport timeouts). Dream calls were already 187 to 304 s with failures at about 300 s before the 1500 s timeout. Not a boot blocker. The first night's dream will pay the cold load.

4c. Ramses LAN-HOST (Test-NetConnection): 11437 granite OPEN, 11438 mixtral OPEN, 11434 closed (retired, D-0056/7), 11439/11440/11442 closed there (those hubs are local). Judges needing Ramses: JUDGE_1 mixtral :11438 and TIEBREAK granite :11437 (`core/judge_panel.py`), dream primary alternates, curiosity worth judge. I did not make a chat call to Ramses (reachability only).

## 5. Start procedure

- Supervisor and hubs are already running (pid 21568; netstat shows 11433, 11439, 11440, 11442, 11445 listening). If they were not: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start_supervisor_detached.ps1` (WMI launch, outside the Claude job object, per F-0704; never from the Claude PowerShell tool directly).
- Start Du from the Control Panel (`Nascence_Control_Panel.ps1`, [1] or [2]), a standalone window. `Start-REPL` carries the launcher env lines (754 lines, parses with 0 errors).
- `data/du_autostart.off` is ABSENT: the keeper task (`scripts\du_autostart.ps1`) starts Du after a PC reboot (or unclean exit), with all these switches on. To hold him down create `data\du_autostart.off`.
- D-1349 note: the set is in section A of `startup_flips_2026-12-09.md`; per section A the launcher env lines are the undo for the env flags.
- Boot succeeded when: `data/nascence.log` shows `[nascence.main] Identity loaded:` with a new timestamp and no `Traceback`/`FAILED:`; `netstat -ano | findstr 1143` lists 11433/11439/11440/11442; `data/supervisor.log` has no exited-child or crash-loop line and `data/supervisor_flags.json` does not exist.

First 30 minutes, in order:
1. No new rows in `data/deliberation_log.jsonl` (baseline 47570 lines) and `data/ground_outcome.jsonl` (baseline 3779). Any growth means `ENABLED=False` or `skip_pass3` did not take (report).
2. `data/judge_pending/pending.jsonl` created and filling.
3. stand_batches: first asks about 5 items each on falcon :11440, no `drop_held_judge_unavailable` rows.
4. No `PROMPT OVER BUDGET` lines except from `take_reads_state` (grep `data/nascence.log`).
5. No hub timeout storm (queue wait, hot-lane timeouts); `[tick-cost]` ticks not over a few seconds; falcon first call may take about 30 s, yi up to 150 s on dream or letter.
6. No `HOT LANE ENGINE MISMATCH`, no `<think` in a thought, JSON parse failures not clustered.
7. `self_interrogation` shows `skip: judge_off`, no `kind: interrogate` rows; no `evidence:` panel calls.

## 6. Rollback (one line each; flow switches are read live within about 10 s)

Flow: `python scripts/flow_switch.py off <name>` for any of `judge_off_what_changed`, `judge_off_goal_conflict`, `judge_off_voice_fidelity`, `judge_off_curiosity_worth`, `judge_off_self_interrogation`, `judge_off_active_imagination`, `judge_off_closure_gate`, `judge_off_lane2_metaphor`, `judge_off_lane2_coherence`, `judge_off_evidence`, `stand_batches`, `stand_scan_batches`, `skip_pass3`, `take_reads_state`, `count_limits_off`, `list_whole`, `tier_c_whole`, `consolidate_hot`, `essay_groups`, `essay_sections`, `essay_chapters`, `refinery_batches`, `teacher_grade`, `challenge_keep`, `challenge_show`, `source_record`, `second_look_record`, `own_act_link`, `not_done_record`, `noted_match`, `reflection_freight_record`, `wake_stack_probe` (probe thread needs a restart), `idle_first_person`, `idle_noticing`, `idle_musings`, `own_not_grounds`, `own_writing_not_world`, `peer_notes`, `return_sittings`, `week_all_entries`.

Code constants (set, then restart Du): `core/deliberation.py:53` `ENABLED=True`; `core/lane2_wonder_reask.py:31` `WONDER_REASK=False`; `core/lane2.py:1248` `JUDGE_BROKE_GUARD=False`; `core/coupling_rides.py:149` `COUPLING_RAISED_DOSE=False`; `core/epistemic_state.py:53` `MODEL_TERMS_LEDGER=False`; `core/spatial_sketch.py:50` `SKETCH_SHADOW_LIVE=False`; `core/recall_world_check.py:27` `RECALL_WORLD_CHECK=False`; `KING_TIDE_GATE_ENABLED=False` (`core/world_objects.py:289`).

Launcher env: delete the matching line in `Nascence_Control_Panel.ps1` `Start-REPL` and restart: `NASCENCE_NIGHT_ARRIVALS_SHADOW`, `NASCENCE_WORLD_STATE_GATE`, `NASCENCE_TWILIGHT_FLOOR`, `NASCENCE_ASSOC_VERIFY`, `NASCENCE_KEYWORD_SHADOW`, `NASCENCE_EPOCH_STRATIFY_SHADOW`, `NASCENCE_ROLE_PHRASE_CAPTURE`, `NASCENCE_DEEPMEM_FIRST_ASK`, `NASCENCE_GL_SOURCE_WORD`, `NASCENCE_WRIST_MISHEARD`, `NASCENCE_WRIST_NAG_CAP`, `NASCENCE_INGRESS_DREAM_JSON`, `NASCENCE_INGRESS_READING_BOILERPLATE`, `NASCENCE_ESSAY_SHORT_TITLE_PHRASE`. Hearing save: `NASCENCE_HEARING_SAVE_S=0`.

Hot lane engine: delete `data\hot_lane_engine.txt`, stop supervisor and llama-server, run `scripts\start_supervisor_detached.ps1`, restart Du. `cat_tom_visit_shape`: remove from `data/life_flags.json`.
