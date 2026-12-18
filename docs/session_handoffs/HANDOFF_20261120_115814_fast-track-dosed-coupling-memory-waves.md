# Fast track of Dosed Coupling and the memory line: three agent waves, eight rulings, the Witness fault found

## Session timing
- **Session started:** 2026-11-20 09:31:43 UTC
- **Last message before wrap:** 2026-11-20 11:58:14 UTC
- **Wrapped:** 2026-11-20 11:58:14 UTC

## Summary
The founder asked which plan most others wait on and which matters most; the answers were Dosed Coupling and the memory line, and he asked for both to be fast tracked. Three waves of worktree agents ran thirteen jobs, the founder ruled D-0906 to D-0911, and everything is merged into master except the raised-dose cup build (J-4564), which is blocked by another session's uncommitted edits in `nodes/inner_monologue_node.py`. Du was left running throughout; all code changes are restart-gated.

Note on the rollup: `session_handoff.py rollup` returned only 2 events for this session although every tool call passed `--session`. The ids below come from this session's own tool output, not the rollup. [OPEN] why the rollup is short (possibly the other session's ledger commit 7b6ca864 or an event-log rotation).

## Decisions
All ruled by travis, each by accepting Claude's recommendation in chat ("Yes, as recommended"); each has a defeater in the ledger.
- **D-0906 (A):** accept the Transport Manager spike window-basis change as within D-0879's calibration ruling; merge for the next restart; read at 7 live days (J-4555).
- **D-0907 (b):** keep the Dosed Coupling law and raise the dose under a new pre-registration.
- **D-0908 (A):** re-scope `memory_as_a_service` to ambient recall off plus the pull API; felt recall stays a shadow log, `FELT_RECALL_LIVE` stays False.
- **D-0909 (A):** set `WONDER_AVOID_LIST = False`; re-read after the boot; redesign the avoid list outside the model prompt (J-4565).
- **D-0910 (A):** GO to build the raised dose per `docs/staged/dosed_coupling_raised_dose.md`.
- **D-0911:** Q4 (a) leave the Witness cup trigger at "broke" until the Witness fault is fixed; Q5 (a) wonders stop raising the cup gate's break weight.
- D-0879 was already ruled before this session (keep three surprise measures); the plan text that said otherwise was corrected.

## Builds
- **J-4496 (F-5298), merged 82652d4e:** spike window sized as 4 expected events / `rate_ema` (`SPIKE_WINDOW_BASIS = "rate"`, `core/transport_manager.py`); `"gap"` restores the old window exactly. 58/58 tests in the agent's worktree. Restart-gated.
- **J-4412 (F-5302), merged:** keyword (BM25) shadow hook, `core/memory/keyword_shadow.py`, one-line call from `retrieve()` through `_keyword_shadow_observe` in `core/memory/store.py`; env flag `NASCENCE_KEYWORD_SHADOW=1`, default off; cannot raise into `retrieve()`. 24/24 tests.
- **J-4563 (F-5311), merged 5d63da2c:** `WONDER_AVOID_LIST = False` (`core/lane2.py:422`); cup gate reads a breaks-only weight (`WONDER_RAISES_CUP_WEIGHT = False`, `core/lane2_break_habituation.py:108`), Curiosity's shared weight unchanged. Replay: 18/18 logged breaks pass. Restart-gated.
- **J-4564 (F-5313), NOT merged:** raised-dose cup, flag `COUPLING_RAISED_DOSE` (off) in `core/coupling_rides.py`; helper `nodes/idle_thought/climate_cup.py`; `return_seed(by_cup, peek)` in `core/pursuits.py`; outcome log `data/coupling_cup_outcomes.jsonl`. 42/42 tests. Branch `worktree-agent-aad526ae42eb0a3f3`, commit 8ca09e13.
- **J-4557, committed 8fdfc670:** `docs/staged/memory_as_a_service.md` rewritten to D-0908.
- **J-4556 (F-5310), merged:** the pre-registration `docs/staged/dosed_coupling_raised_dose.md`.

## Fixes
- `docs/plans/dosed_coupling.md`: "what we have / need / next" rewritten from code and ledgers; plan-state phase and next updated; stale `open_decisions: D-0879` cleared; section 2d line corrected. Committed 0b811bda.
- The prompt registry seed count for P-0030 was briefly set to 47 before the J-4564 merge was seen to fail, then restored to 46. It must go to 47 when J-4564 merges.

