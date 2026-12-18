---
name: project-nascence-lod-staged-retrieval
description: "🔵 DESIGNED — SHADOW-TESTED, PASSED — not yet wired live (2026-08-29, J-0372/F-0545, D-0054 gate) — L0/L1/L2 abstraction-level cascade for memory recall: compose the retrieve() result set from staged raw/gist/theme slots instead of the tier-mixed top-k. Lab test beat live retrieve() 98/113 judged pairs (73.5pt margin, kill bar ≥10pt/≥100 pairs). §5 build order (kill-switch LOD_RETRIEVAL_LIVE, shadow-first) not started."
metadata:
  node_type: memory
  type: project
  originSessionId: 64bc16bb-5737-4e30-b55a-13774d41ceb3
  modified: 2026-09-27T10:47:15.795Z
---

**For:** `docs/shelf/lod_staged_retrieval.md` — retrieval-composition idea only (no schema change:
`memory_fragments.abstraction_level` already exists and is populated, per `docs/memory_levels_plan.md`).
Instead of one flat cosine top-k mixed across tiers, score the L0 (raw, 3,732 rows in the lab snapshot),
L1 (gist, 1,303) and L2+ (theme/chapter, 179) pools independently and fill a fixed slot cascade
(~20% L2 / ~30% L1 / rest L0, coarsest-first with shortfall overflow — same spare_slots idiom as
`core/memory/store.py`'s own `TIER_SLOTS` loop).

**Proven (F-0545, verified):** offline lab (`scripts/lod_retrieval_lab.py`, fully isolated via
`lab_env.isolate()`) on 120 replayed frontier questions, blind-judged by the real two-family
`judge_panel.rule_detail` panel — LOD wins 98 of 113 judged pairs (86.7%), a 73.5 win-rate-point margin.
Report: `docs/lab/lod_retrieval_lab_2026-08-29.md`; data: `data/lod_retrieval_lab_shadow.jsonl`.

**Honest caveats:** replayed frontier.json queries, not live `associative_recall` traffic; the LOD arm
replaced the tier partition entirely, so the tier-vs-abstraction-level interaction (§2: full replacement
(a) vs LOD-within-tier (b), which preserves archive-always-present + recency guarantees) is untested and
is an open design question for §5 Step 3.

**Next (§5 build order, none executed):** Step 1 port cascade logic into `store.py` unwired; Step 2 shadow
observe-only hook inside `retrieve()` behind `LOD_RETRIEVAL_LIVE = False` logging to
`data/lod_retrieval_shadow_live.jsonl`; Step 3 decide (a) vs (b) once ≥100 live judged pairs accrue;
Step 4 flip only after live margin ≥10pt confirmed + design chosen + exact rollback path. Kill: if the
live-shadow re-test shows no real margin, archive the wiring effort (F-0545 stays valid).

Origin: `docs/shelf/antigravity_ecosystem_proposals.md` A-1 item 1, D-0054 promotion rule; plan doc
written by J-0413. ROADMAP cluster 10 (External proposals inbox).
