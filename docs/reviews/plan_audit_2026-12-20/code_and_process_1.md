# Plan audit: code and process, part 1 (2026-12-20)

Read-only audit of 8 plans. Labels: [V] verified (file opened or command run this session), [I] inferred, [U] unchecked.
Ledger claims cited by F/D/J id were read in the ledger, not re-measured, unless said otherwise.

## Across the group (short)

- Six of the eight plans are behind the code or the ledgers somewhere: J-4350, jsondu, factory_flow, ramses, data_store_hygiene (Part B text), pre_speech (says J-6145 unmerged).
- [V] Disk: `df` shows C: 953 GB, 113 GB free (about 11.8 percent). D-0156's own revisit condition is "free disk falls below 15 percent despite the rule". It is met now. No plan here says so.
- [I] Three plans are stuck for the same reason: the evidence they wait for needs longer boots or more human arrivals than happen (data_store_hygiene, pre_speech, and in part ramses).
- [V] Incidental: the supervisor killed and relaunched the hot llama server at 10:46 on 12-20, during this audit (supervisor_events.log: two 10 s read timeouts, 23.6 GB RAM free). I made no local model calls. Cause not investigated.

## data_store_hygiene

**Meant to do.** Stop hot loops parsing 60 MB JSON every 5 s (Part A: light side files), and give backups, snapshots and lab copies a retention rule (Part B).

**Now.**
- [V] `SUBC_LIGHT_READ`, `FRONTIER_LIGHT_READ`, `PURSUITS_LIGHT_READ`, `RETENTION_BOOT_ROTATE`, `LAB_SWEEP_BOOT_APPLY` are all True in code. Light files are being written today.
- [V] Boot sweeper and 7-day purge run by themselves (nascence.log 12-18 00:43: purge deleted 7.10 GB; 12-19: nothing to do). The plan's Part B text ("boot path never deletes", J-0943 by hand) is superseded by D-0242.
- [V] Sizes: data/_lab 33 GB, data/_trash 15 GB, data/backups 32 GB (18 `.db` files, newest 1.6 GB; 8.9 GB at ruling), _snapshots 2.8 GB.
- [V] The original problem file shrank: subconscious_state.json is 2.2 MB now (re-seeded 09-28). pursuits_active.json is 38 MB (9 MB when the plan was written), so the growth moved.
- [V] light_sidecar_shadow.jsonl has 10 `fallback` rows (up to Nov 25). F-1448 had read zero. Rare, not read further.

**Tests and results.** Light reads agreed with heavy reads before each flip (F-1212, F-2647). Climate's own tick is about 19 ms now, was 158 ms (F-2522). Off-loop sweeps cut late wakes a lot (F-2765). The lag floor is attributed: largest parts were on-loop SQLite and JSON reads (F-2541, F-2542), then fixed. The 1 to 2 minute freezes are a SQLite query shape that stalls under CPU-hub load (F-2568).

**Open.** J-2242 (needs a boot of 108 h), J-2645 and J-2651 (3100 heartbeat rows in one boot). [V] 29 boots in du_uptime_samples.jsonl, longest 37.5 h; heartbeat rows run about 76 an hour, so 3100 rows needs about 41 h. None has been reachable so far. D-0216 is still on HOLD.

**Hard problem.** A single-process event loop that does file and database work inline, on a box whose memory bandwidth the local models saturate. Each fix finds the next one. Waiting for a 4.5 day boot to test a creep knee looks unworkable while Du restarts every day or two; a synthetic long-run would be needed.

**Overlaps.** ramses_second_tier and J-4350 (CPU hubs cause loop stalls, F-2568); pre_speech (same loop); jsondu (size and layout of stores); god_function_split (both live in the idle thought).

**Answers for others.** F-2568 (hub contention turns a 2 s query into 30 s) bears on pre_speech's unexplained lane waiting. F-4615 (free RAM under 2 GB caused slow probes) bears on J-4350.

## ramses_second_tier

**Meant to do.** Use the idle hardware on the second PC (Ramses) and put stations on the right hardware.

