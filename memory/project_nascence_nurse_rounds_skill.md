---
name: project-nascence-nurse-rounds-skill
description: "Built /nurse-rounds — the \"nurse\" role in the doctor/nurse/founder hospital metaphor, treats Tier 1/2 job-queue backlog only."
metadata: 
  node_type: memory
  type: project
  originSessionId: 5008482f-de41-4dd5-9bed-63c52124f514
  modified: 2026-08-23T12:53:42.463Z
---

Built 2026-08-24 on a direct founder ask, formalizing a three-role split already implicit in the
toolchain: **doctor** ([[reference-nascence-gauge-check-tool]] / `/gauge-check`) diagnoses and files jobs;
**nurse** (`/nurse-rounds`, new) treats jobs needing zero plan-domain judgment; **founder**
(`/decide` + job-queue's `needs_input`) is paged only for real questions.

`nurse_rounds.py` deliberately does not reimplement eligibility — it imports `job_run.py`'s own
`tier_of()`/`compute()` directly, so nurse scope (Tier 1 backfill + Tier 2 doc/hygiene) can never
drift from job-run's own definition, and inherits job-run's hard-won concurrency lesson (never call
`plan_maintain.py` per job — one clean pass after the whole round, not mid-round). Keeps its own
round chart (`docs/nurse_rounds.jsonl`, ids N-0001...) distinct from job-queue's own store — "what
got treated when," same pattern as gauge-check's `gauge_checks.jsonl` chart.

**First real round, same day:** 39/39 open Tier 1 backfill jobs (J-0081–J-0119) cleared in one
background-agent pass — single `build_edges.py` rebuild closed the shared gap, each plan verified
individually via `plan_schema_audit.py` before being marked done, zero referred. Immediately after,
manually closed 2 more stalled `in_progress` jobs the automated round correctly skipped (J-0041,
already gap-resolved; J-0053, a genuine one-field decision-slug fix — investigated and found
D-0013's "plan": "factory_stations" was wrong from the start, no such plan doc ever existed, set to
null rather than force-picking a wrong slug).

**Immediately followed by:** [[feedback-file-findings-as-jobs]] — the founder's own next instruction,
generalizing job-run/nurse-rounds' "spawn findings, don't leave them as prose" rule to the
orchestrating session's own triage synthesis, not just sub-agent findings.

Pointers: `~/.claude/skills/nurse-rounds/SKILL.md`, `~/.claude/skills/job-run/` (owns the tiering),
`~/.claude/skills/gauge-check/` (the doctor).
