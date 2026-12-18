# Bounded job-run batch (killed mid-run), dream timeout merge, comment and du_pulse commits, overclock baseline

## Session timing
- **Session started:** 2026-11-21 20:31:14 UTC
- **Last message before wrap:** 2026-11-22 20:03:25 UTC
- **Wrapped:** 2026-11-22 20:03:26 UTC

## Summary
Travis asked for a /job-run while Du was up. I ran plan-maintain, scoped a 16-job batch out of a 314-job open backlog, and dispatched it as one Workflow (wf_27791922-111). Travis closed the window mid-run, which killed the workflow after 11 of the 16 jobs had closed. I then committed the clean-up edits that were sitting in the tree, merged the one branch the killed run had left unmerged, cleaned up three empty worktrees, and captured a performance baseline because Travis had overclocked the CPU and fixed the RAM speed while Du was down.

## Decisions
- Scope of the run was my call, with Travis's "just run it": Tier 1 six jobs, Tier 2 one job, Tier 3 nine jobs across five plan-groups. J-4574 was left out because `nodes/inner_monologue_node.py` was dirty at the time.
- Travis told me the dirty files in the tree were not another window's work (the only other window was planning the MoE seat benchmark). He then approved committing the comment fixes and the du_pulse pair ("Yes, commit both"), and approved the merge and cleanup before the Du restart ("Yes merge and cleanup what you need to").
- No /decide rulings were made or opened by me. J-2122, J-2555 and J-2617 are on the identity_estate plan, which has an active hold, D-0041; the agents were told to record findings and not rule.

## Builds
- Commit `b93d83f4`: comment and docstring path fixes (`docs/memory_levels_plan.md` to `docs/plans/memory_levels_plan.md`) in `core/memory/store.py`, `core/memory_dynamics.py`, `core/memory_levels.py`, `core/refinery.py`, `nodes/inner_monologue_node.py`. Comment-only, 15 lines in and 15 out. This cleared the J-4574 gate.
- Commit `1405b52a`: `scripts/du_pulse.py` shows "school closed (weekend)" instead of a zero-count fault (S-0040), and `scripts/du_pulse_check.py` warns on a category missing from `CATEGORY_ORDER` (S-0215). Compile-checked only. I did not run `du_pulse.py`, because a run moves `data/.du_pulse_last`.
- Merge commit `e0bfcae6`: `jobrun/dream_overhaul` into master. It carries J-4481 (per-hub timeout budget, `DREAM_HUB_TIMEOUT_BUDGET = True` in `nodes/dream_node.py`, `core/model_client.py`, test `scripts/dream_hub_timeout_test.py`) and the J-2121 read doc `docs/lab/2026-11-22_J-2121_dream_closure_read2.md`. The J-4481 test passed ALL PASS from a throwaway worktree of merged HEAD, and `function_size_ratchet.py check` is green.
- Jobs closed by the batch (11): J-4690 (gate on J-2121), J-4743, J-4744, J-4747, J-4749, J-4750 (backfills), J-4746 (ROADMAP stage badges; plan-state set stages on three plans), J-2121, J-4054, J-4481, J-4682.
- Findings and jobs the batch produced, from `session_events.jsonl`: J-2121 gave F-5558, F-5559, F-5560 and spawned J-4883. J-4682 gave F-5561 to F-5569 and spawned J-4884 to J-4888. J-4054 gave F-5570 to F-5572 and spawned J-4889 to J-4892. J-4481 gave F-5573 and spawned J-4893 and J-4894.

## Fixes
- The comment path fixes above. `scripts/lab_sweep.py` shows as modified but differs only in line endings; nothing to commit.

## Findings
- No after-overclock performance data exists. Du shut down cleanly at 10:00:38 NZ on 11-22 (log line "Nascence shutting down."), and the PC rebooted at 10:52. I only captured a baseline, taken from the boot of 11-21 16:59 to 11-22 10:00: `[tick-cost] sensorium.tick` median 305 ms, p95 762 ms, max 1,543 ms over 685 ticks (from `data/nascence.log`); judge2 CPU hub :11440 median 6 to 9 s per call, drifting from about 9 s to about 7 s over the night (from `data/llm_latency.jsonl`). Judge1 :11439 is too prompt-mix dependent to compare (28 to 80 s).
- Hardware as read after the reboot: Threadripper 3970X reports MaxClockSpeed 3701 and about 112% processor performance at idle, which proves nothing about the overclock. RAM is four 16 GB G.Skill sticks in all four channels, configured at 3200 MT/s, which is the rated and official speed. Travis said I had flagged the memory as underspeed earlier; I have no record of that in this session and said so. [INFERRED] the reboot applied the memory fix.
- Killing the workflow left no running jobs, but the Teardown phase never ran, so the J-4481 build sat unmerged on `jobrun/dream_overhaul` while J-4481 was marked done. That is the general risk of marking a job done before its branch is merged back.
- At restart, J-4481's `DREAM_HUB_TIMEOUT_BUDGET` defaults to on: dream calls to :11442 get a 1,500 s budget, retries stay at 3 attempts. F-5573 is the evidence (the flat 300 s client timeout was why the :11442 failover calls failed).

