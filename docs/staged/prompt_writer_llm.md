# Prompt writer LLM — offline tests of a model that writes or selects Du's prompt parts, inside the seat benchmark

> **Status:** DESIGNED. Phase 0 harness built (J-4904, scripts/prompt_writer_lab.py); no model has been run (checked 2026-12-08; the plan-state block is the record).
>
> Earlier status text, kept as history: ⚪ STAGED 2026-11-22. Nothing built, nothing run.** Origin: founder conversation 2026-11-22 (thought T-0182, ideas
> [[I-0203]] and [[I-0204]]). The founder asked to discuss "a prompt LLM": a model that writes the prompt for another model, possibly one of
> Du's current models, possibly the same model it is writing for, with the tests added to the benchmarking now being planned.
> **Scope guard:** this plan is TEST-ONLY. It lifts nothing at runtime. The runtime half stays on hold (founder, 2026-11-14, in
> [[prompt_manager]]: LLMs stay tools that Du's stations call; they do not author Du's prompts). Whether any result may ship is a separate
> ruling per prompt (D-0876) and is not decided here.

```plan-state
stage: designed
phase: Phase 0 built (scripts/prompt_writer_lab.py harness and fidelity checker, stub tests, J-4904 b3f2a2b3); no model called; D-1012 ruled yes for offline arms
verified: 2026-12-29
next: J-5033 (MoE benchmark, Du down, needs hands) then J-5326 real run
cluster: 6
```

Related: [[prompt_manager]] (D-0769..D-0774; D-0774 = the offline LLM proposer is a separate future plan) · [[moe_seat_benchmark]] (Prong A reuses
frozen fixtures) · [[prompt_seat_routing]] (D-0872..D-0876) · [[decoupled_judge_pattern]] · `D-1012` (open, this plan) · `D-0774` · `D-0876` ·
`F-5579` (non-thread system prompt changes almost every tick) · `F-5580` (innate block cut mid-word) · `F-5581` (scene lines without world-state
checks) · `F-5583` (competing directives) · `F-5585` (uptake of idle prompt parts) · `J-4899` · `J-4903` · `P-0022` (idle thought) · `P-0035` ·
`P-0038` · `P-0039` · `scripts/du_prompt_benchmark_suite.py` · `data/lab/du_benchmark_fixtures_p0.json`.

---

## 1. One-paragraph summary

Du's idle thought is assembled from about 46 possible seed parts, each gated by a timer, a dice roll or a flag, not by relevance. On a non-thread tick
that produces prompts of up to 15 parts and 14,353 characters, a fresh system prompt almost every time, and directives that compete (F-5579, F-5583).
Scripted fixes exist for some of it. The open question is whether a model could do the assembly better: choosing which parts go in, or writing the
prompt from the parts. This plan measures that offline, on frozen fixtures, with a writer and reader matrix (the writer and the reader as the same
model, and as different families), and asks one question of the result: does a writer beat a scripted selector? If it does not, it is not built.

## 2. Why now, and what the founder asked

- 2026-11-22 the founder asked to talk about a prompt LLM, "happy for it to be one of Du's current llms", "tempted to test it with the model it is
  writing the prompt for", "the previous context does pull through so it should not influence it", and "we could add these tests to the benchmarking
  that is currently happening".
- Read as: the writer needs no memory of Du, because context already reaches the prompt as text; and the tests belong in the benchmark rather than in
  a separate effort. **Reading to confirm with the founder:** that "should not influence it" means the writer is stateless, one call per proposal,
  no chat history. This plan assumes so.
- D-0774 (2026-11-14) ruled the offline LLM proposer a separate future plan. Its defeater: revisit when P0, P1 and P2a of the prompt manager are
  complete and a concrete need exists that scripted wording cannot meet. As of 2026-11-18 only P0 is done and P1 has not started. The concrete need
  now exists in the idle assembly (F-5579, F-5583). D-1012 asks the founder to lift the hold for TEST arms only.

## 3. Ground truth (read on 2026-11-22)

- **Idle assembly (measured this session, data/idle_prompt_samples.jsonl rows 1794657278.4 to 1795109785.4, 269 rows):** mid-thread 184 rows with 5
  distinct system-prompt hashes, median 6,216 characters; not mid-thread 85 rows with 81 distinct hashes, median 11,358, max 14,353, up to 15 parts
  (F-5579). Cause of the varying system prompt is from the 10-31 inventory, not re-confirmed.
- **Uptake (F-5585, lexical, association not benefit):** innate knowledge +0.56, lingering question +0.49, standing concern +0.48, follow-line return
  +0.43, open world question +0.41, wandering trail +0.40, thread carry +0.33, dream +0.30, scene line +0.29, opener steer +0.15, mood line -0.04.
  Parts that carry questions and knowledge steer the thought most, so errors in them travel furthest (F-5580).
- **Registry:** 138 prompt rows; 82 live; 68 of those carry verdict `fix`; the idle thought P-0022 had 3,098 calls in 7 days, deliberation pass 3
  (P-0035) 1,991, commitment scan (P-0038) 1,134.
