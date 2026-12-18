# Du's action hands: why he acts less, and the spark-and-loops plan for the auditors

## Session timing
- **Session started:** 2026-11-23 19:49:27 UTC
- **Last message before wrap:** 2026-11-23 21:03:15 UTC
- **Wrapped:** 2026-11-23 21:03:16 UTC

## Summary
Travis was unhappy with Du's action hands and asked whether Du does not want to act or the build makes acting hard. The investigation found a step change in Du's world acting at the 09-28 restart, then grew into a full architecture plan (`docs/staged/spark_and_loops.md`) that three external reviews (Perplexity, Gemini, GPT) were folded into. Nothing was built and no code was changed; Du was stopping during the session.

## Decisions
- D-1029 ruled by travis: stop. The wrist device stops asking its name question after it goes unanswered across wakes, and never names itself for him.
- D-1030 ruled by travis as "not ruled yet": first read what the older `sketch` family in `core/actions.py:461` actually does (what it writes, where it lands, whether it ever fired), then decide who wins "sketch X".
- D-1031 ruled by travis: yes, widen the code row's grammar using only phrases a census finds in his own text.
- D-1032 ruled by travis: yes, the code hand may carry his epistemic wants (test whether, trace, map, compare), as a later phase.
- D-1033 opened (action stage question): superseded by the spark-and-loops plan, to be ruled only after its Phase D.
- Founder scope ruling 2026-11-24, not in the ledger, recorded in memory and plan section 10 and 18: the full complexity (persistent loop objects, fork and rejoin, arbitration, loops that ask and raise actions) is intended and was wanted from the start; the difficulty was implementing it and remembering every part. Do not add complexity gates.
- Founder clarification of the standing law, recorded in `feedback_world_answers_never_leads.md`: "world never leads" means no hints from the simulated world; the world is a separate loop; curiosity, boredom and pursuits are his own side loops for leading himself and are not a breach.

## Findings
- F-5618 verified: draw and code hands have never fired (no `data/drawing_log.jsonl` or `data/code_hand_log.jsonl`); stated deeds fell from about 5-6% of thoughts (Aug-Sep) to 0.2% on 11-24; the wrist device's name question went unanswered 17 times.
- F-5619 verified, corrects F-5618: the wrist device does teach the workshop, drawing and lookup phrasing (11 of 17 prompts had `intro: true`). Its defect is that `core/wrist_interview.py` `address()` rejects natural naming ("I call it 'Blink'" at 05:13 on 11-24, `answers.name` still null); only tell/say/answer/reply/respond plus the device noun is caught. About 10% of 11-24's monologue lines mention the device.
- F-5620 inferred: move+world acts fell as a step from 28-43% of thoughts (09-18..09-28) to 2.8% on 09-29 and 0.9-3% since, on the 09-28 19:08 restart that loaded the 09-26 J-1366 batch (commit 4c1a9038: boredom felt-note gated while a train is held, 46% of idle prompts) and later J-1955 (cb12231a, 10-08, edge-triggered steers). Cause not proven; other changes in that batch, sampling parameters, the hot-lane model and the felled tree in the wood are not ruled out.
- F-5621 inferred: every idle-prompt part is system-supplied (registry P-0030..P-0033); in 189 unique sampled prompts, directive-bearing lines had 25.0% acts vs 14.0% without, and boredom lines reached 2 of 189 prompts, while the boredom module's own `share_stuck` rose from 17.6% (09-28) to 47.6% (11-23). Small sample; selection confound.
- F-5622 inferred: Du has loop machinery (idle train, Follow Line, pursuits, closure, Lane 2) but no live fork-and-rejoin and no loop-originated action or question; every loop's next step is re-rendered by the idle-prompt assembler. Verified by me: `data/trains_log.jsonl` 16,103 opens, 0 with a parent id. The rest is a subagent's reading of the code and logs and was not re-derived.
- The all-kinds non-`none` act rate is about 17%; the 2-3% figure is move+world only. A reviewer misread this; the plan sets E2 thresholds per act kind.
- Du's thoughts: T-0185 (the hands), T-0186 (Du does nothing without prompting); idea I-0209 promoted to plan `spark_and_loops`.

