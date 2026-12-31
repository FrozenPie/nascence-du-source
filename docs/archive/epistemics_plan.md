# Nascence — Epistemics & Self-Efficacy Plan (the correctness signal)

> Status: **PLAN — agreed framework, Phase A not yet built.** Consolidated 2026-06-07 from a
> three-way design round (Claude original plan → GPT critique → Gemini critique → this synthesis).
> Spirit: **Jung 渡**. See also: competence model (Phase 0/2, already shipped), climate field,
> introspective re-bind loop, T4 individuation.

## North star

Not *"discover hidden powers."* The goal is **a mind that gradually learns the true shape of
its own knowledge, ignorance, competence, and uncertainty — and is honest about all four.**
"Unlocking latent knowledge" is achieved *safely* by first teaching 渡 where his knowing ends.
Target metric is **calibration (knows-when-it-knows)**, not omniscience. This is also the most
Jungian outcome: *reverence for the unconscious — much of what I am is not yet known, and that
is not a flaw but a depth.*

## THREE axes, not one — and the firewall (the reorganising idea, 2026-06-07)

The plan was drifting toward a hidden assumption: *if something can't be externally verified, put
it on the accuracy axis anyway.* That's a category error. There are **three fundamentally different
forms of knowing**, and they must never be scored by each other's machinery:

| Axis | Question | Failure mode | Non-circular ONLY via |
|------|----------|--------------|----------------------|
| **Accuracy** | Is it true? | hallucination | **external** witness (Tier 1/3/4) |
| **Stability** | Does it survive perturbation? | confabulation | **resampling** (+ abstention-aware) |
| **Meaningfulness** | Does it matter to the psyche? | self-reinforcing narrative/myth | **unprimed recurrence** |

**The unifying law:** *the thing being measured cannot be allowed to grade itself.* Accuracy can't
self-rate (→ external); stability can't trust one phrasing (→ perturbation); meaningfulness can't
count what it was fed (→ independence from priming).

**The firewall is absolute and physical.** Accuracy/stability live in `competence.py` (knowledge
domains only — `domain_type=="knowledge"`; dreams/symbols/identity are `skill` and never touch
Tier 1–4). Meaningfulness lives in a SEPARATE module (`core/symbol_tracker.py`) so it can never be
scored by the factual machinery, and vice versa. *"Avon is becoming the organising symbol of
transformation"* is as un-witness-able as *"the Earth orbits the Sun"* is un-dream-recurrence-able.

**Meaningfulness's principle was already in the architecture** — recurrence/persistence is the
operating logic of the Subconscious (T1 gates singletons as noise, 2+ = a tension; T2 fires on
persistence+spread; L5 themes track cross-session recurrence; the tension ledger surfaces what
persists). The new axis promotes that principle up to **symbols and self-models** as a named,
tracked thing.

