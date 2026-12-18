# Unchecked GPT items verified, regulatory_loop_closure plan staged, working tree committed and cleaned

## Session timing
- **Session started:** 2026-11-20 21:54:03 UTC
- **Last message before wrap:** 2026-11-20 22:18:27 UTC
- **Wrapped:** 2026-11-20 22:18:27 UTC

## Summary
Picked up item 8 of the previous handoff (HANDOFF_20261120_215148, the GPT-brief items not yet checked), verified four of them against live code and logs, and staged a read-only plan to chase down what the log-only regulatory readouts could do. Then committed the whole shared tree in five groups after a window-crash cleanup, repaired one corrupted plan file, merged one of two stranded job branches, and gitignored generated files.

## Decisions
No `/decide` rulings this session. Founder instructions only: commit in five groups leaving out large/generated files (travis, in chat); merge `jobrun/J-4433` and `jobrun/J-4030` (travis, in chat; J-4030 then failed to merge, see Fixes); gitignore the generated leftovers.

## Builds
- Plan `docs/staged/regulatory_loop_closure.md` (staged, read-only, Phases 0 to 2). Phase 0 job J-4649 (regulatory loop inventory) is queued and ready, not run.
- Commits on master: bf8701b1 (ledgers), 55cbf5fb (regenerated audit reports), 81fc40fd (recovered work from closed windows: follow_line HARDEN_V2B J-4119, judge_condensed_thought J-4581, j2996 gold report J-3717, lab scripts and Gemini packs), 9aa2bd5e (jsondu Phase 0/0b, 32 files), a68c6694 (docs and drafts), 2cc97e5b (prompt registry P-0044 stale), 4ed13d2c (merge of jobrun/J-4433: Follow Line strict_yes, flag off), 2f8bbb91 (.gitignore), edcd608a (ledger rows). Nothing pushed. The tree is clean.
- P-0044 (Follow Line WHY/CONSEQUENCES/AGAINST) set to investigation=stale with a note, because HARDEN_V2B appended two sentences to the WHY and CONSEQUENCES prompts. `prompt_registry.py check` is clean and `function_size_ratchet.py check` is green.

## Fixes
- `docs/plans/the_consciousness_program.md` had been rewritten as UTF-16LE with BOM and mojibake (an em dash as the three characters `ΓÇö`), so git saw a 97 KB binary change. Reversed with decode UTF-16, then encode cp437, then decode UTF-8, LF line endings. The result is byte-identical to HEAD. The corrupted copy is at `C:\Users\USER\AppData\Local\Temp\claude\ae61dc913ea77536\b2df5114-fb5f-4db0-8df1-6b0c0f3e795c\scratchpad\the_consciousness_program.utf16.bak`. [INFERRED] a PowerShell Set-Content/Out-File default encoding by some other window did it; not traced.
- `.gitignore` now excludes `docs/ledger_backups_20261117/`, `docs/lab/jsondu_phase0/volumes/`, `export/`, `sample_pin.json`, `docs/*.jsonl.lock` and `docs/*.mp3`.

