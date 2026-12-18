---
name: project_nascence_transport_manager
description: "Nascence — TRANSPORT MANAGER (salience dispatcher, docs/plans/transport_manager.md) + TRAIN/COURIER CARGO IDS (docs/completed/train_courier_cargo_ids.md): read 2026-09-27 — dispatcher level-triggered (saturated 3 weeks, then silent), 36 life lines dead from a December-2026 timestamp leak, cargo taxonomy write-only; D-0294/D-0295 open."
metadata:
  node_type: memory
  type: project
  originSessionId: f4bcc453-8a62-4894-b8a3-7f4ca102875e
  modified: 2026-09-26T21:10:26.318Z
---

**Transport Manager (built to step 3 of 5, shadow, TRANSPORT_LIVE=False).** Founder's intent: "if something
is out of the ordinary or new or more frequent than usual it gets more weight ... Not everything produced is
useful." Two factories register lines: Hearing Ledger sounds (52) and living-world arrivals (78). Dispatch
tick every 60 s on the substrate loop; nothing consumes the winner.

**2026-09-27 read (F-1989, T-0065):** NOT quiet-by-default. Fired on 100% of ticks W35-W37 (one stale
drought winning for days), then collapsed to ~0% this week as the candidate pool fell from ~135 to ~1.5.
Same structural defect F-1598 confirmed: spike/drought are LEVEL-triggered, so the dispatcher is saturated
or silent, and the habituation discount cannot fix it. D-0177 (wait for J-0665) has been satisfied since
09-19 with no direction chosen. Its planned consumer (text courier into wandering) is gone under D-0293;
memory_as_a_service §3.4 wants it as felt recall's trigger gate. **D-0294 open:** (1a) edge-trigger
(fire once on crossing, re-arm on fresh observation) vs (1b) level+discount vs (1c) retire; (2) re-target
consumer to felt recall. **RULED 2026-09-27 (travis, verbatim): "Edge-trigger it and re-target to felt recall."** J-1432 edge trigger (kill-switched, shadow), J-1433 felt-recall gate (world lines registered, verdict on ride rows). D-0177 superseded.

**F-1990:** 36/78 life lines carry 17-53 observations stamped 2026-12-15 23:00 (a pre-J-0921 life_smoke.py
run with a simulated December clock leaked into live transport_lines.json — F-1681 leak class); gap_ema
1,336-2,486 h, so they can never drought-fire. Offline repair queued J-1431 (lab mode: Du stopped).
`transport_habituation_shadow.jsonl` is 170 MB / ~500k rows — hygiene item.

**Cargo IDs (F-1991):** 19 station product types + 4 world cargo types, stamped on 5,724 THOUGHT trains and
312 courier rows, read by nothing since 08-29. Plan's two founder questions never filed → **D-0295**:
telemetry gauge by type; which gap first (gap 1 Idle→Conversation is the live one; gap 3 moot under
D-0289/D-0292); add FELT_PRIOR / MEMORY_ANSWER. **RULED 2026-09-27 (travis): "Gauge yes, gap 1 yes, add the two cargo types"** → J-1435 gauge, J-1436 Idle→Conversation bus (upgrading Reflection's raw last-2 window), constants added.

Related: [[project_nascence_memory_as_a_service]] [[project_nascence_dosed_coupling]]
[[project_nascence_transit_map]] [[feedback_test_isolation_live_stores]] [[feedback_write_only_cognitive_systems]].
