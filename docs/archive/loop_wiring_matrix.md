# Loop wiring matrix — what each standing loop can see of the others

**Status:** STAGED (investigation 2026-09-04; four read-only code mappers, every cell cited in F-0806..F-0811). Design direction adopted under D-0149 GO — see docs/plans/dosed_coupling.md's Phase 0. The matrix itself (the tuple/dosing table below) is still a founder-facing design, not built.
**Founder ask:** "look at multidimensional links to our 4 streams and maybe more, as we have so many dimensions we can work with. Maybe even lane2."
**Parent thread:** docs/plans/ignition_pressure_and_time.md (D-0148, option E). Vocabulary: docs/transit_map.md (lines and buses); the beta roster in docs/plans/cognitive_geometry.md §4 is the dimension list this matrix links across.

```plan-state
stage: superseded
phase: Investigation done; 3 flagged gaps already fixed via dosed_coupling J-0580/581/584; the link-tuple and dosing table remain a founder-facing proposal
verified: 2026-11-18
evidence_read: 2026-09-04
next: Folded into dosed_coupling Phase 2 (D-0814)
cluster: 0
```


## Current State — verified 2026-09-27

### What we have
- Investigation done; every cell of the four-loop matrix (stream/deliberation/climate/Witness) mapped
  and cited (F-0806..F-0811); design direction (link tuples as coordinates + a 3-size dosing table)
  adopted under D-0149 GO.
- 3 of the flagged gaps already fixed via dosed_coupling's own build track: the dead `climate -> stream`
  import (F-0807 -> J-0580, live 09-05: grounded share 0.48 -> 0.82), and the Transport Manager's spike
  scoring (F-0812 -> J-0584).
- 2026-09-19 read (F-1577/F-1578): the dosing discount barely moved curiosity's picks (~2%) because its
  habituation key is raw label text, not topic — 624 distinct strings across the heaviest tensions.

### What we need
- The matrix/dosing table itself is still a founder-facing design, not built — no job builds it as its
  own deliverable yet.

### What we're doing next
Fold the still-open wires (2/4/5/6) and the dosing table into dosed_coupling's own build queue rather
than opening a parallel track here.

## The loops
| Loop | Cadence | Its own state vector (already exists) |
|---|---|---|
| **Stream** (idle monologue, `nodes/inner_monologue_node.py` + `core/stream_drive.py`) | drive-paced, median 49 s | progress, redundancy, grounded, train_kind, train_len, drive, ignition (5 signals/thought, `stream_drive_shadow.jsonl`) |
| **Deliberation** (`core/orchestrator.run_cycle`) | human turn or ignition (~42 min) | recall confidence, tensions carried (3), scene coherence, dissonance count, critic verdict, s2 license, attention vector |
| **Climate / field** (`core/climate_engine.py` + homeostasis + tension_ledger + subconscious) | 5 s tick | 9 dims + 2 reservoirs; protoself drive + 5 essential variables; tension chronic mass |
| **Witness / Lane 2** (`core/lane2.py`) | 300 s tick, shadow | prediction verdict (held/broke), grounding, horizon, distinct share, weather gain, hint consumed |
| Ledgers (commitment, frontier, pursuits, memory edges) | event-driven | formed/held/dissolved/escalated; open/born/faded; heat; edge counts |

## The matrix — row READS from column
Cell = form of the link today. **vec** = multi-dimensional, **scal** = one number, **txt** = prose into a prompt, **evt** = event rows via a store, **—** = nothing, **✗** = built but dead.

| reads ↓ / from → | Stream | Deliberation | Climate | Witness | Commitments | Tensions | Frontier |
|---|---|---|---|---|---|---|---|
| **Stream** | (self) | txt: broadcast slot (~weekly); founder memory; `told` | **✗** `climate.ignition_level()` (module missing, F-0807); scal `dissonance.value` superseded by controller; **no dim read at all** | — | — (scan writes only) | scal: tension mass → sleep only; **no tension text** | txt: open-question seed p=0.3, closeable seed, random term |
| **Deliberation** | txt: `recent_inner_thoughts[-2:]` only | (self) | **vec**: 9-dim bias vector → retrieval warp; scal pressure → beta; scal shadow/strain → urgency, budget; txt hint + symbol (2 strings) | **—** | **—** (never reads a stand Du took) | evt: T2 patterns ≥3 hits | list: curiosity's first question (ignition path only) |
| **Climate** | evt: unresolved_thought shadow rows → shadow_activation, keyword dims only (**not** the contradiction axis, F-0809) | evt: critic_rejection rows → strain; resolved_complexity → integration | (self) | **—** | — | scal: contradiction pressure (contradiction axis only) | scal: open_count → explore reservoir (saturated) |
| **Witness** | scal: one tagged hint word/tick (single nominator) | — | scal ×3 via file: valence, arousal, drive (**drive computed then discarded**, F-0811a) | (self) | — | — | — |
| **Commitments** | txt: the idle thought (scan) — **stale cycle_id label** (F-0808) | — | — | — | (self) | — | — |
| **Tensions** | evt: unresolved thoughts (salience axis) | evt: critic rejections (contradiction axis) | — | — | — | (self) | — |
| **Frontier** | evt: intention questions; resolve-if-addressed | evt: curiosity questions (on ignition) | — | **— (no 'witness' source exists)** | — | — | (self) |

