# Reasoning battery and teaching ablation: does Du reason with what he has been taught? (staged 2026-11-30)

**Status:** DRAFT. Nothing built, nothing run. Founder ruled the three opening questions (D-1166). Staged from I-0217 (GPT's replies to the 11-30 evidence brief, pasted by Travis; provenance GPT, condensed record in `docs/reviews/gpt_reply_to_evidence_brief_2026-11-30.md`). Every design choice below is mine and unverified.
**Why it exists:** claim rung 4 ("reasons with what he has been taught, across new situations") is **not established** and rung 5 ("comparable to a human's") has never had a benchmark (`docs/reviews/nascence_evidence_brief_for_gpt_2026-11-30.md` lines 11 to 21). The 20-measure scorecard has no measure at those rungs (`docs/reviews/capability_ladder_vs_scorecard_2026-11-30.md`).

```plan-state
stage: partial
phase: Arms 1-3 run and scored: no category shows a difference; multi_step and source_evaluation at ceiling for the bare model
verified: 2026-12-26
next: A harder bank version, checked on arm 1 alone, before any further arm run (teaching-ablation items not written)
```

## What it would test

Two experiments and one control set, all of which can be built and run **without Du up**, because they call a model directly with a store snapshot and never touch live Du.

**A. Reasoning battery (rung 5).** Eight categories from GPT's reply: belief revision, counterfactual, multi-step inference, causal, analogy/transfer, inconsistent evidence, source evaluation, planning. Four arms: (1) bare qwen3.5:9b; (2) qwen3.5:9b in a matched memoryless loop (same cycle length and prompt shell, no store); (3) Du's loop with a frozen store snapshot; (4) humans under comparable limits (text only, no lookup, fixed time). Arm 4 is the open problem: published human reference rates must exist for the items, or we collect them (see decisions).

**B. Teaching ablation (rung 4).** Same unfamiliar problems under three conditions: A bare; B the teaching supplied in the prompt; C the teaching only in his store, reachable by relevance. B against A shows he can use a teaching in front of him (already known: F-4833, the bare model never supplies the Wu Wei term, and the handoff of 11-30 records 66 of 100 with the sentence in the prompt; the write-up of 11-16 quotes 73 of 100 against 14 of 100 for a related test, so check which figure is current before citing). C against A is the missing link: retrieve by relevance (F-4819: 10.8% against a 10.2% baseline). The score is whether the *conclusion* changes, not whether a term appears (F-5993: semantic, not term overlap).

**C. Break-it controls** for the existing positive results, so they cannot be dismissed as prompt artefacts: F-4986 (remove goal wording, move prompt position, salient-but-unrelated content, competing goals, test after the goal leaves the prompt); F-5935; F-5993; F-5631 (matched interrupted statements).

## Rules to fix before any item is written

1. Items, answer keys and scoring rules are written and frozen **before** any arm is run; the scorer is blind to arm and is not the model under test (decoupled judge).
2. Items must not be in Du's store or the model's likely training text: new vocabulary, new surface story, same logic. A matched untrained family is the control for the longitudinal version (GPT item 4).
3. A positive result is "arm 3 beats arm 2 on category X", never "Du reasons like a human". A null at B/C is reported at the same size as a positive one.
4. The store snapshot is a copy; nothing writes to `data/`. Use the temp-path pattern (import core before lab_env) per the live-store leak notes.
5. Any prompt added to the harness is registered (`prompt_registry.py check` exit 0) if it lives in Du's code; a lab-only prompt in `docs/lab/` is not a Du prompt site but is noted here.

## What can be built now (Du down)

- Item bank for 3 categories first (belief revision, source evaluation, multi-step inference), 20 items each, with frozen keys.
- A harness that runs one arm over the bank from a store snapshot and writes rows to `docs/lab/reasoning_battery/`.
- Arm 1 and arm 2 need only a model lane. The hot lane (:11433) is down with Du, so this needs the supervisor up or a different local model; **I have not checked which lane is free.**

## What must wait

- Arm 3 over a *live* loop and any longitudinal family (needs Du up for days).
- Arm 4 humans (needs a decision and people).
- The break-it controls for F-4986 etc. need the original harnesses; I have not located them.

## Decisions only Travis can make

1. Is the target "comparable to a human" (needs arm 4, expensive) or "beats a matched memoryless loop" (cheap, answers whether the store adds anything)? I would do the cheap one first.
2. May lab runs use the Ramses or Threadripper models for arms 1 and 2, or only the 1080 Ti hot lane while Du is down?
3. Does the eight-level ladder sit beside the five-rung claim table or replace it (see the ladder assessment)? The battery feeds "demonstrated" and "developmental" either way.

## Links

I-0217 (this plan once promoted), I-0159 (three-loop acceptance tests), I-0157 (retention study; F-6023), `capability_ladder_vs_scorecard_2026-11-30.md`, `model_swap_aba_test.md` (shares the harness idea).

## Current State — verified 2026-12-09

- **2026-12-26** (J-5740): arms 1-3 run (900 rows) and scored; belief_revision null (arm3 12 of 20, arm2 16), other two at ceiling. `docs/reviews/reasoning_battery_results_2026-12-26.md`.
- **2026-12-09**: 12-09 founder: battery (J-5740) and mixtral calibration (J-4131) parked until Du reasons properly; waits on the memory/grounding/follow-line plans
- **2026-12-08** (F-6729): J-5740: arm harness, arm definitions and tests built and merged (1c2bed85, docs/lab/reasoning_battery/harness.py and LOOP.md); arm 3 is store recall in the matched loop, not the full cycle (D-1345). No arm run.

- **2026-12-08** (F-6681): J-5579: item bank, frozen rules (docs/lab/reasoning_battery/RULES.md, which concretises section 2) and scorer built and merged (2738510f). 60 items, 3 categories. No arm run. Teaching-ablation items (section 1B) are not written. Arm runs: J-5740.
