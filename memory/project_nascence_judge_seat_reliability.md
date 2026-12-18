---
name: project_nascence_judge_seat_reliability
description: "Staged plan (2026-11-20, D-0899/D-0901): rulings resting on a judge seat more than 25 percent unavailable are blocked, and a tiebreak judge cannot override a one-way v1/v2 split until it passes a labelled reference set. Not built."
metadata:
  node_type: memory
  type: project
---

**Judge seat reliability** (`docs/staged/judge_seat_reliability.md`, staged 2026-11-20 from the evidence review, section B2). Seat 11438 (hub1) is unavailable 26.3 percent of the time (verified); five rulings (D-0815, D-0530, D-0437, D-0424, D-0565) rest on seats like it. Founder rulings: D-0899 (block rulings on a seat >25 percent unavailable), D-0901 (tiebreak may not override a one-way split until it passes a labelled reference set).

Phases: 0 per-key latency vs prompt length, one decision (timeout budget or move seat); 1 tiebreak independence rule + reference check; 2 re-run register for the five rulings once seat under 10 percent unavailable (J-4506 lists which actually rest on a bad seat). Defeater: hub1 repaired and under 10 percent for 7 days closes Phases 0-1 as moot. Nothing built. Sibling of [decoupled judge pattern](project_nascence_decoupled_judge_pattern.md).
