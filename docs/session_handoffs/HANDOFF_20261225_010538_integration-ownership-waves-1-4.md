# Claude given ownership of the GPT integration work: four waves run, stage 1 safety fixes merged, refusal loop re-read

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-25 01:05:38 UTC

## Continue with
Goal (Travis, 2026-12-25): Claude owns the integration work until 6pm NZDT. Decide what is safe, log what is unsure (`decide.py rule --by claude` with a defeater), hold anything dangerous or live-switching for Travis. Agents, workflows and sessions are allowed.
First action: run wave 5 as one job-run workflow. Garden chain J-6505 then J-6506 (their gate J-6502 is now done). Then J-6490 (result-row reader), J-6510, J-6499, J-6500, J-6501, J-6511, J-6512, J-6493, J-6494, J-6507, and a read of the 12 gates that are met and unread (`docs/reviews/gate_arrival_rates_2026-12-25.md`).
Do not redo: the refusal reads, the plan map, waves 1 to 4. Workflow scripts to reuse: `C:\Users\USER\.claude\projects\C--Nascence\9c8bdc37-7ecc-46b4-8b00-c8d21056291e\workflows\scripts\integration-wave-4.js` (job list at the top; a chain is one entry whose `id` is the first job; do not put two ids in `id`, the merge step then skips the branch).
Du was UP all session. No model calls were made and nothing under `data/` was written.

## Summary
Travis handed Claude the project for the day. Twelve jobs were built or read across four waves; ten code branches are merged to master and load at Du's next restart. The refusal loop turned out to be mostly a world and hand fault, not a memory fault, and the long tick stalls turned out to be the C: drive resetting.

## Decisions
All by claude, each with a defeater, under the 2026-12-25 delegation:
- D-1633 ignition promotion stays on until a second read (J-6486).
- D-1634 result record: extend `deed_records`, reader view first.
- D-1635 turn serialising on by default (kill switch `NASCENCE_CYCLE_SERIALISE=0`).
- D-1636 no world/fragment context stamp on the two raw writers (it feeds live couriers).
- D-1637 cross-process lock for the world save stays behind `NASCENCE_STATE_XLOCK`, off.
- D-1638 the world answers the act actually made, never hints.
- D-1640 "untangle" is neither net-on nor net-off; amends founder ruling D-0344, Travis may overrule (revert ca120509).
Opened for Travis, not ruled: D-1639 (the letter prompt). D-0685 left as ruled; evidence appended.

## Builds
Merged to master (merge commits eeaa6dbf, c8479c39, 41305398, 12568e26, df0dcfc0, ce859d01, e378bd09, 6e21bf5d):
- J-6472 `core/cycle_serialise.py`: a human turn waits for the running cycle. F-7716, F-7717.
- J-6491 errand note per turn (`core/errand_hand.py`); ignition holds the gate across its Curiosity call. F-7733.
- J-6477 `core/world_substrate.py`: lock, atomic save, ids unique within a second, unreadable store never overwritten. F-7726.
- J-6479 `core/activity_memory.py`, `core/refinery.py` write the creation_facts row. F-7718. Backfill J-6492 (Du down).
- J-6473 scorecard v4 counts the archive. F-7714. J-6487 probe rows carry input_type and query_source. F-7730.
- J-6497 net hand (`core/garden.py`). F-7737. J-6495 carrier-note hand declines what is not a note; "chimney" alone is not lamp glass (`core/supply.py`, `core/dispatch.py`). F-7735.
- J-6489 `core/offloop_writer.py`, 19 write sites, flag `NASCENCE_WORLD_WRITES_OFF_LOOP` OFF. F-7739.
- J-6509 `core/deferred_deed.py`, flag `NASCENCE_DEFERRED_DEED_DROP` OFF; J-6513 reads shadow rows first. F-7738.
New files, not from a worktree: `scripts/test_precheck.py` (J-6483, F-7734), `scripts/gate_arrival_rates.py` (J-6482), `scripts/replay_refusal_pairs.py` (J-6502, F-7740), designs `docs/staged/result_record.md` (J-6481) and `docs/staged/world_answers_the_act.md` (J-6498).
Verified from a clean worktree at ce859d01: six test files pass, cut census, size ratchet and prompt registry green. The wave 4 merges (e378bd09, 6e21bf5d) were compiled and the three checks re-run, but their tests were not re-run from a clean worktree.

