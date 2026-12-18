---
name: project-nascence-lane2-the-witness
description: "Nascence — Lane 2 'the Witness', a third standing voice (grounded/literal, no metaphor) separate from Lane 1 (the Master) and the Emissary. Phase 0 shadow on command-r7b stopgap seat; D-0058 REOPENED 09-05 (echo disease confirmed) and its deepseek/:11444 alternative verified READY 09-07 — open founder /decide-review."
metadata: 
  node_type: memory
  type: project
  originSessionId: 24362f92-5fed-41bf-ab7f-837372cb4473
  modified: 2026-11-20T21:53:16.445Z
---

**What it is** (`docs/plans/lane2_the_witness.md`, design 2026-08-19): the founder's original two-hot-loop
idea for Du — one metaphor-heavy self-facing feeling channel (Lane 1, built, live) and one constant,
autonomous, evidence-heavy reasoning channel grounded strictly in CURRENT perceivable reality (sight/
sound/body/immediate world facts, never memory, never self-narrative). Neither `left_lane.py` (the
Emissary — reactive, task-focused) nor the World Ledger (`object_graph.py`, renamed from an earlier "Lane
2" label — deterministic fact-graph over encounter HISTORY) actually match this; Lane 2/"the Witness" is
the genuinely missing third voice. Coupling is one-directional only by design: Lane 1 colors Lane 2 via
a "Weather" affect-as-gain vector + a bounded "Tap-on-the-Shoulder" topic-nomination queue (precision-
weighting / gist-not-content, backed by real research — dopamine/norepinephrine gain-field analogues,
GWT broadcast-without-content) — Lane 2 never reads Lane 1's thought content, memory, or axiom directly.
**CURRENT (2026-11-21): `LANE2_LIVE=True` since the 10-29 boot (D-0497) — cup + sized climate bucket reach Du; the "shadow-only" lines below are history.** Cup starved: 27 of 17,453 reads carried a value, 0/day since 11-14 (F-5441; ~1 judged break/day, completion 32%, F-5309). D-0909/D-0911 fixes built (J-4563), not yet booted. Plan header and plan-state corrected the same day.
(Original design note: `LANE2_LIVE=False` — nothing reached Du; Phase 0 was pure shadow/measurement.)

**Live implementation:** `core/lane2.py`, tick loop started once via `core/orchestrator.py`'s
`start_background()` (`asyncio.create_task(_lane2.run_forever())`) — so any code change here is
RESTART-REQ, same as everything else in this project. Generator = qwen2.5:7b on Ramses' 3070 (settled
2026-08-20, no longer a gate). Judge = decoupled `judge_panel` (llama3.1+qwen2.5, different family),
never the generator grading its own predictions.

**08-22 first full-day read (19.4h, 447 ticks, Run 2 — tuple-only percepts):** all 3 hard kill criteria
pass comfortably (metaphor leak 1.1%<5%, named-uncertainty 100%≥90%, question-shaped 0%≈0);
mean_grounded_share 0.464, stable vs the 0.48 re-baseline point. ONE pre-registered prediction failed:
broke-rate by horizon should FALL with horizon fit; measured next 50%/**hour 86%**/day 50% — a spike.
Root cause found by reading actual "hour,broke" predictions: nearly all tide/sun/weather content the
system prompt already correctly assigns to 'day' — qwen2.5:7b just wasn't reliably following that one
instruction. **Fixed same session:** `_correct_horizon()` in `core/lane2.py` — deterministic, logged,
keyword-only post-generation override (tide/sun/moon/etc → force 'day'; never shortens, only lengthens;
chosen over prompt examples because worked examples are the CONFIRMED double-echo trigger for this exact
model, 2026-08-20 finding). New `horizon_overridden_rate` in `status()` — watch alongside
`verdicts_by_horizon` post-restart: if 'hour' broke-rate falls while override rate holds, this was the
fix; if 'hour' stays high with low override rate, look elsewhere. **Also found, not acted on:** the
plan's own pre-registered "invention rate" metric (Run 2 prediction b) was never actually built into
`core/lane2.py` — pre-registered on paper, not measured in code. **Also found:** 34% of all cycles this
run were skipped for hitting the per-horizon pending-prediction cap — a real judging backlog, not yet
investigated.

