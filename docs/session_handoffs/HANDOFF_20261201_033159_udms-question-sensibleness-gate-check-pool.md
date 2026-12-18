# UDMS "sensible question" brief: gate check and unlabeled question pool

## Session timing
- **Session started:** 2026-11-30 09:05:19 UTC
- **Last message before wrap:** 2026-12-01 03:31:57 UTC
- **Wrapped:** 2026-12-01 03:31:59 UTC

## Continue with
- Goal: decide whether Du needs a "sensible question" score, using `docs/lab/question_pool_2026-11-30/` as the pool.
- First action: if Travis wants to continue, get blind ratings on the pool (four axes from the UDMS brief), from a judge outside Du's model family plus Travis on a subset. No ratings exist yet.
- Do NOT redo the gate count (F-6109) or narrow `_SELF_TOKENS`; Travis said narrowing is not the best option. T-0208 is dropped "for the time being".

## Summary
Travis passed a UDMS brief (`C:/UDMS/docs/handoffs/udms_for_question_sensibleness_2026-11-30.md`) proposing a sensibleness score at the frontier birth door. I measured the current gate, found the loss small and concentrated in a few ambiguous self-words, changed no code, and built an unlabeled 202-question pool for UDMS.

## Decisions
- Founder: do not narrow the self-word list. Founder: drop T-0208 for now. No decide-ledger entries.

## Builds
- `docs/lab/question_pool_2026-11-30/question_pool.jsonl` (202 questions, seed 20261130, fields in the README beside it) and `README.md`. Already in git, swept into commit eb565a76 by another session.
- F-6109 (verified).

## Findings
- F-6109: `core.frontier.is_world_question` rejects 603 of 14,116 distinct stored questions (4.3%) on `_SELF_TOKENS` substrings. Most are real self-questions. Word-boundary matching at both ends flips 67 (including self-ish "shadows"); left-boundary only flips 10, of which "unbecoming" arguably should stay rejected. The real loss is a few ambiguous words ("shadow", "bridge", "boundary", "mirror", "the river") in literal-world questions, e.g. "What causes the shadow on the wall?". Lane-2: 15 of 3,891 wonders rejected.
- The UDMS dossier for `core/frontier.py:171-176` showed 67 linked files (inner_monologue_node, follow_line, dream_node, lane2, curiosity_node, ingress_filters) and several tests. Used only as a reason for caution.
- No sensibleness labels exist anywhere in the project. The founder sheets, `critic_label_set.json` and `docs/lab/*labels*` label other things.
- UDMS lens bench (`C:/UDMS/README.md`, D-1151) now has a `tangent_normal` lens and a `PointSet` shape for question clouds. Their run on 3,000 questions plus planted corruptions: AUC 0.64-0.77 against 0.50-0.54 for baselines, gibberish caught by baselines too. Pasted summary, not re-run by me; it is a floor check, not a sensibleness measure.

## Open
1. Blind ratings for the pool. Blocked on a non-Du judge and Travis's time. Next: give UDMS the pool path.
2. A scorer, if ever wanted. Blocked on (1) and on Travis. Gate edit also needs his ruling.

## Warnings
- The pool is stratified, not random; its base rates are not Du's. A Claude rating is not Travis's label.
- `core/frontier.py` has 67 linked files; do not edit the gate without a dossier call.
- The shared tree has many other sessions' uncommitted ledger and map edits; I committed none of them.

## Pointers
- `docs/lab/question_pool_2026-11-30/README.md`
- `C:/UDMS/docs/handoffs/udms_for_question_sensibleness_2026-11-30.md`
- `C:/UDMS/README.md`
