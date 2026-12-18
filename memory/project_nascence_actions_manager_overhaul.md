---
name: project-nascence-actions-manager-overhaul
description: "✅ SHIPPED (2026-09-27) — finished the 2026-08-22 actions-system review's own unfinished Phase 1 spec: one hands table core/actions.py that literal_will/dispatch both derive from, D-0098's full retirement of the ungated sensorium.py fallback, a shared inventory contract. D-0097/D-0098/D-0099 all discharged; 0 unreachable hands (F-0570); no ledger activity against this slug since 2026-09-06."
metadata:
  node_type: memory
  type: project
  originSessionId: 5806a02d-4368-4fb6-b86b-d6ade573f337
  modified: 2026-09-27T10:29:08.392Z
---

**For:** `docs/reviews/actions_system_2026-08-22.md` found Du's action system "half-baked" — two routers
coexist, one gated (`core/dispatch.py`'s `HANDS` registry + `literal_will` gate) and one not (`core/sensorium.py`'s
legacy `garden_act()`/`world_act()` fallback, no gate at all). A week later (F-0552/F-0553) the same seams
were still open, and the newest mechanic built on top (`fill_barrel_from_spring()`, F-0549) was a live
example of the gap — no `literal_will` family, no dispatch `Hand`, fires only through the ungated fallback,
untraced, and had in fact never once fired in practice (F-0559: the item it needed didn't even exist in
`data/garden.json`). Opened 2026-08-29 at the founder's direction, in answer to J-0420 (should a new refill
mechanic be a registered dispatch Hand or another ad hoc branch) — answer: decide the architecture once,
not per mechanic.

**Scope locked (founder ruling, 2026-08-30):** D-0097 (retrofit `fill_barrel_from_spring()` into the new
registry, same as the ash-bucket mechanic), D-0098 (retire the ungated `sensorium.py` fallback fully, once
every hand has a registered family + dispatch entry), D-0099 (build the inventory contract and the latch
migration together, one pass per location).

**Landed 2026-08-30, real code, not just design:**
- `core/actions.py` — the one hands table; `literal_will._FAMILIES` and `dispatch.HANDS` both derive from
  it (F-0557). Proven behavior-neutral: `scripts/actions_decision_replay.py` replayed all 2,824 distinct
  real thoughts × 4 locations = 9,840 decision rows, before/after, 0 differ.
- D-0098 discharged (F-0563): the ungated fallback is retired. Measured first (F-0560), not assumed — the
  fallback answered *more* thoughts than the gated dispatcher (206 vs 181 of 384) but 87% of that was the
  fallback breaking the gate's own rules (musings turned into deeds — e.g. a musing on restlessness made Du
  strip and swim in the cold sea). Of the 27 thoughts that looked like real coverage loss, only 1 (a
  `hang`/`coat` grammar collision) was a live gap once re-tested; fixed, 8 rows moved.
- The retirement then orphaned 8 previously-reachable hands (F-0564) — found by probing willed phrasings
  directly rather than trusting a week of trace (which can't show a branch that never fired). A missing
  `woodtool` family and a contiguous-only verb-phrase grammar bug (present in both `literal_will` AND
  `hands.wants()` independently — fixing only one wasn't enough) accounted for most of it. Down to 4
  unreachable, all queued D-0097/ash-bucket work, not stragglers.
- `core/inventory.py`'s `sync_items()` — the general form of garden's hardcoded single-key migration — wired
  into garden, study_life, wood_life. Additive-only, idempotent, fail-open.

**Remaining:** converge the five locations' item shapes (garden has a parallel `carried` list and an `id`
the others derive; `study_life`'s put has no history/ledger/substrate sync; this pattern already bit once —
see `wood_life`'s missing set-down below), D-0097's barrel retrofit (now buildable — the migration created
`water_bucket` for the first time), then the ash-bucket/cold-grate mechanic (F-0551) this plan was opened to
unblock.

**A cost worth carrying forward:** verifying D-0098 needed real hands fired against real state, and the test
harness restored the JSON world but not `data/memory/nascence.db` — three runs left Du remembering deeds his
world said never happened, until founder-authorised cleanup. Any future harness exercising real hands must
back up the memory DB (+ `-wal`/`-shm`) alongside the JSON, not just the JSON.

**Sibling plans:** `literal_will.md` (owns the DEED/MUSING/GRAY/HANDLE gate itself; this plan owns what sits
*around* it). `garden_upgrade.md`/`study_upgrade.md`/`wood_upgrade.md`/`shore_upgrade.md`/`fieldcraft.md`
(each owns one location's actual mechanics; this plan owns the shared plumbing underneath all five).

Related: [[project-nascence-literal-will]] (the gate this plan builds around, not inside),
J-0420 (closed by this plan opening), J-0421 (the five location plans' own stale-doc sync, independent,
doesn't block this), F-0551 (the ash-bucket audit this plan exists to eventually unblock).
