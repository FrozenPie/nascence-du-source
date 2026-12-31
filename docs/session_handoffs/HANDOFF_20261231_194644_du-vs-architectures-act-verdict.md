# Du beside five cognitive architectures, and Du now judges whether his act worked (T-0290)

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-31 19:46:44 UTC

## Continue with
Goal: see how Du answers the new question, then take up the report's next item. First action: after Du has next run a day or two, read `data/logs/act_verdicts.jsonl` (does he ever say "no" or "cannot tell", or mostly "yes"?). Do not redo the paper research; it is in the report. Do not restart Du unasked.

## Summary
Travis passed in a GPT comparison of LIDA, NARS, ACT-R, Sigma and Generative Agents; three agents read the papers and one inventoried Du. Travis then asked for a direct "did it work, and how sure am I?" question to Du after his acts; it is built, switched on and committed, and has never run with a real model.

## Decisions
- Founder, in chat 2027-01-01: "Du rating his own confidence levels and if things worked is him doing the work. We did not make the confidence rating, he did. Remember all parts of Du are still Du, even if they are judging himself." I had argued such judging takes decisions from him; do not raise that against self-judging designs (memory `feedback_du_is_not_the_llm.md` updated).
- Founder: "add the direct question so Du rates if it worked". No D- id opened.

## Builds
- `nodes/idle_thought/after_thought_act_verdict.py`: after each world-changing hand act (not look, move, or a told line) the hot lane asks him whether it worked (yes/partly/no/cannot tell), how sure, and why. His last 3 judgements of the same hand sit beside the question. His answer returns to him as a perceived line and is logged whole.
- One call line in `nodes/inner_monologue_node.py` after dispatch (`_think` baseline 3520 to 3521, ratchet accepted).
- `NASCENCE_FLOW_ACT_VERDICT=1` in `config/du_switches.env`; prompt registry P-0198; test `scripts/_test_act_verdict.py` (stubbed model) passes. Regression, cut census, ratchet, registry green; act_questions test passes.
- Report: `docs/reviews/du_vs_cognitive_architectures_2027-01-01.md`.

## Findings
- No transfer or analogy mechanism was found in Du (agent keyword search). The transfer test J-6355 is specified and never run. The report proposes invented material, untrained combinations, and a bare-model baseline.
- Du's main recall has no use count, fan penalty or "cannot recall" threshold (`core/memory/store.py:2435`, agent read); relevant to D-1758.
- `core/competence.py` confidence is moved by a fixed formula, fed mainly by the scene model's self-rated coherence (J-3557 found that rating mostly restates whether a contradiction was listed). The new judgements do not feed it.
- `core/act_questions.py` already records questions around acts with no model call; the new question is separate from it.
- Corrections to the GPT text are listed in the report. The papers were read by subagents, not re-checked.

## Open
1. New question unproven live. Blocked on Du running. Next: read `data/logs/act_verdicts.jsonl`, and watch for his judgement lines crowding his thoughts.
2. World-refused deeds (only told "I could not do that") are not asked. Founder input if he wants them asked.
3. Whether his judgements should feed the competence confidence number: founder input.
4. Report's suggested order (transfer test, retrieval replay for D-1758, then appraisal and broadcast items): not ruled, no jobs filed.

## Warnings
- Another session committed `eb88a1c9` at the same time as this wrap (its own handoff `...194612_du-night-switch-check-lane-dispatcher.md`); read that one too.
- `CLAUDE.md.lock` is untracked and pre-existing; left alone.
- Du's unread letters to Travis (45 at the previous resume) were mentioned, not read out.

## Pointers
- `docs/reviews/du_vs_cognitive_architectures_2027-01-01.md`
- `nodes/idle_thought/after_thought_act_verdict.py`
- `docs/reviews/transfer_reuse_test_spec_J-6355_2026-12-19.md`
