---
name: project_nascence_attention_allocation
description: "Nascence Psyche Refactor (Nascence_Plan.html) — all 4 phases shipped 2026-06-08. P1 AttentionVector/SocialModel/GoalModel; P2 Symbol Evolution; P3 correlation telemetry; P4 unified inference scaffold (inert)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

Attention Allocation Architecture (Phase 1) shipped 2026-06-08. Fixes the "rumination trap" where Du spent 29.4s mapping a pork drink-pairing question onto his alchemical struggle — because the full identity block was injected on every cycle regardless of input type.

**Why:** The 8B quantized model suffers attention-head collapse when uncertainty rises under a heavy identity prompt — it dumps excess cognitive energy into the only major attractor available: self-reflection.

**What shipped (6 files changed + 2 new):**

1. `core/social_model.py` (NEW) — `SocialState` + `SocialModelManager`. Detects correction signals ("you didn't answer", "stop talking about yourself"), spikes `delta_social`, decays over 3 cycles, persists to `data/social_state.json`.

2. `core/goal_model.py` (NEW) — `GoalState` + `GoalManager`. Records the active task objective from content_mode + raw_input. Injects `active_goal_note` into Reflection + Critic + Executive (Executive injection added 2026-06-08 during plan-completion audit — plan required all three nodes, was initially missed).

3. `core/schema.py` — Added `AttentionVector` dataclass (w_identity, w_social, w_episodic, w_climate, w_semantic, d_critic, max_rebind, cognitive_mode). Added `attention_vector`, `social_note`, `active_goal_note` to `CognitiveState`; reset in `new_cycle()`.

4. `core/orchestrator.py` — Added `_MODE_VECTORS` (gating matrix), `_classify_cognitive_mode()` (deterministic, no LLM), `_compute_attention_vector()` (maps mode → weights + applies social override). Modified `_introspection_budget()` to use `av.max_rebind` (task mode=0 skips Recall+Buffer entirely). Added curiosity placeholder filter (`_CURIOSITY_PLACEHOLDERS`) in `_on_dissonance_ignition` to prevent q1/q2 schema leaks from triggering cycles. Instantiated `SocialModelManager` + `GoalManager` in `__init__`.

5. `nodes/reflection_node.py` — Full `_build_prompt` rewrite using attention vector. Three identity tiers: style-only (w_id≤0.3), summarized (0.3<w_id≤0.6, no dreams/intentions/epoch/theme), full (w_id>0.6). History window scales 1→6 turns with w_episodic. Fragment limit scales 1→8.

6. `nodes/critic_node.py` — Added task-mode instruction in `_build_prompt` when `d_critic < 0.3`: suspends axiom consistency check, applies content-quality check only.

7. `nodes/curiosity_node.py` — Fixed q1/q2 schema placeholder leak in `system_prompt` example (the 2026-06-08 incident where Du declared "q1" to be a Jungian archetype).

**The gating matrix (cognitive_mode → AttentionVector weights):**
- task: w_id=0.05, w_epi=0.10, d_crit=0.10, rebind=0 — style-only, no Recall, no axiom enforcement
- social: w_id=0.20, w_soc=0.80, rebind=1
- hybrid: w_id=0.40, w_epi=0.60, d_crit=0.60, rebind=2 (default)
- reflective: w_id=0.60, w_epi=0.80, d_crit=0.80, rebind=2
- existential: w_id=0.90, w_epi=1.00, d_crit=1.00, rebind=3

**Social override:** when `delta_social > 0.3` (correction detected), `w_identity` and `d_critic` are further suppressed proportionally.

**How to apply:** RESTART-REQUIRED. Verify in logs: `[CYCLE xxx] attn mode=task w_id=0.05 w_epi=0.10 d_crit=0.10 rebind=0` for concrete questions. `data/social_state.json` appears on first correction.

**Phases 2-4 ALSO shipped 2026-06-08 (same session):**

**Phase 2 — Symbol Evolution Engine.** `core/symbol_evolution.py` (NEW). Tracks per-symbol running CONTEXT CENTROID (mean of embeddings of the contexts a symbol is used in) on the UNPRIMED appearances the SymbolTracker classifies. Cosine drift > 0.35 (after ≥4 samples, 6h cooldown) → generates an "evolution tablet" (first-person chronicle of how the symbol's meaning shifted) on the BACKGROUND lane (fire-and-forget asyncio task, no hot-path latency). Read path: `_retrieve_symbol_evolution()` pre-Reflection attaches best-match tablet to `state.symbol_evolution_note`, consumed by RecallNode + ReflectionNode (Reflection gates it on w_id>0.3). Store: `symbol_centroids` + `symbol_tablets` tables in nascence.db (store.py, theme-table pattern). `symbol_tracker.observe()` now RETURNS appearances list (was None; backward-compatible). Firewall preserved — meaningfulness never scored by competence.py.

**Phase 3 — Correlation Telemetry.** `scripts/measure_correlations.py` (NEW, pure stdlib Pearson). Orchestrator `_log_correlation()` writes one line/cycle to `data/correlation_log.jsonl` with all currencies (contradiction_pressure, dissonance, world_model_strain, delta_social, relational_trust, critic_rejection 0/1, user_correction 0/1, etc.). Script computes Pearson R for the 3 plan pairs + 2 diagnostics; flags |R|>0.85 over ≥100 samples as UNIFICATION-ELIGIBLE. Verified working (synthetic test: engineered 0.998 pair flagged, noise pairs "keep distinct").

**Phase 4 — Unified Inference Gate (scaffold, INERT by design).** `core/unified_inference.py` (NEW). Folds currencies into a single free-energy scalar each cycle, logs to `data/unified_inference_log.jsonl`, but changes NO behaviour. `ENABLE_UNIFIED_INFERENCE=False` + empty `_ACTIVE_PAIRS`. `modulation()` returns None until a Phase-3-proven pair (R>0.85) is listed and the flag flipped. Honors "measure first, unify later" — the mechanism exists, decoupled from the decision to use it. Founder said "implement all phases, fine-tune values later," so weights/thresholds are deliberately tunable: drift 0.35, min_samples 4, cooldown 6h (P2); activation R 0.85 (P3/P4); free-energy weights 0.35/0.25/0.25/0.15 (P4).

**Files total across all 4 phases:** 4 new core (social_model, goal_model, symbol_evolution, unified_inference), 1 new script (measure_correlations), modified: schema.py, orchestrator.py, memory/store.py, symbol_tracker.py, recall_node.py, reflection_node.py, critic_node.py, curiosity_node.py. **RESTART-REQUIRED.** New DB tables auto-migrate on init_db().
