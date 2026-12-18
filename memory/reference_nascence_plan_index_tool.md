---
name: reference-nascence-plan-index-tool
description: "The /plan-index skill and its backing script — a fast, cross-checked table of every Nascence plan's age/stage/evidence. Use to orient before touching plan work, or when asked for a plan-status overview instead of opening ROADMAP.md and files by hand."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T01:36:51.196Z
---

Built 2026-08-23, at Travis's request, modeled on Nascence's own `docs/ROADMAP.md` indexing
concept but scoped to be a fast lookup tool rather than a hand-maintained document.

**Invoke via the `/plan-index` skill** (`~/.claude/skills/plan-index/SKILL.md`), which runs
`C:\Nascence\scripts\plan_index.py`. That script:
- Scans `docs/plans/*.md` + `docs/staged/*.md` (skips `DEFERRED_PLANS.md` itself, a registry not a
  plan).
- Cross-checks each plan's stage against **ROADMAP.md** (via a precise `plans/<slug>.md` link
  match — not fuzzy title matching, which false-positives against ROADMAP's catch-all sections) and
  against the matching **`project_nascence_<slug>.md` memory file**'s frontmatter description.
- Flags disagreement between sources with `⚠` instead of silently picking one, and flags plans
  untouched 21+ days as 🕸 stale.
- Writes its output table to [[project-nascence-plan-index]] (auto-generated — regenerate by
  rerunning the skill, don't hand-edit).

**Why cross-checked rather than a single source of truth:** ROADMAP.md is prose, hand-maintained,
and known to go stale (its own header admits this — see the "STALE SECTION" warnings inside it).
Memory files are point-in-time snapshots with the same risk. Treating any one of them as
authoritative would just relocate the staleness problem; showing the disagreement is more honest
than resolving it silently.

**Known gap, not yet fixed:** ROADMAP.md discusses a number of plans only in prose, without a
`plans/<slug>.md` link — those plans show as "not in ROADMAP" in the index even though they're
clearly known/discussed. That's a linking gap in ROADMAP.md itself worth closing, not a bug in the
matcher (see [[project-nascence-plan-index]] for the current "not in ROADMAP" list — it's the
punch-list for that cleanup).

Related: [[project-nascence-plan-index]] (the generated data).
