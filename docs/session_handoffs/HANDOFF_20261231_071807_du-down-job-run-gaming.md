# Job runs while Du was down, then a CPU/Ramses run while Travis gamed (12-31)

## Session timing
- **Session started:** 2026-12-31 02:31:56 UTC
- **Last message before wrap:** 2026-12-31 07:18:06 UTC
- **Wrapped:** 2026-12-31 07:18:07 UTC

## Continue with
Goal: finish the GPU-bound jobs once Travis says the GPU is free. First action: ask or confirm that, then bring the tier up with `scripts/start_supervisor_detached.ps1` and run J-6791, J-6772 step 2, J-6803, J-6792, J-6810. Do not redo the finished jobs; do not restart Du unasked.

## Summary
Two job-run waves ran while Du was down; wave 2 was stopped when Travis said he would game, then CPU-only jobs ran in the background and all finished. At Travis's request the hot model was unloaded and the work committed.

## Builds
- J-6773 (CRITIC_INTERNAL_NAMES_ON = True, F-8114); J-6777 (letter notes one call per letter, P-0190, F-8101); J-6783 (D-1756 ruled by Claude); J-6732 (NASCENCE_FLOW_TENSION_REVIVAL_SHADOW=0).
- J-6797 (idle own-copy recall exclusion, F-8123; self-match left as J-6805); J-6799 (NASCENCE_RECALL_SIM_SLOTS off, J-6809 holds the flip); J-6795 (want stamped with fragment/pursuit id, F-8126); J-6802 (NASCENCE_COMMIT_COMPOSED_NAMED=1, F-8122; J-6804 checks after 60 live h; D-0815 defeater likely to read fired).
- J-6453 (volition+look object needs a willed look verb; replay 169 to 50; no flag, live next start, F-8132).
- J-6774 (witness probe Path 2 built, Path 1 removed, NASCENCE_FLOW_WITNESS_SAMPLE=1, F-8130; command-r7b weak 8/12; J-6811, J-6812).
- J-6772 step 1 (self-matches dropped, 36 pairs not 63, F-8131).
- J-6780 design `docs/staged/second_voice_paths.md` (F-8124, J-6806+); J-6793 design in `docs/plans/t4_watershed.md` (F-8128, replay J-6810).
- J-6794, J-6798, J-6800 done; J-6784 closed (already built, 69024d6f).

## Findings
- F-8097..F-8114 cover wave 1 labs and reads; F-8118..F-8121 backfills; F-8127 (read-count signal, D-1758).
- A dead process's lab lease (`isolate-51672`, from `lab_env.isolate`) refused four jobs; releasing it with `claims.py lab release` fixed them.

## Open
1. D-1757 (ignition promotion repeated-topic stop): Travis. Options: keep + same-topic guard + self-match fix (recommended), switch off, keep as is.
2. D-1758 (read-count signal): Travis. Test quality first (recommended), retire, or wire in.
3. J-6791, J-6772 step 2, J-6803, J-6792, J-6810: need the local GPU model.
4. J-6791 partial `--check6` arm in `scripts/replay_critic_rider_j6460.py` is committed unfinished and unrun; job is open.
5. 45 unread letters from Du to Travis (session-resume note); not yet read out.
6. Pre-existing test failures seen by agents: beachcomb_latch, code_hand_J4898, wood_tin_reach, and 4 in `_test_competence_fence.py`.

## Warnings
- Hot lane :11433 and the supervisor are STOPPED (by Travis's request). The CPU server on :11442 (no GPU layers) is still running; nothing is watching the local servers now.
- A `pytest -q -n 6 tests` process (PID 28208) not started by this main session was running at wrap; left alone.
- 22 `jobrun` worktree entries remain; not investigated.
- `CLAUDE.md.lock` is untracked, pre-existing, left alone.
- Checks at wrap: plan_maintain exit 0, regression 25/25, cut census, size ratchet and prompt registry green. 6 flags read ORPHANED in the pulse; not read.

## Pointers
- `docs/staged/second_voice_paths.md`
- `config/du_switches.env`
- `scripts/start_supervisor_detached.ps1`
