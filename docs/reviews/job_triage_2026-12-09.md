# Job triage, 2026-12-09

Source: `job_run.py plan --json`, 187 open jobs, Du stopped. No job was closed. Classed from briefings, git log, findings and flag files; not every job was re-verified in code.

| Group | Jobs |
|---|---|
| A can do now | 79 (4 of them later) |
| B model lab | 80 |
| C Du running | 16 |
| D founder | 5 |
| E done or moot | 7 |

Embedder-only runs are counted in B. Jobs in A marked 'launcher line' or 'flag' take effect at the next boot.

## A. Can be done now, offline (75)

- J-5735 hold_filter: read post-restart seed rows and settle trail / support typing -- gate met; the read is all that stands before the hold_filter flip
- J-5520 Offline _think test with COUPLING_RAISED_DOSE=True -- stubbed offline run; unblocks J-5239
- J-5239 Flip COUPLING_RAISED_DOSE at a restart (D-0910 GO) and re-anchor J-4996/J-4997 -- after J-5520 is clean; founder GO exists (D-0910)
- J-5786 Run the two ignition promotion lab tests with Du down (after J-5781) -- two tests never run since the code changed
- J-5708 J-5536 follow-up: run the 6 lab_env pursuit-close tests with Du down -- six tests never run, no model calls
- J-5711 DuX1: rebuild the Phase 0 lab volumes with chapter scale and same-text, then run the phase 0 tests (Du down) -- rebuild and test, closes the J-5428 remainder
- J-2240 Re-read speech-vs-thought shadow once 30+ human cycles have accrued; apply 5 percent kill criterion -- 96 human rows now on file, 30 needed
- J-5766 Re-read Judge2 :11440 failed share once the line composer is off (F-6720) -- Du has booted since the fix
- J-5608 After restart: confirm reaffirmed rows are written again (J-5602) -- reaffirmed rows are present to check
- J-5430 After the next Du boot with J-5157 merged: read the life block of the slow tick-cost lines and compare with F-5984 (life median 97 ms) -- Du has booted since the merge (confirm 2 h of tick lines)
- J-5668 Garden: switch on the plant-cause shadow recorder at next restart, then hand-read its rows -- launcher line (step 1); the row read comes later
- J-5748 Set NASCENCE_TIER_INDEX_SHADOW=1 in the launcher for the next Du restart (J-5234) -- launcher line
- J-5729 Flip NASCENCE_WRIST_NAG_CAP on with Du down, then read nag_cap rows -- launcher line, Du is down; row read comes later
- J-5271 Turn on the Item E Phase 0.5 would-store shadow flag (AFFECT_LABEL_WOULD_STORE), restart-gated -- shadow flag, ruled D-0861
- J-5754 Bring the tier C first-N list limits (J-5153 section 4b, group c) to Travis as design questions -- size and open the decisions
- J-5620 Read: done_when second call after F-5496, keep the shadow call or change it (DONE_WHEN_SECOND_CALL_LIVE) -- read and open the decision
- J-5618 Read: STAGE_B_ENABLED retire, or give it a trigger that can fire -- read and open the decision
- J-5617 Read: retire or keep JUDGE_ORDER_SHADOW_ON and JUDGE1_ADAPTIVE_TIMEOUT_ON -- read and open the decision
- J-5616 Read: is D-0525's revisit condition met for TAG_CAPTURE_SHADOW? -- read and open the decision
- J-5619 Read: can EMOTION_CURIOSITY_SHADOW be switched on, and does the founder still want it after F-4751? -- read and open the decision
- J-5023 Study note redesign: put the six design questions to the founder, then draft the prompt job statement -- answers ruled; draft the job statement and prompt
- J-5382 Judge charter audit: for every judge, its purpose and what it can, does, should and could receive and where its output goes -- read-only judge audit, GO given
- J-5387 Factory flow: design talks for the items not built (self-assent, Visitor and school judge, study calls, workshop reader, canon backfill) -- draft per-item recommendations (GPT review follows)
- J-5434 deed_reading T0: Claude second reading in a separate file, never merged -- Claude reads the sheet itself
- J-4993 Make look family verb-required (volition+object must not make a look DEED); needs founder ruling -- replay count, ruled step 1
- J-5768 drawing_hand: stop cutting the eye's description at 600 characters -- remove a text cut
- J-5551 follow_line: with whole_text on, show the 'follows' judge the same consequences render shows (J-2969 rule broken) -- judge sees what render shows
- J-5136 Conversational guard pronoun pin turned "gather them" (memory fragments) into "gather the sand": check the pin's antecedent choice -- F-6433 recorded but no build job spawned yet
- J-3605 Read the Scholar non-answer filter: dropped vs kept share after restart (D-0538 defeater) -- log count
- J-5815 Retire or rewrite tests of the removed closure composer and symbol tablet writer -- tests of removed code
- J-5078 _test_j2245_farewell_echo.py check D fails: asserts no voice_quote_block_log.jsonl in live data/, but Du writes that file himself -- test fails on a wrong assertion
- J-5592 Lane 2: hint_expired logged repeatedly when push_hint returns early -- log over-count fix
- J-5596 Check whether understanding/consolidation writers still store raw JSON or runaway pattern lists as memory text -- check writers store no raw JSON
- J-5449 core/light.py field_at: outdoor light dips below the twilight floor in the half hour before sunset and after sunrise (F-6387): decide and fix -- outdoor light dip
- J-5799 Move emotional_prior_best, self_narrative_material and last_cycle off the event loop (asyncio.to_thread via helpers) -- move memory reads off the loop
- J-5158 Stop soundscape rewriting the hearing ledger on every tick, and stop homeostasis listing data/letters on the loop -- stop per-tick rewrites
- J-5189 Smell field: advance() still rewrites smell_field.json every 5 s tick; make it rare without lagging fire and rain -- smell field per-tick rewrite
- J-5795 Soundscape note_exposures: batch to one save per tick -- batch exposures
- J-5796 Soundscape active_sounds spikes (372-624 ms) behind the worst ticks -- find spikes
- J-5793 Slow ticks: log process CPU time beside wall time, plus disk and memory state -- log CPU time on slow ticks
- J-5794 Cat shadow row: record Smoke-Root's location and activity beside the tom's state -- cat shadow row
- J-4937 J-4350: launch dreamer hub with --min-ram-load-gb 24 --ram-guard-shadow (supervisor.py + launch_servers.ps1) -- apply the ready launch-flag patch
- J-5507 Measure hot-lane prompt prefix cache reuse (read-only; 24576 ctx) -- measured from stored prompts and logs
- J-5502 I-0182: DuX1 storage encoding experiment (plain vs compression vs column+dictionary) -- storage encoding measurement
- J-5517 One offline lab battery harness for new lab work (T-0179) -- build harness
- J-5521 Offline UDMS question-quality trial (T-0206) -- offline scoring, no model
- J-5506 UDMS offline AI-vs-human text separation -- offline scoring, no model
- J-5478 I-0159 pre-register three end-to-end loop demos -- write pre-registrations
- J-5474 Read-only plan overlap map and merge proposal (I-0233) -- overlap map
- J-5476 Check geometry_tuple_index plan covers cross-store recurrence tracing (T-0020) -- coverage check
- J-5479 Locate du_pulse rebuild plan and fold T-0038 in (read-only) -- pulse rebuild plan
- J-4695 du-pulse: scope the five asks in S-0026 (deeds summary, judge-panel cause logging, Travis/Du conversation block) -- write the specs
- J-5791 Sync ROADMAP stage badges — 17 plans disagree -- 17 stage badges
- J-5792 Backfill missing index fields — second_voice_paths -- index fields
- J-5565 run the churn-vs-last-read list weekly -- hook the built list into maintenance
- J-5493 Toolchain improvement pass, plan maintenance first (T-0170) -- toolchain pass
- J-5472 I-0057: add additive downtime/outage flag to gauge_correlate skill -- gauge_correlate outage flag
- J-5477 Re-run graphify for the Nascence transit map (T-0021) -- graph.json dates from 08-25
- J-5516 Graphify/UDMS code graph over runtime scripts (T-0178, merge T-0021) -- code graph (do with J-5477)
- J-4929 Housekeeping: stale worktrees and jobrun branches, verify wrist_device_a merge, claude/modest-swartz-55406f unmerged -- worktree cleanup (needs git writes)
- J-5471 I-0055: check whether scripts/retention.py --apply was ever run -- check retention apply
- J-5470 I-0017: grep FreshStart/archives for what served localhost:20128 (read-only) -- find the dead port
- J-5492 I-0171: decide-ledger side table of rulings resting on a weak judge seat -- weak-seat rulings table
- J-5534 Check why data/reentry_shadow.jsonl stopped growing (last write 11-22) -- why the shadow stopped
- J-5473 I-0060: offline replay of hodge_governor over real thought history (shadow, never live) -- hodge replay
- J-5523 More samples of gizzard-style idle thoughts (T-0213) -- sample thoughts
- J-5482 Provenance trace of mottainai in Du's memory stores (T-0079) -- provenance trace
- J-5480 Trace the name moment of 2026-09-03 18:44 read-only (T-0042) -- name moment trace
- J-5481 History of Du's reactions to quit/restart from nascence.log (T-0063) -- restart reactions
- J-5490 Outside survey: Du vs comparable projects, gap list (T-0149) -- web survey
- J-5501 Celestial holography applicability note (read-only) -- web note
- J-5504 arXiv 2610.07130 applicability note for Du -- web note
- J-5505 I-0188: inventory of public-domain maths textbooks for Du's shelf (beside model-drafted hints) -- textbook inventory
- J-5519 List stoppable Windows services/apps, list only (T-0205) -- list only
- J-5491 PantryManager: bugs, six-hub links, modular split (T-0152) -- PantryManager, not Du