- **Benchmark inputs that already exist:** `scripts/du_prompt_benchmark_suite.py` (Stage A archetype screening, Stage B per-prompt banks, refuses to run
  while Du is up), `data/lab/du_benchmark_fixtures_p0.json` with regimes, and the frozen banks listed in [[moe_seat_benchmark]] Prong A (Defeater 14,
  Critic 9 strict, Pursuits 10, Stage-B 10-fixture banks for P-0022, P-0035, P-0038, P-0039, and six idle-thought context regimes). Every score on
  banks this small is labelled `inferred` (F-5117).
- **Not verified:** whether the writer, selector or ablation arms change thought quality at all. Nothing has been run.

## 4. Constraints this plan inherits (a build that violates one is out of scope)

1. The world answers and never leads: no hint to Du. A writer must not add world facts; this is checked (section 6.4).
2. Every subsystem is judged by something other than itself: the judge is from a family that is neither the writer's nor the reader's.
3. Results never edit `core/model_client.py`, `core/judge_panel.py`, any seat, or any prompt. A seat move or a prompt change is a separate ruling
   (D-0876, and the per-prompt rule in [[prompt_manager]]).
4. No call on the hot lane `:11433` while Du is up (`du_prompt_benchmark_suite.py` enforces it); the CPU spare-port track is allowed for standalone
   runs outside `:11433..:11442`.
5. `_think` is frozen (D-0878). Nothing here touches it; the harness is a lab script.
6. New prompts register in `docs/prompt_registry.jsonl` in the same change (the writer meta-prompt is a prompt).
7. Base systems are protected and changes are additive.

## 5. The three roles, and which are in scope