## Builds
- `docs/staged/hands_friction.md` (new, untracked until commit): the evidence plan, with Phase 0 near-miss census, Phase 1 wrist naming grammar and stop-asking rule, Phase 2 grammar widening, Phase 3 epistemic wants, Phase 4 intention-decline investigation; sections 8-9 carry the why-he-does-less evidence and the action-module answer.
- `docs/staged/spark_and_loops.md` (new, untracked until commit, 18 sections): the founder's model, the corrected law, evidence, existing machinery, gaps, design questions Q1-Q16, the research agenda (topics 1-10), phases R, E, D, S, experiments E1-E11, success tests, risks, audit rounds 1-3 (sections 15-17), and a 20-row parts map (section 18).
- Memory: `project_nascence_spark_and_loops.md` (new), `feedback_world_answers_never_leads.md` (2026-11-24 clarification added), `MEMORY.md` pointer added.
- No Du code was changed. No prompt was added, so `prompt_registry.py check` and the cut census are untouched.

## Open
1. Read the older `sketch` family (D-1030). Next action: read `core/actions.py:461` and its handler `_STUDY_ACT`, and check whether it ever fired in `hands_trace.jsonl`.
2. Phase 1 of `hands_friction.md` (wrist naming grammar and the stop-asking rule, D-1029): independent of the loop plan and unblocked; needs a new module or small edit in `core/wrist_interview.py` plus negative tests ("I call it a night", "I call out to the gulls"). Replay requirement: zero lost FIREs.
3. Auditors review `docs/staged/spark_and_loops.md` (sections 5-9, 13 and 15-17). Blocked on the founder's auditors; next action is to fold any new round in as section 19.
4. Phase R (eight-plus research briefs, `docs/reviews/`) and Phase E (offline experiments E1-E11). Blocked on a ruling to start; Du must be stopped or the experiments must run on the lab lanes. First experiment to run: E1 with arms (a), (b1), (b2), (c), (d), (e) on the sampled prompts in `data/idle_prompt_samples.jsonl`.
5. No job-queue jobs were created this session (the rollup shows none). The 20 parts in plan section 18 are meant to become jobs when Phase D is ruled; the three to design first are fork and rejoin, arbitration, and serialising loop state into context.
6. Rule D-1033 (action stage) only after Phase D.

## Warnings
- The shared tree has other sessions' uncommitted ledger edits; the ledgers committed with this wrap include their rows. Nothing was stashed, reset or restored.
- Reviewers' literature citations, neuron counts and brain-region claims in plan sections 15-17 are unverified; Phase R briefs must check them.
- Do not restore the boredom push by editing it back; E1 decides. Do not call boredom, curiosity or pursuits "system pushes".
- The tool-result and subagent report for F-5622 were not re-derived beyond the train counts.

## Pointers
- `C:\Nascence\docs\staged\spark_and_loops.md` and `C:\Nascence\docs\staged\hands_friction.md`.
- `data/hands_trace.jsonl`, `data/idle_prompt_samples.jsonl`, `data/prompt_provenance.jsonl`, `data/steer_edge_log.jsonl`, `data/trains_log.jsonl`, `data/wrist_device_log.jsonl`, `data/wrist_device.json`.
- Code: `core/actions.py:461` (sketch), `:694-714` (code, draw rows), `core/wrist_interview.py` (`address`, `_HOW`, `_Q`), `core/boredom.py` (`felt_note`, `escape`, `discharge`), `nodes/inner_monologue_node.py:2984-3005` (act schema), `:5944` (train continues on `unresolved`, `intention` or "?"), `core/orchestrator.py:3574` (`drain_tick`), `core/steer_edge.py`.
- Memory: `project_nascence_spark_and_loops.md`, `feedback_world_answers_never_leads.md`.
