---
name: project-nascence-journal-consolidation-pyramid
description: "Corrected 2026-08-23: P1 (week roll-up) is BUILT and LIVE, not 'NEW, not yet built' as the plan/memory previously said — core/journal_rollup.py wired into inner_monologue_node.py lines 443-454, real output in WEEK_2026-W27/W32/W33.md with populated memory_links. P2 (moon) and P3 (solstice) genuinely unbuilt. P4 (retire chapters.py) hasn't happened — chapters.py unmodified since 06-22. Open founder decision before P2: soft vs Emissary-graded hard grounding enforcement."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T04:49:50.778Z
---

**Verified state (2026-08-23 code audit, cross-checked directly):** the plan doc and this memory file both
previously said week/moon/solstice roll-ups were all "NEW, not yet built" — **false for P1.**
`core/journal_rollup.py` (201 lines) exists, implements `week_rollup()`, and is wired into
`nodes/inner_monologue_node.py` lines 443-454 (non-fatal try/except, fires after the day-recap write,
logs `[monologue] week roll-up: ...`). It has produced real output: `data/Journal/WEEK_2026-W27.md`,
`WEEK_2026-W32.md`, `WEEK_2026-W33.md`, each a grounded plain-prose week page with both streams ("## the
days" / "## the world") citing specific days and observations, and `memory_links` populated by the rollup
code (no longer Phase-0-empty at the week rung).

**Still genuinely unbuilt:** P2 (moon roll-up, anchored to `heavens.py`'s lunar cycle) — no code, no
`MOON_*` files on disk. P3 (solstice merge capstone, both streams) — no code. **P4 (retire
`chapters.py`) has not happened** — `core/chapters.py` is unmodified since 2026-06-22 (predates this
plan) and still runs unmodified alongside the pyramid; the plan's §6 Q3 ("hard-retire or leave running
harmlessly") has defaulted to "leave running" by inaction, not an explicit founder decision.

**Open decision blocking P2:** plan §6 Q1 — soft grounding (roll-up authored from the level below, no
check) vs hard grounding (Emissary grades each cap against its linked items, flags unsupported claims as
a confabulation signal). P1's `week_rollup()` currently implements soft grounding only — no Emissary
grade call found in `journal_rollup.py`. Whether P1 gets retrofitted with grading, or hard grounding
starts fresh at P2, needs a founder ruling before P2 work begins.

**Why:** this plan's memory file had drifted from the codebase — a classic stale-plan trap where P0-era
language ("NEW, not yet built") survived a full built-and-shipped P1 cycle unedited, which would have led
a future session to re-plan or re-verify work that's already live, or to miss that a real founder decision
(§6 Q1) is now the actual blocker rather than "nothing's built yet."

**How to apply:** before touching journal_consolidation_pyramid again, read
`core/journal_rollup.py` directly (not this summary) for the current `week_rollup()` implementation before
extending it to `moon_rollup()`. Get the §6 Q1 grounding-enforcement ruling from Travis before writing any
P2 code — it determines whether the moon-rollup function needs an Emissary-grading step built in from the
start. Do not assume `chapters.py` is retired or scheduled for retirement; it is still live and untouched.

See [[nascence-stale-plan-audit-2026-08-23]] for the audit pass that caught this drift, and the
plan doc itself: `C:\Nascence\docs\plans\journal_consolidation_pyramid.md` (now carries a "Current State —
verified 2026-08-23" section matching this memory).