## Findings
- F-5452 (verified): Ignition Promotion cannot fire. `PROMOTION_LIVE` False; the orchestrator already calls `register(self)` (`core/orchestrator.py:380`) so the module docstring is stale on that step; the monologue hook (`nodes/inner_monologue_node.py:1409`) only calls `observe()` and never awaits `maybe_promote()`. Going live needs the flag plus that await. Shadow log 11-14 to 11-21: 4680 rows, 993 eligible, grid hits 1146/926/660 at 0.6/0.7/0.8.
- F-5453 (verified): the only multi-slot Memory Service caller is `core/follow_line.py:964`, and its `why` and `how` slots are dead (free text where an edge id and a fragment id are needed). Ride log: follow:what 4075 of 4407 nonzero, follow:why 0, follow:how 0.
- F-5454 (verified): Prism seeds but does not resolve. 511 prism-source Frontier questions, 2 resolved (0.4%), 504 faded, 166 ever offered. Comparison: curiosity 3.0%, asked 4.5%, dream 9.8%.
- F-5455 (inferred) and F-5456 (verified): live vs log-only. LIVE: stream_drive sets the idle gap, homeostasis feeds affect (`AFFECT_SOURCE_PROTOSELF` True), somatic. LOG-ONLY: arousal (`AFFECT_SOURCE_AROUSAL` False), emotion_construction (`EMOTION_CONSTRUCTED` False), attention-schema control (`AST_CONTROL` False), idle allocator. The earlier unverified line that Arousal reads the protoself is correct: `arousal.py:93-97` reads `homeostasis.status()` arousal as interoceptive PE.
- The `jobrun/J-4030` branch (c7e11c1e, 11-15) conflicts with master in `core/frontier.py` (master gained about 345 lines, including `finding_from_lookup`) and `core/follow_line.py` `_expire`. I aborted the merge rather than hand-resolve a base store. A plain re-application would also leave newer mutators unlocked.
- Three dirty worktrees (`C:/wt/wt_wf5`, `wt_we2`, `wt_wf9`) hold nothing needed: J-2972 is already on master as 5b156455, wt_we2 is line-ending noise, wt_wf9's edit is already on master. [INFERRED] for wt_wf9, from an empty diff against master, not a line-by-line read.

## Open
1. J-4649: run Phase 0 of `docs/staged/regulatory_loop_closure.md`; output `docs/reviews/regulatory_loop_inventory.md`. Ready now. Next action: `/job-run` or `job_queue.py next`.
2. J-4654: redo J-4030 (frontier RLock, `FOLLOW_LINE_OFFLOAD` off) on current master, lock every mutator including the newer ones, keep the `finding_from_lookup` guard. Next action: run the job in a throwaway worktree. Restart-gated.
3. J-4648: drop or fix the dead `why`/`how` slots in `follow_line._stop_connections` (F-5453). Next action: after items 2 and any follow_line commit, edit `core/follow_line.py`. Restart-gated.
4. J-4647: read-only analysis of why Prism questions rarely resolve (F-5454).
5. Carried from the previous handoff, untouched: J-4626 (Witness cup empty since 11-14), D-0971 and J-4629, D-0970 and J-4645, and the follow-up jobs J-4630 to J-4644.
6. Three older unmerged branches not examined: `claude/jovial-carson-3c0dd3`, `j2437-ambiguity-window-stage-a` (Stage A ambiguity window, 900 lines), `keep/stash0-2026-08-29`. Next action: founder decides keep or delete.
7. 86 worktrees exist, 55 `jobrun/*` branches. Cleanup not done. Next action: `/job-run` housekeeping or a manual prune; the three dirty ones above are redundant.
8. [OPEN] Ledger rows F-5452 to F-5456, J-4647, J-4648 and J-4649 were logged without `--session`, so the session rollup misses them (it shows only J-4649, J-4654 and P-0044). The tools have no retroactive stamp and ledgers must not be hand-edited. They are listed here by id instead.

## Warnings
- `core/follow_line.py` now carries HARDEN_V2B (J-4119) and strict_yes (J-4433), both restart-gated. Nothing has been restarted, so neither is live.
- The ignored files (ledger backups, jsondu volumes and exports, mp3, lock files) are still on disk. The mp3 is commercial music and must stay out of any public repo.
- Du's `data/nascence.log` last line was 08:21 on 11-21 at the previous check; Du may be down.
- A handoff-note quirk: the git log shows commits by other windows landing during this session (3838f77e, 3b507fe2, 51b67a49). Check `git log` before assuming the tree matches this document.

## Pointers
- Plan: `docs/staged/regulatory_loop_closure.md`
- Findings: F-5452 to F-5456 in `docs/findings.jsonl`; previous handoff `docs/session_handoffs/HANDOFF_20261120_215148_gpt-review-hidden-questions-decide-sweep.md`
- Code touched by findings: `core/ignition_promotion.py`, `core/memory_service.py`, `core/follow_line.py`, `core/curiosity_queue.py`, `core/arousal.py`
