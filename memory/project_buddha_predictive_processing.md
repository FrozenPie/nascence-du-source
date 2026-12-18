---
name: project_buddha_predictive_processing
description: "Predictive Processing / surprise loop implemented in Buddha's chronicle_engine.py (Era 12.6, 2026-05-28)"
metadata: 
  node_type: memory
  type: project
  originSessionId: c089ffe1-47f2-4488-a220-eedfdc4c733c
---

Predictive Processing (PP-1 consciousness indicator) added to `core/simulation/chronicle_engine.py` on 2026-05-28. First of the three-item cognitive roadmap ([[project_cognitive_frameworks_roadmap]]).

**The loop:** After narrating round N (`process_round`), Buddha calls `_forecast_next_round(N, ...)` — one LLM call producing JSON `{narrative_forecast, predicted_distribution, anticipated_tension}` over the canonical `SIM_ACTION_TYPES` vocab, stored in the new `buddha_predictions` table (target_round = N+1). When N+1 is processed, `_resolve_prediction` computes surprise = total-variation distance between predicted and actual action-type distributions (`_surprise_tvd`, bounded 0-1, NO LLM).

**Three uses of surprise:**
1. Memory salience — surprise reflection stored via `_store_memory` with `importance = 1.0 + 2.0×score` (ties PP into the memory system, the founder's stated emergence lever — see [[feedback_memory_is_emergence_path]]).
2. Narrative — `surprise_context` string injected into `synthesize_history` (new optional param) so the chronicle reflects on its own wrong expectation. Zero extra LLM calls.
3. Emergence signal — `_log_surprise` appends to `data/Buddha_Archive/surprise_log.jsonl` + prints `[BUDDHA][SURPRISE] Round N: score (BAND)`. Bands: LOW <0.25, MODERATE <0.5, HIGH <0.75, EXTREME ≥0.75.

**Key details:**
- `_action_distribution` excludes PENDING/IN_PROGRESS/FAILED — only committed actions count.
- Net cost: +1 LLM call per round (the forecast; itself valuable output). Error scoring is pure computation.
- `SIM_ACTION_TYPES` constant = STUDY, SOCIAL, AUDIT, WRITE, MOVE, MEDITATE, RESEARCH, CLAIM_JOB, PERFORM_JOB, DECOMPOSE_JOB, GRAND_WORK, SLEEP.
- Validated live: Buddha on threadripper_1080ti produced clean normalised JSON forecast; TVD math + resolution + JSONL log all confirmed.

**How to apply / gotcha:** First surprise score appears TWO rounds after daemon restart (round N produces a forecast for N+1; N+1 is the first round that can be scored). Daemon must be restarted to load the new code.