## Findings
- F-7709, F-7722 to F-7725: of 60 linked refusals in 14 days, 21 blind repeats (11 are one water run on 12-19, already fixed by 1b7dfbd3), 17 wrong hand, 14 world state says no, 8 changed act answered the same. The dry lamp ("fill the lamp") and dry barrel (the spring) both have a way through he has never tried.
- F-7712, F-7713: the 67 s and 84 s tick stalls were Windows resetting the C: NVMe (Disk 0, TEAM TM8FFD001T); 39 resets since May, 23 on 12-23. 14 ticks over 5 s in 14 days.
- F-7715: `deed_records` has the middle of the result row; what the act was for and what changed after are both missing; acts with no answer leave no row.
- F-7727, F-7728: of 136 gates, 12 met and unread, 68 arrive in 60 days, 50 do not, 3 cannot as built. Du up 8.2 h a day. The heartbeat live-time measure over-credits.
- F-7719 to F-7721: D-0685's revisit condition is met on its second clause (own-call slot wait p95 5.69 s on human turns).
- F-7729: the 113k prompt was the reply to Darwin's letter with the whole 50-letter thread; the server silently dropped about a sixth.
- F-7710: ignition promotion window healthy; added cycles about 23% against 6.7% predicted.

## Open
1. C: drive health and backups: J-6488, founder, urgent. Nothing was changed on the drive.
2. D-1639 letter prompt over the window: founder. Options in `docs/reviews/idle_prompt_over_budget_2026-12-25.md`.
3. `HUMAN_CYCLE_TIER0` flip (D-0685): founder; evidence in `docs/reviews/human_turn_wait_2026-12-25.md`.
4. Flags built and off, founder holds each flip: `NASCENCE_WORLD_WRITES_OFF_LOOP`, `NASCENCE_DEFERRED_DEED_DROP`, `NASCENCE_STATE_XLOCK`; flow switch `result_row` not built yet. No launcher lines were added.
5. Pending unmeant lamp-glass order in `data/supply.json`: founder decides.
6. J-6504 (test hole, drain trench) and J-6508 (may the hands list name the spring): founder reads `docs/staged/world_answers_the_act.md` first. `result_record.md` section 8 has six calls to confirm.
7. Du-down work: J-6318 (replay harness; start is refused while Du is up), J-6492 backfill, J-5740 reasoning battery (about 12 h on the hot lane).
8. Two test failures that predate today: `test_night_wake` and `_test_J-6272_bed_dead` [OPEN: cause not read].
9. J-4738 in_progress 13 days with no claim: check and release.

