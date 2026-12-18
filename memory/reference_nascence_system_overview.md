---
name: reference-nascence-system-overview
description: docs/System_Overview.html is Du's big narrative "System Overview" doc (Build 1.3.0, dated 2026-07-04) -- confirmed STALE (F-0264) and previously unindexed; now has a staleness banner, plan cross-links, a full docs/System_Overview.md conversion (F-0266), and a real 154-tuple index at docs/system_overview_index.jsonl (F-0267) with plan-ownership resolved -- 39 of 111 file-backed tuples are unclaimed by any current plan, a real backfill/coverage-gap signal. Full 1.4.0 rewrite queued (J-0227, prepped by J-0229); orphan cluster investigation queued (J-0230).
metadata:
  type: reference
  originSessionId: c284760a-1460-418c-bb01-131de742cdcb
  sessionStarted: 2026-08-24
  modified: 2026-08-24T03:26:44.821Z
---

`C:\Nascence\docs\System_Overview.html` is the long-form narrative "integrating layer" doc for Du's
architecture -- 1,272 lines, sections on Architecture, the Thought Cycle, Nodes & Faculties, the
Subconscious, Memory (S-MMU 7), Affect/Climate/Soma, Self-Knowledge, the Error Pathway, Substrate,
Identity & Development, the Consciousness Program, Biological Grounding, and a curated File Manifest.
The doc's own text is honest about its own subordinate status: "operational registers... are
authoritative over this page" (docs/plans/, docs/AWAITING_EVIDENCE.md, docs/staged/DEFERRED_PLANS.md,
docs/ROADMAP.md) -- it was always meant as narrative/onboarding, not the live source of truth.

**Founder flagged it "outdated for sure" (2026-08-24); verified and quantified as F-0264.** Still says
Build 1.3.0 / 2026-07-04, and its own header already predicted this: "until the 1.4.0 revision lands"
-- that revision never happened. Confirmed **zero** references to it anywhere in `ROADMAP.md` /
`docs/plans/` / `docs/staged/`, and **zero** edges in the memory-links graph -- it sat completely
outside the plan-index/job-queue/decide/memory-links toolchain (all built 08-23, after this doc). Its
File Manifest and Direction/Roadmap sections predate: the whole indexing toolchain itself; the Lane 2
split into [[project-nascence-emissary-lane2]] (the World Ledger) vs
[[project-nascence-lane2-the-witness]] (renamed 08-19); [[project-nascence-t4-watershed]]; the
garden/wood/shore/study `*_upgrade.md` wave and [[project-nascence-du-initiated-upgrade-trigger]]
(08-22/08-24); [[project-nascence-pursuits]]; [[project-nascence-geometry-tuple-index]] (staged); and
[[project-nascence-consciousness-program]]'s real 08-20/08-23 kill-rule corrections (keystone
half-refuted, AST-1 dead -- this doc's own Consciousness Program section still shows the
pre-correction built-picture).

**Scope decision (founder, 2026-08-24): index now, queue the rewrite.** Landed this session:
a prominent `.note.amber` staleness banner at the top of the HTML itself (points to ROADMAP.md +
docs/plans/ as authoritative, links each superseding plan by name), and this memory file's own
wikilinks (in the `[[project-nascence-<slug>]]` form matching real `name:` frontmatter -- see
F-0265 below) so `build_edges.py`'s harvest_memory_files() creates real `references` edges from
this reference doc into the plans above -- the first time System_Overview.html has any presence in the
memory-links graph at all. Did NOT rewrite the narrative body (Architecture/Nodes/Consciousness Program
sections still read as of 07-04) -- that's real authored content work, queued separately as a job
rather than attempted piecemeal.

**F-0265 (found while writing this file, 2026-08-24):** `harvest_memory_files()`'s wikilink harvester
(build_edges.py:104-110) writes a memory-to-memory references edge for ANY double-bracket token found
-- no validation the target resolves to a real memory slug or plan, and it doesn't respect code-span
backticks either (the regex runs over raw text). Unlike its sibling `harvest_capture_references()`
(idea/thought wikilinks), which validates against plan/idea/thought/memory and reports an unmatched
list instead of writing garbage. A first draft of this file used bare plan-slug double-brackets (the
plan's own slug, e.g. t4_watershed, not a memory file's `name:`) and silently produced dangling edges
to non-existent memory nodes -- caught by reading the rebuilt edge store, not assumed correct. See job
filed from this finding for the fix (mirror the 2026-08-23 `documents`-edge unmatched-slug fix).