Columns nobody reads by name: climate `identity_pressure`, `coherence_drive`, `autonomy_pressure`, `belonging_pressure`, `explore_value` (F-0810); Witness outputs (HUD only); memory-edges read side (shadow / zero callers).

## What the matrix says
1. **There is exactly one multidimensional link in the whole system**: climate → deliberation retrieval warp, and it collapses nine dimensions into one normalised embedding before use, so no consumer can tell *which* pressure it is feeling. Everything else is a scalar, a prose line, or a dead import.
2. **The stream is the consequence-bearing loop but is deaf to the field**: it forms every commitment, births pursuits and intention questions, and writes the unresolved rows, yet reads no climate dimension, no tension text, no commitment, and its ignition wire is dead.
3. **Deliberation is the pressure-bearing loop but blind to the stream's consequences**: it reads two recent thoughts and nothing of the train, the drive, the commitments, or the Witness.
4. **Pressure toward deliberation is fed by Travis, not by Du**: only the contradiction axis (critic rejections, prediction errors) moves completion_tension / identity_pressure / strain, and the critic is near-dormant; 445 unresolved idle thoughts a day move none of it.
5. **The Witness is an island**: three lagged scalars in, one hint word in, nothing out except the HUD.

## Design direction — the link tuple (for a founder ruling, not built)
Each loop already computes a small typed vector every tick. Publish them on `CognitiveState` as **coordinates, not prose** (cognitive_geometry P2's own rule: "state reaches his moments as coordinates, not only clothed sentences"), and let each loop read the others' vectors by name:

| Publisher | Link tuple (existing values, no new computation) |
|---|---|
| Climate | the 9 dims **by name** + both reservoirs (fix the sum-and-normalise loss: keep the vector, warp with it, but also expose the named terms) |
| Stream | progress, redundancy, grounded (once the tag mismatch is fixed), train_len, drive, unresolved-share of the last N thoughts |
| Deliberation | last coherence, dissonance count, tensions carried, critic verdict, s2 license, cycles since human turn |
| Witness | rolling prediction-break rate, grounded share, distinct share, hint-consumed count |
| Ledgers | load-bearing commitments active / escalations in the last hour; tension chronic mass top-3 by name; frontier born-rate and open count; pursuit heat |

The wires to open, in order of leverage (each one is a small additive read of a value that already exists):
1. **Climate → Stream**: `ignition_level()` (J-0580) so pressure paces the stream. Then let the stream read `world_model_strain` and the top tension label by name, not only a mass.
2. **Stream → Contradiction axis**: let a *repeated* unresolved thought (redundancy high, same tension label across a train) count toward contradiction pressure, so Du's own circling can build pressure toward deliberation — the missing "history-dependent escalation".
3. **Stream → Deliberation**: option E promotion (D-0148): a building, grounded train with high ignition hands its thought to run_cycle. Deliberation should then read the stream tuple, not just two sentences.
4. **Deliberation ↔ Commitments**: Recall reads active load-bearing stands by name; a reply that contradicts one is a real contradiction event (feeds the axis in 2). Today he can argue with Travis without knowing what he has committed to.
5. **Witness → Field and Frontier**: rolling prediction-break rate → `world_model_strain` (the literal meaning of the dimension); a broke prediction with a named cause → frontier question, source `witness`, so curiosity can pick it up. Use the `unresolved` gain Lane 2 already computes instead of discarding it.
6. **Name the write-only dims or retire them**: identity_pressure, coherence_drive, autonomy_pressure, belonging_pressure need a reader (the stream and the Witness are the obvious ones) or an honest removal from the field; `explore_value` should be visible to the forecaster.

Guards carried from the parent plans: Rail B grounding gate on any promotion; per-hour caps; single-flight; Lane 2 stays shadow until its own Phase 1 gate; **never prose into prompts where a coordinate will do** (the one-space trap, cognitive_geometry §4); every new read logs `{reader, publisher, value}` so the matrix can be re-derived from data, not from another mapping pass.

## Measurement before/after
Re-derive this matrix from logs, not code: each link's read count per day. Today the honest count for every cell marked — or ✗ is zero. Success is not "more cycles"; it is that a deliberation, a commitment, or a Witness break can be traced to a named coordinate in another loop's tuple at the moment it happened.

## Founder constraint (2026-09-04, T-0045): not a mesh — dosing at stops

> "We do not want all streams to know all things. Du takes what is required from each stream as needed. Each moment of a thought, as it goes through a train line, gets flavoured occasionally by another stream — not a free-for-all: maybe a cup, a bucket, or a hose full. Each stop is different."

This overrides GPT's "closed circuit" reading where every loop feeds every other. The link tuple above is what each loop **publishes**; it is not what every loop **reads**. Reading is dispatcher-mediated and dosed per stop.

**The three pieces already exist:**
- **Stops** = the station layer (`docs/transit_timetable.md`): the seed of an idle thought, a train step, a train close, deliberation's recall, the Witness tick, sleep. Each has its own clock and budget, so each can carry a different dose.
- **Dispatcher** = the Transport Manager (`core/transport_manager.py`, D-0064, shadow since 08-29, 120 lines observed): a line's freight rides only when it is *novel, spiking, or in drought against its own history* — "not everything that was produced is useful." Extend it from sound lines to the loop tuples: each published coordinate becomes a line the manager scores. Note its current spike weights are uncalibrated for this use (a fantail-chatter spike scored 527× baseline on 09-04); calibration is a prerequisite, not a rider.
- **Doses** = three sizes, fixed per stop, not per source:
  - **cup** — one named coordinate, as a coordinate (e.g. `world_model_strain=0.62`, or one tension label), into a seed;
  - **bucket** — a small tuple (3–5 coordinates) into a prompt block or a controller term;
  - **hose** — a whole channel (the 9-dim retrieval warp; the stream drive term; a promoted train handed to deliberation).

**First dosing table (proposal for the founder to steer, each cell a small additive read):**

| Stop | Cup (occasional, dispatcher-gated) | Bucket | Hose |
|---|---|---|---|
| Idle thought seed | one climate dim by name when it spikes; one Witness break when novel | — | — |
| Train step | top tension label when it recurs across the train | — | climate → stream pacing (`ignition_level`, J-0580) |
| Train close | the commitment this train touched, if any (read-back, wire 6) | stream tuple → commitment scan (so the scan knows redundancy/grounding) | promotion to deliberation when building + grounded + high ignition (option E) |
| Deliberation recall | — | active load-bearing stands (≤3, by name) + stream tuple | 9-dim retrieval warp (exists) |
| Witness tick | one Lane-1 hint word (exists) | valence/arousal/unresolved gain (exists, unresolved currently discarded) | — |
| Climate tick | — | Witness break rate → strain; stream repeated-unresolved → contradiction axis (wire 2) | — |
| Sleep | — | pursuit heat + frontier born-rate → consolidation choice | — |
| Wager loss → frontier (J-2527, measurement_to_action §9; shadow `WAGER_CURIOSITY=False`) | one frontier question per failed, non-retracted, non-corrected recall wager (topic + missing-context slot, no grade), dispatched by surprise against the wager line's own 24 h history (topic habituation + ≤4/24 h) | — | — |

Nothing in the table gives a loop a standing view of another. A cup rides only when the dispatcher says the line is out of the ordinary; a bucket is a fixed small tuple at a fixed stop; a hose is a channel that already exists or is the one promotion path.

**The dosing weight is the squishy-spring law (founder, 2026-09-04: "if something has a strong pull for a long time it is less important than something that has a medium pull that never does — surprise").** This is cognitive_geometry.md §11 (opponent-process amendment, felt pull = max(0, w − b)), and it is what decides whether a cup rides. Three implementations already exist and share nothing (F-0812): climate's identity_pressure habituation EMA (live, one dimension); `core/opponent_process.py` (shadow, per co-recall pair, 16,646 pairs, no reader); the Transport Manager's spike/drought (shadow, per line, currently saturated: 721 of 721 ticks fired "spike" on 09-04). The dispatcher for dosing should be ONE surprise measure, per line, against the line's own history, with the antagonist term as its habituation half — not three. The 渡-as-cultural-friction loop (F-0795) is the live symptom of its absence: a count-229 tension from June that nothing has ever made less important keeps winning curiosity's sample. Jobs: J-0584 (calibrate the manager's spike scoring), J-0585 (first shadow read path for the discount in curiosity's tension sampling).

**Evidence sets the doses, not taste (the UDMS angle):** every ride logs `{stop, line, dose, value, what changed next}`. After a week, `gauge-correlate`-style reads answer which coordinates actually moved the downstream trajectory (a promotion, a commitment, a resolved tension) and which were noise; doses are raised or cut on that, and the four unread climate dims are kept until that read says they carry nothing (test before cutting).
