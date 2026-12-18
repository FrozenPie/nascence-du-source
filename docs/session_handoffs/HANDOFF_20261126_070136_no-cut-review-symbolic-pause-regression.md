# shadow_distill review, symbolic_reading paused (D-1037), full regression after the no-cut work

## Session timing
- **Session started:** 2026-11-24 04:26:54 UTC
- **Last message before wrap:** 2026-11-26 07:01:36 UTC
- **Wrapped:** 2026-11-26 07:01:36 UTC

## Continue with
- Goal: start Du on the unbooted no-cut work, then verify it live.
- First action: start Du (Control Panel option 1), then watch `data/nascence.log` for "PROMPT OVER BUDGET" and bring each caller to the founder.
- Do NOT redo: the shadow_distill review, the full regression, the symbolic pause. All done and committed. Do not reintroduce any cut or selection-to-fit. Supervisor death (03:18 on 11-23) was deliberately set aside by the founder.

## Summary
Continued from the 11-24 no-cut handoff. Reviewed the committed shadow_distill build (its test passes, ratchets green), got the founder's ruling on symbolic_reading and paused it, then ran the full 631-script test regression in throwaway worktrees and found no real regressions beyond two pin tests of the old cut behaviour, now marked superseded.

## Decisions
- D-1037 (ruled, by travis): pause the symbolic_reading lens now; accept the no-model option 2 if the reader gap stays near 0.15; literal symbols count as images; archive the lens if no reader shows value. Defeater: a reader beats the 0.15 gap, or a repaired passage-window log reverses the F-3916 null.
- :11441 context size: founder believes Ramses was set lower (to stop overflow to RAM). The repo cannot confirm: `deploy/ramses/launch_ramses.ps1` and `CARE_PACKAGE_2026-08-23.md` say `-Ctx 8192`, `core/model_client.py` sends against 4096. Treated as 4096. Founder declined a note asking Ramses to report the live `--ctx`.

## Builds
- Commit 848556e7: `core/symbolic_reading.py` gains `PAUSED = True`; `read_symbolically` returns `None` before any model call. Set `PAUSED = False` to resume.
- Commit 7bb1bdd7: `scripts/_test_text_clip_curiosity.py` and `scripts/_test_J-2911_render.py` marked SUPERSEDED (skip), same format as the earlier 27.

## Findings
- shadow_distill (fdf208e6): `scripts/_test_J4962_distil_groups.py` ALL PASS; cut_census 126 <= 126, function-size ratchet green, prompt registry OK (two old DEAD-with-caller warnings, P-0021 and P-0097, not from this work). Unverified: the other callers of `grade_gist_faithfulness` (`core/journal_grounding_shadow.py` lines 94, 109, 177; `core/journal_observation_shadow.py:41`; `core/memory_levels.py:1409`) now send sources uncut and were not size-checked against the 8192-token judge window.
- Regression: 631 `scripts/_test_*.py` run in a worktree of HEAD, 57 not exit 0, 51 of those also fail at the commit before the no-cut work (a backlog of old failures, not triaged). 6 differed: two real (now superseded), four were noise from running 6 in parallel in one worktree (hermetic-guard hits on shared `data/` files; they pass alone once the leftover files are cleared). Parallel runs in one worktree make `data/` hermetic tests unreliable; run those serially.
- `scripts/life_smoke.py`: 4 FAIL (bat at dusk, bat feature-first, book LEARNS the name, name now known); identical at the pre-change commit, so not caused by this work.
- All 94 changed `core/` and `nodes/` files compile.
- `docs/reviews/pending_restart.md` regenerated: last boot 11-23 22:18, Du stopped 11-24 09:16; no flag needs flipping; the hands (wrist, code, drawing, eye) were switched on via the Control Panel on 11-22 and have been booted since.

## Open
1. Start Du and run the live checks: "PROMPT OVER BUDGET" in `data/nascence.log`, shadow_distill produces gists and the frontier advances, the grader's other callers do not overflow the judge window. Blocked on the founder starting Du.
2. The 51 old failing tests: untriaged backlog. Next action: decide whether to triage them (separate job).
3. `grounded_learning.consolidate` and `_self_relate_check` still need founder choices (from the 11-24 handoff).
4. Reruns of E1, E2, E6, E14 on uncut prompts after Du restarts and produces new samples.
5. `docs/staged/spark_and_loops.md` is about 68 KB against its 40 KB cap.
6. About 28 switched-off flags in `pending_restart.md` have no owning job or decision. Separate cleanup.

## Warnings
- The shared tree carries other sessions' uncommitted edits (many `docs/plans/*.md`, `docs/prompt_registry.jsonl`, review audits). Commit by explicit path; never stash, reset, checkout or restore.
- 29 old tests are now superseded (skip), which hides any other change they would have caught.
- In Bash, `$TEMP/wt_*` worktrees were removed; none remain from this session.

## Pointers
- `docs/reviews/pending_restart.md`, `docs/reviews/J-3140_symbolic_reading_repurposing.md`
- `core/symbolic_reading.py`, `core/memory_levels.py`, `core/left_lane.py`
- `scripts/_test_J4962_distil_groups.py`
- `deploy/ramses/launch_ramses.ps1`
