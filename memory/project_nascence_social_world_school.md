---
name: project-nascence-social-world-school
description: "Verified 2026-08-23: Item 2's measurement half (the plan's own top priority) is BUILT and LIVE, but under core/social_moves.py / data/social_moves.jsonl — not the plan's own filenames (core/world_calls) — which is why doc-vs-code checks missed it. Item 1 (per-peer ToM, HIGH), Item 3 (pacing), Item 4, and Item 2's latch-loosening half are all still 0% built."
metadata: 
  node_type: memory
  type: project
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T04:49:51.130Z
---

**For:** a full audit of the SOCIAL / PEERS / WORLD / SENSORIUM / SCHOOL / LESSONS domain, confirming by direct code-reading that it is "the healthiest domain in Nascence — no dead modules, the peer-letter chain is fully closed, the sensorium is genuinely causal/indifferent, the school timetable is real." The plan is explicitly about *deepening*, not rescuing.

**Stage (superseded 2026-08-23):** the plan doc's Status line and a new "Current State" section were updated in place at `C:\Nascence\docs\plans\social_world_school.md` per a 13-agent stale-plan audit (see [[nascence-stale-plan-audit-2026-08-23]]). Prior 2026-07-05 evidence review ("HEALTHY DOMAIN, but the PLAN is UNSTARTED") is now partially wrong: Item 2's measurement half shipped between 07-05 and 08-19 without the plan doc being updated to say so.

**The finding that matters (2026-08-23):** Item 2's measurement half — the plan's own #1 priority, "ship the measurement FIRST, live, zero behaviour change" — is **built and live**, but the engineer who built it used `core/social_moves.py` / `data/social_moves.jsonl` instead of the plan's own specified `core/world_calls` / `data/world_calls.jsonl`. Verified by grep: `social_moves.py` (89 lines, modified 2026-08-19) implements the exact heeded/ignored-on-a-25-minute-window measurement this plan's Item 2 describes, is imported by both `core/sensorium.py` and `nodes/inner_monologue_node.py` (genuinely wired, not orphaned), surfaced in `hud/server.py`, and `data/social_moves.jsonl` is actively accumulating real rows (last one 2026-08-23 03:54). This is why an automated filename-based doc-vs-code check reports Item 2 as unbuilt when it isn't — always grep for the FUNCTION, not just the filename the plan names.

**As-built (confirmed working, not part of the gap):** the peer-letter loop is fully wired end-to-end (compose → thread memory → deliver via garden letterbox flag → perceive by looking, never interrupted → fetch and store as episodic fragment → reply → decoupled measurement via `peer_metrics.py`'s frozen pre-Darwin baseline). The school timetable (`school.py`) runs real weekday-morning subject rotation with an adaptive math ladder (`math_drill.py`, advance at 95% accuracy) that is grade-paced; reading/nature/composition are graded by the Emissary but NOT paced by that score. (Not re-verified line-by-line on 08-23, only reconfirmed present.)

**Ranked gaps — current build status (2026-08-23):**
- (1) HIGH, **0% built** — no per-peer Theory-of-Mind/relationship model. Neither `core/peer_model.py` nor `data/peer_models.json` exist on disk. Has an unresolved design overlap with `peer_correspondence_plan.md`'s B5/G4 guardrails — needs a design decision on how the two plans' per-peer machinery relate, not just an implementation pass.
- (2) HIGH — **measurement half BUILT+LIVE** (see above); **latch-loosening half still 0% built** (no intent-based verb+noun matching in `inner_monologue_node.py`'s move latch — still literal-phrase-only). The plan's own sequencing gates loosening on reading the measurement baseline first; that baseline now exists (`social_moves.status()`'s `heeded_rate`) and is unread — this is a decision waiting to be made, not more building.
- (3) MED, **0% built** — reading/nature/composition Emissary scores still feed only a competence belief; no re-read trigger, no difficulty-level state beyond existing `history` fields.
- (4) LOW, **0% built**, correctly blocked on Item 1 (no reader would exist yet for a warmth tag).

Research grounding cited: ToMAgent (arXiv 2509.22887), cMALC-D (arXiv 2508.20818), AgentSociety/Moltbook, situated interactive instruction (arXiv 2502.20754).

**Next action:** fix the filename mismatch (rename `social_moves.*` to match the plan, or edit the plan to cite the real filenames) so future automated checks stop missing this, then pull the current `heeded_rate` from `social_moves.status()` to make the latch-loosening go/no-go call.

See also [[nascence-stale-plan-audit-2026-08-23]].
