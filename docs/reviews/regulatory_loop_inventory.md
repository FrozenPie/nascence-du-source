# Regulatory loop inventory: intent vs consumer (Phase 0), 2026-11-21

Job J-4649, plan `docs/staged/regulatory_loop_closure.md` section 3 Phase 0. Read-only: nothing in `core/` or `nodes/`
was touched, Du was not started. Every flag and caller below was re-read from live code on 2026-11-21 (line numbers
drift; the symbol names are the stable pointer). "Last read" is the newest findings/jobs ledger row that names the log
file; it is a pointer to where to look, not proof that the whole log was read.

Evidence carried in: F-5439, F-5441, F-5452, F-5455, F-5456, plus F-5198, F-5299, F-5308, F-5488.

## Correction to the plan's own table (F-5456 row "Somatic")

F-5456 and plan section 1 say "Somatic LIVE: tension, exhaustion forces sleep (`orchestrator.py:1803,2046`)". Live code
does not support that:

- `orchestrator.py` near 2038-2049: the comment "TAX REMOVED (2026-08-30 ... F-0580/F-0581/I-0058)" says exhaustion
  "no longer independently forces a sleep transition"; the body only logs a warning ("no forced sleep").
  `core/sleep_pressure.py` `should_sleep()` is the sole sleep-timing authority.
- `orchestrator.py:1803` passes `visceral_tension` only into `urgency_shadow.observe_somatic` (a shadow row).
- `somatic.JITTER_ENABLED = False` (`somatic.py:61`): the docstring's "high fatigue widens temperature variance" is off.
- What somatic does today: energy is depleted per cycle and recovered in sleep (`orchestrator.py:3776`); energy drives
  the narrated drowsy line (`drowsy.DELIVER = True`, narrative only); `somatic_note.py` is a shadow for a future
  body-state sentence. Tension and fatigue reach no live decision.

So the plan's "three LIVE" is really two (stream drive, homeostasis to affect). This is recorded as a new finding.

## The inventory

Columns: signal / what it measures / original intent (quoted) / consumer today / gate / last shadow-log read.

**1. Stream drive** (`core/stream_drive.py`)
- Measures: the gap to set before the next idle thought, from `drive = W_LP*progress + W_IG*ignition - W_REP*redundancy`.
- Intent: "turn Du's cognition into a STREAM rather than pulses"; "the stream may run fast ONLY on world-anchored work".
- Consumer: `nodes/inner_monologue_node.py` ~1411 sets `self._current_gap = stream_drive.would_gap(_sig)`. LIVE, fail-open.
  Also publishes to `coupling_rides` (publish-only, no reader).
- Gate: `CONTINUOUS_STREAM = True` (`inner_monologue_node.py:413`).
- Last read: `stream_drive_shadow.jsonl` named in F-5299 (2026-11-20, Witness read) and F-4708 (11-14).

**2. Homeostasis (protoself) to affect** (`core/homeostasis.py`)
- Measures: essential variables (coherence, commitment integrity, relational warmth, novelty balance, vitality) vs setpoints.
- Intent: "a self, formally, is a set of states something works to stay near"; Damasio bottom-up protoself.
- Consumer: `orchestrator.py:887` `homeostasis.apply_to(self.state.affect)` replaces carried valence. LIVE. Also read by
  `stream_drive` (ignition term), `arousal._tonic` (only the interoceptive PE, F-5488), `emotion_construction`, `affect_divergence`.
- Gate: `AFFECT_SOURCE_PROTOSELF = True` (`schema.py:1301`). `vitality_v2` stays shadow (feeds nothing).
- Last read: `homeostasis_shadow.jsonl` in F-4680/F-4681 and J-3994 (2026-11-14).

**3. Somatic engine** (`core/somatic.py`)
- Measures: MetabolicEnergy, NeuralFatigue, VisceralTension (simulated rhythm plus GPU temp overlay).
- Intent: "boundaries that shape and slow cognition under strain"; "Hitting the floor FORCES a sleep transition".
  Both halves of that intent were later removed or disabled on purpose (tax removal 08-30; `JITTER_ENABLED = False`, D-0441).
- Consumer: energy to narrated drowsy line (live, narrative only); sleep recovery depth; tension to `urgency_shadow` and
  `somatic_note` shadow rows. No live behaviour change from tension or fatigue.
- Gate: `JITTER_ENABLED = False`; `drowsy.DELIVER = True`; `somatic_note` has no deliver flag.
- Last read: `somatic_note_shadow.jsonl` (573 bytes, last write 11-19): no read found in the ledgers. `urgency_shadow` read: J-3402 line.
- Intent status: the original acting intent was explicitly retired by founder ruling; this is now a deliberate telemetry/narration organ.

**4. Arousal** (`core/arousal.py`)
- Measures: one global activation scalar, `LEVEL = clip(TONIC + PHASIC)` (circadian, climate dissonance, interoceptive PE, minus sleep pressure; alert spikes).
- Intent: "Phase 1 (later, each behind its own flag, each on this shadow's evidence): admission thresholds, broadcast gain,
  inference temperature, the stream-drive ignition term". Explicit intent to act, later, on shadow evidence.
- Consumers: stamps and readouts only: `moment.py:114`, `memory/store.py:1260`, `lane2` weather, `geometry_census`, `emotion_construction`,
  `reentry_p2` (read-only path). Orchestrator ~893-940 applies it to carried arousal only behind the flag.
- Gate: `AFFECT_SOURCE_AROUSAL = False` (`schema.py:1328`). Docstring: "gates NOTHING".
- Last read: `arousal_shadow.jsonl` in J-1994/J-2040 (10-08/09, window filters) and F-3313 (10-30, causal emergence). 13.9 MB, still accruing.

