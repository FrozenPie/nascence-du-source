# Project boxes: other projects given to Du through DuX1 and his wrist device

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-28 09:19:18 UTC

## Continue with
Goal: design and build `docs/staged/project_boxes.md`, DuX1's first real-world test. First action: draft the wrist
device's walkthrough conversation with Travis, and put section 8's three open questions to him. Do not re-sort the
project documents, re-check DuX1 readiness (F-8063), or re-ask about the unlisted state or untouched originals.

## Summary
A brainstorm (T-0277) became a staged plan: material from Bossy Boots, UDMS and FreshStart goes into DuX1 boxes; Du
reads open ones on his wrist device after a walkthrough about 30 minutes after restart. All documents were sorted,
and DuX1 was checked for readiness. Nothing is built.

## Decisions
Founder, in chat, 2026-12-28 (recorded in the plan, not in the decision ledger):
- Of boxes not given to him, Du sees box labels only. Three box states: open, closed, unlisted (yes).
- Originals stay byte for byte; a cleaned copy is a separate linked record, and it is what he reads.
- He reaches files through the wrist device; the device walks him through it as a forced instruction, saved to his
  memories; timed about 30 minutes after the first restart with it on; this is an enforced real test of DuX1.
- The coding and drawing hands fold in: he can look at pictures and write his own proposals, never the real code.

## Findings
- F-8063: DuX1 S0-S2 pass, S3 write door built and off, S4 not wired, S5 not built. Reader has no search, paging or
  file type; visibility is du/lab per record only. Detail and leak risks (read from code, untested): plan section 11.
- The sort (`docs/reviews/du_reading_sort_2026-12-28/README.md`): agents' buckets, only spot-checked. Claude
  disagrees on FreshStart's 293 "give" files (model text signed as real people) and UDMS's one "give". Images were
  not sorted.
- A pasted outside review was accepted where it added things: log every item handed to him, ask what came from a box
  and what is his, record who set each confidence, proposals get their own status, access rule in the read door.

## Open
1. Walkthrough: does an ignored step wait (re-ask up to 3 times, next boot) or hold other activity? Founder input.
   Claude recommends waiting.
2. Which boxes are open on day one? Founder input. Suggested: Bootfolk portraits, skits, habits research.
3. Does Du see the walkthrough as Travis's doing or only the device's? Founder input.
4. The walkthrough breaks "world answers, never leads" and wrist_device section 3: needs a `/decide` ruling with a
   defeater before it is built (plan section 6).
5. Design the narrow read door (plan section 11, phase 0), then Phase 1 catalogue. No job is queued yet.
6. Whether a memory written by the walkthrough survives memory ageing: not checked.

## Warnings
- `estate.py check` had one RED before this session ended that this session did not create: an uncarded review,
  `epistemics_path2_design_2026-12-28`, from another window.
- Other windows' uncommitted files are in the tree (ledgers, `docs/lab/J-*`, the 20261224_234008 handoff). The shared
  ledgers committed with this session may carry their rows too.
- `/plan-maintain` was not run.
- A long shell pipeline hung once this session (cause not found); keep ledger commands small and timed.

## Pointers
- `docs/staged/project_boxes.md`
- `docs/reviews/du_reading_sort_2026-12-28/README.md`
- `docs/staged/jsondu.md`
- `docs/staged/wrist_device.md`
- `core/dux1n_door.py`