## A (later). Offline, but the file is being edited by another agent (4)

- J-5769 SHM river: idle-thought made_from writer, switch off (shm_spine sec 13) -- nodes/idle_thought being edited
- J-5559 scripts/_test_J3183_grounder_null.py fails one check on HEAD (null clause wording) -- core/left_lane.py being edited
- J-5800 Shadow-only name resolver from Du's own naming deeds (Smoke-Root = the cat) -- logs at the left-lane grounder (core/left_lane.py)
- J-5460 Archive the self-relate pass (P-0052) to docs/staged, restart-gated (from J-3342, F-6428) -- nodes/subconscious_node.py has uncommitted edits

## B. Needs a model lab (lease held by J-4598) (80)

- J-5822 Run the design 2 objection test (D-1370): does Du hold against wrong objections
- J-5811 Lab: test the identity Critic (P-0008) on a different model, with planted faults
- J-5764 Lab (Du down): run the widened Defeater and Critic gold banks on hermes3:8b and falcon3:7b, then score
- J-5758 Run offline V4 vs V5 night prompt test (needs Du down)
- J-5785 Replay the judge-shaped second voice offline (J-5782 design)
- J-5741 Second voice replay 3: a different second model against the control voice (J-5583)
- J-5740 Reasoning battery: build the harness and run arms 1-3 on the frozen bank -- harness built, arms not run
- J-5746 Prompt vs history Level 1: swapped-parts replay (needs Du down, after Level 0) -- also needs Level 0 census
- J-5719 Judgement visitor P1: generate and grade 20 shadow letters (needs model hubs)
- J-5695 tiny_bonsai follow-ups: targeted control vector and downstream answer-quality test (offline, Du down)
- J-5767 drawing_hand: first real-model run of the drawing grader (P-0169), then Travis's flip
- J-5771 friction B3: why-lesson cold item check (then replay ablation once the lesson has run)
- J-2341 condensed_thought Phase 0 7-day read: judge controls, metrics 1-9, section 6 kills (gate: build booted + flag on) -- judges
- J-4604 Condensed-thought judge rerun once Ramses judge hubs are back (concurrency 1-2, retry nulls)
- J-2900 Offline A/B of the dreamer's schema and phase-note wording (movement pegged, 'find myself' openings)
- J-2928 Lab: continuity input for Grand Work parts (stop restating the carried tail) (P-0029)
- J-2829 ConsolidationNode: drop the 2.5k-char persona block from the prompt; test temperature class -- flag built off, replay not run
- J-4135 J-3747 remainder: gemma arm A/B and yi arm A on G when hubs 11439/11442 respond
- J-4139 Isolate the previous-thought quote as the anchor-idiom trigger (qwen3.5:9b, real idle prompts)
- J-2951 Replace or recalibrate the pegged self_interrogation genuine judge (P-0042, F-3642)
- J-3208 Implement D-0598: shadow-log hollow verdicts from the repaired genuine judge; re-baseline the Lane 1 endpoint -- waits on J-2951
- J-3328 T5 retrospective control arm: decoupled judge on recognised versus matched unrecognised answers (164 pairs plus null calibration)
- J-3344 J-3142 option 2: agency-over-time on ordinary self-stance thoughts, two different-family coders (the deferred Adler test)
- J-5107 Lab: finish J-3593 social backfill (2213 rows, ~49 h) and re-cut the voice set
- J-3819 Re-measure the voice-set veto agreement after the J-3593 backfill and bring D-0645's question back (J-3592 deferred) -- waits on J-5107
- J-5103 J-4147 follow-up: gemma4 :11439 arm of R1 order replay
- J-5104 J-4147 follow-up: hot-lane critic/executive order arms (P-0008, P-0009)
- J-4131 Finish mixtral arm of J-3411 judge calibration
- J-4518 Second-reader labels for the J-3048 tension gold set (F-4387) and re-score -- needs second family
- J-4983 Independent second read of F-5685 settle_overlap hand grades -- blind sheet built, needs second family
- J-5094 Lab: finish v3 metaphor panel on remaining 173 ticks for full-frame precision (J-3401 follow-up)
- J-5097 Lane 2 MADE line: three false broke on vague claims, rework tolerance wording
- J-5170 Lane 2 break collapse: replay old breaks through current held/contradicted judge, label falsifiability of 6-minute sound predictions
- J-5198 Lane 2 empty-prone payloads: which percept feature flips empty to non-empty (ablation replay, from J-5037)
- J-5641 Lab: replay the Lane 2 metaphor judge on the 33 J-4872 passages to find why it misses every figurative one
- J-5704 Lab (Du down): falcon coherence judge flags ordinary place moves as incoherent, replay against a second family
- J-4646 Lens 2 circularity control: neutral and shuffled fact seeds vs day/night fact -- embedder
- J-4657 Ramses hub: forward logit_bias/schema options and test as the fix for the wonder-avoid empty-reply fault -- hub patch could be written now
- J-4688 Label the 40 flagged address rows with a non-Claude local judge; build founder check sheet (all judge-positives plus a few negatives)
- J-4696 lab_j1240: widen bool-vs-why coherence regex once gemma why-texts exist again (S-0180)
- J-4721 Rail C pool repair 3: frontier concreteness check and reading-pool verification, then non-Claude re-judge -- re-judge
- J-5099 Study notes wrong-referent: widen pool (notes in subfolders) and window, remaining sample
- J-5359 Offline replay of RECORD and REACTION study-note prompts (D-1172)
- J-5219 DuX1: scale the frozen J-5211 question set to n~60 per testable cell (TI, DR, KP, SRC) and rerun with the same leakage rules
- J-5406 DuX1 near-duplicates: relabel the cosine bands with two readers under the strict reading, then bring the measure to the founder
- J-4964 Shadow motor-model: score a small model's act/muse reading of each thought against the dispatcher
- J-5715 Follow Line WHY replay on the current grouped whole-ground stop, 3 samples (model part of J-5108)
- J-5091 literal_will judge batch remainder (J-4358 follow-up, about 230 clauses)
- J-5294 literal_will: re-run retro judge report on 48-row corpus (model-labelled rows added J-5267)
- J-5101 Panel replay remainder: 22 V0 gold pairs, V1, --extra 150 (J-3718 continuation)
- J-5102 SOLIDIFY control arm: fill 2 unmatched probations, second control offset
- J-5533 Re-measure tightened watershed classifier (D-1263)
- J-5130 Part 3 second judge (gemma4:12b) and kappa vs 0.60 bar
- J-5131 Teaching-to-synthesis: second-model applicability judge (gemma) or founder labels
- J-5143 Profile the 5-second non-model memory retrieval stage on human cycles (offline, isolated) -- embedder
- J-5188 Build specificity (negative-control) check for the grounding Q1 judge before any port
- J-5215 Dream collision offline A/B (flag off vs on, same seeds, commit=False)
- J-5231 Recall arm E: structural fix for conflicts stated only in the reconstruction (F-6107)
- J-5319 Decoupled hub labels for 20 v2 valence-shadow retrievals (F-6232)
- J-5374 deed_reading T11: contrast pairs at 8B and 14B (negation, metaphor, irrealis)
- J-5399 Geometry retest R3: fitted ranker on about 1,800 labelled pairs, two reader families (D-1243)
- J-5400 Geometry retest R4: link distance against wording distance (reuses R3 labels) -- after J-5399
- J-5402 Geometry retest R2: add a third reader family to the labels
- J-5475 I-0161 bare-model house-style baseline (off-live, read-only)
- J-5499 FQ-09 I-0126 offline box labels (labels only, no causal links)
- J-5503 Harder coding bank for MoE seat benchmark (existing 15-task bank saturated)
- J-5522 Logo for PantryManager via FLUX, Claude-driven (T-0198) -- image model
- J-5542 Finish set_down null test at low concurrency (J-4431 remainder)
- J-5563 Offline replay: one ask() caller's real cues with a second slot filled vs what-only (composite cue) -- embedder
- J-5573 J-5304 follow-up: offline chunk-and-pool read for the 5 embedding-slice sites (D-1288) -- script built, embedder run left
- J-5279 mineness self-voice centroid: replay lab on held-out Aug thoughts (Du-down) -- script built, embedder run left
- J-5712 Interests view: offline build and subject-grouping replay (D-1323) -- view built, embedder grouping left
- J-5572 Replay the J-3048 gold v2 set (attempts-log tension ids) through the resolves prompt variants
- J-5580 Docket sealed-ruling experiment step 1: blind rulings on the 60-id sample, sealed (D-0859, D-1176)
- J-5718 J-5196 part b: granite tiebreak on the 84 split rows of the strict-judge gold replay
- J-5798 Ask-back: draft a narrower ASK_SYSTEM wording and rerun the J-5422 replay before any flip
- J-5444 A/B the idle system prompt block order on whole payloads (constant blocks first)
- J-5326 Prompt writer lab Phase 1 real run (Prong C) after J-5033, Du down -- after J-5033
- J-5117 Scope and replay-test converting the idle prompt body to first person -- plan staged, replay left
- J-5115 Lab: finish cur_mixtral full-size run (dwell-release judge, option B of D-1092)

