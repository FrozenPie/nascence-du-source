# Job-run while Du is down: six waves, about 90 jobs closed

## Session timing
- **Session started:** 2026-11-21 00:30:09 UTC
- **Last message before wrap:** 2026-11-21 02:45:03 UTC
- **Wrapped:** 2026-11-21 02:45:06 UTC

## Summary
The founder asked for a job-run while Du is down, quick easy jobs first and long labs last. Six waves of up to 20 agents each closed roughly 90 jobs (hygiene/backfill, short analysis, small builds), spawned about 30 follow-ups, and ended with `plan_maintain` run once and a docs/ledger commit `95acf755`. Du was never started.

## Decisions
- No rulings were made by this session. Agents opened D-0991, D-0992, D-0993 (question for the founder) and others; none is ruled.

## Builds
- J-4706 (F-5511): `scripts/nascence_cpu_server.py` now drops abandoned requests, `supervisor.py` / `launch_servers.ps1` set judge1 :11439 resident. Live only after the hubs restart; follow-up J-4735 (needs hands).
- J-4700: `memory_levels_plan` compacted 280 KB to 39 KB (history in `docs/plan_history/memory_levels_plan.md`); J-4710: `memory_as_a_service` under the cap.
- J-4731: JSONDU Phase 1 converter design as section 6c of `docs/staged/jsondu.md`; J-4675 split into J-4731..J-4734.
- J-4635: drawing_hand design note only (F-5498), no code. J-4721: frontier concreteness check `is_abstract_question` in `core/grounding_injection.py`, shadow-only.
- J-4587 part (a): `_ACHIEVED_JUDGE_SYS` reworded in `core/commitment_ledger.py`, P-0125 marked stale.

## Findings
- J-4664 verified GPT review claims F-5483..F-5489; J-4687 wisdom export F-5500; J-4701 done_when shadow read F-5496; J-4629 D-0971 consequences F-5499; J-4669 found the reader already tolerant, F-5481.
- The local judge hubs ARE running (:11433, :11439, :11440, :11442, :11445) while "Du is down"; only the thinking process is stopped. Ramses :11438 accepts connections but returns nothing.

## Open
1. J-4587: replay of 103 shadow rows through judge_mixtral blocked (Ramses :11438 silent); rerun from a HEAD worktree when it answers. A founder ruling is needed before a stricter overlap rule.
2. J-4717: tension-judge J1 timeouts; offline analysis recorded, hub unreachable.
3. J-4690: needs a way to edit a job gate; job_queue has no such option.
4. J-4705 (lab hub on a live tier), J-4634 (audio download, D-0947), J-4638 (delete docs_site/), J-4164 (merge jobrun/J-3750): each needs the founder's OK before anything runs.
5. J-4679, J-4612, J-4001, J-3208, J-4173, J-4689: waiting on a Du restart, live rows, or an upstream job.
6. Restart-gated flag flips (J-4319, J-4332, J-4334, J-4631, J-4509, J-4510, J-4511, J-4632) and the long lab_experiment jobs (about 80) were not run.
7. Technical positioning builds J-4716, J-4718, J-4719 touch the same state-file writers; run them one at a time.

## Warnings
- The rollup for this session shows only T-0177 because every agent used its own job id as `--session`; use the job ids above and `plan_ledger.py` to see the work.
- Uncommitted code from other sessions remains: `core/memory/store.py`, `core/memory_dynamics.py`, `core/memory_levels.py`, `core/refinery.py`, `nodes/inner_monologue_node.py`, `scripts/du_pulse.py`, `scripts/du_pulse_check.py`, `scripts/lab_sweep.py`, `public_repo`. Do not commit them blind.
- J-4741's commit also carried another session's header refresh in `docs/plans/transport_manager.md`.
- `docs/staged/*.md.lock` / `docs/plans/*.md.lock` files are untracked plan_state locks; not committed.

## Pointers
- Run log: `docs/reviews/plan_maintain_run.md`; commit `95acf755`.
- Scratch plan JSON: `C:\Users\USER\AppData\Local\Temp\claude\e15646b0a3a7fb78\a75ffe56-dbf6-4764-9e61-93facd813a6f\scratchpad\plan3.json`
- Workflow journals: `C:\Users\USER\.claude\projects\C--Nascence\a75ffe56-dbf6-4764-9e61-93facd813a6f\subagents\workflows\`
