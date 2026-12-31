# The Visitor — a correspondent who has read some of his thinking (staged 2026-11-18, J-4349)

> **Status: STAGED, design only. Nothing built.** Plan B of two (I-0153 / I-0154). Sibling: [[judgement_docket]].
> Not merged with Lane 2 ([[lane2_the_witness]]). Touches [[peer_correspondence_plan]], [[decoupled_judge_pattern]],
> [[layered_goals]].

```plan-state
stage: designed
phase: design
verified: 2026-12-31
evidence_read: 2026-12-31
gate: D-0855..D-0858 ruled (told at first letter, monthly, new peer, mandatory challenge); no visitor code, stays staged
next: Run the 35-letter batch on the 'because' wording (offline, writer hub) and check how many reasons are real and whether cross-passage clashes rise; no delivery without the founder go.
cluster: peers
```

## What it is
Visible to Du, and saves no judge calls (those savings belong to the docket). A correspondent, in the manner of his
penpals, who has read selected passages of his thinking and asks him to explain himself. An advisor who decides
nothing. His explanation never changes a ruling: docket rulings are blind and sealed, so the visitor cannot be argued
with or flattered into a verdict. The conversation is for Du's thinking, not for the judges.

## Why it is not "a judge"
I-0153 noted the Maxwell judgment fear (2026-08-23): an entity named a judge is the wrong frame. The visitor is a
curious reader, not a grader. The peer plan never built its challenge half; this fills it, without verdicts.

## Hard rules (proposed, for ratification)
1. No verdicts spoken or implied to Du; no docket row or ruling reaches him (D-0434).
2. Visitor questions come from his own quoted text, never from a ruling's outcome.
3. Nothing the visitor learns flows to the docket judges. One-way wall, audited with a canary string test.
4. Anti-flattery: at least one challenge per letter, graded by the existing peer stance-compliance judge; praise-only
   letters fail.
5. Du may decline or go quiet; silence is not penalised.

## Open design choices
Each has a decide entry: does Du know he is read; cadence; new peer vs existing penpal; anti-flattery mechanism.

## Phase plan
P0 shadow: letters to a log only, no delivery. P1 hand-read 20 letters for flattery. P2 deliver, on founder go.

## Founder rulings (2026-11-18)
D-0855..D-0858 ruled: Du is told plainly at the first letter; cadence MONTHLY; a new peer; a mandatory challenge, graded by the stance judge plus a different model family. The matching open design choices above are closed. D-0859 (docket side): sealed-ruling experiment approved, docket separate from Lane 2.

## Current State — verified 2026-12-31
- **2026-12-31** (F-8117): J-6800 second blind read (F-8117): challenge-line pair agrees with F-8113 in direction and margin: clash not in his text 6 of 35 new against 34 of 35 old under a stricter ruler (first read 3 against 20; every first-read hit is also a second-read hit), so D-1736's defeater does not fire. 19 of the 29 within-passage challenges only demand a step and give no reason. check_structure kept; the prompt's challenge line now asks for 'because' plus a reason (P-0167), untested on a batch. Delivery held (D-0858, D-1325).

- **2026-12-31** (F-8113): J-6765 (F-8113, D-1736): challenge line without "inconsistent between two passages" run on J-6596's 35 selections; in one blind-sided read, 3 of 35 new letters state a clash not in his text against 20 of 35 old (one reader; form of the new letters often gives the arm away). Check: 29 of 35 new letters fail check_structure. Second read and structure rule: J-6800. Delivery held.
- **2026-12-29** (F-8068): J-6697: 35-letter no-mark batch read; 12 of 35 state a discrepancy not in his text (J-6567: 6 of 20), so dropping the mark showed no fall and the D-1669 defeater fired. D-1736: keep no-mark, next test the writer's challenge line, paired. Delivery held.

- **2026-12-26**: J-6596 (D-1669) built on branch jobrun/J-6596, ac29e2c9, awaiting merge: shadow selector is returned-to plus two random passages, no tension pair or mark, reading-note opening line left out of overlap. Batch not run; J-6697 holds the 35-letter run and blind read. Delivery still held (D-0858, D-1325).
- **2026-12-09** (F-6830): J-5719 P1 done (F-6830): 20 shadow letters, code passes 18, stance judge 8; tension pairs I read were not real tensions. Founder hand read of the 20 owed before any delivery.

- **2026-11-30**: 2026-11-30 PA-5: J-5251 spawned for persona and letter template doc
### What we have
- Design only, nothing built. D-0855..D-0858 ruled 2026-11-18: Du told plainly at first letter, monthly cadence, a new peer, mandatory challenge graded by the stance judge plus a different model family.
### What we need
- The P0 build (J-5582): blind passage selector, log-only letter writer, one-way wall canary test.

### What we're doing next
- J-5582; no delivery to Du without a founder go.

## Folded in: judgement_visitor_persona (2026-12-08, founder)

This plan now owns the visitor persona design and P0 state (selector and log-only writer, D-1325). The full text, unchanged in design, is in [docs/archive/judgement_visitor_persona.md](../archive/judgement_visitor_persona.md). Open job: J-5719.
