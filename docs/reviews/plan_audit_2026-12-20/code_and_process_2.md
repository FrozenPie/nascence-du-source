# Plan audit, group "code and process" (part 2), 2026-12-20

Read-only. Labels: [V] verified (I opened or ran it), [I] inferred, [U] unchecked.
All six plans were read in full (docs/completed/). I did not read any docs/plan_history file.

Side effects of the audit: I ran `estate.py check` and `triage`, `plan_state.py lint --all`, `plan_ledger.py`
(without a session id), `scripts/world_laboratory.py` (python -B) and `scripts/_test_pending_restart_manifest.py`
(temp git repo only). The last one printed ALL PASSED but exited 97 because its "hermetic guard" saw files under
data/ change. [I] that is Du writing while he runs, not the test.

## Summary of the things that matter most

1. **The storm moves the mantel driftwood.** `core/world_objects.py:143-173` `process_storm_surge` checks only
   `position[1] < 3.0`, never `location`. driftwood_17 was brought to the study mantel on 10-15 (position
   [0.68, 2.2, 1.42]); on 11-10 a storm moved it to the shore shingle point [12.4, 4.1, 0.2] while its location
   still says `study`. [V] code and data/world_objects.json history.
2. **The world lab tests a toy, not the world.** `scripts/world_laboratory.py` passes A-E but imports nothing from
   `core` (0 matches). It proves nothing about the real world code. [V]
3. **D-0902 is built but mostly not used.** 111 open file gates; 18 declare a unit, 93 do not. Of 58 file gates
   created after 12-01, 12 declare a unit and none declares a carrying boot (`after_commit`). [V] docs/job_queue.jsonl
4. **The write fence caught a real leak on 12-19** and no job owns it: `scripts/_test_care_package.py` reached
   `care_package._keep_note_as_travis_words` -> `store.store_fragment` on the live DB and was refused. Without the
   fence a test note would have gone into Du's memory as Travis's words. [V] data/logs/db_fence_shadow.jsonl;
   0 mentions of the script in job_queue.jsonl.
5. **Lint says nothing is regrowing, but size still is.** 171 plans linted, 21 over the 40 KB cap (13 after J-1483
   on 09-27), 0 "regrowing". The lint counts headings, so bullets piling up under the one heading are invisible.
   lane2_the_witness is 176 KB with a 56 KB Current State section. [V]

## estate_method

- Meant: cut the share of agent context spent on planning text (37.2 percent) with one tool, short cards, four read
  depths, a generated map, a triage docket and cold storage.