**Now.**
- [V] HTTP GET /api/tags on Ramses answers on 11436, 11437, 11438, 11441, 11444.
- [V] Real traffic since 12-17 (llm_latency.jsonl): 11441 7,620 calls (5 fails), 11444 391 (9 fails), 11437 6 (0), 11438 160 (0 fails, all from `main`, i.e. scripts, not a production node).
- [V] The Witness ticks on :11444 deepseek-r1:7b (126 of 126 ticks since 12-19). `LANE2_PAUSED = False`.
- [V] Tiebreak is Ramses :11437. JUDGE_1 and JUDGE_2 are both local falcon :11440. Dreamer is local :11442 (Gemma 26B).
- [V] The plan's section 5.6 "standing layout" table is stale: :11438 is no longer commitment defeater or dream primary, and :11444 is not "not live".
- [V] The plan says the grounder "stays on :11440 until a re-measure of :11438". The grounder is not running at all: `core/deliberation.py` `ENABLED = False` (D-1217, 12-10). Moving it back is moot unless that is reversed.

**Tests and results.** Model fitness labs (station matrix, Witness lab 0.932 deepseek vs 0.875 command-r7b, dream arc evals). F-6137: :11438 transport failures fell from about 80 percent to about 1 percent after 11-26. F-2871: the grammar flag did not explain the sitting-judge release rise. F-6896: both judge seats are one model on one hub.

**Open.** J-4928 (needs Travis: token cut-off on :11444, Mixtral quant, DIMM layout). J-4657 (needs hands: sampler options on the Ramses hub). The repo copy of the hub server has changes not deployed to Ramses (F-2494). Phase 3 "signal box" was never scoped.

**Hard problem.** Nobody allocates calls to hardware. The plan froze the layout (D-0101) instead. A second real problem: the judge panel was built to use two model families and now runs both seats on one model. That is not in this plan's plan-state.

**Overlaps.** decoupled_judge_pattern, lane2_the_witness, pre_speech (hot lane only), data_store_hygiene and J-4350 (local CPU and RAM).

## J-4350_dreamer_ram_guard

**Meant to do.** Stop the yi:34b dreamer loading when RAM is low, and stop the supervisor killing a hub that is only starved.

**Now.**
- [V] Part (a) is live code: `HOST_STARVED_RAM_GB = 2.0`, `_host_starved` in scripts/supervisor.py.
- [V] Part (b): `_ram_guard_before_load` is in both hub server copies; default off.
- [V] No `RAM-GUARD` line in nascence.log. `data/dreamer_engine.txt` is empty or absent, so the dreamer is Gemma on llama-server and the yi guard cannot apply.
- [V] D-1520 (travis, 12-15) ruled A: retire J-4937 and J-4938, keep the code off. Both jobs are done. The plan still says "next: J-4937 apply the patch" and lists D-1520 as open. The plan is stale and can be closed.
- [V] Judge idle-unload 300 to 120: not done. judge2 is still 300 s; judge1 is now resident.

**Tests.** scripts/test_ram_guard_before_load.py, 17 checks (claimed; [U] not re-run). No live read ever ran.

**Hard problem.** RAM headroom with several resident models. It is not solved, only moved: J-5938 records 0.7 GB free with all servers and Gemma awake (decision deferred, D-1495). llama-server has no such guard. [V] Since 12-11 the events log shows 2 slow probes with under 2 GB free (12-11, both passed); 27 GB free at audit time. D-1520's revisit condition (hub restart under 2 GB) is not seen in the lines I printed.

**Overlaps.** ramses, data_store_hygiene, sleep/dream plans, J-5938.

## factory_flow_plan

**Meant to do.** Treat every prompt and script as a factory with a product; stop outside or model text entering Du's thought as his own; audit judges; make DuX1 the product store.

**Now.**
- [V] data/flow_switches.json: 108 of 109 entries are true (one false). Plan says 33. The file now holds many later switches too.
- [V] Still absent (off): obs_grades, own_prior, hold_filter, stand_span, tension_reopen, ask_back. `own_why` is on (J-6046 done).
- [V] The grounder leak (F-6298) is closed by switching the grounder off (D-1190 ruled "observer now, own act as goal"; D-1217 then stopped it). The plan still says D-1190 is open.
- [V] `prompt_registry.py check` prints OK (4 rows warned for no resolved caller). `cut_census.py --check` green (120 against baseline 126).
- [V] DuX1 as product store: only lab writers exist. No `data/dux1n/`, no production caller of the write door.
- [V] The plan's data links point to docs/completed/*.jsonl; the jsonl files are in docs/staged/. The history file it names does not exist in docs/plan_history.

