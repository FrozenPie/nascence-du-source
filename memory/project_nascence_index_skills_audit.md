---
name: project-nascence-index-skills-audit
description: "2026-08-23 decoupled 7-agent audit of the 5 planning-index skills found 18 real defects (3 latent crashes, ~11 wrong-output) — parsers, not design; plus the spec for the /plan-maintain keep-up-to-date skill. Full report at C:\\Nascence\\docs\\reviews\\index_skills_audit_2026-08-23.md."
metadata: 
  node_type: memory
  type: project
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T05:56:55.611Z
---

Travis's direction (08-23 evening): the index skills ([[reference-nascence-plan-index-tool]],
[[reference-nascence-plan-files-audit-tool]], [[reference-memory-links-tool]],
[[reference-nascence-liveness-decide-tools]]) are the foundation; next step is a **keep-up-to-date
skill** so they get more useful over time. Before building it, the five were audited by agents
decoupled from their author. Report: `C:\Nascence\docs\reviews\index_skills_audit_2026-08-23.md`.

**Headline:** the filesystem-derived facts are right (0 false MISSING, every row count re-derived
matched). The bugs are all in *parsing hand-written conventions*: Status-line regex (case, 2000-char
cap, unmapped words like "nothing built"/"stalled"), ROADMAP first-link-wins (prose link beats the
emoji bullet), memory-file stage scan over raw frontmatter (4 of 6 ⚠ flags were parser artefacts;
the 2 real disagreements had none), `.json` state files counted as evidence (45/105 `evidence_for`
edges), `last_verified` matching any historical "verified" token, `documents` edges to 48 phantom
plan ids, overlap-audit hub-and-spoke pairing asserting the opposite of its source line, all 56
index links dead (relative path from the wrong dir), `decide` reopen leaving `ruled_in`, `--by`
defaulting to travis (manufactures founder attribution).

**Structural:** three scripts full-rewrite the shared edge store with no shared code, no atomic
write; scripts split unprincipled between `C:\Nascence\scripts` and `~/.claude/skills`; four
hand-written `reference_*_tool.md` memory files duplicate SKILL.md and are already stale.

**Why:** exactly the pattern in [[feedback-my-failure-modes]] — I shipped plan-liveness + decide on
top of an unaudited base and self-certified. The decoupled judge found in one pass what I'd have
trusted for weeks.

**How to apply:** (1) fix order = crashes → edge-store common module with atomic save → parsers;
(2) `/plan-maintain` run order per the report §3: lint conventions → plan_index → plan_files_audit
→ build_edges (rebuild from scratch) → plan_liveness → decision edges from ledger → reports; stamps
NOTHING automatically — "verified" means a human/agent read evidence; (3) delete the four
reference_*_tool.md files once SKILL.md is authoritative, or keep them to one line each.

**FIXED 2026-08-23 (same session):** all 3 latent crashes, and every wrong_output/silent_gap finding
except `decide check` (new feature, not a bug) and full NZ-timezone correctness (mitigated with a
same-day grace window, not a real fix). Shared `C:\Users\USER\.claude\skills\_plan_tools_common\common.py`
built first (atomic edge I/O, path/slug normalisation) — all five scripts now import it.
`build_edges.py` rewritten to REBUILD its own edge types from scratch each run (foreign types
evidence_for/awaits_decision/decided_by/ruled_in pass through untouched) rather than backfill-only,
which is what actually purged the 48 phantom `documents` edges and the wrong hub-and-spoke pairs —
a code fix alone would have left them live forever. All three scripts also RELOCATED out of
`C:\Nascence\scripts` into their own `~/.claude/skills/<name>/` dirs per Travis's 2026-08-23
direction: these are Claude Code assistant tools, not part of Du/Nascence, and must not live in the
Nascence repo. Verified post-fix: 0 phantom documents edges, 0 .json evidence_for edges, all 5
tools run clean from new locations. Old dated report files deleted.
