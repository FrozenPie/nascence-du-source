# Restart-gated flags flipped before Du's next boot, sky cutover set to now

## Session timing
- **Session started:** 2026-11-21 00:30:09 UTC
- **Last message before wrap:** 2026-11-21 03:12:19 UTC
- **Wrapped:** 2026-11-21 03:12:19 UTC

## Summary
Second half of the job-run session (first handoff: `HANDOFF_20261121_024506_jobrun-six-waves-du-down.md`). On the founder's instruction every restart-gated flag with a ruling and owner job was flipped in code, three of the four founder-OK'd jobs ran, and the sky cutover was moved to the current moment. Nothing was restarted; every flip takes effect at Du's next boot.

## Decisions
- The founder approved in chat: flip all restart-gated flags before the restart, and OK'd jobs J-4705, J-4634, J-4638, J-4164. The founder also asked for the sky cutover to happen now. No new /decide rulings were made.

## Builds
- Flags flipped to the values their rulings specify: `ACHIEVED_JUDGE_GATES_RETIREMENT` True (J-4319, D-0815, core/commitment_ledger.py); `SETTLE_OVERLAP_SHADOW` True, log-only (J-4334, D-0945, core/follow_line.py; J-4631 closed as duplicate); `VALENCE_RANK_SHADOW` True (J-4632, D-0961, core/memory/store.py:2025); `SKY_MODE`="live" (J-4509, D-0749, core/world_place.py); `COMMITMENT_ANCHOR_LIVE` True with `COMMITMENT_ANCHOR_DOSE` 0.5 (J-4510, D-0754, core/concerns.py); `FALLEN_TREE_CONSEQUENCE` True (J-4511, D-0841, core/locomotion.py).
- J-4332 (F-5545): census project and fragment-context tail-seek env defaults changed to on, `BECOMING_NODES_ENABLED` True (WRITE/SEED/PROJECT left False per D-0745), `PRACTICAL_FIRST` True (D-0720 option A), `COMMON_GROUND_SHADOW` True; two tests that pinned old defaults were updated.
- J-4638: docs_site/ removed (commit adc68726, D-0965), archive at C:/Nascence_archive_J-4638/docs_site_HEAD_9c87a583.zip.
- J-4634: five public-domain/CC0 recordings from archive.org added to data/music (gitignored); the playable shelf went from 1 to 7.
- J-4164: already merged (commit 64a85f25), no action needed.
- Sky cutover: `SKY_CUTOVER_TS` set to 1795230800.0 (2026-11-21 03:13:20 UTC) in core/world_place.py, committed via safe_commit; Du is down so no old-model window exists.

## Findings
- J-4705 was not run: available RAM was 1.1 of 63.9 GB, the :11442 dreamer hub holds about 29 GB and :11439 judge1 about 15 GB, so the lab hub's own defeater (under 10 GB headroom) is met. The agent appended this to the job.
- [INFERRED] `common_ground_shadow` plan note failed because that plan lacks a "## Current State" heading; run `plan_compact.py common_ground` first.

## Open
1. After the next boot, check the new reads: J-4870 (D-0815 168-live-hour check), J-4871 (sky sleep-onset read), J-4873 (PRACTICAL_FIRST 720-live-hour read), plus `becoming_nodes_shadow.jsonl` and `common_ground_shadow.jsonl` gaining rows and peak RAM / sync_fragment_context time on the next sleep.
2. J-4705 (lab hub): retry when the hubs are down or RAM is free; next action is a RAM check.
3. J-4054 (merge jobrun/J-4030 and flip FOLLOW_LINE_OFFLOAD): not run because the founder did not OK that merge.
4. Worktree directory `...\scratchpad\J4332_wt` could not be deleted (permission denied); `git worktree prune` was run.
5. From the earlier handoff: J-4587, J-4717, J-4690, the long lab_experiment jobs.

## Warnings
- None of the flips has been exercised against a live boot; their reads are all post-restart.
- Uncommitted code from other sessions still sits in core/memory/store.py (VALENCE_RANK_SHADOW flip was committed from a HEAD copy, working_tree_synced was false for that file), core/memory_dynamics.py, core/memory_levels.py, core/refinery.py, nodes/inner_monologue_node.py, scripts/du_pulse*.py, scripts/lab_sweep.py, public_repo.

## Pointers
- `docs/staged/pending_restart_manifest.md` for the restart-gated flag list; ledger snapshot commit 2758764d.