**Tests.** F-6306 (switches off: no behaviour change, two review passes). F-6677: hold_filter did nothing as built, fixed, still off. F-7009: post-boot read, log switches writing, held rows carry correctly. F-7051: 54 judge charters done. D-1193 to D-1213 answered. [U] No read of whether any ON switch changed what he thinks or says; the founder skipped the all-off baseline (F-6559), so there is no clean before/after.

**Open.** J-5737 (stand_span evidence), J-5739 (tension_reopen on fresh pairs), J-5387 (design talks: self judge, school judge and Visitor, needs Travis), J-5425 (own-act claim returns, the "goal" half of D-1190). Writers W2 to W4 and Phase 3 reader not built. hold_filter flip is Travis's.

**Hard problem.** "Information reaches him only through his own acts" against a system where almost every useful signal is a model or a script writing into his prompt. Labelling (D-1191) is the compromise. Judging whether he is better for it has no readout by design and no baseline. About 100 switches flipped in batches cannot be attributed individually. [I]

**Overlaps.** jsondu (its store), judgement docket, decoupled judge, teacher_grade, own_act_grounding, sleep_as_a_mode, god_function_split (new behaviour goes through the same `_think`).

**Answers for others.** F-6975/F-7132 (record-built pair reading parses 260 of 260, no better than prose) answers jsondu's first-consumer question of form. D-1473/D-1532 (his own models' judgments are his thought) changes jsondu's hidden-assessment rule.

## god_function_split

**Meant to do.** Split `_think` and `_run_cycle_impl`. Re-cut to: freeze growth, build an equivalence harness, count structure-caused bugs; split parked.

**Now.**
- [V] Ratchet green: `_think` 3,544 lines, `_run_cycle_impl` 1,463, both under the 11-20 baselines (3,598 and 1,525).
- [V] undefined_name_check: both clean. nodes/idle_thought/ has 39 entries. 52 `seed_parts.append` remain in the node file; 81 commits to it since 11-20.
- [V] think_equivalence.py exists (743 lines), J-5426 and J-6199 fixes merged.
- [I] So the freeze works: growth has reversed while features kept landing.

**Tests.** F-5127: 9 of 69 past defects structure-caused (about 14 percent), all in `_think`. F-5732: old-vs-old identical, controls differ, 48 percent of lines covered. F-6376: first real use, identical with three switches off. F-7266/F-7269: it was not deterministic in one scenario, then fixed.

**Open.** The reopen gate is "harness used on real edits and catching the same class". [U] Nobody keeps a count; I found F-6376, F-6796 and the prompt-manager use (F-7266) as uses, and no recorded catch. F-6359 is one further retry-loop defect found after the count. D-0877's defeater (is 14 percent "material"?) has not been put to the founder.

**Hard problem.** No offline harness can prove a move safe for blocks it cannot fire, and the code fails open. As framed (prove byte-identical over 3,500 lines) a full split is not provable; block-by-block moves are.

**Overlaps.** test_coverage_characterisation (cycle harness), prompt manager, factory_flow.

## jsondu (DuX1)

**Meant to do.** A new format for claims, links, several ratings per thing, revisions; a tool for writing and linking what the old stores cannot (founder 11-30), not better retrieval.

**Now.**
- [V] S0, S1, S2 done in the lab (J-5945, J-5950, J-5951). S3 live write door `core/dux1n_door.py` is built and merged (J-5946 done, commit 6f04ef03) with switch `dux1n_door` OFF. The plan says S3 is "on hold" and "next: S0". The plan is stale.
- [V] Nothing in core/ or nodes/ calls `submit()`; no data/dux1n/. No reader in Du.
- [V] Related record-only side store is on: `creation_facts` switch true, 6,565 rows in the memory DB, written "with dux1 in mind".
- [V] Next chain: J-6072 (wire night pair reading, needs input), J-5986 (flip, needs hands), J-4742 (source change rate, open), J-5203 (tiering guard, needs input).

**Tests.** F-6938: native form passes the speed bar after a reader fix (35 microseconds per links lookup at 5M links). F-7056: encoding sizes. F-6108: cat sighting writer. J-5219: no relation passes the held-out retrieval gain rule. F-7240: near-duplicates, 12 to 23 percent "same thought" at cosine 0.95 and over, no rule reaches 80 percent (D-1550: exact match only). F-6904: model pair reading has untrustworthy polarity and useless confidence. F-7277: no gate judge takes unperceived world truth. [U] The 192 + 118 tests were not re-run.

