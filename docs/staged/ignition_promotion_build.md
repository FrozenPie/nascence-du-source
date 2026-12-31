# Ignition Promotion — shadow-first build plan (staged, 2026-11-26)

```plan-state
stage: live
phase: Phase 3 live window at threshold 0.8; PROMOTION_LIVE=True since 2026-12-24 (D-1619); first read F-7710
verified: 2026-12-31
evidence_read: 2026-12-31
next: Founder ruling on the repeated-topic hit (D-1757); Recall self-match job from F-8123; check pre-affect lines on promoted cycles after the next start.
open_decisions: D-1757
cluster: 2
```

**Status:** LIVE (Phase 3 window at threshold 0.8, `PROMOTION_LIVE` True since 2026-12-24, D-1619). Written from D-1020 (ruled A by travis, 2026-11-23), parent plan `docs/completed/regulatory_loop_closure.md`,
evidence in `docs/reviews/regulatory_loop_candidates.md` section 1, original design `docs/staged/ignition_pressure_and_time.md` Option E.
Doc only: this plan writes nothing to `core/` or `nodes/` and flips no flag. Source job J-4941.

## 1. What is being built, and why

`core/ignition_promotion.py` can already evaluate a building, grounded stream thought against a held ignition level, a refractory
and a cap (`PROMOTION_MAX_PER_HOUR = 2`), and `maybe_promote` can hand it to `run_cycle(thought, input_type="internal")`. It cannot act:
`PROMOTION_LIVE = False` and nothing awaits `maybe_promote` (F-5452; the hook at `nodes/inner_monologue_node.py` ~1424-1427 calls
`observe()` only). The goal is a live, capped addition to the dissonance accumulator's own fires, reached in four gated phases,
shadow first (Dosed Coupling: one path, capped, refractory, grounded only).

Evidence on file (from the candidates review, counted 2026-11-23; re-verify before relying): 5,996 shadow rows, 1,313 eligible,
45.9 percent of eligible rows already seen by the ledger commit scan, cap simulation about 1.35 to 1.54 promotions per dense live hour
against about 2.5 existing ignition fires per hour (roughly 55 to 60 percent more deliberate cycles, inferred). A shadow cannot show
that a promoted cycle is better than the accumulator's; only Phase 3 can.

## 2. Hard rules

1. Nothing flips until each phase's gate is met and recorded. `PROMOTION_LIVE` stays False through Phases 0 to 2.
2. Frozen functions (D-0878): the await lives in `run_forever`, not `_think` or `_run_cycle_impl`. Logic goes in `core/ignition_promotion.py`
   (a function named `attempt_promotion`), called from the hook by ONE line. Before the session ends:
   `python scripts/function_size_ratchet.py check` must exit 0; if `run_forever` grew by the one line, `accept --why "J-NNNN: one-line call, logic in core/ignition_promotion.py"`.
3. No readout to Du (D-0434): the ignition level and the promotion are never shown to him. He feels only the consequence (an extra internal cycle).
4. No prompt text is added, so no registry change is expected; if the cycle's seed changes, run `prompt_registry.py check`.
5. Do not hand-edit ledgers; use the tools. Never stash or reset in the shared tree.

## 3. Phases

### Phase 0: stage the await, flag still False
- In `core/ignition_promotion.py` add `async def attempt_promotion(signals, thought, scan_saw)`. When `PROMOTION_LIVE` is False it
  evaluates exactly as `maybe_promote` would (same eligibility, threshold `LIVE_THRESHOLD`, refractory, cap, `_cycle_active`
  single-flight check) but does NOT discharge or run a cycle. It writes one `would_have_awaited: true` row (threshold, ignition level,
  `ledger_scan_saw_thought`, whether `_cycle_active` was set, what blocked it) to `data/ignition_promotion_shadow.jsonl` via `shadow_log.append`.
  When True it calls `maybe_promote`. Fail-open, own try/except, local imports.
- In `run_forever` add one line beside the `observe` call: `await ignition_promotion.attempt_promotion(...)`. When False the await must never
  delay the stream loop (no sleeps, no LLM call, no lock).
- Tests (isolated temp-path store, read side too): flag False writes the row and never calls `run_cycle`; flag True with a stub orchestrator
  calls it once; cap and single-flight honoured; an exception inside returns without raising. Do not touch the live store.
- Gate to exit: tests green, ratchet green, `scripts/cut_census.py --check` green. The code is inert until Du restarts (record in
  `docs/reviews/pending_restart.md`).

### Phase 1: rerun J-3940's read (offline, after at least 72 live hours of Phase 0 rows)
- Count live hours with the J-3940 report's own definition (re-read it; the candidates review only assumed 10 or more rows per clock hour).
- Per-threshold refractory simulation over 0.6, 0.7, 0.8 that honours the real refractory and cap AND models the reservoir discharge a live
  promotion causes (the earlier greedy simulation ignored that a discharge resets the reservoir and changes later rows). Report promotions per
  live hour, added deliberate cycles as a share of `data/ignition_log.jsonl` fires, and the topic repetition rate of would-be promotions.