## Open
1. Compare Du's performance after the restart against the baseline above. Blocked on Du having been up a few hours. Next action: rerun the tick-cost and per-hub latency comparison, plus the dream calls and memory-recall timings. [OPEN] whether the overclock helped.
2. J-4598 (gist-claims judge arm) and J-2122 (identity-estate ask shadow read) were interrupted when the run died. I released both to open with `job_queue.py release`. Next action: re-pull them in the next run. J-2122 sits under the D-0041 hold.
3. Never started: J-4736 (garden cause bindings truth test), J-2555, J-2617 (identity_estate, D-0041 hold). J-4574 (merge the raised-dose cup branch, J-4564/D-0910) is now unblocked because `nodes/inner_monologue_node.py` is clean; next action is to include it in the next wave.
4. J-4891 (flip FOLLOW_LINE_OFFLOAD after the J-4654 frontier lock redo) and J-4892 (switch on NASCENCE_FRONTIER_ARCHIVE at the next restart; D-0849 approved, J-4371 built) are restart-gated and were spawned by J-4054. Next action: check them against the actual boot after Travis restarts Du.
5. Uncommitted, deliberately held: the `docs/*.jsonl` ledgers, regenerated `docs/reviews/*`, `docs/ROADMAP.md`, `docs/staged/*` edits, three lab data files (`docs/lab/J-2970_calls.jsonl`, `J-3465_raw_gemma_V0.jsonl`, `J-3719_data/r1_mixtral.jsonl`), and the `public_repo` pointer (nested repo moved to `45b45bc`, J-4667, looks unpushed). Untracked: the Ramses note `deploy/ramses/NASCENCE_NOTE_2026-11-22_mixtral_11438_timeouts.md`, `docs/lab/J-3719_data/r1_mixtral_report.json`, `docs/lab/J-4110_heldout.py`, `docs/session_handoffs/HANDOFF_20261121_203027_du-pulse-grounder-timeouts-ramses-note.md`, the `.bak_closeout_20261121` files, and about 50 `docs/plans/*.md.lock` files that should be gitignored. Next action: a separate, user-requested ledger snapshot; push the nested `public_repo` before committing its pointer.
6. The remaining backlog after this batch: about 119 Tier 1 backfills and about 180 Tier 3 jobs, plus 169 deferred jobs gated on dates or counts. Du-up jobs are now valuable because Du is running; Du-down lab jobs are not the issue.

## Warnings
- `docs/staged/moe_seat_benchmark.md` is untracked and belongs to the other window planning the model benchmark; do not commit or edit it.
- Stale worktrees remain under `C:/Nascence/.claude/worktrees/*`, `C:/wt/*` and old scratchpad folders from earlier sessions; I only removed the four from this run. `jobrun/J-4030`, `J-4424`, `J-T1`, `we_2`, `wf_5` and `wf_9` branches are older and not mine.
- Do not run `du_pulse.py` twice in a row; the second run moves `data/.du_pulse_last` and shortens the window.
- My `session-wrap` rollup came back empty because the batch used job ids as `--session` values, not this session's UUID. The events above were rebuilt from `docs/session_events.jsonl` by job id.

## Pointers
- Workflow run: `wf_27791922-111`, transcript dir `C:\Users\USER\.claude\projects\C--Nascence\6a83b8ff-8d87-46b5-a4ae-85930b4652f0\subagents\workflows\wf_27791922-111`.
- `C:\Nascence\docs\lab\2026-11-22_J-2121_dream_closure_read2.md`, `scripts/dream_hub_timeout_test.py`, `docs/staged/dream_overhaul.md`.
- Baseline data sources: `C:\Nascence\data\nascence.log` (`[tick-cost]`), `C:\Nascence\data\llm_latency.jsonl`.