- Now [V]: `estate.py` runs (get, brief, find, list, triage, map, cards, check, move). `estate check` is GREEN.
  docs/map has 13 files, MAP.md 4 KB. Cold job files 2026-08..10 plus an index exist. `decide show` and
  `findings_log show` default to the card; `job_queue show` still prints the whole row by default (on purpose, code
  comment J-5043; the plan's Phase 2 text says otherwise). job-run and nurse-rounds templates use `estate brief`.
- Tests: rescan 12-12 (F-6951): estate text 28.9 percent of tool-result chars, 18.4 without estate.py output;
  size refusals 0 (was 84); plan-doc reads 97 in two weeks, 86 percent by subagents. [V] the results file;
  [U] I did not rerun the scan. The two windows differ (3 months vs 2 weeks), so the drop is indicative.
  estate.py itself is now the largest estate source (10.6M of 29M chars) and has 452 "too large / persisted output"
  markers across ledger-tool calls.
- Open: triage has 340 nominations: 237 cold-nominate (by design), 24 over cap (was 20), 18 open jobs on cold plans,
  18 stale cards, 11 card flags, 7 bad stage words, 4 finished plans still in live folders. [V] No cancel reason
  for jobs (Phase 3 asked for `close --reason`; `job_queue.py done` only has `--note`). [V] The move command is
  `estate.py move`, not `plan_state.py move` as D-1070 says. [V] ROADMAP.md grew from 200 KB to 235 KB. [V]
  Open ideas 94 and open thoughts 32 (from 212 and 194 rows mostly open at the start). [V]
- Hard problem: agents need current truth, and the truth is spread over prose, blocks and ledgers. A card helps
  routing but cannot say whether the doc is right (the plan itself says cards are not evidence). 11 plans still
  contradict themselves. Not unsolvable; it needs someone to fix the flagged docs.
- Links: builds on planning_process_redesign; same "one home per fact" aim as pending_restart_manifest.

## evidence_gate_hygiene

- Meant: every shadow-read gate counts the right unit, on the boot that carries the change, with one live-day rule.
- Now [V]: `job_gate.py` has `unit`, `after_commit`, `live_day` (heartbeats x 65 s). Census script and report exist.
  See finding 3 above: it is optional, so most gates still count raw rows.
- Tests: census (J-5268) found 9 burst logs, 8 new, so the "fewer than 3" defeater was not met. [V] report head.
  Re-gate of seven burst-log jobs (F-6270). [U] I did not re-check all seven.
- Open: nothing ticketed (0 open jobs). [V] The ruling's "every gate declares" is not enforced by the tool. [I]
- Hard problem: the right unit depends on the question being asked; a tool can demand one but cannot choose it.
- Links: answers a question other plans keep hitting. Its census names burst logs for pursuit close (J-3664, J-4023:
  54 of 63 asks fell on one day), watershed claim control (J-3864) and thought_grounding (J-2615, 871 rows in one
  day). Any reader of those logs should report a by-day split. Depends on restart facts from pending_restart_manifest.

## pending_restart_manifest

- Meant: one generated list of what is built but not live until the next boot.
- Now [V]: script and test exist; `plan_maintain.py` runs it every pass. The report on disk is for the 12-19 14:09
  boot: 6 commits merged since boot, 23 flags off, 5 ORPHANED (CONDENSED_TWIN, deliberation ENABLED, DOUBT_SEED,
  PROMOTION_LIVE, VALENCE_RANK_SHADOW), 0 waiting on boot, 17 READY gated jobs, 147 accruing. Hermetic test: 52
  PASS lines, ALL PASSED.
- The 5 ORPHANED are probably false items: CONDENSED_TWIN (D-1524), DOUBT_SEED (D-0613) and VALENCE_RANK_SHADOW
  (D-1555) have the ruling written in the code comment, and deliberation ENABLED cites D-1217. [V] comments. So the
  J-6149 hand lists (RULED_OFF, AUDITED_OFF) go stale when a new ruling lands, although bb861924 is merged. [V]
  PROMOTION_LIVE has no comment. [U] whether any decision owns it.
- Open: CLAUDE.md says a nonzero ORPHANED count is to be read the same session. The bigger pile is 17 READY jobs
  whose gate is met and are not run (some since 11-06). [V]
- Hard problem: "is this on?" has many sources (constants, env, life_flags.json, launcher). Name matching cannot
  know intent; a disposition written next to each flag would. Not unsolvable.
- Links: shares the ORPHANED question with docs/reviews/flags_built_not_on_2026-12-01.md.

## planning_process_redesign

- Meant: a plan doc is design plus one state block plus one Current State; history is derived from ledgers.
- Now [V]: plan-state, plan-ledger, plan-compact exist; 0 plans without a block; 38 history files (2.6 MB);
  plan-index, plan-liveness, plan-snapshot read the block; memory-links has the `history_of` edge; job-run SKILL
  forbids new dated headings. All its follow-up jobs J-1483..J-1488 and J-1502 are done.
- Stale in the doc: Status line still says reader migration, ROADMAP rows and compaction are queued; all done. [V]
  The block's `next:` waits for S-0222's review; S-0222 is already `applied`. [V]
- Tests: J-1483 pass cut over-cap plans 24 -> 13 and exposed that "verified" and "evidence read" had been one field
  (F-2046). F-2199: 2 of 9 plans had gaps already closed under a sibling plan.
- Open: size cap (finding 5). `plan_compact` folds only dated headings, not bullets or long design.
- Hard problem: plans grow because work adds facts and nothing forces old ones out. A heading lint cannot fix that;
  a byte budget on the Current State section might. Cross-plan stale gaps (F-2199) are the harder part: state is
  keyed by plan slug, but a fix can be filed under another slug.
- Links: base for estate_method. F-2046's split (verified vs evidence_read) matters to any evidence-gate reading.

## world_historicity_specification

- Meant (08-10): a headless lab proving the world has deterministic physics and history before Du meets it
  (experiments A-E, then driftwood, footprints, sound, sensory link, encounter).
- Now [V]: `scripts/world_laboratory.py` exists and passes A-E (run today). The real pieces exist separately:
  `core/world_objects.py` (driftwood_17, 741 objects, 2051 history entries), storm surge and `move_tick` called from
  `sensorium.py:368/396`, `advance_trace_decay` at `sensorium.py:4615`, data/world_traces.json updated today.
  ROADMAP says the fourth module of the sibling blueprint (latent items) was built in shore_life (F-0152).
- The doc has no state block, no findings, no jobs, no decisions under its slug. [V] Its header still says
  "Ready for Phase 0".
- Gaps: the lab does not exercise real code (finding 2). The driftwood bug (finding 1) is the kind of thing it was
  meant to catch. Its Headless Isolation Invariant was broken early: driftwood_17 history holds three events within
  20 ms from the build tests (STORM_SURGE, Du_agent_mutation, STORM_SURGE) plus `STORM_SURGE_TEST_PH3` in the live
  store. [V] world_store_write_fence is what later made that impossible.
- Also [V]: nascence.log has 0 lines with "storm surge", "grinding roll" (the percept text). [U] whether Du has ever
  perceived a surge; the percept may not be logged.
- Hard problem: real world code reads files, clock and weather, so a deterministic run of it needs those injected.
  Solvable, but not by a copy of the physics.

## world_store_write_fence

- Meant: any process that is not live Du cannot change his world state or memory DB.
- Now [V]: `run_nascence.py` calls `mark_live()`; `guard_path` raises for others (lab sandbox data/_lab allowed);
  `store.py:563 _FENCE_MODE = "enforce"`. `guard_path(` appears in 206 of 496 core/*.py files, far more than the
  doc's "22 modules" (string count, includes comments).
- Tests: D-0352 7-day read (F-2923, a wandering-drift cap filed under this plan): own-thought share 21.6 percent,
  defeater not fired. Fence log: 10 log-mode rows (du_pulse) and 6 enforce refusals from 5 test scripts
  (11-06, 11-15 x2, 11-21, 11-23, 12-19). [V] No NonLiveWriteError in nascence.log. [V]
- Open: the 12-19 care_package leak (finding 4) came after the plan was closed. Design section still describes
  redirect-and-warn, replaced by D-0179's hard raise. [V]
- [I] 11 core files added since 11-23 write under data/ without guard_path (errand_hand, goal_origin, move_attempt,
  assessment_events, visitor_shadow, second_look, take_reads_state, lane2_wonder_reask, promised_deed_shadow,
  wrist_notices, dreamer_engine by regex). Most look like logs, outside the "physical world state" scope, but a test
  importing them would append to live data. Not checked one by one.
- Hard problem: the fence is opt-in per write call, so each new writer can miss it. The DB half is solved at one
  choke point; files have no such point. It can only be closed by one shared write helper or an OS-level read-only
  data/ for non-live runs.
- Links: protects every evidence gate and lab result (contaminated logs); closes the isolation gap
  world_historicity_specification assumed.

## How they connect

- All six are about one problem: **knowing what is true now** (of plans, gates, flags, world state).
  estate_method and planning_process_redesign do it for documents, pending_restart_manifest for switches,
  evidence_gate_hygiene for evidence counts, the fence and the world lab for the data the evidence is read from.
- The common weak point: each built a tool and left the discipline optional (unit not required, disposition lists
  kept by hand, state-section size not measured, guard added per writer).

## Gap check pass 1

Second checker, same day. All 18 listed items were looked at. Labels as above. Scripts and scan outputs went to the
session scratchpad. Side effects: ran `rows_per_unit_census.py` (--out to scratchpad), `pending_restart_manifest.py`
(--out to scratchpad), the manifest test (temp repo), `test_gates_J6105.py` (temp stores), `estate.py` reads and
`move` dry runs. Fetched five public source pages for item 5.

### What is new or different
- **Shore look shows a log that is in the study.** `core/sensorium.py:2033-2059` reads driftwood_17's position and never
  its location. [V] code. Since 11-10 its position is on the shore, so a shore look finds it "high on the shingle" while
  the record says `study`. While it was on the mantel (y 2.2) the same code would have said it lay on the bedrock shelf. [I]
- **The storm surge percept cannot fire again** while the log's y is 4.1 (the surge needs y < 3.0). [V] code.
- **The care_package refusal was swallowed.** The fence raises `sqlite3 ... not authorized`, not `NonLiveWriteError`;
  `_keep_note_as_travis_words` catches it at debug level. So the test would not fail on it, and its "live data untouched"
  check watches files, not the DB. [V] code and fence log; [I] test outcome (not run).
- **Many state writers have no fence.** AST scan of core/ and nodes/: 134 files have a writing function and no
  `guard_path(` anywhere; 56 of them name a `.json` file. Checked by hand: boredom.py:187, intentions.py:49,
  affections.py:56, moment.py:176 write state unguarded. [V] for those four; the 134/56 are a heuristic count.
- **J-3864 cannot fill.** Its producer is off (`WATERSHED_PROMOTE_SCAN = False`, D-0605); 405 rows, none with
  claim_control, last write 11-14. The job already carries a note saying so (AUD-13) but is still open. [V]

### estate_method
1. Transcript scan rerun [V]: 7,125 files, 11-28 onward: estate share 28.1 percent of tool-result chars (recorded 28.9).
   Taking estate.py output out of the numerator only, as the recorded 18.4 appears to do [I], gives 19.0.
   0 Read size refusals. The scan includes today's audit transcripts.
2. Subcommands [V]: get, brief, find, `move` (dry run; refuses a staged plan and an already moved one) work. Cold ids
   resolve (get/brief J-0001, J-0500). `find storm surge` returns one idea only and warns that plan bodies are not searched.
   Cards: 8 random plan cards match their docs; 2 carry state words although cards should not, and one
   (followline_structured_judge, "5 founder questions") is out of date. 37 of 1,186 cards are stale; 4 of 231 touched
   paths do not exist; 17 open ideas/thoughts have no card while `check` is GREEN.
3. Cold readers [V]: plan_ledger and build_edges read the cold files; job_queue show does; findings spawn-job takes new
   ids above the cold maximum. job_run and nurse_rounds read live rows only, which holds every open job. session_handoff
   does not read the job file at all. plan_index, plan_schema_audit and decide.py read live only (their counts skip
   archived done jobs). Ids: 2,321 cold + 4,102 live, 0 duplicates, 0 overlap, 0 gaps in J-0001..J-6423, index matches.
4. [V] idea_log/thought_log `add --line` writes a card, but `--line` is optional. All 47 handoffs since 11-30 are carded.
   Drops: 0 drops lack a reason; 76 rows cite D-1069 (70 thoughts, 6 ideas); none reopened. 14 random thought drops and
   the 19 that name a plan or file have plausible reasons. [I] that they are right: I read reasons, and did not open
   each named section.
5. [V] Outside claims: Chroma 18 models and one distractor; Skills about 100 tokens / under 5k; memory 200 lines or 25KB;
   Manus restorable compression; stale bot 20 projects (more closed, fewer contributors); arXiv 2606.09090, 23.0 percent
   of 356 repos, agent config files. All confirmed. Other citations were not fetched (the design says it does not rely on
   the ones it could not read).
   Phase 1 numbers rerun with records cut at 11-26: 37.1 percent (recorded 37.2), 158.0M of 425.5M chars, 84 refusals
   (84), tool 44.9 / read 41.0 percent. Git at 11-26 23:29: 153 live plan docs (153), ideas 212/167 open, thoughts
   193/137, jobs 5,024, decisions 1,057, ROADMAP 201,051 bytes. Matches.

### evidence_gate_hygiene
6. [V] test_gates_J6105.py: 5/5 pass (they do not cover live_day). All 162 open gates evaluate without error; 17 show
   met; 13 name a file that does not exist yet; none is stuck on a commit or boot lookup. live_day checked on synthetic
   heartbeats (day index turns at 24 h run time, gaps add nothing). after_commit: an unknown token waits, a real one
   (J-6149) resolves to commit then first boot after it.
7. [V] The seven: J-3545 5/10 open; J-4471 2/7 done; J-3664 63/30 done; J-4023 6/30 done (judge retired, unrun);
   J-1983 0/1 open; J-3864 0/3 open (see above); J-2615 38/40 open. F-6270 said J-3664's read must give the by-day split
   (54 of 63 on one day); F-6400, in the part I read, does not. Other census rows: J-2222, J-2265, J-2490, J-3536,
   J-4319, J-3951 are all done.
8. [V] Census rerun today: 14 burst logs (9 on 11-30). Of 93 open file gates with no unit, 3 sit on a burst log:
   J-6142 (look_verb_shadow, 100 rows), J-6229 (dwell_release, 3), J-6379 (ask_what_shadow, 200). The census skips
   nascence.log, so J-3947's gate there was not tested for bursts.

### pending_restart_manifest
9. [V] PROMOTION_LIVE is covered by D-1020, D-1043 and D-1327 ("stays False; the flip is a separate founder go"); no
   open job owns the flip. So it is a false ORPHANED like the other four. Ledger rows naming each flag
   (decisions/jobs/findings): PROMOTION_LIVE 3/8/7, VALENCE_RANK_SHADOW 2/5/3, DOUBT_SEED 7/12/12, CONDENSED_TWIN 2/9/6.
   None of the four is set in the launcher.
10. [V] Regenerated: READY is now 19 (17 on disk; rows have grown). Every READY row count or hour figure recomputed with
    job_gate and met; J-3208 and J-6329 are date gates. Sections 1 and 2 match git (5 non-merge core/nodes commits plus one
    merge = 6 since the 12-19 14:09 boot) and no launcher change since boot. 5 ORPHANED unchanged.
11. [V] Test rerun: exit 97, all PASS lines. The changed files listed are Du's live logs (llm_calls, idle_prompt_capture,
    garden_life, supervisor_events...). The test runs on a temp repo (`--root`), its only subprocess is git. So it is Du
    writing, not the test. A run with Du down is no longer needed to know this.

### planning_process_redesign
12. [V] Line check over every commit that shrank a plan into docs/plan_history (45 plan/commit pairs, 32,370 lines over
    30 characters): 8 lines are not found in the new doc or history, all rewritten `next:`, heading or pointer lines.
    No content loss found. The By Cluster section is in the memory file project_nascence_plan_index.md (9 clusters,
    150 rows, "Unclustered (74)").
13. [V] No `cluster: top` left; plans/staged now: 77 numeric, 75 with none, 1 non-numeric (judgement_visitor: `peers`).
    S-0222 works when asked: `plan_ledger.py literal_will --mentions fill_barrel_from_spring` shows F-0559, F-0570 and
    D-0097; without `--mentions` they are absent. It depends on the caller remembering.

### world_historicity_specification
14. [V] No memory fragment holds the surge percept ("deep grinding roll" appears only in book text); nascence.log has 0.
    Whether it fired on 11-10 depends on where he was, which I found no record of. Prompt captures (12-13 on) have no
    line putting the driftwood on the mantel. The look line is not logged. world_substrate location (`study`) agrees with
    the objects file and so disagrees with the position.
15. [V] 741 objects: driftwood_17 is the only one whose last move is a storm yet sits outside `shore`/`gone`. 738 shared
    with world_substrate agree on location. 29 study larder items sit slightly past the study's 4.2 m width (a separate
    placement slip). Latent burial (F-0152) has run live: 13 burials, 25 reveals in shore_events.jsonl (last write 12-01);
    its reveal line appears 0 times in the log and memory, so no sign he noticed one [I]. Acoustics: the same function
    serves cat sounds, with recent cat percepts in soundscape_state.json.

### world_store_write_fence
16. [V] The 11 files write logs or their own app folder, none physical world state; take_reads_state only reads axiom.
    Tests exist for 7 of the modules and point the log elsewhere or only mention the name; errand_hand, goal_origin,
    visitor_shadow and lane2_wonder_reask have no test. Wider coverage: see "Many state writers have no fence".
17. See "swallowed" above. Only one other test reaches open_parcel (J-6196) and it uses lab_env.isolate(db="empty").
    The fence log has 6 enforce refusals from 5 scripts; the only care_package one is 12-19. The test was not run.
18. [V] Read the history file by search (126 job ids in the J-0714..J-1334 range), not end to end. AST check: 509 try
    blocks with a NonLiveWriteError handler in 87 files, 0 ordered after a broad except. 39 handlers do not re-raise
    (30 log, 9 return quietly), and 170 broad `except` blocks wrap a direct guard_path call without re-raising. The write
    is still refused there; only the loud failure is lost.
