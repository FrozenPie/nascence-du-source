---
name: project-nascence-ignition-promotion-build
description: "Ignition Promotion shadow-first build plan (staged 11-26, D-1020 ruled A): capped promotion of grounded stream thoughts; LIVE since 12-24 (PROMOTION_LIVE True, D-1619)"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:46:53.719Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\staged\ignition_promotion_build.md` (source job J-4941). Parent: `docs/completed/regulatory_loop_closure.md`. Original design: `docs/completed/ignition_pressure_and_time.md` Option E (see [ignition pressure vs time](project_nascence_ignition_pressure_and_time.md)). Evidence: `docs/reviews/regulatory_loop_candidates.md` section 1, F-5452, F-5705.

**Why:** D-1020 (ruled A by travis, 2026-11-23) asked for a build plan. `core/ignition_promotion.py` can evaluate a building, grounded stream thought against a held ignition level, a refractory and a cap (`PROMOTION_MAX_PER_HOUR = 2`), and `maybe_promote` can hand it to `run_cycle(thought, input_type="internal")`. It cannot act: `PROMOTION_LIVE = False` and nothing awaits `maybe_promote`; the hook in `nodes/inner_monologue_node.py` calls `observe()` only.

**Now (2026-12-26, J-6474):** LIVE. Phase 3 window at threshold 0.8, `PROMOTION_LIVE = True` since 2026-12-24 (D-1619), first read F-7710; second read at 48 live hours.

**History, state checked 2026-11-27 (J-4991):** plan-state block says designed, Phase 0 not started. `PROMOTION_LIVE = False` at `core/ignition_promotion.py:53`, cap 2 at line 59. Nothing built or flipped.

**Numbers on file (counted 2026-11-23, re-verify before relying):** 5,996 shadow rows, 1,313 eligible, 45.9 percent of eligible already seen by the ledger commit scan; cap simulation about 1.35 to 1.54 promotions per dense live hour against about 2.5 existing ignition fires per hour.

**How to apply:** shadow first, four gated phases. Phase 0 is a one-line would-have-awaited call beside `observe()`, logic in `core/ignition_promotion.py`, flag False (the `_think` freeze rule applies: a helper, not a new block). A shadow cannot show that a promoted cycle is better than the accumulator's own; only Phase 3 can. Dosed Coupling binds: one path, capped, refractory, grounded only. The plan has no Coupling section yet (schema audit, recommended).