**Open.** S4 to S6. The founder's section 6 questions on sleep_as_a_mode that J-6072 waits on.

**Hard problem.** The store is ready before anything has a reason to read it. Its value depends on good links, and the only automatic link maker tested so far is not reliable on for/against (F-6904). Retrieval gain has not appeared (J-5219), which the founder says is not the aim; then the pass test is "a question it can answer that was not possible before", and no live consumer asks one yet. [I]

**Overlaps.** factory_flow (W2 to W4), sleep_as_a_mode 3.8, record_built_prompts, cat_dux1_subject, geometry tuples, data_store_hygiene.

**Answers for others.** F-7240 answers any plan wanting cosine-based dedup (memory reclaim, consolidation): it is not safe. J-5219 answers plans hoping typed links improve recall: not shown.

## pre_speech_pipeline_latency

**Meant to do.** Cut the roughly 73 s from human arrival to Voice start without changing what he says.

**Now.**
- [V] Phase 0 shadow on (`ENABLED = True`): 55 cycles in pipeline_stage_shadow.jsonl, last 12-18 18:13.
- [V] Recomputed: median wait 76.9 s over all 55. Critic retried 1 of 55. Stage medians: reflection 12.6 s, recall 13.5 s per pass (36 passes), executive 10.0, voice 9.6, wave2 8.3, buffer 6.2, retrieve_memory 5.0, perception 4.7, critic 4.4.
- [V] `REFLECTION_HEDGE = 2`, unchanged.
- [V] Two cheap changes are on in the launcher: `NASCENCE_FAREWELL_FAST_POOL=1`, `NASCENCE_RECALL_PREWARM=1` (the call is in orchestrator.py:575). No `[assoc] prewarm:` line found in nascence.log, so the prewarm has not fired visibly. The plan header still says J-6145 is unmerged and "no levers built"; it is merged and on.
- [V] llm_latency rows carry server timing again (`pe_s`, `ec_s` on the last row), so the gap noted after 12-11 seems closed [I].

**Tests.** F-5965: the Critic never rejected, caps not binding; levers 1, 2, 3, 6 have no data. F-6609 / D-1312: keep two drafts. F-6984: lane-waiting rise did not hold. F-7142, F-7162: no retrieval part worth moving. F-7165: farewell fast path 774 ms against 1663 ms (one case). F-4711 to F-5957: an earlier fix did not shorten retrieval.

**Open.** J-6031 (third read; gate 80 rows, 55 now). D-1096 (no hold on background calls).

**Hard problem.** The wait is a serial chain of five or six model calls on one card. Trimming gives seconds, not the tens of seconds wanted, without changing how he thinks. As framed ("faster with no change to quality") it has no large lever left in the data. Measurement is also starved: few arrivals, many of them the quit message. [I]

**Overlaps.** speech_thought_concurrency (shelved), data_store_hygiene, ramses, prompt size work, J-6145.

**Answers for others.** Critic retry 1 of 55 is evidence for any plan assuming the Critic gates replies. F-6609 (second draft adds nothing clear) bears on hedged-call plans.

## test_coverage_characterisation

**Meant to do.** Inventory 865 test-like scripts, run the safe ones with one command, add a cycle-level harness for `_run_cycle_impl`.

**Now.**
- [V] docs/regression_manifest.json lists 25 scripts; plan-maintain step 7g runs them; the run written 12-20 09:21 says 25/25 passed.
- [V] F-7141's three live-write failures are gone in that run. `record_stop_on_load` now merges intervals.
- [V] scripts/ has about 1,066 test-named files against 25 in the manifest.
- Step 3 cycle harness: not now (D-1326). Steps 4 (stale pass) and 5: not started.

**Tests.** F-6252 (inventory by regex only), F-7141 (first run 22/25).

**Open.** No job for the stale pass found among open jobs [I]. `_run_cycle_impl` still has no behaviour harness.

**Hard problem.** Most scripts were written as one-off lab checks and many mention live data; turning them into a suite costs a read per script. The useful unit is the small manifest, grown on demand.

**Overlaps.** god_function_split (owns think_equivalence), technical_positioning_audit (parent, D-0952), live-store write fence.

## Unchecked

