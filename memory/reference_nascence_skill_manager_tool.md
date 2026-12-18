---
name: reference-nascence-skill-manager-tool
description: "skill-manager skill (built 2026-08-23) — catalogs ~/.claude/skills project-local skills, browsable index + registration-gap job filing"
metadata: 
  node_type: memory
  type: reference
  originSessionId: c06d69f3-0995-4169-b1f3-7650b9d4d3cd
  modified: 2026-08-23T10:09:18.531Z
---

`/skill-manager` (`~/.claude/skills/skill-manager/skill_manager.py`) catalogs every project-local
skill under `~/.claude/skills` — built the same day (2026-08-23) the toolchain grew to ~17 skills
across several concurrent sessions with no shared index of what existed.

**Commands:** `scan` (full sweep — writes `C:\Nascence\docs\skill_index.md`, files a `category: doc`
job per registration gap, source `skill-manager:<dir>`), `list` (stdout table only, no writes), `show
NAME` (one skill's full description + files).

**What it catches that nothing else did:** a skill directory with real code but no `SKILL.md` —
invisible to Claude's own skill-matching, never appears in a session's skills list. First real find:
`day-timeline` (`day_timeline.py`, a genuinely working tool used in a real 10-agent investigation
[[project_nascence_day_investigation_audit]] the same day) had no `SKILL.md`. Filed `J-0063` to fix it.

**Report structure** (`skill_index.md`): quick-reference table (skill → cluster → one-line trigger
clipped at the description's first em-dash), an Issues section (structural gaps only — missing
SKILL.md, missing name/description frontmatter, name≠directory mismatch), full descriptions grouped
by cluster (the complete "when and why," not just the clipped line), and a raw file/mtime inventory.

**Deliberately does NOT do:** judge content quality or cross-skill overlap (a skill can be
well-registered and still redundant with another — no evidence of that being a real problem yet, so
not built; would be a natural v2 if it ever is, same pattern as
project_nascence_plan_overlap_audit did for plans). Does not fix gaps itself — queues as a job,
same discipline as [[reference_nascence_plan_schema_audit_tool]]. Does not cover Anthropic's built-in
`anthropic-skills:*` skills — those are fixed upstream and already visible in Claude's system
reminder; scope is deliberately just the project-local set that's actually drifting.

**Not yet wired into `/plan-maintain`** — that pipeline is scoped to the Nascence planning-index
corpus specifically (plans, not the skills toolchain itself); left standalone rather than forced in,
matching the same "check real scope before merging" judgment call plan-schema-audit's own build
documented (see [[reference_nascence_job_filing_across_toolchain]]).
