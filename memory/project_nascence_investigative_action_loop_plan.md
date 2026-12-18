---
name: project-nascence-investigative-action-loop-plan
description: "Implementation plan (2026-08-11) for an Epistemic Affordance Advisor that ranks Du's available Gibsonian affordances by expected information gain toward his own active uncertainties (including 'do nothing' as a valid candidate) and logs recommendations in shadow mode first, without ever touching or polluting the existing physical affordance selector."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-10-04T02:37:41.110Z
---

**Problem addressed:** the doc frames a 3-generation architectural arc from historical audits of 21,873 memory fragments — Gen 1 (May 30-June 10) was a closed self-reframing loop (83.8% self-reframing, "who am I beyond Carl Jung?"); Gen 2 (June 18-present) is the current flat Gibsonian affordance selector (56.7% direct world encounter). The proposed upgrade is an inquiry-driven epistemic loop layered on top: active uncertainty → candidate hypotheses → predicted differences → advisor ranking → Du's own independent choice → observation → evidence evaluation → model revision.

**Current stage (explicit in the doc):** **"🟢 CLEARED FOR SHADOW-MODE DEPLOYMENT."** Phase 1 (shadow/passive telemetry) is the cleared next step — the advisor would observe location, affordances, recent thought, and active uncertainty, and log ranked candidates to `data/investigative_action_log.jsonl` WITHOUT altering Du's actual action selection. Phase 2 (live advisory) is explicitly gated: "Only enabled after shadow-mode evaluation proves sane." Nothing in the doc states the code (`core/epistemic_affordance_advisor.py`, table additions) has actually been written yet — read as a cleared design/plan, not a built-and-verified system.

**Core components proposed:** `InvestigativeEpisode` dataclass (question, competing hypotheses, discriminative prediction, evidence outcome, agency_mode, selection_source); `rank_epistemic_affordances()`; a non-destructive `get_available_affordance_objects()` export from `core/affordances.py` that never modifies the existing Gibsonian text/latches; a new `investigative_episodes` SQLite table.

**Key safeguards (the "11 Clearance Invariants" in Phase 2, the more elaborated final plan):** the advisor never pollutes `within_reach_text()`; advice is volitional/conditional language, never a command; a 5-state adoption-provenance taxonomy (UNSEEN/PRESENTED/CONSIDERED/ADOPTED/REJECTED) keeps "presented" distinct from "adopted"; information gain is computed from hypothesis-conditioned distributions, never from ground-truth object state (the advisor is blind to Layer 1 causal truth); internal epistemic metrics (IG, entropy reduction) are firewalled from external researcher-only audit metrics; `do_nothing` is a first-class successful stopping state when IG < 0.30; and critically, the advisor must NEVER generate curiosity Du hasn't expressed himself (e.g. "that wood looks beautiful" → SILENCE) — a direct instance of this project's "world answers, never leads" law.

Dated 2026-08-11.

**UPDATE 2026-10-04 (J-1759 / D-0326, supersedes the "not yet built" and "Phase 2 explicitly gated" lines above):** Stage A is built and live (J-0180/J-0189; 1,350 real closed `ep_im_` episodes by 2026-10-04). Phase 2 / Live Advisory Mode is **permanently closed, never built** — it is the same mechanism the 2026-08-14 founder no-hints law removed (F-2192), and Travis ruled the law stands (D-0326, 2026-10-03). Principle D was reworded: its Phase-1 exit gate is now the non-invasive Epistemic Independence metric (Invariant 9), computed from real closed episodes via the advisor's own pure ranking function with zero live wiring (2026-09-28 snapshot, F-2193: 128/1,317 hint-eligible; Du's choice = advisor's top action 26.6%, any ranked candidate 51.6%) — no numeric pass/fail bar, because none ever existed. `epistemic_advisory_hint()` has zero call sites and must stay that way. Open follow-ups: J-1776 (readout script + docstring), J-1777 (`adoption_state: PRESENTED` mislabel on shadow rows, F-2395).

Related: [[project-nascence-curiosity-organ]] (adjacent exploration/worthwhileness machinery this advisor sits beside).
