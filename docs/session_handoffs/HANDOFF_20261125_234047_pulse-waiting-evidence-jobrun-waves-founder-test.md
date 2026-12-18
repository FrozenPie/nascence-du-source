# du-pulse waiting-on-evidence section, seven job-run waves, decide-review, founder test sheet

## Session timing
- **Session started:** 2026-11-25 20:46:34 UTC
- **Last message before wrap:** 2026-11-25 23:40:47 UTC
- **Wrapped:** 2026-11-25 23:40:47 UTC

## Continue with
Goal: clear what is waiting on Travis, and stop over-reporting "gate met" jobs that are really not ready. First action: read this file's Open list and `docs/reviews/founder_test/FOUNDER_TEST_2026-11-26.md` status with Travis (he deferred the hand labels to Claude on 11-26 but no label is his, see Warnings). Do NOT redo: the seven job waves (all closed/held jobs have findings F-5642..F-5672), the decide-review (D-1022..D-1027, D-1033, D-1042, D-1043, D-1005 ruled), or the du-pulse section (built, committed).

## Summary
User suspected du-pulse did not check all the evidence we are waiting on. Verified true (F-5642), built a `[7.5] WAITING ON EVIDENCE` section (`scripts/pulse_waiting.py`, wired into `scripts/du_pulse.py`), then ran a decide-review, seven waves of read-only job subagents, a plan-maintain pass, and built a three-section founder test sheet for the hand-label jobs.

## Decisions
Ruled by Travis in chat this session (logged `--by travis`): D-1022 not yet (wait Phase 0c), D-1023 not yet, D-1024 per vector kind, D-1025 keep light_events/shadow_events hot (live readers: climate_engine, balance, subconscious), D-1026 full precision embeddings, D-1027 cold storage forever, D-1033 run the section 8 offline experiment first, D-1042 not yet (hand-check the 10 rumination letters first), D-1043 LIVE_THRESHOLD 0.8 (PROMOTION_LIVE stays a separate flip), D-1005 defer until Phase 2 built. Opened: D-1044 (revisit D-0870 soundscape mix; Travis said yes open it). Also approved in chat, no decision id: flip CRITIC_INTERNAL_FRAMING_ON and JUDGE_RETRY_ON_TIMEOUT at the next restart; J-2555 model load only in a Du-down window; check which axiom.json Jung fields reach prompts before reopening D-0509. D-1022..D-1027 have a typo-free defeater each in the ledger.

## Builds
- `scripts/pulse_waiting.py` (new) and `scripts/du_pulse.py` section `[7.5]` + flags + JSON gauge `waiting_on_evidence` (F-5642, S-0338 applied). Commit 4e57f3c7. Later fix: a met gate is not READY while its own `not_before` is future (commit 8d11b5b3).
- `core/closure.py:300-303` passes `timeout_by_url=_dn._dream_timeout_by_hub()` (J-4894, F-5652), test section [5] in `scripts/dream_hub_timeout_test.py`. Restart-gated. Commit 8d11b5b3.
- Founder test pack `docs/reviews/founder_test/` (FOUNDER_TEST_2026-11-26.md, section_A/B/C and their _KEY files). Commit 46020592.
- Spawned jobs: J-4971 (redo J-2433 fully), J-4970 (rate-gated LLM extractor, from J-2562), J-4973 (stalls, from J-2611), J-4974 (set threshold 0.8), J-4975 (flip CRITIC flag), J-4976 (flip JUDGE_RETRY flag), J-4977 (trace axiom.json Jung fields to prompts).

## Fixes
`scripts/pulse_waiting.py` liveness filter tightened (only lines starting with the failure mark count, so a NEVER inside a comment no longer false-flags).

