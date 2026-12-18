---
name: project-nascence-chapter-id-repair
description: "🟡 Chapter ID Repair (real plan doc created 2026-09-15, J-1048) — core/world_consolidation.py's tag-matching predicate (bug fixed at commit 2d678ab) misfiled reading/study memory fragments under the wrong book's chapter_id by checking only one word of a title's signature. Full-corpus dry-run (J-1001/F-1384): 128 flagged gists across 115 titles, 12,005 fragments already correctly filed against 14,707 misfiled; every one of 32 magnet gists individually fragment-level characterized, zero structural exceptions (F-1370/F-1419). Repair methodology BUILT and verified end to end; one capped first batch scripted and pre-verified. Execution BLOCKED pending a founder ruling — D-0221 open, reopened a third time 2026-09-15. Zero DB writes anywhere in this investigation to date."
metadata:
  node_type: memory
  type: project
  originSessionId: 069b0e5b-0710-49f0-972e-fe7877c32ec0
  modified: 2026-09-15T04:18:32.820Z
---

**What it is:** `docs/completed/chapter_id_repair.md` (🟡, created 2026-09-15, J-1048/F-1428). For 12+ days
this investigation ran with no real plan doc — every finding/decision/job carried `plan: null` or an
auto-generated bucket, except one job mistagged onto `world_store_write_fence.md` (a scope mismatch its
own Inventory section rules out: cognitive/memory-store work, not physical/consumable world state). That
caused real damage — 3 of 4 real job-run worktree-merge conflicts in one session were `plan:null` jobs
from this thread landing at the same anchor. J-1048 created the real doc, moved the three
chapter_id-repair-specific Current State entries out of `world_store_write_fence.md` verbatim (byte-exact
verified against the pre-migration git blob), added a ROADMAP.md entry (§ 2 · Memory & Knowledge), and
resolved the already-open **S-0122** that had flagged the gap.

**The bug:** `core/world_consolidation.py` files reading/study fragments under a `chapter_id` pointing at
the gist they're about, via `sweep()`/`file_book_notes()`. The tag-matching predicate
(`_cites()`/`_cites_clause()`) checked only ONE word of a title's `_title_signature()` as a `content LIKE`
test against a candidate gist's entire raw content — fixed at commit `2d678ab`. A handful of gists absorb
a disproportionate share of the resulting wrong fits ("magnet" gists): 4 originally confirmed (F-1370),
28 more found once J-1001/F-1384 extended the dry-run from D-0221's original 25-title sample to the full
remaining ~103 titles. Full picture: 128 flagged gists / 115 titles, 12,005 correct / 14,707 misfiled.
J-1033/F-1419 later fragment-level-characterized all 28 new magnets (3,657 fragments): 0 show a live or
structurally different collision under the already-fixed predicate — all pre-fix historical residue.
Clearing `chapter_id` (→ NULL) is the module's own documented reversible undo; a cleared fragment simply
re-enters ordinary recall until `sweep()` next re-files it correctly.

**Status — D-0221, ruled and reopened three times:** ruling 1 (2026-09-14) asked for a hand-reviewed
sample first — met by F-1370/J-0993. Ruling 2 authorized capped, skip-untagged batches — reopened when
J-1001/F-1384's fuller sweep found a materially larger scope and far more magnet gists than anticipated.
Ruling 3 ("proceed, extra care on ALL magnets", 2026-09-15T00:45:52) was itself reopened within hours
when J-1015 found the one already-prepared batch (About You Second Edition, 8 fragments, `J-1008`) sits
under gists that are themselves confirmed magnets — open question: does a batch whose specific target
`fragment_id`s were already individually hand-reviewed still need a fresh separate-review pass, or is it
already exempt? Full ruling/defeater/reopen text: `decide.py show D-0221`. **Zero live writes anywhere in
this investigation to date** — every session has independently reconfirmed `nascence.db`'s own
`LastWriteTime` unchanged since 2026-09-13 10:24:19, most recently J-1015/F-1414. J-1008's own
`job_queue.jsonl` record still carries a stale `"plan": "world_store_write_fence"` tag — `job_queue.py`
has no CLI facility to retag a job's plan field, and this project's rule against hand-editing `.jsonl`
stores applies, so it was left, flagged rather than hand-fixed (matching J-1008's own original choice).

**Next real step:** the founder's ruling on D-0221's open sub-question, then (once permission and ruling
both hold) actually running the first prepared batch.
