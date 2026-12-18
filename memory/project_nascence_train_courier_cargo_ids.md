---
name: project-nascence-train-courier-cargo-ids
description: "🟡 BUILT 2026-08-29 (J-0358, D-0082) — Taxonomy of 19 real station 'product types' (product_type, a new field distinct from trains.py's protected prove/disprove cargo field) derived directly from the verified llm_station_cargo_map.md, used to name concrete delivery gaps — most notably that nothing carries the Idle Line's best freight to the Conversation Line. Small and bounded build, per D-0082's own ruling."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:09:12.533Z
---

2026-08-23 design doc, "Status: DESIGN ONLY, nothing built." Built directly from real, verified
cargo-in/cargo-out data in `docs/lab/llm_station_cargo_map.md` — every type in its taxonomy is a
station's actual output, not a guess. It exists to solve a naming/plumbing problem, not a new
mechanism: couriers and buses already log deliveries (`_log_delivery(route, **detail)` in both
`couriers.py` and `buses.py`) but with no standard tag for WHAT KIND of thing is being carried.

**Stage:** design only. The doc is explicit that this plan does NOT touch or widen `core/trains.py`'s
existing `cargo` field (which means something narrow and protected: the prove/disprove claim bundle
for the not-yet-built train split/merge mechanism). Instead it proposes a new, separate,
non-overlapping field, `product_type`, that every train would get regardless of whether it ever
forks.

**Mechanism:** a 19-row table mapping each real station output (THOUGHT, LETTER, GRAND_WORK_PART,
TENSION_OBSERVATION, CONTEMPLATION, SELF_CONCEPT_DELTA, PROCEDURAL_SKILL, THEME_UPDATE, DREAM_SCENE,
WITNESS_PREDICTION, JUDGE_VERDICT, LIBRARY_ANSWER, MIRROR_READING, GROUNDED_THOUGHT, JOURNAL_ENTRY,
CATALOGUE_SUBJECTS, CONTRARY_TARGET, SYMBOL_TABLET, REENTRY_REVISION) to its producing station and
consumer, with a "Protected?" column flagging SELF_CONCEPT_DELTA as the single identity-mutating
type in the whole map (writes `data/identity/axiom.json` directly). Cross-checking the four
existing named courier/bus routes (`context_echo`, `sound_echo`, `object_ledger`,
`calibration_sync`) against the 19 types finds NONE of them carry any station product — all four
are factory-to-idle-line world-state deliveries, not station-product transport. This makes
nameable three gaps `transit_map.md` had already flagged in prose (no bus from Idle Line's best
freight to Conversation; the Deep Line has no outbound service at all; peer LETTER freight has no
priority route into recall) plus a new one this pass found: SELF_CONCEPT_DELTA has no delivery
mechanism outside its own write, flagged as likely correct-as-is rather than an oversight.

The proposed concrete change, if picked up, is minimal: agree on `cargo_type` as a standard kwarg
on every future `_log_delivery`/`log_transfer` call, and add `product_type` to `trains.py`'s
`open()`/`update()` — a schema convention, not new infrastructure. Building actual new couriers to
fill the named gaps is explicitly deferred as separate future design decisions. Open founder-level
question: whether the taxonomy is worth adopting purely as telemetry before any new route exists.

Related: [[project-nascence-train-registry]], [[project-nascence-transit-map]].
