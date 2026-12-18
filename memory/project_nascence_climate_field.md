---
name: nascence-climate-field
description: Nascence — Climate Field Cognition. Medium-timescale 9-dim field + dissonance accumulator replacing the fixed 120s curiosity timer. Zero-LLM. Built 2026-06-07.
metadata: 
  node_type: memory
  type: project
  originSessionId: 55974379-5c4a-4690-8e31-ed8f1502564e
---

Shipped 2026-06-07 (Nascence, C:\Nascence). New file `core/climate_engine.py`.

## What it is

The third timescale of affect, completing the spine:
- **FAST** AffectState (seconds-min) — carried emotion (joy/fear/anger/trust)
- **MEDIUM** ClimateField (hours-days) — THIS — standing psychological weather
- **SLOW** Self Model (days-weeks) — autobiography, T4 gate, epochs, themes

Replaces the Subconscious's old habit of *writing text* into every prompt (tension reports, dream fragments) on a fixed clock. Now the unconscious warps cognition via a continuous numeric **field** and surfaces symbols only on threshold crossing.

## The load-bearing constraint: ZERO LLM

Every `ClimateField` dimension is a pure DB query + arithmetic. This is what keeps it on the medium timescale and stops it becoming a 4th autobiography layer. If you ever want to "summarise the climate in a sentence," that belongs to the slow Self Model, not here.

## ClimateField — 9 dimensions (all [0,1], no emotional vocabulary)

`shadow_activation` (recency-weighted unresolved shadow_events, 6h half-life), `completion_tension` (drained contradiction pressure via `tension_ledger.contradiction_pressure_for`), `identity_pressure` (`identity_cost.contradiction_norm`), `integration_drive` (`integration_pressure_for`), `coherence_drive` (T4 gate readiness heuristic = 0.5*(identity_pressure+integration_drive)), `world_model_strain` (fraction of recent charged material that's critic_rejection × saturated volume — epistemic instability), `novelty_hunger` (quietness + accumulated dissonance), `autonomy_pressure` / `belonging_pressure` (deterministic keyword scan of shadow rejected_draft text).

Dissonance is **NOT** a dimension — it's an accumulator (momentum, not position). Splitting them was the key GPT-informed refinement.

## DissonanceState — the accumulator that replaces the 120s curiosity timer

Per-second rate: `strain*0.0010 + completion*0.0004 + shadow*0.0002 - integration*0.0006`. Clamp [0, 2.0]. Ignites when `value > 1.0` AND refractory (300s) elapsed. `integration_drive` BLEEDS pressure — when actively metabolising, no need to ignite.

## Wiring (core/orchestrator.py)

- `__init__`: instantiates `ClimateEngine(ignition_callback=self._on_dissonance_ignition)`, shares `state.climate` / `state.dissonance`.
- `start_background()`: starts `climate.start_background(state)` (5s loop). **Curiosity removed from the fixed-interval `_background_loop`** — it now runs ON DEMAND from ignition only.
- `_on_dissonance_ignition(dim, field)`: runs Curiosity node once → fires `run_cycle(question, "internal")`.
- **New single-flight guard**: `run_cycle` is now a thin wrapper around `_run_cycle_impl` holding `self._cycle_active`. A human cycle always wins; an autonomous (internal) cycle that arrives mid-conversation is dropped (Carl doesn't interject while spoken to; pressure rebuilds). This closed a pre-existing latent concurrency hazard.

## State (core/schema.py)

`climate: object` + `dissonance: object` on CognitiveState, in the "persists across cycles" block — NOT reset by `new_cycle` (the weather persists by definition).

## Persistence

`data/climate_state.json` (atomic tmp+replace). Deliberately NOT subconscious_state.json — the Subconscious does whole-file rewrites and would clobber it. In-memory state.climate is live source of truth during a run.

## Verified

AST parse + functional test (dims in [0,1], dissonance rises under strain, integration drains it, ignition+refractory logic, clamp) + orchestrator integration (wiring, new_cycle preserves climate, resets emotion_vec) + persistence round-trip. All pass on live DB data.

## Phase 2 — the warping layer (built 2026-06-07, same day)

The field is now actually FELT in cognition. Four warps:

1. **Retrieval warp** — `store.retrieve()` gained `bias_vec` + `bias_weight`. `query_vec = normalise(query_vec + beta*bias_vec)`. Orchestrator `_climate_bias_vec(field)` projects the 9 dims into embedding space via 9 cached anchor-phrase embeddings (`_CLIMATE_ANCHOR_TEXT`, lazily embedded once). beta dynamic = `0.15 + 0.30*field.pressure()` → 0.15 calm .. 0.45 charged. `pressure()` = max(completion_tension, world_model_strain, shadow_activation). Anchor embeddings live in orchestrator.py NOT climate_engine.py — preserves the engine's no-embed/no-LLM invariant. Verified: distinct climates (belonging vs autonomy) give bias cosine 0.31.
2. **Salience warp** — in run_cycle after Wave-2: `urgency = min(1.0, urgency + 0.10*shadow_activation + 0.05*world_model_strain)`. Shapes attention/executive; deliberately does NOT re-trigger the urgency interrupt (climate tilts, doesn't pre-empt).
3. **Executive prior** — `ClimateField.executive_hint()` returns a one-line behavioural stance for the dominant dim IF > `_HINT_THRESHOLD` (0.55). Set on `state.climate_hint`, injected into Executive prompt ("Underlying climate (shapes how you respond): ...").
4. **Symbolic emergence** — `ClimateField.surfacing_symbol()` returns Jungian image for dominant dim IF > `_SYMBOL_THRESHOLD` (0.65, rarer than hints). Set on `state.climate_symbol`, injected into Reflection ("Something surfaces at the edge of awareness: ..."). Below threshold both are None and the climate works silently — emergence, not scheduled narration.

`climate_hint`/`climate_symbol` are CognitiveState fields, reset by new_cycle, computed pre-Reflection. Text maps (`_EXECUTIVE_HINTS`, `_SURFACING_SYMBOLS`) live in climate_engine.py (pure string lookups, no LLM).

Files changed Phase 2: `core/climate_engine.py`, `core/orchestrator.py`, `core/schema.py`, `core/memory/store.py`, `nodes/executive_node.py`, `nodes/reflection_node.py`.

## STILL not built (lower-priority climate INPUTS, not consumers)

T1→climate delta events (T1 writes weight deltas ClimateEngine reads), affective prior ↔ T3 baseline coupling. These feed the climate more responsively; the climate already computes from the shadow/light/tension tables every 5s without them. Both are refinements, not gaps.

**RESTART REQUIRED.** Watch: `[climate] field loop started`, `[climate] dominant=... dissonance=...` (~5min telemetry), `[climate] IGNITION` → `[ignition] dominant=... -> autonomous thought`, `[memory] ...climate-warped beta=...`, `[climate] salience warp`, `[climate] symbol surfaced`.