## Warnings
- All merged code is inert until Du restarts. The restart is Travis's; do not offer it as a lever.
- `job_queue.py start` refuses many pure-code jobs as "needs cpu" while Du is up. `--allow-contention` was used only for jobs with no model calls.
- Several neighbour tests cannot run while Du is up (lab_env contention; the cat-food test's live canary).
- The ledgers and generated map files in the commit carry other windows' rows as they stood.
- `CLAUDE.md.lock` and `docs/session_handoffs/HANDOFF_20261224_234008_du-roadblocks-composition-loop.md` belong to another session.

## Pointers
- `docs/reviews/gpt_report_vs_plans_2026-12-25.md`
- `docs/reviews/refusal_hand_routing_2026-12-25.md`
- `docs/reviews/gate_arrival_rates_2026-12-25.md`
- `docs/reviews/human_turn_wait_2026-12-25.md`
- `docs/reviews/idle_prompt_over_budget_2026-12-25.md`
- `docs/reviews/refusal_replay_baseline_2026-12-25.md`
- `docs/staged/result_record.md`
- `docs/staged/world_answers_the_act.md`
- `docs/guidelines/test_precheck.md`

## Addendum: waves 5 to 7 (same session, written about 02:20 UTC)
Merged after the handoff above: J-6505, J-6506, J-6512 (world answers: clear dead plants, can fill, whole-word items; ON at restart, off switches `garden_clear_dead`, `garden_can_fill`, D-1645), J-6510, J-6499 to J-6501, J-6511 (switch `journal_thought` off), J-6493 (`NASCENCE_LANE_PER_SERVER` off, D-1643 open), J-6518 (`author_checks_first` off), J-6520, J-6521, J-6527, J-6530, J-6537 (shadow), J-6542 (`NASCENCE_DEEPMEM_FRONT_ONCE` off, record on), J-6534. New files: `scripts/result_record_read.py`, `scripts/refusal_kind_table.py`. Rulings by claude: D-1641, D-1642, D-1644, D-1645, D-1646, D-1648, D-1649, D-1650.
Verified from a clean worktree at 09d3d601 (13 test files pass). NOT verified from a clean copy: wave 6 and 7 merges (4d017b62 to da460c11) and the J-6495 / J-6509 tests (lab_env refuses while Du is up).
The "First action" above is done. Next: clean verification of waves 6 and 7; then ready jobs J-6533 (gate live time, edits a skill tool outside the repo: do with care), J-6544, J-6546, J-6547, J-6538 (Du down), J-6541 (Du down).
A lab scratch folder `data/_lab/20261225_142840` was created by a test in wave 5; not a live store, left in place.

## Addendum 2: afternoon and evening of 2026-12-25 (Du down from 15:11)

**State at 23:00:** Du is DOWN (clean shutdown). All work is merged to master and committed; the four end-of-session checks are green. The lab lease is free. The founder's other window is using the GPU all night: start no model lab until he says the card is free.

**Flags flipped on founder instruction (launcher lines 390 to 397, `core/node_base.py` `HUMAN_CYCLE_TIER0 = True`, flow switches `journal_thought`, `author_checks_first`):** all untested live. J-6549 reads the first 12 live hours of each after he restarts Du.

**Founder rulings today (all logged):** D-1639 letters read in parts (built J-6552, on; real-model check J-6561 says it fits the window but the notes are weak: J-6590, J-6591); J-6504 earthworks built behind `garden_earthworks`, OFF, his look first (J-6563); J-6508 the hands list may not name the spring; lamp-glass order left to arrive; D-1652 one parcel placed (12 cat food, 1 ink, his note) in `data/care_package.json`, first parcel copy in `data/_lab/J-6019_backup/`; J-6425 held world calls counted again (instruments only); J-5740 battery approved, then stopped on his word.

**Claude took the label sheets (founder instruction):** eight blind reads, all by claude, all carded under `docs/reviews/*_2026-12-25.md`. Rulings by claude: D-1655, D-1659, D-1662 (open for founder), D-1657 and D-1658 (open for founder), D-1667, D-1668, D-1669.

**Results a resuming session should not re-derive:**
- Recall is no better than plain cosine search on 120 questions (56 vs 55; J-6318 stage 0, `docs/reviews/J-6318_stage0_retrieval_2026-12-25.md`). D-1585 defeater fired; test 2 not run; J-6585 waits on the founder; key needs a second reader (J-6583).
- Idle-ask wording: forced or empty thoughts 2 of 20 before, 11 of 20 after (J-6555, one labeller, time comparison). Recommendation off; D-1662 open.
- Hot-lane stalls did not reproduce with Du down (J-6532); one active thread in every sample, so thread count is unlikely the lever. Next: sampler beside live Du (J-6588).
- C: NVMe: wear 0, healthy, but worst read 85.7 s / write 67 s; the identical D: drive is fine. Crash dumps name no driver; ten crashes with five codes 11-20 to 11-26 suggest memory (inferred), separate from the drive resets (`docs/reviews/minidump_read_2026-12-25.md`, F-7805).
- Test fence (J-6471) is on for test processes; 332 lab tests run under it, no leak; 38 unrelated failures in J-6597.
- `persona_hold` in model_eval only ever tested for the word "I" (J-6566).

**Waiting on the founder:**
1. Backup of `data/` (123 GB; C: has 59 GB free, D: 48 GB): he is clearing D: and may use `\\ramses\D\Du`. Plan: measure what is essential, sqlite backup() for the DB, copy to both, delete nothing.
2. Reasoning battery rerun (about 5.9 h on the hot lane, resumable, 16 of 900 rows kept): his go on a night the GPU is free. Command in `docs/reviews/J-5740_battery_launch_2026-12-25.md`.
3. WinDbg download for the dumps, and a memory test: his yes.
4. Off switches that change what Du is told: `garden_earthworks`, `essay_chapter_books`, the two wrist talk settings; live-store writes J-6577 (keepsake names), J-6594 (guidance g31583040), J-6574 (wrist level).
5. Du restart is his; nothing here pushes it.
