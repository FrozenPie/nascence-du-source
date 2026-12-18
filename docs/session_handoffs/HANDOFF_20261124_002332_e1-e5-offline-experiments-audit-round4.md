# Spark and loops: the five offline experiments (E1 to E5), audit round 4, and D-1034 ruled

## Session timing
- **Session started:** 2026-11-23 21:08:35 UTC
- **Last message before wrap:** 2026-11-24 00:23:31 UTC
- **Wrapped:** 2026-11-24 00:23:32 UTC

## Summary
Continuing `docs/staged/spark_and_loops.md` from the previous handoff, I ran every Phase E experiment that can run offline while Du was shut down (E1 push ablation including arm c, E2 quiet baseline, E3 boredom gates, E4 first-pass impetus census, E5 drives check plus an ignition follow-up). I then folded three new auditor reviews (GPT, Gemini, Perplexity) into the plan as section 19 and the founder ruled D-1034 on the loop-line boundary. Nothing in Du's code or live data changed; nothing is committed.

## Decisions
- D-1034, opened and ruled by travis in chat (all four recommended options): (1) a loop may make its state salient and expose an open step, and may not supply an imperative, force a response, open a forced-resolution slot (Q3 option ii rejected), offer a menu, or raise an action opportunity; (2) "no disposable thoughts" becomes "no silent erasure without a lifecycle state"; (3) Phase D designs Row 13 (serialising a loop's state into context), then Row 8 (arbitration), then Row 4 (fork and rejoin); (4) loops request neither resources nor actions, and the coordinator allocates opportunity but never judges importance. Defeater is in `docs/decisions.jsonl`.

## Builds
- All experiment scripts and raw results are under `docs/reviews/` (untracked): `e1_mini_2026-11-24/` (runner `e1_mini.py`, arms a b1 b2 c d e, 576 result rows, analyser, rebuilt idle system prompts), `e2_quiet_2026-11-24/` (quiet arms, 480 rows, `quiet.py`, `e2_analyse.py`), `e3_gates_2026-11-24/e3_gates.py`, `e4_census_2026-11-24/e4_census.py`, `e5_ignition_2026-11-24/e5_ignition_acts.py`.
- Plan edits in `docs/staged/spark_and_loops.md`: E1 result block, E2 decision rule written before the run, E3, E4 and E5 result blocks, section 19 (audit round 4), Row 18 status, Phase R now ten briefs and Q1 to Q16, and the `next:` line.
- Method note for reuse: I rebuilt Du's four idle system prompts in a throwaway worktree (read-only copy of small `data/` state files, `activate_profile` then `lab_env.isolate`), checked fidelity by hash (mid-thread variant `56d1c25a` matches 196 of 518 logged samples), took a before/after fingerprint of live `data/` (only `supervisor.log` changed, which the running supervisor writes), then removed the worktree.

## Findings
- F-5623 (verified): E1 mini. On 48 real mid-thread idle prompts, 2 repeats, `qwen3.5:9b`, restoring only the boredom felt-note (b1) lifts move+world acts from 1.0% to 32.3% (paired +31.2, CI +20.8..+41.7); felt-note plus the escape imperative (b2) gives 18.8% move+world but more observing and asking; neutral "free to act" line (d) does nothing; no assembler content (e) acts 4.2% all kinds. Arm a reproduces the logged rates.
- F-5624 (verified): arm c, the J-1428 founder-recall line restored from real would-have-shown rows, gives no lift (move+world 2.1%, all kinds 13.5%).
- F-5625 (verified): E2. Scene, mood and ambient sense lines only (q1) give 5.0% acts, the pre-registered "almost nothing" band; adding back only the MID-THREAD carry line (q2) restores the full-prompt level (19.4% vs 15.6%). The other directive and feed lines add no detectable act rate.
- F-5626 (verified, one part inferred): E3. A held train is true on 61.0% of 25,859 logged idle thoughts (10-16 to 11-24) and blocks both boredom lines; 1,296 prompts (5.0%) were eligible and not held (696 escape fires plus 600 felt-note checks); the edge gate delivered 153 of 600; 849 prompts (3.3%) carried a boredom line, 82% as the imperative. The replay of the boredom level (30.5% of prompts at or above MILD, 63.7% of those held) is an upper bound. [INFERRED] the count blocked by the hold, since that block is not logged. The boredom level has no consumer outside the prompt except discharge on acts.
- F-5627 (inferred): E4 first pass, lexical not causal. Of 115 acts in 518 sampled prompts, 43% share no content word with any prompt line, 12% carry-over, 11% world/carry-over tie, 10% structural, 7% world, directive and interlocutor about 1% each. Action-bearing directive lines 32.1% vs 21.6% acts (n=28, not significant); Travis present 4.8% vs 22.9% (n=21, CI -25.8..-7.4). World, felt, structural and carry-over lines are in at least 99% of prompts, so presence tests cannot isolate them.
- F-5628 (verified): E5 by code reading. No drive, need or goal can start an act-kind action; layered goals and goal offer are shadow only. The three no-prompt-line routes from a state to behaviour are sleep pressure, climate ignition (starts a thought cycle on a curiosity question) and thought tempo.
- F-5629 (verified): the first thought within 300 s after a climate ignition acts 28.7% vs 24.6% for other thoughts (+4.1, CI +1.0..+7.4), more writing, no move+world change (2.8% vs 2.7%). Joining by cycle id is invalid (one cycle id spans many thoughts; 98% matched).
- Correction I made mid-session: only 352 of 518 sampled prompts (68%) are mid-thread, not "nearly all". E1 and E2 used the mid-thread subset with hash `56d1c25a`, so their results stand.
- Historical regimes from `data/hands_trace.jsonl` (days with at least 30 thoughts): before 09-29 the daily all-kinds act rate had median 58.0% and move+world 32.1%; since 09-29 the medians are 24.8% and 2.4%.

## Open
1. Remaining items in plan section 19 marked for the founder: whether a "lookup is possible" line derived from Du's own earlier unresolved question and acts counts as his; adopting GPT's initiative ladder (levels 0 to 6) as a measurement scale; E14 neutral-opportunity replay (can run now on the E1/E2 harness; E12 and E13 need a loop prototype, so wait for Phase D). Next action: founder rules, or open `/decide` entries.
2. Phase R, ten human-behaviour and octopus-analogy research briefs under `docs/reviews/`, including verifying every literature claim the auditors made (none was verified here). Blocked on a go to start.
3. Remaining Phase E: E6 option representation (needs a ruling first), E7 to E11 historical-data analyses.
4. A true provenance trace through the thought-to-act chain (parts map Row 12), the measurement E4 could not do; Perplexity's criterion "who recognised the possibility, not who wrote the words" is the candidate test.
5. D-1030 (read what the older `sketch` family at `core/actions.py:461` does) and Phase 1 of `docs/staged/hands_friction.md` (wrist naming grammar, D-1029) are still open from the previous handoff.
6. The plan is about 68 KB against the 40 KB cap and `plan_state.py lint` also flags `stage: staged` as outside the stage list; run `/plan-compact` and fix the stage value.
7. Everything this session wrote is uncommitted: plan edits, ledger rows (F-5623 to F-5629, D-1034), the five folders under `docs/reviews/`.

## Warnings
- The shared tree has other sessions' uncommitted ledger edits; commit only my own paths by explicit staging, and never stash, reset or restore here.
- Run Python that needs numpy as plain `python`, not `python -I` (isolated mode drops the user site-packages); scripts under `docs/reviews/` that import neighbours (`quiet.py`) need their folder on `sys.path`.
- Do not restore the boredom push by editing it back. E1 says the felt note works and E3 says the hold blocks it, but D-1034 now bars a loop from supplying an imperative, forced slot, menu or action opportunity; any restoration goes through the Phase D design (Row 13 first).
- E1 and E2 limits: one seat, one 11-16 to 11-24 sample window, 1 event of move+world in arm a, c not byte-exact (text clipped to 200 characters in the log, recall line placed after mood), divergent seed untested. Auditor claims about literature are unverified.

## Pointers
- `C:\Nascence\docs\staged\spark_and_loops.md` (sections 9, 18, 19), `docs/staged/hands_friction.md`.
- `docs/reviews/e1_mini_2026-11-24/`, `e2_quiet_2026-11-24/`, `e3_gates_2026-11-24/`, `e4_census_2026-11-24/`, `e5_ignition_2026-11-24/`.
- Ledger: F-5623 to F-5629, D-1034, earlier D-1029 to D-1033, F-5618 to F-5622.
- Code read: `core/boredom.py`, `core/steer_edge.py`, `nodes/inner_monologue_node.py` (3308 to 3404, 4596 to 4620, 2222), `core/orchestrator.py:3424`, `core/goals.py`, `core/goal_offer.py`.
- Memory: `project_nascence_spark_and_loops.md` (earlier handoff's memory).