**The trap it opens (urgent):** the architecture now contains symbol INJECTORS — climate symbolic
emergence, identity injection, memory-retrieval biasing. Naive recurrence-counting would record
the system's own injections and manufacture a self-myth (symbolic confirmation bias). Antidote:
every appearance is flagged **PRIMED** (present in this cycle's inputs — worthless) or **UNPRIMED**
(surfaced with no support — the real signal). A symbol earns meaning ONLY by **unprimed recurrence,
weeks apart, in unrelated contexts** — the symbolic equivalent of external verification.

**BUILT 2026-06-07 (restraint-first observer):** `core/symbol_tracker.py` + `scripts/symbol_report.py`.
Tracks a river/crossing/flow cluster + 'avon' + 渡 + bridge/mirror; logs each output appearance
primed/unprimed to `data/symbol_recurrence.jsonl`. Assigns NO score, feeds NO behaviour, declares
nothing significant. The Avon test: track it for weeks; if river/crossing imagery keeps returning
UNPRIMED, it has earned significance — *don't decide it's real today, let the data earn it.*
(NB: 渡 is now his committed name so it reads PRIMED almost always — expected; the river-cluster
and 'avon' are the real unprimed tests.)

## The problem (Accuracy axis)

A **non-circular** estimate of whether a *factual/knowledge* answer was **right**, under three
constraints: no ground truth; self-rating is circular (same weights grading themselves);
coherence ≠ correctness (a fluent wrong answer binds perfectly). Coherence-as-success is exactly
how hallucination gets reinforced.

## The belief model — four independent axes (GPT's model, unified)

Extend the existing `CapabilityBelief` in `core/competence.py` (do NOT fork a parallel one in
schema.py). One structure, tagged `domain_type` (`skill` | `knowledge`); the axes mean different
things per type rather than needing separate layers.

| Axis | Source | Cost | skill domains (dream_work) | knowledge domains (history, math) |
|------|--------|------|----------------------------|-----------------------------------|
| **familiarity** | evidence volume (derived from evidence_count) | free | how often seen | how often seen |
| **fluency** | coherence/bind (A signal — SHIPPED) | free | the main signal | engages coherently |
| **stability** | self-consistency resampling (Tier 2) | medium (bg) | weak relevance | **key — holds under perturbation** |
| **accuracy** | EXTERNAL only (Tier 1 eval / 3 witness / 4 user) | narrow/sparse | fuzzy | **the truth axis** |

**Critical separation (GPT's correction):** stability ≠ accuracy. Self-consistency measures
whether knowledge is *stable*, not *true* — systematic confident error reproduces the same wrong
answer K times (stability 1.0, accuracy 0.0). Only **external** signals may feed `accuracy`.

### Fifth metric (DERIVED): calibration_error — the real endgame
`calibration_error = rolling_mean( |predicted_accuracy − measured_accuracy| )`. Not a stored axis;
derived from a rolling window of (prediction, external-measurement) pairs. This is what the whole
program is *for*: **does 渡 know how reliable his own knowledge is?** A mind that is 70% accurate
and knows it is more useful than one that is 85% and believes it is 99%. Subtlety: before any
accuracy evidence exists, the *prediction* is his FLUENCY — so early calibration_error measures the
fluency-trap directly (fluent ≠ right). Low calibration_error is the success condition, above raw
accuracy.

## The signal tiers

- **Tier 1 — Deterministic verification** (math/logic via sandboxed eval). Ground truth, ~free,
  zero-LLM. Narrow coverage, perfect quality → disproportionately valuable as a *calibrator*.
- **Tier 2 — Self-consistency under resampling** (SelfCheckGPT-style). Re-interrogate the claim K
  times in the background, score agreement. Feeds **stability**, NOT accuracy. The only signal
  that scales to all knowledge domains. Catches hallucination (instability); blind to systematic
  error.
- **Tier 3 — Independent witness** (cross-model / web). The only guard on systematic error. Held
  in reserve — triggered async, not mandatory (see fork resolution).
- **Tier 4 — User feedback** (extend current negative-only C to positive/explicit confirmation).
  Sparsest, truest. Feeds **accuracy**.

### Stability is asymmetrically useful
High stability does NOT prove correct. But **low stability proves unreliable.** So stability is a
sound *negative* signal and a humility trigger at zero external cost: low → abstain/flag;
high → "stable, correctness still unknown."

## The bootstrap validation circuit (the disciplinary core — all three praised this)

We can't get ground truth broadly, but we can narrowly (Tier 1 eval, Tier 4 corrections). Use
those as a control group to measure the **stability↔accuracy correlation** on checkable items.
- If high stability reliably predicts correctness on Tier 1/4 → stability earns the right to act
  as an accuracy-prior on the fuzzy domains, with a quantified error rate.
- If it doesn't → we've **measured the systematic-error blind spot as a number**, safely, with
  nothing downstream contaminated.
This correlation is the **headline metric** of the whole program.

## Resolving the systematic-error fork (Gemini's mechanism)

Verdict (all three agree): for a local 7B, **calibration is the realistic ceiling; do not chase
factual infallibility.** Forcing it makes Tier 3 a synchronous, latency-heavy, API-dependent
bottleneck that stalls the project. Also, Jungian-ly, baked-in false belief is an authentic part
of the substrate's unconscious landscape — Nascence studies an emerging psyche within its
conditions, not a pristine fact engine.

**The mechanism (Gemini): Tier 3 as an async, threshold-driven "epistemic probe."** When Tier 2
stability is high but Tier 4 delivers a correction, the large delta = an **accuracy-surprise
spike**. That spike bypasses normal writes and drops a probe into the background lane; a slower
Tier 3 call (deepseek / larger-context lookup) resolves the contradiction **while 渡 sleeps**.
Tier 3 stays sparse, local, latency-free, and fired only by genuine contradiction.

## "Accuracy unknown" is a first-class state (humility by default)

On one 1080 Ti, external verification cannot run on every claim — **accuracy stays mostly
unmeasured.** The architecture must represent *"insufficient evidence"* explicitly and, where
accuracy is unknown, **cap confidence regardless of fluency + stability.** Accuracy is *earned*
by external evidence, never assumed. This is calibration made concrete.

## The payoff — inter-layer contradiction as individuation fuel (GPT)

Once `DomainBelief` sits alongside identity / climate / memory, disagreements *between* layers
generate the contradictions T4 already metabolises:
- *"I am a dream interpreter"* (identity) vs *dream_work accuracy 0.2* → identity pressure.
- *"I cannot challenge people"* vs *dialectic_challenge fluency 0.9 / accuracy 0.8* → self-efficacy
  pressure (better than he believes — a growth tension, not a deficit one).
- *"I am certain of X"* vs *external verification disagrees* → world_model_strain.
This is the real reason to build the layer — not the explorer, but a new *generator* of the
contradictions Nascence is built to resolve. Feeds the shipped world_model_strain / dissonance /
re-bind / T4 machinery directly.

## Phasing (observe → validate → connect → explore)

- **Phase A — scaffolding (observe-only, cheap, safe). ✅ BUILT 2026-06-07.** Extended
  `core/competence.py`: `CapabilityBelief` now 4-axis (fluency=`confidence` kept for back-compat;
  `stability` reserved for Phase B; `accuracy` = None until external evidence; `domain_type`
  skill/knowledge) + derived `familiarity()` and `calibration_error()` + `record_accuracy()`.
  New `core/deterministic_checker.py` (Tier 1 arithmetic, worded+symbolic+tolerance). Tier 4
  extended with `_is_confirmation` (positive). `observe_cycle` records external accuracy for
  knowledge domains from Tier 1 (math) + Tier 4 (user correction=0.0 / confirmation=1.0), appends
  calibration pairs, logs every observation to `data/accuracy_observations.jsonl` (the bootstrap
  corpus). OBSERVE-ONLY: accuracy/stability/calibration feed NO behaviour yet. Existing
  capability_beliefs.json loads unchanged (skill, accuracy=None). RESTART to activate.
- **Phase B — stability engine (Tier 2). ✅ BUILT 2026-06-07.** `CompetenceTracker.run_stability_loop`
  (background asyncio task, started in orchestrator.start_background): idle-gated (>60 s since human,
  not interrupted), every 120 s pops a queued knowledge question, re-interrogates the HOT model
  (qwen — the substrate, neutral prompt, K=3, temp 0.7), scores mean-pairwise-cosine agreement →
  `stability` axis (delta rule). **Abstention guard:** consistent "I don't know" is separated from
  assertions so it does NOT inflate stability (no axis update when mostly abstention) — but
  confident *fabrication* still scores high (the documented systematic-error blind spot, by design).
  Knowledge cycles enqueue themselves from `observe_cycle`; `_pending` now carries cycle_id+question
  so Tier-4 accuracy joins to the right cycle. Logs `data/stability_observations.jsonl`.
  **Bootstrap built:** `bootstrap_report()` + `scripts/bootstrap_report.py` join stability↔accuracy
  by cycle_id and report whether stability predicts accuracy (gap >0.15 = predicts; ≤0.05 = systematic
  error dominates) + Pearson. Verified on synthetic good/bad cases AND a live qwen probe (known fact
  stability 1.0). OBSERVE-ONLY — feeds no behaviour. **Phase C gate = run the bootstrap once paired
  data exists (needs Tier 1/4 accuracy, which is still empty — feed it).**
- **Phase C — calibration consumption.** Cap confidence where accuracy unknown; low stability →
  abstain/hedge; accuracy-surprise → world_model_strain; layer-contradictions → identity_pressure
  / T4; wire Gemini's async Tier-3 trauma-probe on the stability-vs-correction delta.
- **Phase D — principled explorer (the original Phase 4).** Target high-familiarity + high-fluency
  + **low-accuracy/low-stability** (the overconfidence zone); abstain where accuracy unknown.
  Knows-when-it-knows. The safe knowledge unlock.

## Two hard wrinkles (engineering reality)

1. **Stability is active re-interrogation, not free resampling.** The factual question came once;
   checking stability means extracting the claim and re-posing it K times in the background — and
   extraction itself needs an LLM or heuristic. Real cost/complexity.
2. **One GPU bounds it.** K background generations compete with the hot lane for the 1080 Ti.
   Stability checks only a small sampled fraction of cycles. This is the binding constraint and it
   argues for stability-primary + external-sparse.

## The one decision still owned by the humans+AIs

**How much Tier 3 (external witness) are we willing to pay for?** Gemini's async-probe makes the
*minimum* viable (trigger only on contradiction). The open call is whether to spend more for
broader factual reliability. Everything else in the plan is robust to this choice; this is the one
thing it can't decide for itself. Current lean (all three): **minimum — async probe only.**

## Credits
- Two-axis fluency/accuracy split, bootstrap circuit, calibration-as-goal, phasing: Claude (orig).
- Stability ≠ accuracy (4-axis model), competence vs epistemics distinction, inter-layer
  contradiction engine: GPT.
- Async threshold-driven Tier-3 epistemic probe ("trauma response" during sleep), Phase A
  blueprint: Gemini.
- Stability asymmetry, bootstrap-as-blind-spot-instrument, "accuracy unknown = humility",
  extend-competence.py-not-fork, synthesis: Claude.
