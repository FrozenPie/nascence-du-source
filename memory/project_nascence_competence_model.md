---
name: nascence-competence-model
description: "Nascence — Competence/Self-Efficacy model (Phase 0, pure observer). Beliefs about what Jung 渡 can do, learned by prediction error from a coarse A+C outcome signal. Built 2026-06-07."
metadata: 
  node_type: memory
  type: project
  originSessionId: 55974379-5c4a-4690-8e31-ed8f1502564e
---

Shipped 2026-06-07 (Nascence). New file `core/competence.py`. Phase 0 of a 4-phase plan.

## The missing self-structure

Nascence modelled beliefs about WHO 渡 is (axiom/T4) and WHAT HAPPENED (memory), but nothing about WHAT HE BELIEVES HE CAN DO. This adds the self-efficacy layer — competence held as BELIEFS WITH EVIDENCE, not a fixed registry.

## Key design decisions (from the Gemini→GPT→Claude chain)

- **Learning signal = PREDICTION ERROR, not raw performance** (GPT's reframe). Each belief's `confidence` doubles as the prediction; `surprise = |expected − observed|`; delta-rule update `confidence += lr*(outcome − expected)`. Individuation driven by violated expectation, not capability. Same shape as the dissonance/world_model_strain machinery, pointed at capability.
- **The hard part GPT renamed but didn't solve:** there is NO ground-truth competence signal (Critic = identity fidelity not correctness; Reflection.confidence = self-rated/circular). The prediction-error reframe doesn't dissolve this — `observed` is still unmeasurable. BUT it LOWERS the required precision: surprise only needs gross-mismatch detection, not a calibrated score. So we use a COARSE non-circular outcome:
  - **A — coherence/bind (dense):** `coherence_outcome(scene.coherence, introspective_passes)` = `clamp(coherence − 0.15*passes, 0, 1)`. Reads the introspective re-bind loop. Non-circular (scene structural stability, not 渡's self-opinion). Requires a bound scene → trivial cycles give no evidence.
  - **C — user correction (sparse, negative-only):** if the next human turn matches correction cues (`_CORRECTION_CUES`), dock the prior cycle's domains (lr_c=0.05, outcome 0.15). Positive uptake too ambiguous to detect cheaply — deferred.
- **Domains:** 7 in-character for Jung 渡 (symbolic_interpretation, dialectic_challenge, dream_work, paradox_holding, philosophical_synthesis, emotional_attunement, crossing_threshold). Classified by embedding cosine of cycle text vs domain anchors (≥0.30), no LLM. A cycle can exercise several. See [[nascence-jung-du]] for why 渡-domains (crossing/liminal) are in-character.
- **Do NOT rebuild identity into a generic SelfModel container** (my caution vs GPT's unified-SelfModel idea). CapabilityBeliefs is a NEW sibling layer; in later phases it FEEDS the existing identity/T4 machinery via world_model_strain/identity_pressure — same update *pattern*, separate *storage*. Respect what works.

## Phase 0 is INERT BY DESIGN

Writes `data/capability_beliefs.json` + `[competence] domain=... expected=... outcome=... surprise=...` logs ONLY. Feeds NOTHING into world_model_strain/identity_pressure/T4. Purpose: validate over days of real logs whether the coherence-based outcome tracks anything real BEFORE it can change behaviour. Antidote to the project's write-only-cognitive-system failure mode: build the measurement, prove it isn't noise, THEN connect it (Phase 2-3).

## Wiring

`CompetenceTracker` instantiated in Orchestrator.__init__ (`self.competence`); `observe_cycle(state)` called at the END of run_cycle after `_persist_cycle()` (responded path only — silence cycles not observed in Phase 0). Tracker holds `_pending` (last cycle's domains) across cycles for the C signal. ~1ms (one embed) per cycle, no LLM. No CognitiveState field added (fully isolated observer).

## Phase 2 — BUILT 2026-06-07 (capability surprise → climate)

Validation gate passed first: after the recitation-collapse fix + qwen switch, real Phase 0 data showed healthy behaviour (confidences climbing off 0.5 seed, surprises shrinking, in-character domain profile: paradox_holding n=13, symbolic n=11, dream_work n=11) — signal is sane, not noise. So Phase 2 was earned.

**What it does:** capability prediction-error now feeds the Climate Field.
- `competence.py`: each surprise logged to sidecar `data/capability_surprise.json` (bounded 120, separate from capability_beliefs.json so existing data untouched). `recent_capability_surprise()` = decayed aggregate (1h half-life, 6h window, saturating→[0,1)).
- `climate_engine.py` `_compute_field()`: reads it (zero-LLM) and adds `+0.40*cap_surprise` to world_model_strain, `+0.30*cap_surprise` to novelty_hunger. So "I was wrong about what I can do" → epistemic instability + reaching for more. Verified: strain 0.07→0.35, novelty 0.04→0.24 under a fresh surprise.

**Knowledge domains added** (the factual axis the 'unlock latent knowledge' project is about): factual_recall, language_translation, mathematics, science, history_culture (`_KNOWLEDGE_DOMAINS`). Use a LOWER classify threshold (`_CLASSIFY_SIM_KNOWLEDGE=0.25` vs 0.30) because terse factual queries embed weakly (~0.26-0.27 even on-topic); anchors enriched with concrete phrasings. Verified: math/science/translation/history classify; oblique queries miss safely (no false positive on psychological input).

**CRITICAL CAVEAT (the real lock on the door):** for knowledge domains, coherence (the A signal) is a WEAK proxy — a confidently WRONG fluent answer binds coherently. So confidence on `_KNOWLEDGE_DOMAINS` is PROVISIONAL: it tracks "engages this territory coherently", NOT "is correct". Building Phase 4 (active probing) on this without a correctness signal = unlocking confident HALLUCINATION. The correctness signal (lean on C/user-feedback or external verification) MUST be designed before Phase 4. This is the next real design problem, not the explorer.

## Correctness signal — Phase A BUILT 2026-06-07 (after 3-way design round: Claude+GPT+Gemini)

Full consolidated plan: `C:\Nascence\docs\epistemics_plan.md`. North star: a mind that learns the true shape of its own knowledge/ignorance/competence/uncertainty — **calibration > omniscience**.

**4-axis (+1 derived) belief** (GPT's model, my unification). `CapabilityBelief` in competence.py extended (back-compat: `confidence` IS fluency):
- fluency (coherence A, shipped) · stability (Tier 2 self-consistency, RESERVED for Phase B — measures stability NOT truth; systematic error survives it) · accuracy (EXTERNAL only — None until measured = first-class humility) · domain_type (skill|knowledge) · familiarity (derived) · **calibration_error (derived) = rolling mean |predicted−measured|** — THE endgame metric (before accuracy evidence, predicted=fluency, so it measures the fluency-trap directly).

**Phase A built (observe-only, feeds NO behaviour):**
- `core/deterministic_checker.py` — Tier 1 arithmetic ground truth (worded+symbolic+tolerance, no LLM).
- Tier 4 extended: `_is_confirmation` (positive) alongside correction.
- `observe_cycle` records external accuracy for knowledge domains (Tier1 math=1/0, Tier4 user correction=0/confirmation=1), appends calibration pairs, logs ALL to `data/accuracy_observations.jsonl` (the bootstrap corpus).
- Knowledge domains use lower classify threshold (0.25 vs 0.30); anchors enriched.

**Key design decisions from the round:**
- stability≠accuracy (GPT). Bootstrap = measure stability↔accuracy correlation on checkable items = quantify the systematic-error blind spot (Claude).
- Tier 3 (independent witness) NOT mandatory/synchronous — Gemini's async "trauma-probe": fires only on accuracy-surprise spike (high stability contradicted by user correction), resolved during sleep. Lean: minimum Tier 3.
- "accuracy unknown" caps confidence (humility default).
- Payoff: inter-layer contradictions (identity vs competence vs world-model) feed T4/world_model_strain (GPT).

**Phase B BUILT 2026-06-07** (stability engine + bootstrap): `CompetenceTracker.run_stability_loop` (bg asyncio task, started in orchestrator.start_background; idle-gated >60s, every 120s) pops queued knowledge questions, re-interrogates HOT qwen K=3 @temp0.7 (neutral prompt — the substrate, not persona), scores mean-pairwise-cosine → `stability` axis (record_stability, delta rule). Abstention guard separates "I don't know" from assertions (consistent refusal must NOT inflate stability; confident fabrication still scores high = the documented blind spot). `_pending` upgraded to {cycle_id,question,domains} so Tier-4 accuracy joins the right cycle. Logs `data/stability_observations.jsonl`. `bootstrap_report()` + `scripts/bootstrap_report.py` join stability↔accuracy by cycle_id → verdict (gap>0.15 predicts / ≤0.05 systematic-error). Verified: synthetic good(gap0.55,r0.996)/bad(gap-0.01) + live qwen probe. OBSERVE-ONLY.

**Phase C gate:** run `python scripts/bootstrap_report.py` once PAIRED data exists. Currently 0 accuracy obs (Tier 1/4 never fired in live sessions — must deliberately ask 渡 arithmetic + correct/confirm facts). Stability will fill on its own (idle probes). Bootstrap result decides if Phase C is justified.

## THREE-AXIS reframe + Meaningfulness (2026-06-07, the project's sharpest recent correction)

The "correctness signal" was annexing domains where truth doesn't apply (dreams, symbols, identity). THREE forms of knowing, each with a non-circularity discipline (unifying law: *the thing measured can't grade itself*):
- **Accuracy** (is it true?) — failure: hallucination — non-circular via EXTERNAL witness. `competence.py`, knowledge domains only.
- **Stability** (survives perturbation?) — failure: confabulation — via RESAMPLING (+abstention-aware). `competence.py`.
- **Meaningfulness** (does it matter to the psyche?) — failure: self-reinforcing myth — via UNPRIMED RECURRENCE. NEW separate module.

**Firewall is physical:** accuracy/stability in competence.py (domain_type=="knowledge" gates Tier1-4; dreams/symbols are `skill`, never scored for truth). Meaningfulness in `core/symbol_tracker.py` — can't touch the factual machinery. Meaningfulness's PRINCIPLE already existed (Subconscious recurrence-gating: T1 2+=tension, T2 persistence, L5 themes); the new axis promotes it to symbols/self-models.

**The trap:** we built symbol INJECTORS (climate emergence, identity/memory injection) → naive recurrence-counting = symbolic confirmation bias. Antidote: flag every appearance PRIMED (in this cycle's inputs = worthless) vs UNPRIMED (surfaced unfed = real signal). A symbol earns meaning only by unprimed recurrence weeks apart in unrelated contexts.

**BUILT (restraint-first observer):** `core/symbol_tracker.py` + `scripts/symbol_report.py`. Tracks river/crossing/flow + avon + 渡 + bridge/mirror; logs output appearances primed/unprimed to `data/symbol_recurrence.jsonl`. NO score, NO behaviour, declares nothing. The Avon test = track for weeks; if river/crossing keeps returning UNPRIMED it earned significance. (渡 reads PRIMED always now — it's his name; river-cluster + avon are the real tests.) Tier-3 witness, when built, is KNOWLEDGE-SCOPED only (firewall).

**Remaining:** Phase C (calibration → climate/identity/T4 + Gemini async trauma-probe, knowledge-only), Phase D (explorer). Tier-3 likely promoted from reserve→sampled background witness because human Tier-4 verdicts are structurally scarce (founder co-explores, doesn't quiz). Also pending: `/right /wrong` REPL side-channel for the rare human verdicts.

Phase 3 (capability-vs-identity divergence → identity_pressure → T4) folds into Phase C. RESTART to activate Phase A. Watch `[competence] ACCURACY ...` logs + `accuracy_observations.jsonl`.
- Phase 4: CapabilityExplorer — deliberate probing of high-uncertainty domains when novelty_hunger + world_model_strain high. Only after months of evidence. (Note: parametric knowledge is only accessible via generation, so "knowledge discovery" reduces to principled exploration.)

## Verified
AST · A-outcome mapping · delta-rule update (expected/surprise/convergence/neg-evidence) · correction detector · end-to-end observe (dream cycle → symbolic_interpretation+dream_work classified, rose on clean bind, dropped on correction+fractured rebind) · UTF-8 persistence round-trip (渡) · orchestrator wiring · trivial-cycle no-op safety.

Don't duplicate procedural_skills (C.6): proficiency there = recency/frequency of REUSE, not success. Different axis. RESTART-REQUIRED. Watch `[competence]` log lines + `data/capability_beliefs.json` growth.
