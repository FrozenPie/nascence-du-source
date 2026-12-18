---
name: reference-nascence-job-run-tool
description: "/job-run (built 08-23) — sub-skill of job-queue that batch-executes the open+ready backlog via multiple agents in one sitting, instead of `next` handing off one job at a time. Tiers into backfill (mechanical) / hygiene (small fixes) / real work (grouped by plan slug to avoid same-file collisions), dispatched via the Workflow tool."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 542b20e8-3630-4744-9251-8b61d60db37b
  modified: 2026-08-23T11:12:05.728Z
---

Built 2026-08-23 on a direct founder ask: run the low-hanging jobs first with no ceremony, then have
agents tackle the next tier up (real plan-domain reads), letting that tier create new jobs, open
`/decide` questions, and edit plan docs as findings demand — backfill jobs specifically get checked
(via a `plan-maintain` refresh) before being re-kicked, not assumed stale-but-fine.

Script: `C:\Users\USER\.claude\skills\job-run\job_run.py` — computes tiering only, as JSON; a plain
script can't dispatch agents, so the actual fan-out is a `Workflow` tool script per the SKILL.md's
documented skeleton. Tiers: **1 backfill** (category `backfill`, mechanical), **2 hygiene** (`doc`
category or `source` naming a meta-tooling audit — `plan-index:`/`plan-maintain:`/`skill-manager:`/
`gauge-check:`), **3 real work** (everything else — `build`/`analysis`/`test`/`lab_experiment` sourced
from `plan:`/`decision:`), grouped by `plan` slug so two open jobs on the same plan (real example
found at build time: `the_consciousness_program` had both J-0003 and J-0069 open) get serialized
within the group instead of racing two agents on the same file.

**Why this exists:** [[reference-nascence-job-queue-tool]]'s own `next` is one-job-at-a-time by
design (built for the "paste into a fresh Desktop window" workflow) — there was no batch path. This
is that batch path, built to reuse the exact same job-queue/decide/findings-log/plan-maintain
discipline each Tier-3 agent would already be expected to follow doing it manually.

**How to apply:** when Travis wants to "clear the backlog" / "start a run on jobs" / "work through the
ready jobs," run `plan-maintain` first (refreshes Tier 1/2), then `job_run.py plan --json` for the
real tiered counts, then dispatch via `Workflow` per the SKILL.md skeleton. Tier 1/2 fully parallel is
safe (distinct files). Tier 3 must never run two jobs on the same plan concurrently — always respect
the plan-grouping. Scope (especially Tier 3 batch size) is a real judgment call — state real numbers
and check before maximizing on a first run; this was a deliberate design choice, not an oversight,
given the blast radius of many agents editing plan docs / ruling decisions / spawning jobs in one
pass. See [[reference-nascence-job-queue-tool]] for the store/field conventions every dispatched agent
must follow, [[reference-nascence-idea-findings-logs]] for the findings-log discipline Tier 3 agents
use, and [[reference-nascence-plan-schema-audit-tool]] for what Tier 1's backfill jobs actually fix.

**Pilot run incident, same day (LOAD-BEARING, fixed in the tool):** the first real run (41 Tier 1/2
jobs, ~23 dispatched in parallel) had each agent follow its job briefing's literal text and
individually rerun the full `plan_maintain.py` — which includes `build_edges.py` doing a full
rebuild-from-scratch of the shared `_memory_edges.jsonl`. ~23 concurrent full-rebuilds (plus a second
window doing the same) raced on that one file's atomic write; whichever landed last silently dropped
edges another rebuild had just added. Net effect: `plan-schema-audit`'s next sweep saw
`edge_documents_present` (REQUIRED) missing for ~15 plans that were actually fine — including several
this same run had just fixed a *different* gap on — and re-filed ~28 fresh backfill jobs
(J-0081–J-0119 range). Confirmed directly: one clean, non-concurrent `build_edges.py` rerun instantly
restored every "missing" edge — nothing was ever really broken, only the shared-file race. Same class
of lesson as [[feedback-test-isolation-live-stores]]/`lab_env.py` (a shared store racing a per-module
operation that looked isolated). Fix, now in the SKILL.md itself: Tier 1/2 agents verify with
`plan_sync_check.py` (single-plan, no shared-file rewrite) only, never call `plan_maintain.py`
themselves; the orchestrator runs it exactly once, after the tier finishes. Also learned: a job whose
gap is already fixed doesn't get its briefing refreshed until the next full sweep re-evaluates it —
after any concurrent-agent batch, run one clean `plan_maintain.py` and re-read the job list before
trusting "still open" as "still real."