- No test suite, harness, regression run or lab script was executed. Ratchet, name check, registry check and cut census only.
- Plan history files (data_store_hygiene, jsondu, ramses) and docs/reviews/jsondu_format_spec.md were not read.
- Ledger findings were read, not re-measured, except where marked [V].
- Whether D-0242's "any week with net loss" condition is met (C: was 225 GB free on 10-15, 113 GB now; weekly series not built), and what uses the space.
- Whether flags read in code or set in the launcher are active in the running Du process (boot about 20 h old).
- Typed against quit-message split of the 55 latency rows.
- factory_flow section 5C items (3), (5), (6), (7): reply scan behaviour, whole-text breaches, flags without owners, logs without readers.
- Cause of the 10:46 hot-lane restart.

## Gap check pass 1

Second checker, 12-20, about 10:45 to 11:10 NZDT. [V] verified, [I] inferred, [U] unchecked.

### Urgent, found on the way

- [V] Du's hot model server (:11433) was down from 10:46 to 11:09. supervisor_events.log: restart after restart failed ("8 restarts in a row" by 11:06), because the model did not load inside the 90 s grace and was killed. A later try loaded in 86.4 s at 11:09:08; /health said ok at 11:09. nascence.log shows idle thoughts failing with "all servers exhausted" in this time.
- [V] The margin is very thin: 84 s boot against a 90 s grace. It can loop again.
- [I] First kill (10:46): the old server was still working. Its log stops at 95 percent of an 11,000-token prompt, after two 10 s /health read timeouts. RAM was 23.6 GB free. The Windows System log returned no events since 10:30. Why /health did not answer is not recorded.
- [I] Slow loads came with heavy disk reading by many scripts at once (supervisor top_io: grep, transcript scans, test scripts, the HUD server). This audit's own agents are part of that. My own disk-size walk ran for about 5 minutes inside the window and may have added to it. It did not start the outage (first kill 10:46, before the walk).

### data_store_hygiene

- [V] D-0242 "any week with net loss": MET. C: free was 225.09 GiB on 10-15 (F-2810), 215 GB on 10-18 (F-3119), 111 GiB on 12-20 (df). A net fall over nine weeks means at least one week lost space. No weekly series exists. Its other limits are not hit (free above 65 GiB, data/_lab 33 GB under 100). The plan still says "not met" (10-15).
- [V] What uses the space (folder walk, 856 GB seen, 369 folders unreadable): .ollama 194 GB, AppData 174 GB (Temp 45, Vortex 45), Nascence 140 GB, llama_models 82.5 GB (all created after 10-15), pagefile 30, hiberfil 26, .cache 36 (huggingface 34).
- [V] Nascence data: _lab 32.7, backups 31.5, _state_ring 23.0 GB real (34.6 counting hard links twice), _trash 14.1, memory 8.4.
- [V] New: data/_state_ring (scripts/state_guardian.py, 20-minute snapshots kept 14 days) holds 14.7 GB of copies of geometry_tuples.jsonl alone. The plan does not mention the ring at all (grep: 0 hits).
- [V] Plan history read in full. It is a trail of dated reads; nothing in it changes part 1's picture. It records that D-0242's sweeper first quarantined and did not delete.
- [V] The 10 fallback rows: 11-10 to 11-25, 9 climate and 1 frontier, each matched by a "light sidecar fallback -> heavy (missing/unparseable)" log line. All are later than F-1448 (09-17), so F-1448 was right at its date. Four are from 11-20 (the crash that zero-filled light files, F-5157). None since the .prev fallback (J-4442) came in; one damaged light file on 11-28 was recovered by it. The cause of the 11-10, 11-14 and 11-17 rows is not recorded.

### ramses_second_tier

- [V] Plan history read (two sections, to 09-09).
- [V] Ramses checked by share (\\ramses\D\Du) and GET /api/status on all five hubs. All report max_gen_seconds 150 and the new counters, up about 3.4 days. So F-2494 (J-1830) IS deployed; the plan notes saying otherwise are stale.
- [V] Smaller drift remains: the share copy (dated 11-11) lacks J-4657 (sampler options) and the J-4937 RAM guard. Both do nothing unless asked for.
- [V] :11444 stopping near 1,075 tokens is the 150 s deadline (F-7529). DIMM layout still needs someone at the machine.
- [V] No production code routes to :11438. SERVE_CHAINS["judge_mixtral"] is :11440; dream_node uses :11442; code_hand defaults to hot; data/prompt_seat_table.json has two shadow rows, neither mixtral. core/seat_table.py still lists a judge_mixtral seat at :11438 and model_client maps the port; lab scripts call it. llm_latency shows 160 calls on 12-18, from scripts.

