# Follow Line: stricter settle (proposal, staged, J-4029 / F-4720)

Status: BUILT, shadow flag ON since 11-21 (J-4056: settle_overlap() in core/follow_line.py, SETTLE_OVERLAP_SHADOW=True, D-0945). Offline replay done (J-4279); a live gate awaits a second reader (J-4983) and a founder ruling.

```plan-state
stage: superseded
phase: SETTLE_OVERLAP_SHADOW True (D-0945), log-only; 197 settle_overlap rows by 12-08; Claude hand-grade of 35 held-out rows meets both criteria (F-5685)
verified: 2026-12-08
next: Folded into follow_line 2026-12-08 (founder).
```


## Problem
A line closes (resolved=yes, closure_how=ok) when Du's own idle-thought JSON self-reports settled=yes. Hand grading J-4029: about 48% of
48 closures (Wilson 34-62%) do not answer or engage the question; 33% of sampled logged-yes rows likewise. See docs/lab/J-4029_hand_grade_results.md.

## Proposal (flag-OFF, shadow first)
1. Content-overlap gate: closure only if the thought shares content terms with the question text or its returned text
   (lemmatised noun/verb overlap >= threshold, stoplist for tide/cat/silence etc. recurring set pieces). Else log would_not_close, keep line open.
2. Optional second judge (different family from the generator, e.g. gemma4 on a judge hub) used only in shadow to compare against the overlap gate; not on the hot path.
3. Shadow row fields: overlap score, gate verdict, original verdict. Promotion read: against the 48 hand grades (target: gate rejects >= 70% of the 23 hand-no
   while keeping >= 80% of the 14 hand-yes).
4. Check the prompt registry (follow_line settle prompt) if any prompt text changes.

## Open question for the founder
Is a falsely closed line costly (line dropped) or cheap? Decide only if the build job is spawned.

## Current State
- **2026-12-08**: J-4983: blind sheet and scorer ready (docs/lab/J-4983_data/blind_sheet.md); waits on Travis labels or a non-Claude reader with Du down

- **2026-11-26** (F-5685): J-4933: Claude hand-grade of 35 held-out settle_overlap rows: rejects 12/14 hand-no, keeps 10/11 hand-yes (criteria met; single Claude grader, Travis/second read still owed before any live-gate ruling)
- **2026-11-21** (F-5087): Flipped SETTLE_OVERLAP_SHADOW to True in core/follow_line.py per D-0945 (travis, 2026-11-20): log-only, appends settle_overlap rows, closes nothing; a live gate is a separate ruling. Verified: flag read at follow_line.py settle path (called, not write-only); import/settle_overlap check passed from a throwaway HEAD worktree. Takes effect at next Du boot.

- **2026-11-21** (F-5370): J-4575 live read (HARDEN_V2B, plan slug follow_line has no doc): WHY first-person 56.8% vs 49.5% baseline, starts-with-I 51% vs 45% (replay said 80%); consequence restate 5.5% vs 10.7%. Flag stays True; replay J-4594.
- **2026-11-18** (F-5087): J-4279 offline replay: settle_overlap meets both promotion criteria at thresholds 0.13-0.16 (0.15: rejects 21/23 hand-no, keeps 12/14 hand-yes); in-sample, narrow band. Script scripts/settle_overlap_replay_J4279.py.

