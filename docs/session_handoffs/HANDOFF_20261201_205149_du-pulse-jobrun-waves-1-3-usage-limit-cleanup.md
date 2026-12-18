# Du pulse after the 11-28 restart, job-run waves 1 to 3, usage-limit stop and cleanup

## Session timing
- **Session started:** 2026-11-28 10:17:25 UTC
- **Last message before wrap:** 2026-12-01 20:51:49 UTC
- **Wrapped:** 2026-12-01 20:51:49 UTC

## Continue with
The goal was to work the job queue in waves overnight on 11-28/29 while Du was live. Waves 1 and 2 finished and are merged; wave 3 died on the usage limit and nothing from it landed. The first action for a resuming session is to decide whether to re-dispatch the 11 released wave 3 jobs (listed under Open) with `/job-run` against today's queue. Do not redo waves 1 and 2, and do not re-apply the three patch files blindly: master has moved a long way since 11-29 (factory flow build, 36 flow switches), so each patch must be re-read against current code first. This window holds no plan claims or lab lease.

## Summary
A pulse one hour after the 11-28 22:15 NZ restart showed Du healthy. Two job-run waves then closed 21 jobs and opened decisions D-1096 to D-1106; a third wave of 16 jobs was cut off by the Fable usage limit on 11-29. On 12-02 the session resumed only to clean up: 11 dead job claims released, unfinished edits saved as patches, three empty worktrees removed.

## Decisions
None ruled. Opened for the founder by wave agents (all `--by claude` questions, none ruled here): D-1096 (hold deferrable background hot-lane calls during a human turn), D-1097 (two Reflection drafts on human turns), D-1098 (conversational_action_bridge Phase 2: park, redesign or build flag-off), D-1099 (bring FOLLOW_LINE_OFFLOAD and the frontier archive live together or apart), D-1100 (wrong wrist-device name "or watch light"), D-1101 (system prompt for the J-4533 replay), D-1102 (two conflicting D-1071 rulings ten minutes apart), D-1103 (which list-length limits count as a cut), D-1104 and D-1105 (estate-ask gate), D-1106 (garden summary re-emitting the wet-earth smell every 5 seconds). These are three days old; check each with `decide.py show` before acting, since later sessions may have overtaken them.

## Builds
- Wave 1 (merge f9909198): J-4891 set `FOLLOW_LINE_OFFLOAD = True` (db51b25f, F-5968); J-4892 set `FRONTIER_ARCHIVE_MODE = "on"` and added the sidecar to the backup list (4475f54e, a7e41d1e, F-5969). Both were restart-gated at the time.
- Wave 2 merges: J-5051 pending-restart manifest filter (ad0dd984, F-5985); J-5133 missing-object detector no longer flags "without a X" (dafce737, F-5971); J-4995 estate-ask gate tightened in shadow (6510868f, F-5982); J-5062 deep-memory feed cap built flag-off (0fd99426, F-5974); J-4962 closure dream prompt gets the whole last scene plus the list-limit inventory (9eb8e878, F-5980); J-5138 world-manifest write moved to a writer thread (b324ae5c, F-5983, F-5984); J-5059 cold banners on ROADMAP and AWAITING_EVIDENCE (estate_method merge, F-5981).
- J-5064 moved four finished or dead plans and corrected seven stage words (F-5972); committed with the plan notes as fd85afae.
- A reusable wave script was written for the Workflow tool; it lives only in this session's transcript folder and is not in the repo.

## Fixes
- `docs/lab/jobrun_wave3_leftovers_2026-11-29/`: `J-5078.patch` (farewell-echo test), `J-5150.patch` (feed-cap flag and its test), `J-5151.patch` (wrist-interview parser), plus scratch scripts for J-5135, J-5136, J-5157 and a regenerated manifest draft for J-5159. All untested.

## Findings
- F-5956: every missing-object flag in the 14-day window, including both CRITICAL ones, came from the idiom "without a X". Fixed by J-5133.
- F-5965 (J-4287): median wait from human message to Voice start was 75.3 s; about 31 s is model compute and about 20 s is lost queueing on the hot lane behind background calls. The Critic rejected nothing in 31 of 31 cycles.
- F-5957 (J-4886): commit 371b5c84 did not shorten retrieve_memory (median 5.0 s before and after).
- F-5959, F-5960 (J-4994): the dedup sweep is off the event loop, but long night freezes remained, with the loop stuck in other memory-database readers. Cause inferred, not tested.
- F-5975 to F-5978 (J-5050): the code hand, drawing hand, image engine and eye had not fired once in 1,974 thoughts as of 11-28.
- F-5958, F-5962, F-5966: conversational_action_bridge Phases 1.5 and 2 were not built because 91 live replies held no real action dispatch and no missed look attempt.
- Wave 3 failure mode: each agent called `job_queue.py start`, died on the usage limit, and the workflow's retry then refused the job as already claimed by the same session id. A wave cut off by a limit leaves its jobs stuck in_progress and its worktrees behind. [INFERRED] from the start timestamps (11:37 UTC, the wave's launch time) and the retry results.

## Open
1. Eleven wave 3 jobs are open again and unworked: J-5145, J-5135, J-5134, J-5136, J-5151, J-5157, J-5158, J-5159, J-5153, J-5078, J-5053. Blocked on nothing; next action is a `/job-run` wave, after checking each briefing against current master.
2. J-5150 is marked done (2026-12-01, by another session) but `DEEPMEM_FEED_CAP_ON` is still False at `core/scholar.py:162`. [OPEN] whether the cap is switched on by an env variable or a flow switch; resolve by reading `Nascence_Control_Panel.ps1` and `core/flow_switch.py` for the cap's name.
3. J-3722 (social-cognition v4 judged sweep) and J-5117 (first-person idle prompt replay, about 600 hot-lane calls) need a window when Du is down.
4. J-4899: the Control Panel was changed by a wave agent (ddcd4567) to set `NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT=1`. Not reviewed by this session; next action is to read that commit.
5. Four leftover worktrees under the old scratchpad (`...\677b9276978c0f5e\c83e1bc5-...\scratchpad\wt_J-5078`, `wt_J-5150`, `wt_J-5151`, `wt_J-5149`). The first three hold the edits saved as patches; `jobrun/J-5149` holds one commit (6c246a75) made redundant by master. Next action: `worktree_dispatch.py cleanup --key <key> --force` once the patches are judged.
6. `/plan-maintain` was not run at this wrap, because the ledger changes are three days old and later sessions have run it since.

## Warnings
- The shared tree held about 18 uncommitted `core/` files from other sessions at wrap time. This session committed only its own paths.
- Do not trust any wave 1 or 2 "restart-gated" note as still pending: Du has been restarted several times since 11-29.
- The three patches were written against master at 85ba1de3.

## Pointers
- `docs/lab/jobrun_wave3_leftovers_2026-11-29/`
- `docs/reviews/no_cut_followup_J-4962_2026-11-29.md`
- `docs/staged/pending_restart_manifest.md`
- `docs/plans/conversational_action_bridge.md`