- Use `would_have_awaited` rows to measure how often `_cycle_active` would have blocked a promotion (single-flight loss rate).
- Record each number as a findings-log row; `--confidence verified` only where a command was actually run.
- Defeater check (from D-1020): revisit if promotions exceed 2 per live hour, added cycles exceed 60 percent, or over half of would-be
  promotions still duplicate scan-caught thoughts. Any of these opens a decide row, not a quiet tweak.

### Phase 2: rule on the duplicate share
- 46 percent of eligible rows are thoughts the ledger commit scan already caught. Options: (a) skip when `ledger_scan_saw_thought` is true
  (promotion becomes a gap-filler for what the scan misses), (b) promote anyway, (c) promote but require a higher level. Phase 1 reports
  the volume left after the skip, which is what (a) costs.
- Open as a `/decide` entry with a defeater. Claude recommends (a) unless Phase 1 shows the remainder is too small to matter; then the question
  becomes whether the idea is worth keeping, which is D-1020 option C's ground and a founder call.
- Gate to exit: ruling recorded.

### Phase 3: short live window at threshold 0.8
- Flip `PROMOTION_LIVE` only on a founder go, with `LIVE_THRESHOLD = 0.8` (highest, lowest volume), cap unchanged at 2 per hour, for a bounded
  window (suggest 6 to 12 live hours, set at the go). No other threshold before this window is read.
- Measure: promoted cycles per hour, cycle cost (LLM calls and latency against the deliberate-cycle budget), topic repetition across consecutive
  promoted cycles (rumination), whether the accumulator's own fires fell, and any change in Du's behaviour through consequence. A promoted cycle
  on a thought the scan caught is a duplicate: count it.
- Stop conditions: repeated topic in promoted cycles, over 2 per hour, a cycle failure loop, or any harm signal. Flip back to False and open a finding.
- Gate to exit: the window read recorded as findings, then a separate decide on keeping it on, changing thresholds or retiring the idea.

## 4. Open questions for the founder (none block Phase 0)
- Window length for Phase 3 (suggested above, not ruled).
- Whether Du's deliberate-cycle LLM budget has changed since D-1020 (a defeater there).

## 5. Not in scope
Arousal into carried affect (D-1021, own plan), attention-schema control, the idle allocator, any change to the dissonance accumulator,
and any threshold outside the grid before Phase 3 has been read.

## 6. Jobs to spawn
Phase 0 build (code, restart-gated); Phase 1 read (lab, gated by evidence of 72 live hours of `would_have_awaited` rows, not a date);
Phase 2 decide; Phase 3 live window (needs_input, founder go).

## Current State — verified 2026-12-31
- **2026-12-31** (F-8123): J-6797 (F-8123): the F-8106 pre-affect self-match is fixed (33f5e87e, on at the next start). Recall has the same self-match and is a separate open job. PROMOTION_LIVE and D-1757 untouched.

- **2026-12-31** (F-8105): J-6486 second window read (F-8105): the repeated-topic defeater of D-1619/D-1633 is hit (road-scrapings twice running on 12-31); cap, completion, added-cycle share and silence share are inside limits. HELD for the founder, PROMOTION_LIVE unchanged. F-8106: every promoted cycle's pre-affect matches the thought itself (sim 1.00).
- **2026-12-25** (F-7710): J-6434 first Phase 3 window read (F-7710): PROMOTION_LIVE is True in code since 2026-12-24 23:17 (D-1619). 10 promoted cycles in 14.3 wall hours (0.70 an hour, never over 2 in an hour), all completed, median 69 s against 71 s for other internal cycles, 0 scan-caught duplicates, no consecutive repeated topic; the word silence is in 4 of 10 promoted thoughts (watch). Accumulator fires did not fall (44 in window); added deliberate cycles about 23 percent. No stop condition hit. D-1633 (claude): keep on at 0.8, read again at 48 live hours.

- **2026-12-08** (F-6737): J-5781: D-1327 (a) built. A thought the ledger scan already saw is not promoted; shadow rows list blocker ledger_scan_saw. PROMOTION_LIVE stays False. Older lab_env tests not yet run (J-5786).
- **2026-12-08** (F-6658): J-5255 Phase 1 read done (F-6658): at 0.8, 1.10 promotions per live hour, net +6.7 percent deliberate cycles, 77 percent scan-caught (trips the D-1020 duplicate defeater). Phase 2 question opened as D-1327; PROMOTION_LIVE still False.

- **2026-11-30** (F-6129): Block was stale: Phase 0 was built by J-4979 (651d1ef4, flag False) and 1565 would_have_awaited rows exist (F-6129); Phase 1 read job spawned.
