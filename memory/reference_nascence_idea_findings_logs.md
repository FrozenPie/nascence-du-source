---
name: reference-nascence-idea-findings-logs
description: "idea-log + findings-log skills (built 2026-08-23) — pre-plan idea capture and truthful-findings ledger, both spawn/link into job-queue and memory-links"
metadata: 
  node_type: memory
  type: reference
  originSessionId: c06d69f3-0995-4169-b1f3-7650b9d4d3cd
  modified: 2026-08-23T10:28:06.615Z
---

Two skills built 2026-08-23 on a direct founder ask: "we will have ideas we are talking about that
are not plans yet... we will want to be truthful in our findings and make new jobs for testing and
labs and other things where required."

**`/idea-log`** (`~/.claude/skills/idea-log/idea_log.py`, store `C:\Nascence\docs\ideas.jsonl`) —
`add`/`list`/`promote --to-plan SLUG`/`drop`. The pre-plan counterpart to [[reference-nascence-liveness-decide-tools]]
(`/decide` stops a RULING evaporating once a question exists; this stops the IDEA evaporating before
it's even framed as one). `promote` writes an `idea --[promoted_to]--> plan` edge into the shared
memory-links graph — `query.py idea:I-0003` shows what plan an idea became.

**`/findings-log`** (`~/.claude/skills/findings-log/findings_log.py`, store
`C:\Nascence\docs\findings.jsonl`) — `record`/`spawn-job`/`list`/`show`. Operationalizes CLAUDE.md's
"I know / I infer / I'm guessing" rule structurally: `record --confidence verified` with under ~15
chars of `--evidence` is a **hard refusal**, not a lint warning — same discipline as `/decide rule`
refusing a ruling with no defeater. `spawn-job FID --kind test|...` calls job-queue's own
`spawn_record()` directly (extracted from `job_queue.py cmd_spawn` specifically so this didn't
reimplement the lab-isolation-reminder logic), sets the new job's `source` to `finding:FID`, and
appends the job id to the finding's own `spawned_jobs` — link visible from either record.

Both call `common.py`'s new `log_event()` on every mutating action — see
[[reference-nascence-session-events-log]] for the shared logging primitive both were built alongside.

**Not built**: idea `reopen` (a dropped idea that needs revisiting gets a fresh `add` instead —
deliberately simpler than `/decide`'s revision history, since an idea doesn't accumulate multiple
rulings the way a decision does). Findings-log doesn't verify evidence is real, only that it's
present — the "verify before asserting" step is still a human/agent judgment call, this just makes
skipping the citation impossible rather than merely discouraged.