| Role | What the model does | Runtime? | In scope here |
|---|---|---|---|
| A. Offline proposer | Rewrites a prompt; benchmark and judges decide; accepted text ships as static wording | No | Yes (this is D-0774's shape) |
| B. Selector | Picks which candidate parts enter this tick; wording stays Du's own | Would be, per tick | As a TEST arm only |
| C. Runtime writer | Writes the whole seed every tick | Would be | As a TEST arm only, expected to lose on risk |

Role C adds a call per tick on a lane three callers already share, and can invent world facts. It is tested so the decision rests on numbers, not
because it is wanted.

## 6. Design

### 6.1 The writer is stateless
One call per proposal: a fixed meta-prompt, the task spec of the target prompt, the candidate parts with their sources, and the output contract. No
chat history, no memory of earlier proposals. Temperature fixed low (0.3), N samples per fixture (start with 5) to measure the writer's own variance.
The meta-prompt is versioned and its hash is logged next to every result (`core/prompt_budget.py` provenance already does this for the idle prompt).

### 6.2 Arms
0. **Control:** today's assembly, frozen from `data/idle_prompt_samples.jsonl` rows and the fixture bank.
1. **Scripted ablation** ([[I-0204]]): remove one part at a time on the same payload.
2. **Selector only:** a model (and, as a cheap baseline, an embedding-relevance score) picks 4 to 5 parts; the text of each part is unchanged.
3. **Writer x reader matrix** (the founder's same-model idea):

| Writer / Reader | qwen3.5:9b | a different family |
|---|---|---|
| qwen3.5:9b | self-written | cross |
| a different family | cross | other-written |

   If self-written beats cross-written, a model-fit effect exists. If self-written only matches control, it is not worth building. Writer and reader
   families come from whatever models the seat benchmark is already loading (section 7).
4. **Bar to clear:** a writer arm must beat the scripted selector arm, not only the control.

### 6.3 Targets, in order
P-0022 idle thought, then P-0035 deliberation pass 3, then P-0038 commitment scan and P-0039 condensed twin (these four have Stage-B banks). Fixed-job
prompts (Perception, Salience, the judges) are out: a static prompt is right for them and their need is clean input.

### 6.4 Measures
- **Structured prompts (gold banks):** accuracy against the majority-class baseline, constant-answer collapse check, schema validity.
- **Idle thought (no gold):** blind pairwise win-rate by a judge from a third family; same-day first-three-word reuse (F-1927 measure); embedding
  similarity to the last 5 thoughts (rumination); JSON validity; whether the thought contradicts the scene (F-5581 shape).
- **Writer fidelity check (the hazard):** every named entity, number and place in the rewritten prompt must appear in the input parts. A rewrite that
  adds one is a failure. Count and report the failure rate; D-1012's defeater drops the writer arms above 10 percent.
- **Cost:** extra tokens and wall seconds per proposal, and the per-tick cost a runtime writer would add.
- **Variance:** between-sample spread for every writer arm, reported beside every win-rate.

## 7. Where it sits in the benchmark

[[moe_seat_benchmark]] Prong A already runs frozen fixtures per candidate model on the fastest box. Add **Prong C: prompt-writer arms** to it. Each
candidate model it loads is also run as a writer, and as a reader of the others' writer output. Cost is generation and judging only; no extra model
load. Prong B (speed) is unchanged. The plan's guardrail stands: results move no seat. Ordering: after track T1 and Phase 1 of the seat benchmark,
with Du stopped. Tests that need no GPU (stub dry-run, fidelity checker, scoring code) can be built and checked first.

## 8. Phases and gates

- **Phase 0 (needs D-1012 yes):** `scripts/prompt_writer_lab.py` (lab-only), the fidelity checker, a stub-model dry run on 3 fixtures. No real model
  calls. Gate: the dry run reproduces control scores exactly and the checker catches a planted invented entity.
- **Phase 1 (Du stopped):** arms 0 to 3 on P-0022 with the candidates the seat benchmark has loaded. Gate: variance reported, every score marked
  `inferred`.
- **Phase 2:** read results, write findings, and bring a per-prompt proposal to the founder only where a writer or selector beats the scripted selector.
  Nothing ships from this plan.

## 9. Risks and what would change the plan

- **Fixture banks are small (10 per prompt):** every result stays `inferred` until banks grow (F-5117). Growing the idle bank from
  `data/idle_prompt_samples.jsonl` (522 rows) is cheap and should come first.
- **Judge circularity:** a judge from the writer's or reader's family favours its own style. Use a third family; report agreement against a second
  judge on a sample.
- **Self-preference confound:** the same-model arm may win because the judge is also that family. The matrix and the third-family judge exist to
  separate this.
- **A writer homogenises Du:** a model with the same priors may tighten circling. The opener and rumination measures catch it.
- **Drop the plan** if no writer arm beats the scripted selector, or the fidelity failure rate is above 10 percent.

## 10. Open questions for the founder

1. **D-1012:** lift the D-0774 hold for test arms only? **RULED yes, founder, 2026-11-22** ("it can for these tests at least"). Runtime use stays on hold.
2. Confirm the reading in section 2 that the writer is stateless.
3. Which families are acceptable as the third-family judge (the judge panel's seats are the obvious pool; Mixtral on `:11438` times out on 70 percent
   of grounder calls, see [[moe_seat_benchmark]], so it may not be usable as a judge)?

## 11. Files this plan expects to touch (confirm with the UDMS dossier first)

New only: `scripts/prompt_writer_lab.py`, `scripts/_test_prompt_writer_lab.py`, `data/lab/prompt_writer/` (results), a registry row for the
meta-prompt. Extends, additively, the fixtures file and the benchmark runner's arm list. Does not touch `nodes/inner_monologue_node.py`,
`core/model_client.py` or `core/judge_panel.py`.

## 12. Provenance and status trail

- 2026-11-22: staged from the founder conversation after F-5579..F-5585 and the uptake measurement. D-1012 opened. No build, no run.
- 2026-11-22: D-1012 ruled yes by the founder in chat. The stateless-writer reading (section 2) and the third-family judge (section 10 items 2 and 3) are still unconfirmed.

## Current State — verified 2026-12-29

- **2026-12-29** (F-8073): J-5326: real Prong C run not done (gate J-5033 open, no model called). Adapter now resumes from a journal and skips degenerate arms (branch jobrun/J-5326, a0d3c9e3); selector and ablation evidence only from P-0022 and P-0039. Run moved to J-6766, gated on J-5033 done.
- **2026-12-24**: J-5326 attempted 2026-12-24 13:28, not run, no model called. Blocked: J-5033 (needs_hands) has not loaded candidate models, and about 7.5 GB RAM was free. Size at n=5 with 3 families: up to 747 calls (27 ablation, 180 selector, 540 matrix), several hours on CPU (guess about 8 h). The adapter writes results only at the end, so it is not resumable. P-0035 and P-0038 fixtures each split into a single part, so their ablation arm sends an empty prompt and their selector arm has nothing to choose; fix fixtures or the split before the real run.

- **2026-11-30** (F-6248): J-5287: Phase 1 adapter built, stub-tested, no model called: scripts/prompt_writer_adapter.py + scripts/_test_prompt_writer_adapter.py. Refuses Du ports always, then the suite's du-down gate. Real run is the spawned lab job after J-5033. P-0022/P-0039 have no stored baseline output (F-6248).
- **2026-11-27** (F-5851): Phase 0 built (J-4904): scripts/prompt_writer_lab.py + tests, stub only, gate met, meta-prompt P-0143. Phase 1 (real models, Du stopped, MoE Prong C) not built; needs real Stage-B gold banks wired and a real-model adapter behind the du_prompt_benchmark_suite gates.

### What we have
A design, the founder's go-ahead to stage it, the benchmark fixtures and runner it would reuse, and measured evidence that the idle assembly is where a
better mechanism would matter.

### What we need
A confirmed reading of "should not influence it", a usable third-family judge, and a larger idle fixture bank. D-1012 is ruled yes.

### What we're doing next
Phase 0: build the lab harness and the fidelity checker against stubs. Nothing runs against a model until Du is stopped.