### J-4350_dreamer_ram_guard

- [V] test_ram_guard_before_load.py re-run: ALL PASS on both copies (36 checks, 18 each).
- [V] data/dreamer_engine.txt does not exist (absent, not blank). That means Gemma.
- [V] supervisor_events.log whole: 6 lines show under 2 GB free, all hot_ollama skips between 11-27 and 12-08. None since. No kill line shows under 2 GB. D-1520's revisit condition is not met.
- 10:46 restart: see "Urgent" above. Not a RAM matter [V: 23.6 GB free].

### factory_flow_plan

- [V] 108 switches on. Only 10 are named by a finding since 12-01 that reads live behaviour (name match, rough). Some did change him: first_person switch, repetition up (double_repeat 0.8 to 11 percent) and causal wording down (7.6 to 1.4 percent; F-7041, F-7298 explains only about half); deed_vote stopped 13 deeds and added 15, about 7 with wrong object or family (F-7606). For most switches no effect read is recorded.
- [V] 5C (3): replies are now scanned (core/reply_commitment_scan.py, switch reply_stand_scan on), shadow only, 10 rows. Plan text "replies are never scanned" is stale.
- [V] 5C (5): the four whole-text breaches are closed. whole_text is on, so P-0114 and P-0120 pass whole; judge_panel pre-fire splits instead of slicing; the epoch prompt takes fragments whole. New one of the same kind: stand second look sends statement[:300] and scope[:120] (F-7051; not re-checked in code).
- [V] 5C (6): P-0144 (WRITE_AHEAD_LIVE False) has a history of jobs, all done. docs/reviews/pending_restart.md still lists flags as ORPHANED (for example CONDENSED_TWIN, deliberation ENABLED, DOUBT_SEED, PROMOTION_LIVE).
- [V] 5C (7): prompt_flow_map marks 11 log outputs with no reader. Today each is named only by its writer or by offline scripts, apart from du_pulse for one. The plan's "six" list itself was not found.
- [V] Rows exist: prompt_flow_map 148, census destinations 45, products 213, scripts 99. Charters: 54 judges (factory_flow/charters/) plus a 12-12 supplement.
- [V] W3 exists only as a plain log (data/percepts_by_moment.jsonl), not DuX1 claims. W4: docs deed_reading.md is "designed"; no DuX1 writer for readings or products. core/dux1n_door has no caller.

### god_function_split

- [V] Recorded uses of think_equivalence: F-6359, F-6376, F-6796, F-7265 (plus its build and fixes, F-5732, F-7266, F-7269). F-6361 and F-7266 caught faults in the harness itself. I found no record of it catching a fault in an edit. F-6359 notes its scenarios did not reach the path being changed.
- [V] nodes/idle_thought: 38 .py files = 32 helpers (13 seed_part, 15 after_thought, 4 attempt), __init__, and 5 others; the 39th entry is __pycache__.
- [U] Harness not run (a lab run; also the box was under load).

### jsondu

- [V] Plan history read. jsondu_format_spec.md: outline and sections 4.6 to 4.9 read; 3.x and 4.1 to 4.5 not read.
- [V] Lab volumes exist (dux1 text volumes, header format_version 1; N1 volumes in docs/lab/J-5950_data/volumes). Headers opened only. Nothing in data/.
- [V] sleep_as_a_mode section 6 questions 6 to 8 are ruled by travis 12-11 (D-1446, D-1447, D-1448). That part of J-6072's gate is met. What still blocks it: the 4a re-test (F-6904 polarity and confidence unusable; J-6113 open). The plan's "next" line still asks for the founder answers.
- [U] The 192 + 118 tests were not re-run.

### pre_speech_pipeline_latency

- [V] Of 55 rows, 7 have farewell-like text, 48 other (medians 80.6 s, 76.3 s). Using "last human line before a shutdown within 15 min": 16 rows, median 68.6 s; the other 39, 80.1 s.
- [V] Both launcher variables are set to 1 in the running process (pid 50892, started 12-19 14:08).
- [V] No prewarm line because it only logs when the recall matrix is over 900 s old at a human arrival. Only one measured arrival since the flag was added (12-13 23:06), on 12-18. [I] idle recall keeps the matrix fresh, so it may rarely fire.

