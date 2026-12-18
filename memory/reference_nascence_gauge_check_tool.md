---
name: reference-nascence-gauge-check-tool
description: "/gauge-check (built 08-23) — hospital-triage severity (critical/urgent/watch/new/stable) layered over plan-liveness's per-instrument readings, with a timestamped append-only chart (docs/gauge_checks.jsonl) linkable to job-queue and /decide. `triage` sweeps, `check` records a real reading, `history --plan` shows a patient's chart over time."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6c9b63ee-7195-4d45-9c35-905cb9d9283a
  modified: 2026-08-23T09:58:19.476Z
---

Built 2026-08-23 for a specific ask: survey ALL of Nascence's P0/SHADOW-stage plans (its "gauges on a
pipe" — each an accruing shadow log nobody's necessarily read), figure out which need attention, and
turn that directly into `/job-queue` entries instead of a report that evaporates when the session ends.
Script: `C:\Users\USER\.claude\skills\gauge-check\gauge_check.py`. Store:
`C:\Nascence\docs\gauge_checks.jsonl`. Reuses `plan_liveness.collect_findings()` and
`plan_index.collect_rows()` directly (imported, not shelled out) — adds a severity layer + persistent
chart, doesn't reimplement the underlying gauge reading.

**The metaphor, literally:** plans are patients, shadow instruments are gauges, `triage` sorts patients
by how sick they look, the sickest get sent to a job (`/job-queue spawn`), every real check gets a
timestamped chart entry (`history --plan X`) so "is this patient progressing" has a real answer later,
not just a memory of a one-off sweep.

**Severity is a first sort, not a diagnosis** — built from raw unread-row-counts and missing files, and
it does NOT know a plan's own nuanced Current State. Caught this directly 2026-08-23: `pursuits`
triaged "critical" by row-count (4,837 unread) even though its own plan doc may already claim later
phases are built; a bug in the same first pass mislabeled 6 very-new plans "stable" when they only had
a generic state-snapshot file registered (fixed same session, corrected chart entries appended G-0020–
G-0025 rather than editing the wrong ones — append-only chart discipline).

**First real run, 2026-08-23:** all 19 SHADOW/P0-stage plans triaged (4 critical, 3 urgent, 3 watch, 6
new/discovery-gap, 3 stable-already-read-this-session), every one given a spawned job (J-0043–J-0062
range) with a briefing scoped against the plan's OWN real promotion criteria, linked back via `--job`.

**How to apply:** run `triage --stage SHADOW` before assuming which plans need attention next — don't
re-derive the picture by hand. Read the plan doc before trusting a severity label as settled fact
(especially "critical," which can just mean "big number," not "actually broken"). Record a `check` for
every patient actually looked at, even ones that turn out fine — silence and "confirmed stable" are
different facts. See [[reference-nascence-job-queue-tool]] for where triaged patients become executable
work, and [[reference-nascence-liveness-decide-tools]] for the underlying per-instrument reading this
tool layers severity on top of.
