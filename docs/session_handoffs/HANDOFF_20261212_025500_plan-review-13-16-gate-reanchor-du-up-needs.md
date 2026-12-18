# Plan review rows 13-16, then gates that reset every boot: re-anchoring, Du-up needs list, silent-writer sort

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-12 02:55:00 UTC

## Continue with
Goal: finish the one-by-one plan review (oldest first, founder agrees each disposition before a row is ticked) and keep Du's evidence reads moving.
First action: row 17 `memory_knowledge` in `docs/reviews/plan_review_checklist_2026-12-12.md` is REVIEWED BUT NOT TICKED. The founder asked for the plans memory_knowledge, memory_multiway_linking, cognitive_geometry and the new `knowledge` plan to be treated as one program; the merge ruling (below, Open 1) has not been made. Make it (decide.py open then rule `--by claude` with a defeater, per the 12-07 delegation), then tick 17 and go on to row 18.
Do not redo rows 1-16. Do not re-anchor the 37 job gates again. Do not use `--since-boot` on any new gate.

## Summary
Rows 13-16 were reviewed and ticked (friction_and_self_evidence_plan, self_relate_pass_archived, affect_drives, curiosity_goals_dreams), with jobs made for each gap. The founder then pointed out that Du has booted 438 times and that "since boot" gates throw away the data from every earlier boot, which is why the queue said nothing was left to do with Du up and he was stopped. That became a gate re-anchoring pass, a Du-up needs list, and a sort of the 36 silent log writers.

## Decisions
- Row dispositions agreed with the founder: 13 keep partial, jobs for B5 and B6 and the sowing trace; 14 superseded, tick as is; 15 keep live, Item D prerequisite job, gates fixed; 16 keep partial, plan-state rewritten (prism retirement D-1400/J-5898 recorded, essay flips already on, Items 3 and 5 deferred with a revisit condition).
- Founder: data must be combined across all boots. No ruling number; it is the standing instruction behind every gate change below.
- No new D- ids this session beyond the earlier D-1502.