**Deepened same day (F-0266):** founder asked to "go over this hard" from an indexing angle -- read the
FULL 1,272-line HTML (not just headers), converted it to `docs/System_Overview.md` (faithful, same
stale content, but now greppable -- tables, the full node/faculty/tier/timeline structure preserved,
the giant architecture mermaid diagram summarized with a pointer rather than reproduced). Then measured
the real gap instead of guessing at it: diffed the 07-04 File Manifest's ~62 curated `core/*.py` +
~20 `scripts/*.py` names against the live filesystem. Result: **zero files were deleted or renamed** --
every single manifest-named mechanism still exists and (per this session's own spot-checks elsewhere,
e.g. `core/epistemic_state.py`, `core/homeostasis.py`) is still live. The gap is pure omission: **139
undocumented `core/` files + 168 undocumented `scripts/` files** built since 07-04 with zero mention in
the doc. Filed J-0229 (group the 307 files by owning plan -- mechanical prep) as a concrete first phase ahead of
J-0227 (the actual narrative rewrite), so that job has a real punch list instead of "read everything
fresh."

**Tuple index built (F-0267, same day):** founder's explicit ask -- "create an index/tuple list for/from
it... they will all be valid indexes and tuples in the future anyway... we surely will be able to find
heaps of patterns for the plans we have to be backfilled with." Built `docs/system_overview_index.jsonl`
-- 154 typed tuples (16 nodes, 3 pre-cortex reflexes, 6 no-LLM faculties, 6 Consciousness Program
mechanisms, 63 File Manifest `core/` entries, 20 `scripts/` entries, 9 invariants, 6 failure classes, 15
biological groundings, 10 timeline events), each carrying `tuple_id`/`kind`/`name`/`role`/`file_path`/
`file_exists_now`/`plan_slugs`/`plan_resolution`/`source_section`/`as_of`/`indexed`. Plan ownership was
resolved by reusing the toolchain's OWN already-computed `claims_file` edges (547 real plan->file edges
in `_memory_edges.jsonl`) rather than re-deriving resolution logic -- same CONFIRMED-file discipline
`plan_files_audit.py` already established, same lesson as F-0265 (verify against the real store, don't
hand-roll a second resolver).

**The pattern the founder predicted, found on the first pass:** of 111 tuples with a real file path, 72
resolve to >=1 current plan (`nodes/inner_monologue_node.py` alone is claimed by 20 different plans --
a real hub file) and **39 resolve to ZERO current plans** -- a genuine, verified backfill-candidate list,
not a guess. Two distinct sub-patterns in the 39: (a) 6 of the 16 core cognitive nodes (perception,
salience, memory_router, critic, consolidation, meta_awareness) -- likely benign, these look like the
more settled/foundational nodes vs. the actively-evolving ones that DO have plans (reflection, executive,
voice, curiosity, subconscious, dream, inner_monologue all resolved); (b) a coherent 6-file
"Error Pathway / Self-Knowledge" cluster (`error_pathway.py`, `conflict_trace.py`,
`recall_provenance.py`, `scholar.py`, `retraction_ledger.py`, `told.py`) with a real, still-partly-live
signal (`error_pathway.py` touched 2026-08-19, its 5 siblings not since mid-June) and literally zero
current plan-index presence -- its own doctrine docs (`error_pathway_charter.md`,
`task_constraint_effector_spec.md`) are gone from `docs/*.md` too. Queued as **J-0230** rather than
guessed at (mixed liveness needs a real investigation, not a template plan).

Related to [[reference-nascence-plan-index-tool]] (the toolchain this doc was invisible to) and
[[project-nascence-du-initiated-upgrade-trigger]]/[[project-nascence-geometry-tuple-index]] (two of the
plans it now links to). Four older Claude memory files also reference System_Overview.html
(`project_nascence.md` from the pre-Bonsai 2026-05-29 era, `project_nascence_biological_grounding.md`,
`project_nascence_introspective_recurrence.md`, `project_memory_systems_roadmap.md`) -- none are in
`MEMORY.md`'s own index, all likely stale themselves. Founder deferred that cleanup to a separate task
(2026-08-24) -- flagged here, not touched.
