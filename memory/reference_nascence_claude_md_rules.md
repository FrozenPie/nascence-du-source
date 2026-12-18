---
name: reference-nascence-claude-md-rules
description: "C:\\Nascence\\CLAUDE.md (created 2026-08-23) — the toolchain rules doc that auto-loads for any Claude Code session opened in Nascence; plus skill-manager's new suggestions capability"
metadata: 
  node_type: memory
  type: reference
  originSessionId: c06d69f3-0995-4169-b1f3-7650b9d4d3cd
  modified: 2026-08-23T10:35:54.073Z
---

**`C:\Nascence\CLAUDE.md`** — created 2026-08-23, direct founder ask ("write a rules doc for new
sessions to follow"). Nascence had no `CLAUDE.md` before this (confirmed: checked, none existed) —
this is the first one, scoped deliberately narrow: how a session should USE the planning/tracking
toolchain (job-queue, decide, idea-log, findings-log, plan-index family, skill-manager,
session-wrap/resume), explicitly NOT Du's own cognitive architecture (that stays in
`docs/ROADMAP.md`/`docs/plans/`/`SESSION_HANDOFF.md` — a much older, unrelated file at Du's own repo
root, last written 2026-06-07, not touched by this work).

Content: "First thing every session: `/session-resume`" + 5 numbered rules (log live not at wrap time;
idea-log for pre-plan ideas; docs/staged vs docs/plans for plan-in-progress vs plan-live — already an
existing convention, no new bucket invented; findings-log's verified/inferred/guessing with evidence
required; skill-manager suggest for tooling rough-edges noticed mid-task) + a "which tool for which
fact" quick-reference table + the toolchain's own hard-enforced conventions (no ruling without a
defeater, no verified without evidence, never hand-edit a .jsonl store).

**`/skill-manager` extended the same session** with a suggestions mechanism (direct founder ask:
"jobs can recommend changes to skills as they go") — `suggest --skill NAME --text "..."`,
`suggestions [--open]`, `resolve ID --status applied|declined --why "..."`. Store:
`C:\Nascence\docs\skill_suggestions.jsonl`. Open suggestions surface in `scan`'s own
`skill_index.md` report (new "Suggestions" section) — no separate lookup needed. Deliberately a
separate store from `/idea-log` (Nascence plan ideas) and `/job-queue` (confirmed work) — this is
about the TOOLING layer, skill-manager's own domain. See [[reference-nascence-skill-manager-tool]].

Caught one real bug building this: `skill_manager.py` never imported `json` at module level (only
used inside function bodies, so `py_compile` didn't catch it — only running the new commands did).
Fixed. Reinforces this toolchain's own lesson: compile-checking isn't enough, run the actual command.
