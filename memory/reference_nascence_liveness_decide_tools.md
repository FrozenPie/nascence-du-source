---
name: reference-nascence-liveness-decide-tools
description: "Two planning-workflow skills built 2026-08-23 by porting Du's own organs — /plan-liveness (liveness_audit.py lifted to the plan layer: fires? read?) and /decide (commitment ledger: ruling + named defeater). Both write typed edges into memory-links' store."
metadata: 
  node_type: memory
  type: reference
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T05:12:16.902Z
---

Built 2026-08-23 on Travis's direction to port Du's cognitive organs into the Claude Code planning
workflow, alongside [[reference-nascence-plan-index-tool]], [[reference-nascence-plan-files-audit-tool]],
[[reference-memory-links-tool]]. The four now form one layered check: docs SAY (plan-index) → files
EXIST (plan-files-audit) → evidence FIRES and is READ (plan-liveness) → what's BLOCKED on a ruling
(decide). All four share `_memory_edges.jsonl` as spine.

- **`/plan-liveness`** — `C:\Nascence\scripts\plan_liveness.py`, skill at `~/.claude/skills/plan-liveness/`.
  Verdicts GATE-MET / NEVER-FIRED / STALE / ACCRUING, +UNREAD when rows landed after the plan's latest
  `verified YYYY-MM-DD` stamp. Writes `evidence_for` edges (file→plan, weight=rows). Report:
  `docs/reviews/plan_liveness_audit.md`.
- **`/decide`** — `~/.claude/skills/decide/decide.py`, store `C:\Nascence\docs\decisions.jsonl`.
  Refuses a ruling without a defeater. Edges `awaits_decision` → `decided_by` + `ruled_in`.
  `plan_index.py` now shows an `Open ⚖` column from it. Seeded D-0001..D-0010 with the 08-23 audit's
  open founder calls ([[nascence-stale-plan-audit-2026-08-23]]).

**Why:** the 08-23 audit's three failure types — unread evidence, lost decisions, stale self-report —
each had a Du organ already answering it; porting the FUNCTION (not the mechanism) was cheaper than
inventing. Relies on the `## Current State — verified YYYY-MM-DD` section convention introduced 08-23.

**How to apply:** run `/plan-liveness` before claiming a plan is stalled; `decide list --open` before
asking Travis a question he may have already answered; record his rulings the same turn with a
defeater. First build of plan-liveness produced 3/3 false GATE-METs from parsing current counts as
thresholds — the fixture check caught it; always run new tools against known ground truth first.
Remaining ports queued: epistemic grade on stage claims (KNOW/THINK/SUSPECT by verification age),
session→file `touched_by` harvesting, auto-reopen of decisions whose defeater fired.