## Builds
- `scripts/du_up_needs.py` (read-only) writes `docs/reviews/du_up_needs.md`: every unmet gated job, live hours left, from the recent row rate. 140 unmet; 85 accruing; at 7 days of Du up 59 are met.
- `~/.claude/skills/job-queue/job_queue.py`: new `set-gate` subcommand (`--all-boots`, `--match K=V` repeatable, `--match -` clears, `--file`, `--rows`, required `--why`). Keeps job ids; logs `job_gate_set`. Suggestions S-0369 and S-0370 filed for review.
- Jobs made: J-6007 (why Du's 73 sow attempts never land), J-6010 (B5 vs peer_correspondence B5 tracks, gated on 3 marcus challenge letters), J-6014 (Item D prerequisite: log t4_commit and tension_discharged, give two caller-less events callers; isolation required), J-6015 (B6 into the B1 dwell, 500 rows since 640aee18), J-6016 (Item E review, file missing until J-5271 flag), J-6017 (somatic read, 22 of 40 when made).
- 37 jobs re-anchored across all boots with `set-gate --all-boots`: J-2189 2240 2369 2559 2614 3432 3549 3568 3649 3743 3754 3923 3947 4020 4091 4480 4603 5148 5331 (they already had a `since_ts` change anchor) and J-2491 2496 2668 3450 3526 3538 3548 3567 3621 3630 3633 3638 3698 4121 4176 5808.
- 11 gates rewritten to a form the matcher understands (see Findings): J-3450 3567 3754 4091 4121 4176 4480 4603 5148 (match), J-3743 (now reads `data/critic_replies.jsonl`), J-5586 (now reads `data/common_ground_llm_shadow.jsonl`). J-4585 closed, retired by D-1037.
- Job states: J-5788 released to open (flips were already done 12-09); my earlier boot-anchored jobs J-6008/9/11/12/13 closed and re-added without a boot anchor.

## Fixes
- Plan state: `docs/plans/curiosity_goals_dreams.md` plan-state block rewritten (phase and next).
- Checklist rows 13-16 ticked in `docs/reviews/plan_review_checklist_2026-12-12.md`.

## Findings
- F-6971 (verified): Du has dispatched sow 73 times since 08-27, zero ever succeeded. 72 refusals "the tin is not here" (63 on 10-19), 1 "not their season" on 12-11 (random packet pick). So the B4 gate is blocked by tin location and packet pick, not by Du's wish to sow. Job J-6007 traces it; D-0050 (no seeding) stands.
- Gate counting: 44 open jobs counted rows "since boot" and reset every restart; 57 more wait on live hours (those do accumulate). After the pass only 7 stay per-boot on purpose: J-2242 (needs one long uptime), J-2645, J-2651, J-2655 (a new boot's 3,100 heartbeat rows), J-2658 (old 6,000-row shared log), J-3632 (old essay log), J-3690 (shared provisional_identity log). The last three need a commit anchor; `set-gate` cannot set `since_ts`, so close and re-add with `--since-ts` and a new id.
- Silent writers (full table `docs/reviews/silent_writers_2026-12-12.md`, by a read-only agent; matcher facts verified, intended rewrites inferred): of 36 jobs with zero rows in 14 live days, 11 were gate defects (the matcher only knows `key=value` and `key!=None`), 17 triggers rare, 1 flag off (J-3864, `WATERSHED_PROMOTE_SCAN=False` at `core/watershed_promote.py:342`, needs code edit and restart, founder call), 3 wrong file or retired, 4 event-gated or false alarm (J-5756 rows carry `t_arrive` not `ts`; real count 9 of 10).
- After the rewrites: J-3450, J-3567, J-4121, J-4176, J-4480 are MET; J-4091 89/100, J-3743 50/200, J-5586 3/10, J-3754 3/17, J-4603 0/10, J-5148 0/1. Nine other reads became READY after re-anchoring: J-2668 3526 3538 3621 3633 3638 3698 3630 5808 (J-3630 and J-5808: check row dates for pre-change rows).
- My own mistake, corrected: I first anchored B6, Item E and somatic jobs to the current boot (J-6011/12/13), which discarded earlier boots. Fixed.
- Wrong claims I corrected: the three essay switches were already on and `MODEL_TERMS_LEDGER` was already True; the plan text was stale. Do not trust a plan's "still False" without checking the live flag.
- Overlap [INFERRED]: friction B5 may already be covered by peer_correspondence_plan's "both B5 tracks live"; J-6010 checks it first.

## Open
1. Row 17 memory_knowledge merge ruling. Proposal made, not accepted yet: `knowledge` becomes the successor for memory_knowledge improvements 1, 3, 4; improvements 2 and 5 stay with memory_multiway_linking; memory_knowledge closes once Stage A and its shadows are read. Plus jobs: decide whether PPR trail is already covered by the linking plan (J-2369, J-5210, `recall_trail_edge_aware`), Stage B re-enable gate on `epistemic_stageb_shadow.jsonl`, anchor J-3346 and J-3663, release J-5895 (its next steps are restart-gated). Blocked on: founder yes. Next: ask, then do.
2. Four gates the matcher cannot express: J-3568 (b vs a not separable, key is `follows` for both), J-3649 and J-5079 (phrase inside a text field), J-3947 (`nascence.log` is text). Next: S-0370 (substring operator and text-log mode), or read J-5079's 9 matching rows by hand.
3. Restart. Du was shutting down at 12:57 on 12-12. Many writers load or count only while he runs; restarting him and keeping him up is the biggest lever (founder-launched, Job-object rule). Founder sitting needed for J-5171 flag sheet, J-4875 blind labels, D-1482 and D-1483, and J-6000/J-6002/J-6003/D-1279/J-5111 from the earlier window.
4. The 7 per-boot jobs above (J-3632, J-3690, J-2658 need commit-anchor re-adds).
5. J-3864 flag flip (founder), J-5895 hot-lane disconnect burst (restart-gated steps).
6. Rows 18 to 139 of the checklist.

## Warnings
- `docs/map/handoffs.md` and `docs/map/reviews.md` are over the 25,000-byte cap; `estate.py check` is RED on both (MAP_OVER_BUDGET). That is a design question, not a trim; bring it to the founder.
- Uncommitted ledger churn from other windows is in the shared tree. Only this session's own new files were committed, by path. Never git stash, reset or checkout in `C:\Nascence`.
- `set-gate` is a change to a skill tool; S-0369 asks for review. A gate can only be edited for boot restriction, match, file and rows, not `since_ts`.
- Your reads are only as good as their match: after any new gate, run the count (`job_gate.gate_status`) once to see it is not 0 by a matcher quirk.

## Pointers
- `docs/reviews/plan_review_checklist_2026-12-12.md`
- `docs/reviews/du_up_needs.md`
- `docs/reviews/silent_writers_2026-12-12.md`
- `scripts/du_up_needs.py`
- `docs/plans/memory_knowledge.md`
- `docs/staged/knowledge.md`
