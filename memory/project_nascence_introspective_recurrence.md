---
name: nascence-introspective-recurrence
description: Nascence — Introspective Recurrence. Contradiction-driven Recall→Buffer re-bind loop that breaks the feedforward hot lane. Built 2026-06-07.
metadata: 
  node_type: memory
  type: project
  originSessionId: 55974379-5c4a-4690-8e31-ed8f1502564e
---

Shipped 2026-06-07 (Nascence). Breaks the one-pass conveyor-belt hot lane.

## The discovery (grounded in code, not the diagram)

The hot lane was NOT fully feedforward — two recurrent micro-loops already existed: Critic→Reflection retry (1x, same memory) and Executive→`epistemic_query`→Executive (1x, re-runs ONLY Executive so Reflection never saw the new fragments; triggered by Executive self-report). Gemini's "loop is dead" was wrong. GPT's correction was right: anchor recurrence to EPISTEMIC instability (scene dissonance + world_model_strain), not Reflection's narrative self-report (which becomes a confirmation engine).

Key enabler already in code: `EpisodicScene` (schema.py:351) already outputs `dissonance: list[str]` (named contradictions) + `coherence: float`. The epistemic trigger was already being computed.

## What was built — contradiction-driven re-bind loop

In `run_cycle`, the Recall→attention→Episodic-Buffer block is now wrapped in a bounded loop. When the bound scene is UNSTABLE (named contradiction present AND coherence < bar), it runs a targeted retrieval, appends new fragments, and re-runs Recall+Buffer — repeating until the scene stabilises or the pass budget is spent.

**Stability gate `_scene_unstable(scene)`** (no LLM): unstable iff `has_target` (scene.dissonance OR recall.tensions) AND `coherence < bar`. Global `world_model_strain > 0.60` RELAXES the bar by +0.15 (keep thinking sooner). Base bar 0.55. No target → never unstable (nothing to research).

**Pass budget `_introspection_budget()`**: 1 default; 2 if world_model_strain > 0.60; 3 if > 0.80. Scales deliberation with global epistemic pressure (plugs into the Climate Field).

**Two-source retrieval `_introspective_rebind_retrieve()`** (GPT's refinement, no LLM): queries memory from BOTH (1) EVIDENCE = raw_input + scene.scene (the actual conflicting material) and (2) INTERPRETATION = dissonance + recall.tensions. Querying the evidence too stops the loop confirming the buffer's framing of the contradiction. Climate-warped (bias_vec/beta). Capped at `_INTROSPECT_MAX_NEW=4` new fragments/pass to avoid context bloat. Returns count; 0 new → break (re-bind would reproduce same scene).

Convergence, not fixed-N: stops when scene stabilises. Trivial inputs bind no scene → 1 pass, today's latency. Telemetry: `state.introspective_passes` (reset by new_cycle).

The existing Critic-retry and Executive-`epistemic_query` paths are LEFT INTACT (epistemic_query is now the rarer downstream factual-gap fallback).

## Why this matters

Contradiction becomes a first-class driver of memory construction: retrieve→bind→detect contradiction→retrieve-for-contradiction→re-bind→interpret. Aligns the whole recent arc (shadow/light events, completion_tension, dissonance accumulator, world_model_strain, conjunction gate) around one principle: **contradiction and its resolution**.

## Constants (orchestrator.py)
`_INTROSPECT_COHERENCE_BAR=0.55`, `_INTROSPECT_STRAIN_RELAX=0.15`, `_INTROSPECT_STRAIN_2=0.60`, `_INTROSPECT_STRAIN_3=0.80`, `_INTROSPECT_MAX_NEW=4`.

## Files changed
`core/orchestrator.py` (loop + 3 helpers + constants), `core/schema.py` (introspective_passes field + reset), `docs/System_Overview.html` (mermaid: SG scene-stability gate + loop-back edge; lead + cycle note).

## Verified
AST · budget scaling (0/0.65/0.85 → 1/2/3) · gate (none/coherent/no-target → stable; low+dissonance → unstable; recall.tensions alone is a valid target; strain relaxes bar) · two-source retrieve vs live DB (capped at 4) · full loop convergence (calm→0 passes, strain→converges in 1, persistent→bounded at budget-1, coherent→0) · new_cycle reset · mermaid renders (35 nodes, 0 errors).

## Latency caveat
Under high dissonance, up to 2 extra Recall+Buffer LLM round-trips (~1k tok each) on the hot lane. Bounded; convergence check avoids always paying max. On Bonsai-8B CPU fallback a 3-pass cycle is noticeably slow — that's the intended cost of deliberation. RESTART-REQUIRED. Watch `[CYCLE] introspection pass N: scene unstable ... re-binding`.
