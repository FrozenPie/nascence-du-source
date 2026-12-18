# One night mode, pair-reading test, plans brought up to date (2026-12-11, Du down)

## Session timing
- **Session started:** 2026-12-11 00:59:42 UTC
- **Last message before wrap:** 2026-12-11 01:26:02 UTC
- **Wrapped:** 2026-12-11 01:26:04 UTC

## Continue with
Goal: one night mode (sleep changes priority, does not stop thought) in which the night-mind reads night-arrival pairs into DuX1 records. Design and the first test result are in `docs/staged/sleep_as_a_mode.md` section 3.8.
First action: fix the "cuts against" wording in `scripts/night_pair_read_j5909.py`, add same-topic hard negatives, and re-run Phase 4a offline (hot lane only, Du down).
Do not redo: Phase 4a (J-5909), the V4/V5 wording tests (J-5897), or night-prompt tuning (founder: dead end).
Founder has not yet answered section 6 questions 6 to 8; ask before Phase 4b.

## Summary
Earlier window (51bd9efd, same day) ran the CPU benchmarks, three job waves and a decide review; this continuation designed the night mode, ran the offline pair-reading test, and updated the affected plans. Du has been down since 09:18 local on 12-11 and nothing was switched.

## Decisions
- Founder (chat): night thinking and night linking belong to one night mode; sleep changes priority (I-0236, promoted to sleep_as_a_mode).
- Founder (chat): DuX1 has no live reader only because none is built; missing features are build items; eventually everything native DuX1.
- Founder (chat): pin the guidance classifier to :11441 and fail open (built, 7e28ec05).

## Builds
- `sleep_as_a_mode` 3.8: one queue, two priorities; chain arrivals -> pair reading -> DuX1 record -> skip-already-read -> rationed surfacing; phases 4a to 4d (a345053c, 0dcd1548).
- J-5909 Phase 4a (21b1f86d, `docs/lab/J-5909_data/`, founder sheet `docs/lab/J-5909_data/founder_sheet.md`).
- Earlier window: `docs/staged/followline_structured_judge.md` (J-5905), `docs/reviews/judge_fallback_to_hot_audit_2026-12-11.md` (J-5902), `docs/reviews/silent_refusals_missing_argument_2026-12-11.md` (J-5906).
- Dated notes added to followline_structured_judge, own_act_grounding, jsondu, arrival_hook, decoupled_judge_pattern.

## Fixes
- `core/guidance_learning.py` `_classify` drops any hot-lane entry and fails open (F-6902). The commit says J-5907 by mistake (J-5907 is the registry lane text); J-5908 carries the follow-up.
- Link count in the plans corrected: 916 links from 24 arrivals. Claude's 14,626 was a character count (the `l` field is a string).

## Findings
- F-6904 (inferred): reader says does-not-bear for 15/15 random controls and 50/100 linked (6% high, 61% middle, 85% floor similarity); 4.4 s median, about 850 pairs an hour. "Cuts against" and confidence are unusable; 11 of 32 supports quote the passage. 23 of 24 arrivals from one book; hot server died once mid-run, cause unknown.
- F-6903 (inferred): Qwen3.6-35B labels about as well as Gemma-4-26B, 2 to 9 times slower; its structured file is irregular; gpt-oss-20b never ran (J-5033 briefing updated).
- Night thought today: one memory plus an avoid list, never the previous thought; only the last one per sleep reaches waking (first-thought seed).

## Open
1. Phase 4a re-run (polarity wording, hard negatives): ready, Du down. Then founder questions 6 to 8 (sleep_as_a_mode section 6): replace or run beside the night thought; hot lane reads with a different model sampling; may a reading reach him.
2. DuX1 build items for 4c: `scripts/dux1/schema.py:22-41` (no against/follows/does-not-bear), `validate.py:334` (second id unchecked), `door.py:518-540` and `:360` (no pair-read lookup or per-id count).
3. J-5033: run gpt-oss-20b and re-run Qwen structured, CPU free. Panel stays one falcon voter until then (D-1445, F-6896).
4. The day/night priority queue itself has no build job yet; blocked on 4a re-run and the founder questions.
5. `followline_structured_judge` section 7: five founder questions; Phase 0 hand labels for the 12 disagreements.
6. J-5904 left in progress: ninth orphan flag `core/deliberation.py ENABLED` (D-1217 step c) has no disposition; estate check RED `MAP_OVER_BUDGET` handoffs.md 25,484 B vs 25,000 (founder design question).
7. J-5908 (registry P-0018 lane text for the pin); J-5900 needs judge hubs; J-5811 planted-fault Critic test.
8. Du restart carries, none live yet: 7e58c511, d539a1f0, d85caeb4, 6040d28b, Critic reply log, 4c5cab4b, 615a969b, f945d806, 7e28ec05. A restart resets boot-count gates (J-4996, J-5664).

## Warnings
- Du, supervisor and hubs are down by the founder's choice; do not start them without a go-ahead. Check for stray `llama-server.exe` before any benchmark; a resident one also eats the CPU and RAM.
- The hot lane for lab work is started by hand (only the GPU llama-server on :11433), never via the supervisor while CPU benchmarks run; stop it afterwards.
- The V5 night prompt stays off (V4 live); the founder did not choose between V5, V4 or structural.
- `docs/plans/pursuits.md` and the ledger jsonl files were already modified before this session; commit by explicit path only.

## Pointers
- `docs/staged/sleep_as_a_mode.md`
- `docs/staged/arrival_hook.md`
- `docs/lab/J-5909_data`
- `scripts/night_pair_read_j5909.py`
- `docs/staged/followline_structured_judge.md`
- `docs/lab/J-5033_cpu`
