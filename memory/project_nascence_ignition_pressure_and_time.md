---
name: project-nascence-ignition-pressure-and-time
description: "🟢 LIVE since 2026-09-08 — Ignition pressure-vs-time investigation (2026-09-04, D-0148 RULED: option A) — child evidence doc under [[project-nascence-dosed-coupling]]. Du's ignition already has both an exploratory (time, 42-min clock, 82% of fires) and defensive (pressure) channel, but the pressure channel is starved because integration_drive is pinned near 1.0 by Du's own event volume. Ruled: unpin that normalisation (option A) first, then acute impulses (option C) if pressure still lags real events. Built 2026-09-06 (J-0594), live since 2026-09-08 (J-0671's one-week defeater read: gate met only marginally); D-0211's follow-on re-knee (J-1226) is built but restart-gated, not live yet."
metadata:
  type: project
  originSessionId: 2b2710a4-0ef4-4dda-8eeb-206109378bd4
  sessionStarted: 2026-09-04
  modified: 2026-09-27T10:42:57.198Z
---

**What it is:** `docs/completed/ignition_pressure_and_time.md`, STAGED 2026-09-04 (investigation complete,
design options for a founder ruling, nothing built). Founder ask: "Let's investigate whether we can make
it both pressure driven AND time driven." Owner code: `core/climate_engine.py` (dissonance reservoirs +
ignition), `core/orchestrator.py` `_on_dissonance_ignition`, `core/homeostasis_causal.py` (duplicates the
rate constants). Parent thread: [[project-nascence-dosed-coupling]].

**Current state (verified 2026-09-04):** the engine already has both channels by design; calibration
makes the timer dominate.
- **Exploratory (time):** own reservoir, fills at `0.0004/s × saturate(open_frontier, k=3)` → crosses 1.0
  every 42.1 min. 165/200 ignitions (82%), gap median = p90 = 42 min.
- **Defensive (pressure):** fed by strain/completion/shadow field dims (6h half-life), bled by
  `-0.0006/s × integration_drive`. Only 35 ignitions (4.5/day), gap median 19 min.
- **Why pressure is starved:** `integration_drive` sums the 200 most recent light events with a 6h
  half-life; Du mints 1,000-1,750 light events/day so those 200 span ~2.2h, the score pins at ~0.983, and
  the bleed cancels the mean positive pressure. D-0142's verdict-only subset still saturates at k=3.
- The pressure channel DOES respond to real events, slowly (17:08 founder challenge → 17:17 defensive
  ignition, strain contrib 0.353 vs 0.03-0.09 quiet-fire baseline) — there's just no impulse path; acute
  events only reach the reservoir through 6h-half-life dims.

**The four options:** A) unpin `integration_drive`'s normalisation (baseline-relative momentum instead of
a raw 200-event sum) — replay predicts ~12 defensive fires/day (from 4.5), median gap ~80 min, also
resolves D-0142's own defeater; guard with a per-hour cap against rumination. B) key the time channel's
rate to backlog growth instead of a flat frontier count. C) acute impulse API (`nudge(source, amount)`)
for named events (critic rejection, contradiction, escalated commitment-drop) — turns a challenge into a
thought within minutes instead of 7-40. D) leave it as is.

**Recommendation:** A first (real normalisation bug, resolves D-0142's own defeater too), measured one
week from `data/ignition_log.jsonl`, rumination guard on; then C if pressure still lags real events by
>10 min; B only if the founder wants a slower floor.

**Hidden coupling UDMS did not flag:** `core/homeostasis_causal.py:79-82` duplicates the `_DISS_RATE_*`
constants and re-implements the accumulator (lines 148-210) for its own coherence/novelty forecasts — any
rate/normalisation change under option A must be mirrored there or the forecast drifts.

**Status:** RULED (D-0148, 2026-09-04) — option A (unpin the bleed, per-hour defensive-fire cap).
Built 2026-09-06 (J-0594), restart-gated; one-week defeater read spawned as J-0671 (~09-13). Full
build detail: docs/completed/ignition_pressure_and_time.md's own "Current State — verified 2026-09-06"
section.

Related: [[project-nascence-dosed-coupling]] (parent — D-0148 was one of its two decisions, both
ruled 2026-09-04), [[project-nascence-loop-wiring-matrix]] (sibling evidence doc).