## Findings
- F-5642 (verified): the pulse read no job gates/not_before/manifest; 29 jobs had met gates unread.
- Live-hours gates over-report: J-3605, J-2369, J-3522, J-2242, J-3376, J-4567, J-3670, J-3669 all had a met or near gate but an unmet real condition (event counts, flag off, boot only about 2h old). The nearest real fix is a queue-side change that counts only hours since the commit actually booted; not built.
- Closed with results: J-3880 (dream-origin share 1.4% vs 47%, F-5647), J-3779 (distortion 1.1% firm, F-5649, inferred floor), J-4004 (F-5655 inferred), J-3940 (F-5662, 0.8 proposed), J-4920 (F-5663, overclock shows no gain, inferred), J-4453 (F-5666), J-2611 (F-5667), J-4923 (F-5668), J-4612 (F-5670).
- J-4612 [INFERRED]: WHY strict-I fell from 83.2% to 54.9% after the 11-24 18:15 boot carrying the no-cut prompt change (J-4961); cause untested.
- Possible exception to the 11-24 no-cut rule: the J-4900 innate sentence clip (F-5668). Not checked against `scripts/cut_census.py`.
- J-4935 (F-5661): soundscape mix FAIL (masked 0.076 vs 10-50%, audible p90 9 vs 4); opened D-1044.
- J-2433 was closed on partial work (criterion 1 only, F-5643); the tool cannot reopen done jobs, so J-4971 is the successor.
- J-3383 closed on an unchecked regex; D-1042 resulted. The regex split 10/1/9 was never saved and cannot be reproduced (section A KEY holds a crude reconstruction 7/2/11).
- F-5672 (inferred): three non-founder reads of the test agree on 75 of 113 items; B1 (10/20) and C1 cuts (15/30) diverge most. Spot checks: A1.18 is rumination (pasted reviewer right); CUT-02/CUT-06 claims are questions and the sheet rule says unsure=NO (blind read nearer right).

## Open
1. Hand labels, Travis only: A1 letters and A2 wisdoms (D-1042, J-4584), B1/B2 (J-4447, J-2122), C2 (J-3773), C1 (J-4001, 150 items). Blocked on founder input. First action: ask Travis for sections A then B; fix the six C1 cut items with no objection (cut-03, 13, 16, 21, 22, 24) before scoring.
2. D-1043 follow-through: J-4974 (set 0.8). Next: run it, then no PROMOTION_LIVE flip without a ruling.
3. J-4975 and J-4976 flag flips at the next restart; J-4977 Jung trace, then Travis decides whether D-0509 reopens (J-2617 stays open).
4. J-2555 CPU model load: wait for a Du-down window.
5. D-1044 (D-0870 revisit), J-4562 (Ramses hub half speed since 11-12, needs someone at that machine), J-4929 (stale worktrees/branches), J-4695 (scope the du-pulse asks).
6. Held-open jobs waiting on live hours or events: J-2240 (not_before 11-29), J-3376 (72h), J-4567 (48h), J-3670, J-3669, J-2369, J-2242, J-3522, J-4447, J-2122, J-4939 (27 READY manifest items unworked).
7. Du restarted 2026-11-26 09:31 NZDT; `docs/reviews/pending_restart.md` was 40h old and still described the 11-23 boot. Regenerate with `scripts/pending_restart_manifest.py`.

## Warnings
- Never record a Claude or external-reviewer label as Travis's; he deferred the test to Claude but a ruling made by Claude is not his (`/decide rule --by` rule). Nothing from the test is logged as his.
- Several subagents closed jobs on partial reads; read each closed job's finding before trusting it (J-2433, J-3383 especially).
- The shared tree still holds other sessions' uncommitted work (`nodes/*`, `scripts/state_guardian.py`, `public_repo`, `docs/prompt_registry.jsonl`, review docs). Commit by path only; never stash/reset.
- `data/.du_pulse_last` marker was moved by two pulse runs this session.

## Pointers
`scripts/pulse_waiting.py`, `scripts/du_pulse.py`, `docs/reviews/founder_test/FOUNDER_TEST_2026-11-26.md`, `docs/reviews/plan_maintain_run.md`, `core/closure.py`, `docs/findings.jsonl`
