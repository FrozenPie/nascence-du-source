# Overnight job-run spree (Du up) and morning decide-review

## Session timing
- **Session started:** 2026-11-20 11:44:13 UTC
- **Last message before wrap:** 2026-11-20 21:12:59 UTC
- **Wrapped:** 2026-11-20 21:12:59 UTC

## Summary
The founder went to bed and asked for as many jobs as possible to be run until 8 am with Du up. Nine Workflow waves (about 140 job attempts, roughly 115 marked done) ran between about 00:45 and 07:50 NZDT on 2026-11-21, then a /decide-review ruled 19 of 22 open decisions. Only docs and ledgers were committed; worktree build branches were merged into master during the run.

## Decisions
Ruled by travis in /decide-review (session label decide-review-20261121): D-0914 leave legacy path; D-0915 keep done_when second call in shadow, judge-quality read first; D-0916 keep closure gate enforcing until his hand-read of the 7 yes rows; D-0917 rewrite P-0088 so null is admissible; D-0918 leave CONTEMPLATION; D-0919 model labels confirmed for the five sheets; D-0920 not yet; D-0921 re-base the flip criterion and tighten the overlap rule; D-0922 close as now; D-0923 not yet; D-0924 raise the commit cap only after a new pre-registered re-score; D-0925 both hub fixes (lab-only hub plus server patch with :11439 idle-unload 0); D-0926 score name-blind and name-aware separately; D-0927 rehearse; D-0928 build a tideline scene clause; D-0929 keep the habituation block; D-0930 keep sampling; D-0931 snow counts as wet; D-0932 not yet, run J-4616 first.

## Builds
Merged into master via worktree_dispatch merge-back (all test-side or flag/shadow-gated, effective at Du's next restart): J-4462, J-4572, J-4552, J-4239, J-4429, J-4430, J-4263, J-4501, J-4488, J-4492, J-4543, J-4460, J-4435, J-4172, J-4530, J-4566, J-4165, J-4415, J-4455, J-4467, J-4469, J-4593, J-4489, J-4507, J-4246, J-4606, J-4608, J-3680, J-4221, J-4228, J-4477, J-4479, J-4482, J-4524, J-4559, J-4569, J-4600, J-4373, J-4159, J-4331, J-4475, J-4421, J-4615, J-4493. J-4534 comment fixes were committed by explicit path (5c51a431). function_size_ratchet and prompt_registry checks were green after the final merges; registry key P-0013 was updated for J-4489's rename.

## Fixes
J-4543 fixed pulse_shadow reading r.detail instead of r.raw (gpu_util was always None). J-4488 stopped CoalescedJsonStore.load silently dropping a dirty entry. J-4492 made _commit_gist roll back an unlinked gist. J-4608 snow now has a ladder position in sensorium/soundscape.

## Findings
F-5341 through F-5435 cover this run. Notable: F-5359 judge hubs :11439/:11440 are single-request servers with no cancel on disconnect (D-0925). F-5421 Follow Line WHY gain is real but smaller than the replay (+11 points raw), 4.3% of post-boot WHYs are a list-parse artifact. F-5430 do not enable JUDGE1_ADAPTIVE_TIMEOUT_ON while Ramses is slow. F-5411 recalled-fragment logging cost.

## Open
1. J-4605 (needs-input): docs/plans/the_consciousness_program.md was emptied by a crashed J-4528 at about 00:51; the restore was denied by the permission classifier. At wrap it is 97910 bytes in the working tree, so someone restored or edited it. Verify against HEAD (git diff), then re-run J-4528 and J-4577. [OPEN]
2. J-4613 (needs-input): Ramses :11441 (command-r7b) refused connections from about 02:33 NZ on 11-21 and Du's Follow Line failed over. Check whether it is down on purpose.
3. core/follow_line.py has uncommitted HARDEN_V2B prompt edits (live since Du's 11-20 12:17 boot) that block merging jobrun/J-4433 and building J-4609/J-4610. Founder to commit or review them.
4. D-0904, D-0912, D-0913 are still open (D-0912/D-0913 are drafts you edit yourself: docs/staged/cat_overhaul_litter_wording_DRAFT.md and docs/staged/maths_method_hints_levels_10_17_DRAFT.md).
5. Follow-up jobs implied by the rulings were NOT spawned: D-0915 judge-quality read, D-0917 P-0088 prompt rewrite and re-measure, D-0921 overlap-rule tightening and re-based read, D-0924 pre-registered re-score, D-0925 lab hub and nascence_cpu_server.py patch, D-0928 tideline scene clause then uptake rerun, D-0926 scoring split. Spawn them with job_queue.py spawn.
6. Founder spot-checks: docs/lab/J-4513_spotcheck_sample.md (8 items) and docs/lab/J-4515_spotcheck_sample.md (5 items).
7. Not touched on purpose: restart-gated flips J-4319, J-4332, J-4334, J-4509, J-4510, J-4511; prompt rewrites J-4499, J-4220, J-4505, J-4587; hub-dependent labs (wait on D-0925); 66 jobs under active Holds; 166 deferred jobs.
8. Unbuilt despite a job: J-4424 (think_equivalence harness), J-4487, J-4229, J-4592 produced no commits; J-4422 waits behind J-4421; J-4433 branch unmerged.
9. plan-maintain was not completed: its decision-edge resync step failed with a PermissionError on memory/_memory_edges.jsonl (file locked). plan_index was re-run after the rulings.

## Warnings
Agents used their job id as --session, so session_handoff.py rollup for this session id is empty by design; use job_queue/findings/decisions ledgers (F-5341..F-5435, D-0912..D-0932, J-4591..J-4622). Uncommitted core/ and scripts/ edits from other sessions remain in the tree (core/drowsy.py, homeostasis.py, orchestrator.py, sound_knowledge.py, stream_drive.py, transport_manager.py, scripts/j2996_pursuit_gold_report.py, scripts/judge_condensed_thought.py): not committed by this session. docs/staged/jsondu.md and humanity_scorecard files were also left out of the commit. The 11-21 workflow wave 4 was stopped by TaskStop (one hung agent) and its branches merged by hand.

## Pointers
Commit of docs/ledgers: see git log (message begins "Overnight job-run 2026-11-21"). Workflow transcripts: C:\Users\USER\.claude\projects\C--Nascence\47124fb1-919b-47fd-b304-37f5d2df2977\subagents\workflows\. Reusable wave script: ...\workflows\scripts\job-run-overnight-w3-wf_17bd04b0-9ef.js (args {analysis:[...], builds:[...]}). Decision ledger: python C:/Users/USER/.claude/skills/decide/decide.py list --open.
