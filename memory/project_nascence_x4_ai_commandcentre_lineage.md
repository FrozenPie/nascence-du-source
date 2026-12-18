---
name: project-nascence-x4-ai-commandcentre-lineage
description: The predecessor chain behind FreshStart's ABF Pillars traces to a real, versioned project c:\X4-AI-CommandCentre (V1 dated 2026-03-12), absorbed into TheFates, partly surviving today at D:\AI stuff\Merged.
metadata:
  type: project
  originSessionId: be7b0232-e3ca-49ce-b843-f9179dd994ac
  sessionStarted: 2026-08-24
  modified: 2026-08-23T13:15:30.950Z
---

Deep-lineage fact-file split out of [[project-nascence-abf-pillars-archaeology]]'s round 2, so the
lineage claim is its own addressable node rather than buried in a longer narrative.

**The chain, oldest to newest, as currently evidenced:** `c:\X4-AI-CommandCentre` (real, versioned —
a `V1` folder exists, dated 2026-03-12 per a surviving directory snapshot) → absorbed into
`c:\TheFates\InTray\OldAI\` (as `X4-AI-CommandCentreV1`, `X4-AI-CommandCentreV2`, and a third
near-identical copy under `Genesis\Multiverse\Hearth\`) → `TheFates` itself apparently renamed
mid-migration to `C:\Dimension13` (only ever seen as a migration script's string-replace target,
never confirmed complete) → FreshStart's own `core/lib/abf/` + `scripts/legacy/` arrive 2026-03-18
through 03-20, carrying `TheFates` attribution comments.

**Neither `C:\TheFates` nor `C:\Dimension13` nor `c:\X4-AI-CommandCentre` exists anywhere on this
machine today** — all three `Test-Path` false. But a large fraction of what TheFates absorbed
physically survives at **`D:\AI stuff\Merged\`**, discovered via `D:\AI stuff\Merged\
full_manifest.csv` — a 267,417-row `Get-ChildItem` export, apparently taken of `C:\TheFates` before
it was deleted. This corrected a wrong first-pass assumption ("nothing of TheFates survives") —
treat that manifest as the first stop for any future dig into this lineage, not an assumption to
repeat.

**Where "Titan" came from:** `Mines of Titan` is a real 1994 MS-DOS game (`TITAN.EXE` + `.OVL`
overlay files + `.DAT` disk data, all surviving at `D:\AI stuff\Merged\contractors_shed\Mines of
Titan\`, dated 2026-03-11 01:06:59 AM — the new earliest-dated artifact across both ABF and Ghost
Index digs). It was used as real compression benchmark data alongside MS-DOS 6.22 install media —
the benchmark's name almost certainly stuck to the compression engine itself (Titan Forge / Titan
Engine / Titan Lab), not the other way around. A `personas/the_contractor/correspondence/Mines of
Titan/` folder holds an identical copy — whether "the_contractor" was written as this work's
in-fiction owner is unresolved (see [[project-nascence-titan-final-recovery]] question list).

**Deliberately not chased, flagged for the ghost-index thread instead:** `X4-AI-CommandCentre`'s own
`village_root`, `CHRONICLE.md`, and `Entities\Inhabitants` are the same vocabulary
`ghost_index.py`'s own unresolved attribution names ("Ported from X4-AI village_root/.library/
ghost_index/ concept" — see [[project_nascence_session_handoff_20260823_124347_ghost-index-archaeology]],
still-open finding F-0003). This session's manifest grep for `.library` turned up
`Library_Manifold_Alpha.library.abf`/`.library.ply` (89MB+15MB, `Research_Room_1\public\manifold\`)
— a `.library`-suffixed *file*, not the `.library/ghost_index/` *folder* Ghost Index's own dig went
looking for, so this doesn't resolve F-0003 outright. Founder's explicit instruction (2026-08-24):
leave this as a pointer for the *next* Ghost Index dig, don't cross into its territory from the
Pillars side.

Full narrative and all findings: `C:\FreshStart\docs\archaeology\abf_pillars.md` §5-6.
Open questions this fact-file feeds: see [[project-nascence-abf-pillars-archaeology]] for the linked
idea-log entries (I-0007 through I-0014).
