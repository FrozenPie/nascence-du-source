---
name: reference-nascence-job-filing-across-toolchain
description: "Which Nascence planning-index tools auto-file job_queue.jsonl entries from their own findings, which deliberately don't, and the shared common.py helper (file_or_refresh_job) all of them use. Use when adding job-filing to a new tool, or when asked why some findings become jobs and others stay report-only."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9b9dc563-4db8-4c83-95ca-732442b932c9
  modified: 2026-08-23T09:57:40.873Z
---

Built 2026-08-23, from a direct founder ask: "a lot of these skills should be making jobs to resolve
problems and answer questions on the job queue." Landed as additions to three existing tools plus one
new shared helper, not a new tool — see [[reference-nascence-plan-schema-audit-tool]] for the first
tool that needed this shape (backfill jobs), which is where the pattern originated.

**The shared mechanism:** `common.py`'s `file_or_refresh_job(jq, rows, source, title, briefing, ...)`
— dedupes by an EXACT `source` string, refreshes an existing open job's `briefing` in place when
freshly computed content differs (id/created/status untouched), returns `("added"|"refreshed"|
"unchanged", job_id)`. Built by extracting plan-schema-audit's own create-or-refresh block (which had
already caught one real bug: a job filed before a new schema field existed would otherwise stay
frozen, silently never mentioning the new gap — fixed by refreshing in place, not just skip-if-exists).
Takes the `job_queue` module as a parameter rather than importing it at module level — job_queue
imports common.py, so the reverse import would be circular.

**Who files what (as of 2026-08-23):**
- **plan-schema-audit** — `category: backfill`, one job per plan with a required schema-field gap.
- **plan-index** — `category: analysis`, source `plan-index:stage-mismatches` — ONE aggregate job
  listing every ⚠-mismatched plan (all three sources' text side by side), not one per plan.
- **plan-maintain** — `category: analysis`, sources `plan-maintain:roadmap-orphan:<slug>` /
  `plan-maintain:decision-bad-slug:<id>` — one job per orphan ROADMAP link / bad decision slug.
- **gauge-check** (built earlier the same day by a concurrent session, `~/.claude/skills/gauge-check/`)
  — the designated path from plan-liveness's own findings (GATE-MET, unread-row backlogs) to
  job-queue. Deliberately NOT automatic: `triage` is read-only, a session scopes + spawns manually via
  `job-queue spawn`. Confirmed actively in use by a concurrent session while this work was happening
  (J-0044/46/47/48/49 appeared mid-session, including the exact `capacity_to_commit` example already
  documented in gauge-check's own SKILL.md) — this is why `plan_liveness.py` itself was deliberately
  NOT given its own auto-filing: it would have raced/duplicated with gauge-check's designated role.

**The volume test that decided what DOESN'T get auto-filed — apply this before adding a new one:**
run the check for real first. `plan-index`'s ⚠ mismatch started as a candidate for one-job-per-plan
until a live run showed 23 of 56 plans flagged — the same "systemic pattern, not a rare bug" shape as
`current_state_section` (see [[reference-nascence-plan-schema-audit-tool]]'s own lesson from earlier
the same day). Response: ONE aggregate tracking job instead of 23. Deliberately never auto-filed at
all: missing Status/Current-State sections (plan-schema-audit keeps `recommended`), memory-file
underscore names (cosmetic, auto-normalised at read time by `common.normalize_memory_slug`),
unharvested `docs/reviews/*.md` (a meta-tooling gap — extend a harvester — not a per-item task).

Related: [[reference-nascence-plan-index-tool]], [[reference-nascence-plan-schema-audit-tool]],
[[reference-nascence-job-queue-tool]].
