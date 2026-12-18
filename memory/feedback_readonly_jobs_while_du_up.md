---
name: readonly-jobs-while-du-up
description: "Travis allows overriding the job-queue contention block for pure reads, and for code-only fixes built in a worktree, while Du is up"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 67eebb61-2587-4d26-abd3-36cd6255655a
  modified: 2026-12-08T02:36:57.076Z
---

Ruled by Travis 2026-12-08, in two steps. The job-queue contention override may be used while Du is up for (a) a job that only reads files and calls no model, and (b) a code-only fix built in a separate worktree, with no model calls and no writes to Du's `data/` stores; any live check waits for his next restart.

**Why:** many jobs are tagged as model-lab work although they cannot contend with him, and code only loads at restart.

**How to apply:** read the briefing first and confirm it fits (a) or (b). No restarts, flag flips or launcher edits. Say in the report which jobs used the override. Anything that runs a model or a lab test keeps the block. If the permission classifier still denies the call, do not work around it.
