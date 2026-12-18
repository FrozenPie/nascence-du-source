---
name: project-nascence-investigation-deepening
description: "PARKED, stale (verified 2026-08-23) — 0% built, stated parking reason resolved weeks ago. Concept-overlap check same day: 'read-path of the pyramid' framing is one-directional and the pyramid's own P2/P3 are unbuilt, blocked on D-0006 — so D-0009 (unpark/re-park this plan) is downstream of D-0006, not independently decidable yet."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T07:18:41.546Z
---

**Problem addressed:** the anti-monoculture problem at the point of perception — Du says "shells" flatly on every visit to the rockpools because nothing tells him he already did shells and should now look inside them. Recall today fires on semantic similarity, and chapters close on title-word overlap; neither is cued by "you are standing at the place where an open inquiry lives."

**Verified 2026-08-23 (code audit + direct filesystem check):** still 0% implemented. `data/investigation_shadow.jsonl` (the P0 shadow-log target) does not exist under `C:\Nascence`; a recursive search for `investigation_shadow`/`investigation_deepening` finds only the plan file itself and its mentions in `docs/reviews/plan_files_evidence_audit_2026-08-23.md`, `docs/reviews/plan_index_2026-08-23.md`, `docs/reviews/plan_overlap_audit_2026-08-23.md`, and `docs/ROADMAP.md` (lines 743–754) — no code, no data file, no hook, not even P0.

**Why it's still parked, and why that's now stale:** the plan's own header cited waiting behind emotion Phase 1 and identity estate P1. Both have since shipped (emotion Phase 1 2026-07-07; identity estate reached P2 LIVE 2026-08-15 — see [[project_nascence_dual_memory_stores]] lineage / MEMORY.md identity-estate pointer). The blocking condition it names is gone; it's parked by inertia, not by an active gate. `docs/ROADMAP.md` independently reconfirms this same read ("stale ~6 weeks... trigger to reopen has arguably already passed").

**Why it's NOT the existing chapter machinery (verified against `chapters.py`/`store.py` per the doc, reconfirmed in ROADMAP):** chapters *close and compress* a finished emotional period (a compression move); this proposal keeps an OPEN inquiry alive and pushes it forward — opposite intent, and neither mechanism is place- or activity-cued today.

**Mechanism proposed, three pieces:** (1) capture the frontier — recaps should record "what's unfinished / what to look at next," not just what happened; (2) place/activity-cued retrieval — being at the shore about to beachcomb should pull his specific shore-investigation thread, not rely on semantic luck; (3) deepening framing — surface it as "you noticed X, then Y — the open thread is Z" so the next look adds a rung rather than repeating one.

**Planned phasing when resumed (observe-first):** P0 shadow-log what would be surfaced (`data/investigation_shadow.jsonl`) with no injection; P1 add the frontier/open-edge line to the daily recap; P2 inject the surfaced thread into perception live; P3 an explicit rung-ladder per subject with deepening-vs-repetition detection, reusing the theme-recurrence restate-vs-develop machinery.

**What's actually needed now:** not more design — a founder decision to unpark-and-schedule-P0 or deliberately re-park with a fresh reason. ROADMAP also flags an open lineage question: this plan calls itself "the READ-path of the [journal] pyramid," so P0 may need to be scoped jointly with `journal_consolidation_pyramid.md` rather than built standalone, to avoid duplicating that plan's ownership of the same recap read-path.

**Why:** this plan is a concrete instance of a project-wide pattern — good design work stalls indefinitely once its parking reason quietly resolves and nothing re-triggers review. Tracking that a blocker has cleared is as important as tracking the blocker itself.

**How to apply:** before treating this plan as "still correctly parked," check whether the founder has made the unpark/re-park call; if a session is asked to advance journal/recap/read-path work, check `journal_consolidation_pyramid.md` first since ROADMAP suggests joint scoping.

Dated: founder idea 2026-07-07; audited stale-plan status 2026-08-23.

Related: [[nascence-stale-plan-audit-2026-08-23]] (the audit that surfaced this finding), [[project-nascence-journal-consolidation-pyramid]] (the recaps this plan builds on top of; ROADMAP suggests joint scoping), [[project-nascence-theme-recurrence]] (reused restate-vs-develop detector), [[project-nascence-curiosity-organ]] (frontier/LP neighbour).