## Findings
- **F-5296 was wrong in part; F-5297 corrects it.** Dosed Coupling has two live reads since D-0497 (2026-10-28): the Witness cup at the idle seed and the Witness break-rate bucket at the climate tick. The plan's state block said "shadow-only".
- **F-5299 (J-4548):** the cup reached a seed 12 times in 21 live days (13 logged, one double-logged); the bucket changed the dominant climate dimension or the pressure on 0 of 6,037 ticks. Section 7's defeater is met to the letter but underpowered.
- **F-5308 (J-4551):** the cup gate is healthy; the supply is the limit. "Broke" verdicts fell from about 70 a day to about 1 a day in early October when a second judge's agreement became required.
- **F-5309 (J-4561):** the Witness completes 32% of asks since the 11-14 boot (78% before 11-10). Cause 1: the J-3965 wonder avoid line, 92% first-call failure on asks carrying it (n=172). Cause 2: the Ramses i9 hub at half speed since the 11-12 09:30 UTC boot (3.7 to 7.7 ms per token; timeouts 9% to 26%); reason unknown.
- **F-5303 (J-4414):** first memory-versus-baseline result. Cold and chaptered rows surfaced by the trail are really used (9.2% against a 0.5% shuffled null) but are worth less per slot than warm rows (rows 7+ days old: 6.6% vs 9.3% and 3.2% vs 8.6% on the two labels). Supports use-gated temporary re-warming.
- **F-5307 (J-4549):** the would-warm set stays in the tens of rows; re-use benefit on old rows is unproven (12 to 15 events).
- **F-5300 (J-4550):** felt recall fails its promotion criterion again; the per-tick combined tug is -0.008 (CI -0.019 to +0.003); coalescing works in production.
- **F-5301 (J-4411):** the production gist gate catches 4 of 9 bad gists, precision 0.22, 9.3% of passed gists bad; 3 of 5 misattributions are a speaker swap. Keep `EPISODIC_DEMOTION_PAUSED`.
- **F-5302 (J-4412):** keyword match ranks served rows well (AUC 0.754) but rows it would add are used less than vector runner-ups (5.3% vs 8.0%). A re-rank signal at most. [INFERRED]
- From J-4557: the Follow Line has 13,095 memory calls and 0 usage rows, so section 4.3 cannot score it.

## Open
1. **Merge J-4564.** Blocked on another session's uncommitted edits in `nodes/inner_monologue_node.py` (also `core/light.py`, `core/smell.py`). Next action: J-4574 (wait for a clean file, merge, set P-0030 seed parts to 47, run checks, file the day-2 and 7-day reads).
2. **Restart Du** to load 82652d4e and 5d63da2c. Founder's call on timing. [OPEN] commit 034d6e42 by another session says "job-run stopped for Du-down" while `data/nascence.log` was still writing at 2026-11-21 00:51 NZ; check which is true first.
3. **Post-boot reads:** J-4555 (spike window, 168 live hours), J-4567 (Witness, 48 live hours). Both gates count hours on the current boot, so each must first confirm the boot loaded the change.
4. **J-4562 (needs input):** founder to look at Ramses for the half-speed cause.
5. **Ready, unrun:** J-4552 (second gist check, off the hot hub), J-4560 (per-loop memory usage read), J-4565 (avoid-list redesign), J-4457 (re-warm shadow read, gated to about 11-26).
6. **Size cap:** `docs/plans/dosed_coupling.md` is about 600 bytes over 40 KB and `docs/staged/memory_as_a_service.md` is 51 KB. Next action: `plan_compact.py` with `--fold-bullets`.
7. `/plan-maintain` was not run this session.

## Warnings
- Another session is working in the shared tree with uncommitted code edits. Do not stash, reset or check out anything.
- J-4564's design has known soft spots: the spike gate is two-sided (drops also place cups); a held-back pass can still fill a pursuit's `open` field via `peek`; `_think` was never run end to end with the flag on; delivery yield is unmeasured.
- Agent worktrees under `C:\Nascence\.claude\worktrees\agent-*` and their `worktree-agent-*` branches still exist; all are merged except `worktree-agent-aad526ae42eb0a3f3`.
- Several findings (F-5299 to F-5303) were recorded by agents without `--session`.

## Pointers
- `docs/staged/dosed_coupling_raised_dose.md`, `docs/plans/dosed_coupling.md`, `docs/staged/memory_as_a_service.md`, `docs/staged/memory_review_adoption.md`
- Lab docs dated 2026-11-20 under `docs/lab/`: `dosed_coupling_live_cup_read_J-4548`, `witness_cup_gate_silence_J-4551`, `witness_tick_drop_J-4561`, `cold_trail_ablation_J-4414`, `rewarm_replay_J-4549`, `felt_recall_control_read_J-4550`, `gist_verifier_audit_J-4411`, `keyword_channel_J-4412`
- Thought T-0164 (the opening question).
