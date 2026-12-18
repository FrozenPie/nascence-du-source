# Prompt-fix read, then Curiosity redesigned as the holder of his flow of thought

## Session timing
- **Session started:** 2026-11-26 07:21:00 UTC
- **Last message before wrap:** 2026-11-26 08:08:51 UTC
- **Wrapped:** 2026-11-26 08:08:51 UTC

## Continue with
Goal: rebuild the Curiosity prompt so it keeps Du's line of thought moving from one cycle to the next (plan `docs/staged/curiosity_ignition_question.md`). First action: J-5013, the interests research (read `core/affections.py`, `core/concerns.py`, `core/curiosity_progress.py`, `core/boredom.py` first). J-5014 (offline replay of the flow composition) does not wait for it. Do NOT re-trace what Curiosity feeds or re-measure its inputs; that is in the plan sections 1-2 and F-5717. Do NOT record the founder's chat answers in the decision ledger without his revisit conditions (J-5015).

## Summary
Started as a read of how the 11-25 over-budget prompt fixes went once live, then followed the Curiosity prompt down the chain and back to its purpose. The founder reframed Curiosity twice (interest, not loop-break; a flow, not a spark) and the agreed design is staged. No code was changed.

## Decisions
Founder answers given in chat, written into the plan, NOT in the decision ledger (each needs his revisit condition):
- Boredom is the loop-break; Curiosity is "almost what interests him", and interest should weight other parts of him slightly.
- Curiosity must hold a flow: the next cycle follows on from the last, with fresh inputs; "not just a fresh new topic".
- The flow reaches back to the last cycle only.
- The prompt is told when boredom has risen.
- 2-3 questions per ignition if there is room.
- Lean: CPU territory, run behind the scenes. Not verified which CPU lane is up.
- Own essays are not sources of fact; maybe evidence for judging interest.
- Interests are "the big question that we need to research".

## Builds
- `docs/staged/curiosity_ignition_question.md`: the staged plan (I-0211 promoted to it; T-0192 promoted to I-0211).
- Jobs: J-5013 (interests research, ready), J-5014 (offline replay, lab, ready), J-5015 (founder calls owed, needs_input).
- Findings: F-5715, F-5716, F-5717, all inferred.
- Checks at wrap: `cut_census.py --check` 0, `function_size_ratchet.py check` 0, `prompt_registry.py check` OK (one standing warning: P-0097 marked DEAD but has a caller at `core/deliberative_judge.py:127`).

## Findings
- The F-5641 fixes were on disk by 2026-11-25 17:35 NZDT and live from the 20:35 boot that day; the earlier handoff's "not live until restart" is out of date. Log timestamps are NZDT (UTC+13).
- F-5715: Curiosity over-budget warnings 9 to 0 (prompts median 7.2k, max 10.6k of a 12,288 cap). Self-relate 11 warnings in 14.4 uptime hours to 2 in 10.5, but its median is 9.6k so it sits near the cap by design. Scene echo of tensions 0.39 to 0.23, dissonance echo 0.42 to 0.12 (27 vs 10 `lived` records, word overlap only). `:11441` failover lines 5 to 0.
- F-5716: follow-line over-budget bursts on `:11441` (14-17k, about one burst a day, three or four calls each) come from his own essays used as grounds [INFERRED for the 20:27 burst itself]. Self-relate output has no reader (`SELF_RELATE_ENABLED = False`) and has answered `connects=True` 114 of 114 times since 11-20. Curiosity's questions were not measurably better after the fix.
- `DreamNode._gen_episode` on `:11442` went over its 24,576 cap four times (25-34k). The new collision dream had not fired live by the wrap, so its real size is unmeasured. [OPEN] whether the three on 11-26 were Du's dreams or a session's smoke runs.
- F-5717: how the Curiosity prompt is composed today. Same three study items as the previous run in 125 of 216 runs; "Recent themes" is his own last question restated (1,344 of 1,358 lines own-thought, about one shown after the dose); first question shares a word with it in 164 of 216 runs; inner-threads menu taken about 13 of 216; three competing bases in the system prompt; only three of eight outputs have a reader.
- What Curiosity feeds: its first question is the only source for ignition-driven full cycles (`Orchestrator._on_dissonance_ignition`, about 24-28 a day, each writing a `lived` record) and for the idle line "A question lingering in you". Remove it and those cycles stop.
- Boredom (`core/boredom.py`) and Curiosity do not reference each other in code. [INFERRED] the lingering re-asked question works against boredom's push; not measured. `boredom.escape()` was not read.
- `data/llm_calls.jsonl` only held about 10 hours (11-26 09:59 onward), so before/after size comparisons rest on `PROMPT OVER BUDGET` lines in `data/nascence.log`.

## Open
1. Interests research. Blocked on nothing. Next: J-5013.
2. Offline replay of the flow composition, current seat vs a CPU seat. Blocked on nothing. Next: J-5014; first check which CPU lane and model are up and time a call.
3. Founder's revisit conditions, and whether his essays come out of follow-line grounds. Blocked on founder input. Next: J-5015.
4. Dream prompt over the `:11442` cap. Blocked on a live collision dream to measure. Next: read the first live dream's prompt size, then bring it to the founder.
5. Self-relate sits near its cap and its output is read by nothing. Blocked on a founder call about whether it should exist as is. Not queued.
6. `/plan-maintain` was not run at this wrap (session already long). Next: run it at the start of the next Nascence session.

## Warnings
- Nothing in the plan is built. The Curiosity prompt in `nodes/curiosity_node.py` is unchanged.
- Any change to the Curiosity prompt changes what every autonomous cycle is about; go offline replay, then shadow, then a founder flip.
- New behaviour goes in a helper module, not a new block in a frozen function; update registry row P-0011; text a model reads is never cut.
- The shared tree has other sessions' edits. Commit by explicit path only; never stash or reset.

## Pointers
- `docs/staged/curiosity_ignition_question.md`
- `nodes/curiosity_node.py`, `core/orchestrator.py` (`_on_dissonance_ignition`), `core/theme_dose.py`, `core/boredom.py`
- `data/logs/curiosity_theme_dose_shadow.jsonl`, `data/curiosity_log.jsonl`, `data/frontier.json`
- `docs/session_handoffs/HANDOFF_20261126_065952_overbudget-prompts-recall-trail.md`
- `docs/reviews/curiosity_end_to_end_J-3988_2026-11-14.md`
