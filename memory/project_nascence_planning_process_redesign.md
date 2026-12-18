---
name: project-nascence-planning-process-redesign
description: "2026-09-27 founder ruling — plan docs are design + ONE plan-state block + one Current State section; history is DERIVED from the ledgers (plan-ledger), never appended; plan-compact folded 1.4 MB out of 23 plans into docs/plan_history/; folders stay (founder declined one-folder); readers/ROADMAP-row generation queued."
metadata:
  node_type: memory
  type: project
  originSessionId: 436518c4-fb7d-4d7b-a02d-22c63d02ff14
  modified: 2026-09-27T06:32:05.529Z
---

**The ruling (Travis, 2026-09-27):** "The plans are full of so much history they are hard to read and
add to." Approved I-0083's shape minus one item: **keep the plan folders** (`plans/`, `staged/`,
`shelf/`, `completed/`, `archive/`) — no single folder with stage-as-field.

**What exists now** (all under `~/.claude/skills/`, canonical plan `docs/staged/planning_process_redesign.md`):
- `/plan-ledger` — `plan_ledger.py <slug>`: the derived timeline from findings/jobs/decisions/ideas/thoughts by plan slug. Read-only. This is what the 91 appended sections in world_store_write_fence.md were re-narrating.
- `/plan-state` — the ```plan-state block (stage, phase, verified, gate, next, open_decisions[derived], history, cluster). `note` is the ONLY sanctioned post-job touch of a plan doc; `lint --all` = one Current State heading + 40 KB cap.
- `/plan-compact` — folds dated Current State sections to `docs/plan_history/<slug>.md` verbatim; dry-run default; id-audited; refuses on git-dirty docs.

**Why:** the plan doc had become a hand-written second copy of the ledgers (73/77/97% of findings/jobs/decisions carry a plan slug). job-run step 6 ("dated note in Current State") + plan-liveness crediting the newest verified heading = append-per-job.

**How to apply:** after a job, `findings_log.py record --plan <slug>` then `plan_state.py note`; never add a `## Current State` heading; read a plan via `plan_ledger.py <slug> --since <verified>` first. `stage:` values from the first pass were WORD-MATCH GUESSES (44 "live") and `next:` is blank — don't trust them until J-1483's per-plan pass. Bullet-shaped giants (lane2_the_witness etc.) are NOT compacted yet (J-1484). See [[project-nascence-session-handoff-20260927-docs-cleanup-planning-redesign]] once written; related: [[reference-nascence-plan-index-tool]], [[reference-nascence-claude-md-rules]].
