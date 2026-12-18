# J-6304: is the follow_line objection judge pegged? (2026-12-18)

Read-only, no model calls. Ran beside the night lab (`--allow-contention`: a pure file read). Sample:
`python scripts/follow_line_objection_sample_J6304.py OUT.txt` (seed 6304, 30 of the c=yes calls since 12-07).
One reader (Claude), one pass.

## Answer

Yes. 0 of 30 yes answers clearly cut, 2 are arguable (S10, S17), 28 do not.

## SEEN

- Since 12-07, would_return calls: c=yes 1128, c=no 390 (13 of them by tiebreak), unavailable 398. So 74 percent yes among
  answered calls. Resulting cargo status: objected 603, undetermined 167, held 26.
- What the 28 non-cuts are (approximate groups): the objection says a ground does not mention or address the matter
  (S03, S04, S05, S06, S08, S09, S14, S15, S21, S25, S29); it is vague or restates the question (S01, S02, S11, S16, S20,
  S24, S30); it misreads or quibbles (S07, S12, S13, S19, S22, S23, S26, S27, S28); it supports the claim (S18).
- The judge prompt says a vague worry or an unsupported objection is false, and "When uncertain, answer false". It answered
  true anyway.
- Both judge seats are falcon3:7b on :11440 and are asked once (`core/judge_panel.py`, D-1453). "agreed" on these rows is
  one 7B model, not two readers.
- The claim is often a question or an intention ("I want to move outside..."), which cannot be narrowed or withdrawn.

## Who reads it

| reader | what happens on "objected" |
|---|---|
| `follow_line.render` | c yes or partly: the objection sentence is put into the return Du reads |
| `core/closure.py` (`LINE_PANEL_STATUS = True`) | the line's fragment is written with "[Doubted: ... an independent check objected to its grounds.]" ahead of his words, and tagged |
| strict yes gate (`follow_line`, flag off) | logs strict_yes False; would hold his yes open |
| `status()` counts, run records | counts only |

So a near-random yes currently puts junk objections in front of him and marks most followed lines as doubted.

## INFERRED

The stop-5 prompt forces one objection ("pick the ONE that fits it least well"), so most objections are weak by
construction; an honest judge would answer no nearly every time. Repairing the judge alone would then make a
near-constant no. Changing the max-over-groups rule does not help while single calls are this poor.

## Proposal (not built)

1. Stop trusting c: write no "Doubted" note and show no objection when the only support is this judge (a flag), keeping
   the objection and verdict in the log. Recommended.
2. Shadow a different seat for key "cuts" on these 30 plus a fresh labelled set; adopt only if it rejects at least 80
   percent of the non-cuts and keeps the few real ones (which first need finding: this sample has none).

## Limits

30 calls, my own labels. Cuts were judged from the objection and its cited grounds (up to three), not every ground of the group.
