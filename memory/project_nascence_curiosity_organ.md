---
name: project-nascence-curiosity-organ
description: "Nascence — curiosity reframed from question-generator to the EXPLORATION ORGAN; Phase 0 BUILT observe-first 2026-06-16 (gate→queue, prism, deterministic LP estimator)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **CURIOSITY → EXPLORATION ORGAN** — chosen as the next node flesh-out from the node audit
(project-nascence-node-audit / docs/node_audit/_OVERVIEW.md). Plan: docs/curiosity_flesh_out_plan.md
(v3, BOTH auditors GPT+Gemini approved Phase 0). Reframe (GPT): curiosity isn't a question-generator, it's
the **investigative branch** — *"take unresolved but non-actionable material and convert it into world-facing
investigation."* If T4 is the constitutional amendment process, curiosity gathers the evidence before
amendments can be considered.

**The two problems (verified):** (1) the contradiction gate routes abstract self-talk to route="curiosity"
but the verdict **dead-ended in a log** — nothing consumed it; (2) curiosity was transient (re-generated each
ignition), no prioritised self-pruning agenda.

**The function (research):** curiosity = a knowledge-gap appraised worth closing, gated on COPING POTENTIAL
(can I close it?) in the Goldilocks zone (Loewenstein; Kidd&Hayden). Prioritise by **learning progress**
(Oudeyer-Kaplan IAC / Schmidhuber) — pursue gaps that keep yielding, not max uncertainty. KEY convergence:
the same learning-progress filter that makes curiosity productive also PARKS the unanswerable (an abstract
"who am I" has low coping → stalls → self-deprioritises) = the rumination exit ramp, no suppression.

**Auditor contributions adopted:** GPT — surprise/prediction-error → curiosity (MY refinement: split self-
capability errors→identity vs WORLD-prediction-errors→curiosity); the T4 "insufficient-evidence→curiosity"
branch (Brick 3); HARD RULE: generator ≠ progress-estimator (else Goodhart → easy questions). Gemini — strict
type partitioning (3 sources only); the **de-personalization PRISM** (strip first-person, isolate the objective
field, ask how that field treats it: "I feel like a ghost" → "literary origins of the doppelgänger motif");
the Independent Auditor Law (estimator counts ONLY physical state). **MY correction to Gemini:** frontier is
`data/frontier.json` (JSON), NOT SQLite — no schema migration.

**PHASE 0 BUILT observe-first (RESTART-REQ), in-vitro PASS** (scripts/curiosity_phase0_invitro.py):
- `core/curiosity_queue.py` — append-only inbox `data/curiosity_queue.jsonl`; STRICT partition (gate_dissonance
  | world_prediction_error | t4_insufficient_evidence); the prism prompt + `is_world_facing` deterministic
  firewall (no first-person); `shadow_transform` (drain→prism→log to data/logs/curiosity_shadow.jsonl, Phase 0
  LOG-ONLY, no live seed/pursuit).
- `core/curiosity_progress.py` — the deterministic NON-LLM LP estimator: LP=α·new_fragments+β·finding−γ·stalls;
  park at consecutive_stalls≥3. Reads frontier state only (Independent Auditor Law).
- `frontier.record_pursuit(qid, progressed)` — mechanical LP counters (reset stalls+bump fragments on yield /
  increment stalls on empty).
- **Producers:** meta_awareness.scan (gate route=="curiosity" → enqueue gate_dissonance); subconscious T4
  decline when `not passes_fit` → enqueue t4_insufficient_evidence (Brick 3, observe-first, T4 unchanged).
  world_prediction_error: schema accepted, NO live producer yet (the detector is future work — honest gap).
- **Consumer:** CuriosityNode.run override drains the queue via shadow_transform (prism+log); pursuit loop now
  calls record_pursuit for LP bookkeeping.
- du_pulse `curiosity queue` + `curiosity LP agenda` gauges.

**Two falsifiable P0 gates before Phase 1:** (1) prism world-facing rate = **1.0** (zero first-person loops);
(2) unanswerable loops park within 3 cycles (LP→0) while concrete lookups hold high LP. **Phase 1** = inject
transformed questions as live priority seeds + LP-ordered pursuit. **Roadmap (NOT built):** curiosity as a
service to Dream / Consolidation / Memory-retrieval / Executive-resource-allocator. Builds on
[[project-nascence-critic-contradiction]] (gate) + [[project-nascence-t4-redesign]] (governor).
