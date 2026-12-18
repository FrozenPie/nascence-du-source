---
name: reference-nascence-plan-files-audit-tool
description: "The /plan-files-audit skill and its backing script — checks every plan's claimed code/data files against the real filesystem (does it exist, and does its evidence log have real data or is it empty). The plan-vs-codebase layer, distinct from /plan-index (doc-vs-doc stage) and the overlap audit (plan-vs-plan)."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T04:12:05.316Z
---

Built 2026-08-23, same day as [[reference-nascence-plan-index-tool]], in direct response to the
question "can this resemble a plan in action" — `/plan-index` explicitly does NOT verify code, only
cross-checks planning documents against each other. This tool closes that gap for the mechanical
part: file existence and evidence-log emptiness, without needing an LLM per plan.

**Invoke via the `/plan-files-audit` skill** (`~/.claude/skills/plan-files-audit/SKILL.md`), which
runs `C:\Nascence\scripts\plan_files_audit.py`. For all 56 plans: extracts every backtick-quoted
`.py`/`.jsonl`/`.json` path, resolves it against the filesystem (`core/`, `scripts/`, `nodes/`,
`data/`, `hud/`, `deploy/`), and reports OK / MISSING / AMBIGUOUS. Data files that exist get a
size/line-count signal so "180,000 lines of real shadow data" and "an empty file" don't look the
same. Writes to `docs/reviews/plan_files_evidence_audit_2026-08-23.md`.

**First real run found:** 13 claimed code files missing, 13 claimed data files missing, only 1
evidence file exists-but-empty (most shadow logs really do have real accumulated data — one had
52,369 lines). One genuine naming-drift case caught and fixed: `lane2_the_witness.md` claimed
`core/witness_loop.py`/`nodes/witness_node.py`; neither was ever built under those names — the real
implementation is `core/lane2.py` (confirmed by content, not just guessed). Corrected in the plan
doc itself.

**Known limitation, load-bearing:** a plan's design section proposing a "candidate: `core/foo.py`"
filename reads identically to a claim of what was actually shipped — the regex can't tell the
difference. MISSING is "worth a second look" (grep for the real implementation under a different
name before concluding vaporware), not an automatic verdict. The lane2_the_witness case above is the
worked example for why this check matters.

**Second limitation, found 2026-08-23 doing exactly that second-look check:** MISSING also fires on
a real file that simply lives in a DIFFERENT PROJECT — the tool only searches Nascence's own
`core/`/`scripts/`/`nodes/`/`data/`/`hud/`/`deploy/`. `emissary_lane2.md` references
`core/memory/ghost_weaver.py` under a section titled "Considered and declined: the FreshStart
ghost-weaver's LLM query-expansion" — a real, substantial file (32KB) in `C:\FreshStart`, explicitly
investigated and declined as a pattern to port over. Read the surrounding prose before reporting a
cross-referenced MISSING as "never built" — this one is neither built nor a gap, it's a considered
rejection of borrowing from the sibling project. First pass on this got it wrong (reported it as "a
real, designed-never-built gap") until the plan's own text was actually read, not just grepped for
the bare filename.

Related: [[reference-nascence-plan-index-tool]] (stage cross-check), [[project-nascence-plan-index]]
(the generated stage data this tool reuses for each plan's "idea" field).
