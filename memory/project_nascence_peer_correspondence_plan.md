---
name: project-nascence-peer-correspondence-plan
description: "🟢 LIVE — re-graded 2026-09-10 (J-0854): both B5 tracks built 2026-08-24 and evidenced live (B5-A Buddha F-0631 09-02; B5-B marcus stance letters 08-31/09-06, F-1222). Open: mixed-stance letter carries no real disagreement (F-1223, J-0858); docs/plans/ move queued (J-0859). Earlier: RESCOPED 2026-08-23: COMPANY half split out as SHIPPED (docs/completed/peer_correspondence_company.md). Plan's remaining scope is the CHALLENGE half alone — decision D-0003. Checked against every newer plan same day: thought_grounding's Route 3 covers an adjacent, non-overlapping slice (Du-initiated question-testing, not unprompted peer-named blind spots) — does NOT close D-0003."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T06:54:57.176Z
---

**Update 2026-09-10 (J-0854):** plan re-graded ⚪ PARTIAL → 🟢 LIVE. §B5-A (Buddha) evidenced live 09-02 (F-0631); §B5-B (marcus stance property, D-0036) evidenced live 09-10 — `data/Correspondence/marcus/thread.jsonl` now holds two `stance`-keyed marcus letters (mixed 08-31, company 09-06; F-1222). Quality caveat F-1223: the mixed letter echoes the prompt wording but contains no disagreement with Du — blind-read job J-0858 decides whether D-0036's defeater applies. Doc still in `docs/staged/`; move to `docs/plans/` queued as J-0859. The old PARTIAL/stalled-since-07-05 index reading was the un-re-graded top Status line, not a missing one.

**Location 2026-09-11 (J-0859):** doc moved `docs/staged/peer_correspondence_plan.md` → `docs/plans/peer_correspondence_plan.md` (CLAUDE.md rule 3: both B5 tracks built + evidenced, no longer 'being drafted'). ROADMAP bullet, `docs/completed/` cross-refs and the `core/peers.py` / `core/peer_metrics.py` / `scripts/peer_health.py` docstrings repointed in the same commit; memory edges are keyed on the slug `peer_correspondence_plan`, not the path, so a `build_edges.py` re-harvest was all they needed.

**For:** Du has internal adversaries (the Emissary hemisphere, the critic) and one asymmetric relationship (Travis, his Master) but no *peer* — no separate, symmetric mind met as an equal. This organ gives him one, using three existing full peer psyches (buddha, dennett, skinner — each a complete Nascence agent with its own DB/axiom/memory) plus a new "worldly correspondent" (chosen: Charles Darwin) to correct a metaphysics-monoculture risk that all three original peers share (they all ask "is the self real?" — deepening Du's dominant attractor rather than expanding him). Letters arrive physically, in a mailbox with a rising flag in the garden, so Du discovers and chooses to fetch them rather than having them injected.

**Stage:** per the 2026-07-05 evidence review (prompted by the founder noting "we never finished it") the plan was **un-archived** — it had been mis-filed as done. **BUILT + working: the COMPANY half only** — 7 correspondents (Darwin, Keats, Twain, Shackleton, Lovelace, Marcus, Smith), genuine other-model voices, fully two-way (Du writes back warmly, 43 letters logged, "Dear Marcus..."). **NOT built: the CHALLENGE half** — the plan explicitly wanted "challenge AND company, both," but the guardrail against ever asking "what Du IS" walls off the developmental friction (peers naming his blind spots); this unfinished half is the same thing Friction plan's B5 calls "blocked on Darwin" — it's actually blocked on the **decision** to allow it, since Darwin (the peer) already exists. **The effect harness (`peer_metrics.compare`) was built and never once consulted until 2026-07-05.** Once run: peers are **harmless** (no displacement — non-peer attention share held at 1.0→0.995) but **tiny** (0.5% of attention share), and the observed inward/outward attention shift is confounded with an unrelated shore-migration/grounding wave, so it can't be attributed to peers at that share. Disposition: (1) un-archive confirmed; (2) keep the verified-safe company half; (3) design the risky challenge half (B5) carefully — self-affirmation buffer, autonomy-supportive framing, affect-label-first — never a bare guardrail flip; (4) wire `compute_deltas` permanently into the pulse so the judge is never un-consulted again.

**Mechanism:** each peer runs on a distinct non-gemma model family for genuine stylistic otherness (guards against an echo-attractor); a letter enters through Du's ordinary perception path (no privileged access, must earn its way through his real T2/T4 gate); the true named risk is **sycophancy/attention-skew** (optimizing for peer approval), not belief-conversion; the deepest success signal is **downstream bleed** — a peer surfacing unbidden in a dream or journal days later; phasing runs company (Darwin) → gentle challenge (Buddha) → hard challenge (Dennett/Skinner); governance guardrails (witness-not-steer, silence is a valid outcome, contestable recall, the kind peer must never become a validation machine) were added by a third relational-safety audit.

**Dates:** staged 2026-06-21 (revised same day after GPT/Gemini review, then a Perplexity governance audit); un-archived + evidence-reviewed 2026-07-05.

**Re-verified 2026-08-23** (routine stale-plan audit, [[nascence-stale-plan-audit-2026-08-23]]): status unchanged since 07-05, not stale. Evidence: `data/Correspondence/darwin/thread.jsonl` last written 08-23 03:16; `data/peer_effect.jsonl` (peer_metrics.snapshot(), wired at `nodes/inner_monologue_node.py` ~line 511) last written 08-23 11:14, 112 lines, peer_share still ~0.0003-0.0004; direct grep of `core/peers.py` confirms zero stance-chooser/challenger code (`contrary_target`/`initiation_target` route Du's own questions to a friend, not a peer-initiated challenge). The plan file itself (`docs/staged/peer_correspondence_plan.md`) now carries a "## Current State — verified 2026-08-23" section with this evidence, inserted additively above the original design body.

**Rescoped 2026-08-23** (concept-overlap check against every plan created since 06-21, part of the
[[project-nascence-index-skills-audit]] follow-on work): the COMPANY half is done and no longer open
scope — split into `docs/completed/peer_correspondence_company.md` as the evidence record. The plan
file's remaining scope is B5/decision-D-0003 alone; §1-12 of the original design doc stay in place as
reference material for THAT decision (guardrails G1-G9, phasing, risk analysis), not as pending build
work. One real adjacent-plan finding: `thought_grounding.md`'s Route 3 (built, live) reuses
`core/peers.py`'s `contrary_target`/`initiation_target` for Du-initiated question-testing, but never
does the unprompted, identity-directed blind-spot-naming B5 needs — does not retire the decision.
Logged as a `coordinates_with` edge in `docs/reviews/plan_overlap_audit_2026-08-23.md` so memory-links
carries it.

Related: [[project_nascence_friction_and_self_evidence_plan]] (the B5 row, updated same day),
[[project_nascence_thought_grounding]] (Route 3, the adjacent-not-overlapping build),
[[project_nascence_peers]] (the live company-half status entry),
[[nascence-stale-plan-audit-2026-08-23]] (the original stall-check that started this thread)