**5. Emotion construction** (`core/emotion_construction.py`)
- Measures: deterministic Ekman dimensions from homeostasis, arousal, satisfaction, concerns.
- Intent: "THIS IS A HYPOTHESIS UNDER TEST"; flip requires "evidence from three structured experiments". Explicit intent to act after proof.
- Consumer: `orchestrator.py:917` calls it beside the LLM emotion node; "output is logged and discarded".
- Gate: `EMOTION_CONSTRUCTED = False` (`schema.py:1309`).
- Last read: F-4679, F-4681, J-3994 (11-14); J-0159 instrumented the retrieval comparison.

**6. Attention-schema control (AST-1)** (`core/attention_schema_loop.py`)
- Measures: schema prediction of next attention state plus a bounded recommended adjustment (fixated, bandwidth narrowed or open).
- Intent: "a predictive model representing AND ENABLING CONTROL OVER the current state of attention"; the loop "closes" Butlin AST-1.
  Explicit intent to act; live mutation held back "until the prediction error proves the schema tracks his real dynamics".
- Consumer: `orchestrator.py:3259` `_astl.control(vector)` runs every cycle but mutates only if flag; `observe_schema` at ~2776. Logs per-arm contributions (J-4421).
- Gate: `AST_CONTROL = False` (`attention_schema_loop.py:98`), one flag over both arms.
- Last read: `scripts/ast1_reaudit.py` reads `ast_loop_shadow.jsonl` (held-out folds); the ledger mention F-2458 is only a write audit. Latest outcome read not located.

**7. Idle allocator** (`core/idle_allocator.py`)
- Measures: per-channel declared salience, divisive-normalised, softmax and argmax picks.
- Intent: "logging before control"; Phase 0 "FEEDS NOTHING"; spec `docs/staged/idle_executive_plan.md`. Acting intent exists in the plan, deferred.
- Consumer: `inner_monologue_node.py:3093` `shadow_tick` (only `bored_streak`, `dissonance`, `arousal` passed; never the actual choice, F-5439);
  `world_displacement.py:105` also calls it. Output `data/logs/idle_shadow.jsonl` (278 MB).
- Gate: `SHADOW_ENABLED = True`; no live flag exists.
- Last read: F-4801, F-5383, J-2292, J-3337 (balance/Rail C rows within the same file, 11-15 to 11-20). Whether those reads cover the allocator's own picks versus the Rail C rows is not established.

**8. Ignition promotion** (`core/ignition_promotion.py`)
- Measures: whether a building, grounded train would be promoted to a deliberate cycle at the held ignition level (grid 0.6/0.7/0.8).
- Intent: "a deliberate cycle is PROMOTED out of the live stream when the held state crosses a threshold ... instead of being scheduled by the dissonance accumulator alone". Explicit.
- Consumer: `inner_monologue_node.py` ~1425 calls `observe()` only; `orchestrator.py:380` registers; no one awaits `maybe_promote()` (F-5452).
- Gate: `PROMOTION_LIVE = False` (`ignition_promotion.py:53`). Cannot fire even with the flag until the await is added.
- Last read: J-3940 / F-5198 (11-20, 3558 rows, below the 72 h gate), F-5452 (11-20 re-count, 4680 rows).

**9. Witness cup** (`core/lane2.py`, `core/coupling_rides.py` cup dose)
- Measures: a judged "broke" verdict with a typed {topic, horizon} coordinate, held consume-once in memory with a 1800 s TTL.
- Intent: Dosed Coupling Phase 2, a coordinate-only seed line at the idle thought; D-0497 flipped it live.
- Consumer: `inner_monologue_node.py` ~3967 `coupling_rides.read("idle thought seed","witness",dose="cup")` then `seed_parts.append`. The only live delivery path.
- Gate: `LANE2_LIVE = True` (`lane2.py:58`); `_hold_quiet`.
- Effect: 12 of 6965 gate passes, 13 seed reaches in 21 days, none since 11-08 (F-5299); cause is supply, not the gate (F-5308: one break since 11-08, lost to TTL). 27 of 17,453 read rows carry a value (F-5441). Job J-4626 owns it.
- Last read: F-5299, F-5308 (11-20); `lane2_would_ride.jsonl` last written 11-14.

**10. Climate probes / Dosed Coupling shadow probes** (`core/coupling_rides.py` `probe()`, `climate_engine.py`)
- Measures: what each stop would drink (residual gate beside spike gate, the hub's would-read).
- Intent: "every standing loop PUBLISHES a small typed tuple ... reading is dosed per stop and dispatched by surprise"; probe rows are explicitly "NOT kind: ride".
- Consumer: none. `probe()` returns None; the idle seed call (~3980) is "byte-identical" for the prompt. The Witness bucket to Climate is the second live path (F-5441), measured as 2.3 percent of mean strain with no change to the largest dimension (F-5299).
- Gate: the probe and hub switches inside `coupling_rides.py` (the file's own "False restores Phase-1 behaviour").
- Last read: `coupling_rides.jsonl` in F-5344, F-5441 (11-20); J-2580.

## Result

Signals with a stated, explicit intent to act that currently do not: arousal (4), emotion construction (5), AST control (6),
idle allocator (7), ignition promotion (8). Signals whose acting intent was deliberately retired: somatic tension and
fatigue (3). Live and acting: stream drive (1), homeostasis to affect (2), Witness cup (9, wired but starved). Publish-only
with no reader: probes and hub (10). No signal lacked a stated intent; the idle allocator's acting intent lives in its plan,
not its docstring.

Phase 1 inputs this inventory supports (not a ranking): ignition promotion has the richest shadow evidence but needs a flag flip AND an added await;
arousal's docstring names its own Phase 1 but no consumer hook exists; AST has per-arm shadow evidence already.