## C. Needs Du running (16)

- J-5634 Turn on stand_batches and read the batched stand judge -- switch on, read owed
- J-5676 Read the record-only take rows (take_reads_state) -- switch on, read owed
- J-5555 Flip NASCENCE_WRIST_MISHEARD on after J-5151 lands, then read the first wrist rows -- set, read owed
- J-5560 Flip own_act_link after the next restart, then read the 14-day link rows (own_act_grounding 8b) -- set, 14 days of rows
- J-5589 J-5538 flip: NASCENCE_ASSOC_VERIFY shadow, then 1 after the would-heal read -- set to shadow, rows owed
- J-5290 Founder go: flip cat_tom_visit_shape (built, OFF) -- switch set (D-1349), watch
- J-5292 Founder go: WONDER_REASK flag on (shadow re-ask, J-5061) -- stage 2, after one boot (flags_before_startup_2026-12-09.md)
- J-5646 Read follow returns after restart: J-5591 touch de-repeat (D-1300 defeater) -- about 186 of 200 rows (rough count)
- J-5649 Read the first wrist answered/not_caught rows after the J-5151 fix loads -- no answered/not_caught rows yet
- J-5286 Judge seat reliability: re-check the 10 pct defeater over 7 clean days on :11440 -- 7 days with traffic
- J-4738 Shelf fill 3: re-measure librarian no-stack after J-4637, more harakeke and NZ bird species
- J-4742 Measure change rate of the five jsondu source stores
- J-5089 Drawing hand: one render under real hub contention, 16 vs 32 threads -- needs real hub load
- J-4982 Strict tension judge: relabel at 20 confirmed, check 46pct unavailable, drive-share defeater (F-5683) -- needs 20 confirmed rows (9 at last read), then a non-Claude reader
- J-4992 Why Du wrote no letter since 2026-11-04 (route key unexercised, F-5689) -- needs a letter, then a design question
- J-5171 Founder read of consolidation shadow judge flags (D-0566, P-0126) -- wait for about 100 judged