### test_coverage_characterisation

- [V] Live-write safety: run_regression.py puts an audit-hook guard in every child (refuses writes under live data/, writable sqlite there, model ports, off-box). 24 of the 25 scripts also show their own isolation (lab_env, temp dir or patched paths); test_dux1_batch1_j4733.py shows none by grep and relies on the guard.
- [V] Recount today: 1,066 name-matched scripts plus 88 .py files under tests/ (the 865 figure is from 11-30). The 251 / 447 split was not recomputed: its classifier sat in a scratch folder.
- [U] run_regression.py not run here (starts processes; box under load). The 25/25 is from this morning's plan-maintain run.

## Gap check pass 2

### jsondu: format spec sections 3.x and 4.1 to 4.5

- [V] Read `docs/reviews/jsondu_format_spec.md` lines 1 to 310 (all of 3.x), 305 to 764 (4.1 to 4.5) and 779 to 864 (4.7 to 4.9). 4.6 onward to 4.9 was also covered by pass 1.
- **What it asks for.** 3.x: the record model (blocks, relations, brackets, revisions, checkpoints), author and uncertainty on everything, several volumes with cross-volume links, many ratings per claim never averaged, spaces and typed times, bounded named queries with visibility applied first. 4.1 to 4.5 (N1): 10 record kinds, one `link` kind replacing rel/pattern/member, one `reading` per rater, binary tail plus sealed segments, byte-exact text view, Du view and lab view.
- **Stale text in the spec.** [V] Section 4 says "specification only, nothing built"; `scripts/dux1n/` and `core/dux1n_door.py` exist. [V] 3.4b says revision-pinned links are "new work"; `scripts/dux1/door.py` has `to_rev` handling (line 205 on), and N1 has `pin`. That door names five unreachable reasons (adds `withdrawn`); 3.4b rule 4 lists four, 4.7 says five. [I] 3.1 and the binary-journal table in 3.7 are overtaken by N1; 3.1 and 3.7 carry amendment notes dated 11-20 that predate N1 and do not say so.
- **Spec against code (spot checks, not a line-by-line conformance review).** [V] Magics, 64 KiB blocks, zstd level 10 (`fmt.py`), seal at 65,536 records or 16 MiB and fsync at 1 s / 256 frames / 1 MiB (`writer.py:87-88`), converter seal 1,048,576 (`convert.py:477`) match 4.2 and 4.3. [V] `model.py` `source_of` and `du_rule` match 4.5 item 1; the end and reading clauses are in `writer.py` `_du_ok`, which also lets an end with a declared external scheme through (4.9 gap 2). [V] A test (`tests/test_failures.py:292`) enforces that `core/` and `nodes/` never name the lab view. [I] It is a text match only: the live door's `reconcile` imports `prove.py`, which imports `lab.py`, so lab code is loaded into that process on reconcile, though nothing returns it to Du.
- **Dictionary training.** [V] Built: `writer.py:425-435` trains one zstd dictionary per volume once a seal has at least `fmt.DICT_MIN_ITEMS` items, as 4.2.5 describes.
- **Sources not declared.** [V] `scripts/dux1n/sources_proposed.json` says it is proposed only, no `SOURCE/1` block is written by it. [I] So under 4.5, a live volume written today would hide every record by a model identity from the Du view until those are declared. This matters before any reader (S4/S5), and no plan step was checked for it.
- **Switch.** [V] `dux1n_door` is not in `data/flow_switches.json` and defaults off (`core/flow_switch.py:223-232`; env `NASCENCE_FLOW_DUX1N_DOOR` not set in any root `.ps1` by grep); no `data/dux1n/`.
- **Other 3.x claims checked.** [V] `core/mapping_census.py:45` has the 12 spaces 3.6 names. [U] The row counts and file sizes quoted in 3.5 and 3.6 (tuple rows, symbol_tablets, memory_themes) were not re-measured; they are dated design notes.
- [V] `scripts/dux1n/tests/` holds 70 `def test_` functions; not run.
- Note on method: one of my shell commands included a recursive grep over `data/` for `SOURCE/1`; it hung and I stopped it. No grep process was left running.
