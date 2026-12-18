---
name: reference-nascence-plan-schema-audit-tool
description: "The /plan-schema-audit skill — sweeps every Nascence plan against an extensible schema of known index tuples/fields (Status line, Current State section, ROADMAP link, memory file + its frontmatter) and auto-files a job_queue.jsonl 'backfill' category job for any plan with a required gap. Use when asked to reinforce/extend the tuple-indexing discipline borrowed from Du's core/memory_edges.py, or when a new plan-doc convention needs enforcing across the whole plan set."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9b9dc563-4db8-4c83-95ca-732442b932c9
  modified: 2026-08-23T09:39:59.773Z
---

Built 2026-08-23, at Travis's request, to generalize two things that already existed piecemeal:
`/plan-sync`'s gap-check (only ever run per-session, on files one window names) and
`/plan-maintain`'s hardcoded lint step (reports gaps, never queues the work). This is the
systematic, all-plans, auto-queuing version.

**Invoke via the `/plan-schema-audit` skill** (`~/.claude/skills/plan-schema-audit/SKILL.md`), which
runs `~/.claude/skills/plan-schema-audit/plan_schema_audit.py`. Also wired into `/plan-maintain`'s
run order as the final step (2026-08-23), so a routine maintenance pass keeps the backfill queue
current without a separate invocation.

**The extensible schema (the actual point of this tool):** a plain `FIELD_CHECKS` list at the top of
`plan_schema_audit.py` — each entry is `{id, label, category, severity, check(ctx), fix_hint}`.
Adding a newly-established convention (a new memory-edge tuple type, a new required section) is
"append one dict," matching this whole toolchain's existing extensibility pattern (`STAGE_WORD_PATTERNS`
in `plan_index.py` is the model). `severity: "required"` auto-files a job; `"recommended"` only
reports — a new field should start `"recommended"` until proven to actually matter everywhere.

**Real lesson from the first live run, worth remembering before adding the next field:** the first
pass classified `current_state_section` as required and would have auto-filed 49 of 56 plans'
worth of near-identical jobs in one shot. `/plan-maintain`'s own SKILL.md already had the answer —
"that section only belongs on a plan someone has actually verified against reality... a separate,
deliberate act of investigation, not a template to stamp everywhere." Reclassified to
`"recommended"` before the real run; only `status_line`/`roadmap_link`/`memory_file`/memory
frontmatter fields stayed `"required"` (genuinely mechanical, one-pass fixable — the actual test:
can an agent close this gap correctly without first doing real investigative work on the plan?).
Real second run: 35 plans got a job, not 49. **Apply this same test to any future field before
setting `severity: "required"`.**

**Job shape:** one job per plan (not per gap), `category: "backfill"`, `source:
"plan-schema-audit:<slug>"`, `autonomy: "ready"`, `urgency: 2` (below hand-curated founder work,
which runs 3-5 — confirmed `job_queue.py next` still surfaces real founder jobs first). Dedup is by
slug + source prefix — reruns never duplicate an already-open backfill job, and a job whose gaps have
since closed is reported as "looks resolved" but never auto-closed (same "stamps nothing
automatically" discipline as the rest of this toolchain).

**`job-queue.py` itself gained**: a `"backfill"` category choice, and a `--category` filter on both
`list` and `next` (`list --category backfill` is the dedicated view). See
[[reference-nascence-job-queue-tool]].

**`claims_a_real_file` wired live 2026-08-23** (same day, follow-up request): imports
`plan_files_audit.py`'s own `extract_refs`/`resolve_ref`/`ref_is_only_candidate` directly — same
functions `build_edges.py`'s `claims_file` harvester already uses, so this can't drift from what
that audit calls CONFIRMED. Fails only when a plan makes a REAL (non-candidate) file claim that
resolves to nothing; a plan with zero file claims (pure design doc) always passes. Verified against
the real set: 2/56 plans flagged (`transport_manager`, `world_census` — both genuinely claim a
`core/*.py` file plan-files-audit confirms MISSING), 0 false positives. Kept `severity:
"recommended"` — same reasoning as `current_state_section`, fixing it needs investigation
(find where the real file landed, or correct the Status line), not a mechanical edit.

**Two more tuple checks wired 2026-08-23** (same day, second follow-up), against the shared
`_memory_edges.jsonl` graph directly (`ct.load_edges()`), not recomputed:
- `edge_documents_present` (**required** — the one tuple check that IS mechanical: fix is "rerun
  build_edges.py", no investigation) — the plan's memory file, when one exists, is actually
  represented by a `documents` edge, not just present on disk. Caught 2 real plans
  (`lane2_the_witness`, `the_consciousness_program`) whose memory files predated the last
  `build_edges.py` run.
- `no_open_overlap_edge` (recommended — an unresolved conflict is design work) — the inverse of
  every other check: passes by having NOTHING. Fails on an open (non-`_resolved`) `duplicates`/
  `conflicts_with`/`shared_dependency` edge. Verified against real data: found exactly the same 6
  finding-groups (7 edges, ~13 plan-slots) already known open from the 2026-08-23 overlap audit —
  `transport_manager`/`idle_executive_plan`, `thought_cycle_as_manifest_loop`/`train_split_merge`,
  `shore_upgrade`/`generative_world_sedimentation`, `sound_causality`/`sound_world_expansion`,
  `memory_multiway_linking`/`memory_knowledge` (+ its `conflicts_with` on
  `journal_consolidation_pyramid`), `social_world_school`/`peer_correspondence_plan`. Deliberately
  excludes `coordinates_with` (ALREADY-COORDINATED — a good state) and `_resolved`-suffixed edges.

**Real bug caught by adding `edge_documents_present`, worth remembering for any future field:** two
plans already had an open backfill job (for an unrelated gap) when this field was added: since the
dedup logic only checked "does an open job already exist", their job briefings would have stayed
frozen at whatever gaps existed when first filed — silently omitting the new required gap forever.
Fixed by refreshing an existing job's `briefing` in place whenever the freshly computed content
differs (id/created/status untouched) — `main()` no longer just skips-if-exists. Any future
`FIELD_CHECKS` addition inherits this for free.

Related: [[reference-nascence-plan-index-tool]], [[reference-nascence-plan-sync-tool]],
[[reference-nascence-job-queue-tool]].
