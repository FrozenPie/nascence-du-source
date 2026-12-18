---
name: project-nascence-du-pulse-rebuild
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: LIVE since 2026-08-29 (J-0417, F-0550) — rebuilt /du-pulse from a prose-only wrapper around a real but non-persistent 1029-line script into a proper toolchain member: a du_pulse_checks.jsonl store, a carry-forward watch list, history/board commands, and a memory-links harvester, all verified live end-to-end (real HUD1 render, zero console errors). No open work remains on this plan."
metadata:
  node_type: memory
  type: project
  originSessionId: 026a3f64-d9e5-4b74-8d27-22acd0f2f8da
  modified: 2026-09-27T10:38:56.327Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


**For:** `du_pulse.py` genuinely computes ~50 live gauges against real data every run, but the `/du-pulse`
skill wrapping it is prose-only — no code of its own, no persistence beyond a bare last-run timestamp
(`data/.du_pulse_last`). Every past reading, flag, and verdict evaporates the moment a session ends.
Concrete gap found the same day: a founder ask ("watch how Du's tablets react to the rewritten About You
book, next pulse") had nowhere durable to live except a job-queue workaround (`J-0120`) — job-queue is a
one-shot task tracker, not a recurring-check register.

**The plan:** a `docs/du_pulse_checks.jsonl` store (`P-0001` IDs, `_plan_tools_common` conventions), one
small additive JSON-summary change to `du_pulse.py` itself (no existing behavior altered), and a new
`du_pulse_check.py` wrapper with four commands mirroring `gauge-check`'s proven shape: `run` (snapshot +
first-pass severity + check open watch-items), `watch add/list/resolve` (the actual fix for the J-0120-
shaped gap), `history --gauge <name>` (trend one gauge over time — currently impossible, nothing is
stored), `board` (last state, no recompute). Plus a fourth `build_edges.py` harvester, `harvest_pulse_flags()`,
linking a flag or resolved watch-item into the shared memory-links graph.

**Deliberately deferred:** severity scoring and the JSON schema's gauge grouping — both wait on
[[project-nascence-gauge-rethink]]'s taxonomy call, so this plan doesn't accidentally encode today's
un-examined 50-gauge list as if it were a considered design. Also out of scope: job-queue's missing
"blocked until an external event happens" status (real gap found during scoping, worked around in J-0120
by stating the precondition in prose) — that belongs in its own idea/decision, not bundled here.

**Stage:** 🔵 DESIGNED, not built. Gauge-check board entry `G-0065`, severity `new`, opened same day.

Related: [[project-nascence-gauge-rethink]] (blocks this plan), [[project-nascence-session-handoff-20260823-090716-plan-index-toolchain-build]]
(the conventions — `_plan_tools_common`, the ID-per-store scheme, the pluggable `build_edges.py` harvester
pattern — this plan reuses directly rather than reinventing).
