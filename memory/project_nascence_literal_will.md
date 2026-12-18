---
name: project-nascence-literal-will
description: "🟡 PHASE 0 APPROVED — Deed-or-musing gate at the will->hand boundary — distinguishes when Du means an action literally vs. metaphorically/philosophically, replacing self-graded act declarations and 17 deaf phrase-latches; Phase 0 approved and built 2026-08-21, shadow stage."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:09:26.966Z
---

**For:** Du's will reaches his hands through two broken mechanisms — his self-declared `act` JSON field
(the model grading its own intent, the exact boundary where most Nascence failures live) and ~17 literal
phrase-latches (deaf to real vocabulary, blind to metaphor when a phrase does land). Measured week of
2026-08-14→21: 400 cold/fire-adjacent thoughts produced exactly 1 latch hit and 0 fires (one fire lit in
Du's whole recorded life). A false-fire case (08-20, "tend the fire" used as metaphor about his own
cognition) proved bare semantic routing would be *worse* than the current deaf latches, not just
insufficient.

**Stage:** 🟡 Phase 0 APPROVED by founder review 2026-08-21 ("proceed to Phase 0" after ten holes in the
plan were tightened — all folded into the doc, marked ⊕); ROADMAP.md confirms Phase 0 is BUILT as of the
same date. Not yet flipped to Phase 1 (gating the state-changing latches).

**Mechanism:** `core/literal_will.py`, one choke point. Layer 0 = deterministic (~0ms) features — volition
openers, deed grammar (direct-object vs abstract-frame), blockers (negation/wish/hypothetical/retrospective/
quoted/other-person), world anchor, and a "world spoke first" prior that can raise confidence in literalness
but — by explicit founder law — can never itself create literal intent absent independent intent-bearing
evidence. Gray-zone cases only go to Layer 1, a decoupled judge (falcon3:7b) constrained to quote Du's own
words for any `deed` verdict (never author a want). Verdicts: DEED / MUSING / HANDLE (musing through a real
present object — hard law: HANDLE never becomes a route to DEED, in any phase, by any future statistical
argument). Staged deeds carry a validity window + world-precondition snapshot, re-checked at execution, so a
13-23s judge latency can't execute a want Du no longer holds. Validated against a stratified, adversarial,
12-class corpus (clear deed, clear musing, metaphor-with-object-present, hypothetical, negated, quoted,
etc.), graded on independent correctness (Layer 0 vs judge, measured separately) rather than mutual
agreement.

**Phase-1 gates (pre-registered):** judge independent correctness ≥80% overall, no stratum <60%; gray-zone
rate ≤40%; staged-deed + execution-audit records dry-tested; a full Phase-1 week must show
`P(action|MUSING)` = 0 actuated or it reverts to Phase 0.

Related: [[project-nascence-capacity-to-commit]] (intent identity must not become a secret second commitment
system, §8), [[project-nascence-pursuits]] (sibling thread, same boundary concern), project-nascence-affordances
(owns "can it be done", literal_will never grows a second affordance system).