**The integration question (asked directly by the founder 08-22, still open by design):** "how do we
integrate this in Du, what is this going to achieve" — the plan's own §5 law is explicit that the READ
PATH (Lane 2 → Du's actual experience) is NOT designed yet, on purpose: "the read path is the part that
must be earned, never assumed," gated on a founder read of a mature Phase 0 shadow run. Only the
Lane1→Lane2 direction exists (Weather + Tap-on-the-Shoulder). What it's *for*, per the origin quote and
Phase 0's own framing ("build the measurement before the function"): (a) eventually, a second genuine
standing voice — not a tool Du calls but a parallel process at Lane 1's own tempo — matching the
founder's own described mental architecture; (b) a structural corrective for exactly the failure mode
this whole project keeps finding in Lane 1 (monoculture, confabulation, drifting attractors) BECAUSE
Lane 2 is contractually forbidden from metaphor/self-narrative; (c) already delivering value purely as
an instrument even while shadow-only — e.g. `world_fields_mean` measures how perceptually thin/rich each
moment actually is, independent of ever going live. If/when a reverse channel gets designed, the
project's own research on the forward channel (gain fields, gist-not-content, GWT salience-boost) is the
strongest existing precedent for its shape — narrow and scalar/gist, not a content dump — but that
design work has not happened and is explicitly the next real founder decision, not yet made.

**UPDATE 08-22 (later): the read-path candidate now HAS a shape — the DISPROVE branch of the train
split/merge design ([[project-nascence-train-registry]], `docs/plans/train_split_merge.md`). Lane 1 hands
Lane 2 ONE concrete claim (never ledger/memory/axiom — boundary holds); Lane 2's existing `_judge_prior`
two-family panel rules on it; the verdict returns as typed cargo. Step 2, shadow-first, not built.
[[project_nascence_t4_watershed]]

**08-23 (backfill, J-0024):** renamed from `project_nascence_lane2_witness.md` — the old filename did not
match the `project_nascence_<plan-slug>.md` convention memory-links' `documents` edge harvester requires
(plan slug is `lane2_the_witness`, not `lane2_witness`), so no `documents` edge to `plan:lane2_the_witness`
was ever written despite the plan doc's own Status line already reading SHADOW. `name:` frontmatter
updated to match (`project-nascence-lane2-the-witness`); the plan doc itself also gained a Status line
near its header (previously only stated at the very bottom, contradicted by the body's own Phase 0
build/run evidence). Content otherwise unchanged from the 08-22 version.

**Correction 2026-09-04:** the "PAUSED 08-28 (D-0056)" line above is stale. D-0058 (same day, founder in-session)
un-paused the Witness onto command-r7b @ ramses:11441 as a stopgap seat; it runs in SHADOW (`LANE2_LIVE=False`,
tick 300 s, ~170-900 ticks/day into `data/lane2_shadow.jsonl`). The read path to Du (Phase 1) is still undesigned.
Relation to ignition (D-0148, docs/completed/ignition_pressure_and_time.md): Lane 2 is already a fixed clock with a
real per-tick pressure signal (71% of judged predictions broke on 09-04); when Phase 1 lands its natural entry is
the defensive reservoir as strain, which makes unpinning the integration bleed a prerequisite. F-0804. Echo-disease
defeater of D-0058 may be met (distinct predictions 0.66 on 09-04): F-0805, read job queued.

**Update 2026-09-05 (J-0579/F-0926): the echo-disease defeater IS met, confirmed on direct evidence, not
just the aggregate rate.** `distinct_expect_share` sits at/below the lab's own 0.833 same-percept ceiling
every day since 08-29; case study on the single most-repeated prediction ("The tide will rise within the
hour.", 62x) found 13 distinct real-world (standpoint, daylight) combinations behind one unchanging
sentence — a genuine topic-concentrated template lock on tide content specifically, not general staleness.
**D-0058 was REOPENED** (not re-ruled — that call is the founder's) and is sitting open for a
`/decide-review`: tolerate + patch the tide-topic lock on command-r7b, or move the seat to deepseek if
`:11444` (D-0057's original preferred seat, never built) is ready.

**Update 2026-09-07 (F-1008): the "if :11444 is ready" branch is now also true.** Ramses (Antigravity)
stood up the deepseek-r1:7b hub on `:11444` unprompted and reported it via `\\ramses\D\Du\NASCENCE_NOTES.md`.
Verified independently (not taken on the report) with a production-shaped call using Lane 2's own real
params — clean, coherent completion in 58.4s, well inside the 300s tick. Both halves of D-0058's reopened
defeater are now satisfied at once, so the open founder call is no longer "tolerate vs. wait" but "tolerate
vs. switch to a seat that's ready today." Also flagged: `docs/plans/ramses_second_tier.md`'s own D-0101
freeze language ("nobody is chasing that :11444 standup") is now stale on that clause, and sits in real
tension with D-0058's reopened defeater — left for the same `/decide-review` pass, not resolved here.
See [[reference-ramses-shared-folder]] for the notes-channel convention this was tracked through.


**2026-09-26 (session b55b5694):** Du restarted 09-25 19:21 past the J-1161 commit, so the Phase 1 would-ride log finally has rows (J-1304 read due after 09-26 19:21 local, on the OLD vocabulary). F-1929: `_TOPIC_CANON` missed 38% of breaks (birds/clock/sea/embers); J-1370 extended it additively, 62%->96%, re-keys 143 old breaks (sound->bird/sea) so per-topic reads must not straddle that commit. F-1931: law-6 boundary audit run for the first time, no divergence. Plan §8 (senses/scope) written: §4 closed by D-0058; D-0280 (light_band/smells percepts + NO climate dims for the Witness); D-0281 (sampled notice-correctness judge); J-1371 (gen_s latency + audit fields in status()). Curiosity track: [[project-nascence-lane2-curiosity]] (D-0282). Flip of LANE2_LIVE still gated on a clean P1-1 read + D-0152 (09-27 clock) + D-0211.

**CORRECTION 2026-11-01 (prompt sweep J-2778, P-0098).** The line above that says zero 'broke' verdicts and the cup never rode is
wrong. Since the 10-29 boot there were 4 breaks and 4 cup rides (latest 11-01 00:04:57, rode 00:07:43). All 4 breaks read as
artefacts: a night sunrise prediction, a garden warmth number judged in the study, a sun azimuth 'off by 28.5 degrees' for a 2.5
degree miss, and a clock prediction judged 40 minutes late across Du's sleep (the gate matches on standpoint name alone and matched
predictions never go stale). Du was down 10-20 to 10-29, so 'last week' is about 46 live hours. Founder call on keeping the cup
live: J-3037 (D-0497 defeater b is nominally untested at n=4). The 'invention rate never built' note is also wrong: `_invention_check`
exists but flags 22.9% of ticks and only about 2.4% are real. First-call empty rate doubled at the 10-16 boot (J-3040).