## D. Needs the founder (5)

- J-4584 [DEFERRED: second_voice_judge] Founder read of 3 tiebreak-overruled consolidation wisdoms -- deferred by Travis until second_voice_judge reports
- J-4001 Judge reference set: label four weak keys once judge_inputs_log has rows -- hand labels deferred by Travis
- J-5537 D-1274: second-family relabel of 30 agreed-false rows, then repoint plan -- needs GPT or Gemini labels (not available to a local session)
- J-4705 Stand up lab-only resident falcon3/gemma hub so lab jobs avoid :11440 (D-0925 part 1) -- RAM headroom: stop hubs or re-point :11445
- J-4998 Code hand leftovers: clean_prose heading drop, eye bypassing breaker/latency log, O(n) picture scans -- only item (d) left: privileged session and alias policy

## E. Done, superseded or moot (not closed) (7)

- J-3593 Lab: backfill decoupled social verdicts over uncovered human voice rows, re-cut the voice set -- superseded by J-5107, which resumes the same backfill (F-5899)
- J-5106 J-2673 follow-up: weather arm and two-family-panel rerun of place negative control -- absorbed by J-5399 (its briefing: "Absorbs J-5106", D-1243)
- J-5528 Ask-back offline replay (D-1251) -- replay done by J-5422 (F-6755); wording follow-up is J-5798
- J-5628 _judge_defeater prompts run to about 111k chars against a 24,576 cap (founder design question) -- sized in F-6546..F-6552; defeater judge ruled D-1296 and built (J-5630); check that compose_letter (F-6547) has an owner before closing
- J-4901 Gate scene and event lines on world state (lamp lit, cat destination, object material) and decay repeat inspections -- lamp and cat parts merged (17f4c678); rest done as J-5000
- J-4050 Isolate 21 tests refused by profile guard_path in non-live process (J-4042 bucket A) -- triaged F-5021, stale tests refreshed F-5405 (1d0847d5)
- J-5128 Read the Curiosity write-ahead live: hit rate, hot-lane cost -- moot for now: WRITE_AHEAD_LIVE ruled to stay off (J-5377, flags_before_startup_2026-12-09.md)
