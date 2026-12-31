# GPT's full report checked; evidence pack sent back; order of work for integrating Du's faculties

## Session timing
- **Session started:** 2026-12-24 23:21:15 UTC
- **Last message before wrap:** 2026-12-24 23:53:24 UTC
- **Wrapped:** 2026-12-24 23:53:47 UTC

## Continue with
Goal (Travis): integrate Du's faculties better and work through every shortcoming in GPT's report.
First action: ask Travis which loop to close first (refusal / composition / wait for GPT's reply / safety fixes), with `docs/reviews/gpt_report_vs_plans_2026-12-25.md` open. My lean is the refusal loop (J-6476: read the cases first, no building).
Do not redo: reading GPT's report, checking its claims, or mapping them to plans. All of that is in the two review files.

## Summary
Travis shared GPT's report on an older source snapshot, then its missing Part 5. Claims were checked against code and logs, an evidence pack was written for GPT, and 46 shortcomings were mapped to existing plans with a six-stage order of work.

## Decisions
None ruled. Travis agreed in chat that next steps should be integrating all faculties better, and said he will likely continue in a new window on Fable. He has not chosen the first loop.

## Builds
No code changed.
- `docs/reviews/du_evidence_pack_for_gpt_2026-12-25.md`: corrections to GPT, log evidence, 30 random thoughts, 5 traced deeds, learning evidence, 7 questions. Travis sends it himself; whether he has is not known.
- `docs/reviews/gpt_report_vs_plans_2026-12-25.md`: shortcoming by plan tables, shared groundwork, six stages, my stage 3 adjustment.
- Findings F-7705 (turn overlap), F-7706 (scorecard artefact), F-7707 (broadcast empty), F-7708 (refusals repeat). Thought T-0270.
- Jobs J-6472, J-6473, J-6476, J-6477, J-6478, J-6479.

## Findings
- Plan map by leading label: 21 stalled, 12 nothing covers, 9 moving, 4 ruled against. Mostly finishing, not new plans.
- Order: 1 safe shared state; 2 instruments (paired replay on J-6318, a result record); 3 close one loop; 4 knowing and being wrong; 5 needs, goals, choice; 6 integration tests.
- Needs → goals moved to stage 5: no record says which need a deed was for, and D-0764 keeps need pull out of goal selection until revisited. This replaces my earlier "need → goal → deed" suggestion.
- Refusal loop (F-7708): 68 of 131 world outcomes refused in 14 days; 49 next same-hand tries, 47 refused again; 40 of 43 matched pairs identical answer. The key is the hand, so the target may differ: read the cases.
- World predictor never called a weather, tide, daypart or season change. Factual-recall "measured accuracy" 0.50 is a constant score; share of wagers at exactly 0.85 went 66% to 75% after it began to cost.
- Echo (5-word run shared with previous 50 thoughts): 37.7% in the last 3 days, 14.0% two to four weeks ago. Cause unknown.
- Plan prose disagrees with code: `PROMOTION_LIVE = True` (`core/ignition_promotion.py`) while the card says False; `own_act_link` is on while the card says flip pending; J-2057 marked done though F-5966 says same-turn grounding was not built. Not fixed.

## Open
1. Which loop first: founder input. Next: ask.
2. GPT's reply to the pack: waits on Travis sending it.
3. D-0685 (human-turn priority): its revisit condition looks met (p95 wait 6.5 s, join may include background calls). Founder input.
4. J-6472 (turn overlap) and J-6473 (scorecard) are ready; J-6477, J-6478, J-6479 say verify first.
5. Most of GPT's smaller claims were not checked one by one.

## Warnings
- The maintenance run's regression step had one FAIL: `scripts/_test_j3212_selfgist_first_person.py` timed out at 180 s. This session changed no code; cause not checked (see `docs/reviews/plan_maintain_run.md`).
- The tree holds generated map and review files refreshed by several sessions; this commit includes the ledgers and generated docs as they stood.
- Left uncommitted on purpose: `CLAUDE.md.lock` and `docs/session_handoffs/HANDOFF_20261224_234008_du-roadblocks-composition-loop.md` (another session's).
- The evidence pack goes to an outside service: it omits names, human speech and camera or screen content. Re-check if regenerated.

## Pointers
- `docs/reviews/gpt_report_vs_plans_2026-12-25.md`
- `docs/reviews/du_evidence_pack_for_gpt_2026-12-25.md`
- `docs/reviews/du_roadblocks_research_2026-12-25.md`
- `C:\AISaves\GPT simulated brain vs Nascence research.txt` (Part 5 is not in the file; Travis pasted it in chat, and our check of it is appendix 2 of the pack)
