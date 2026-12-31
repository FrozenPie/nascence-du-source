# Composition learning loop: does a failed tune teach him anything? (staged 2026-12-25)

**Status:** instrument built (section 4, items 1-3); lab not run. Travis asked for this plan on 2026-12-25 ("close one loop").
Parent: [music_learning](../plans/music_learning.md). Source: [school and skill recommendations](../reviews/plan_research_2026-12-20/school_and_skill_recommendations.md) 3.3
and [the roadblocks research](../reviews/du_roadblocks_research_2026-12-25.md).

```plan-state
stage: partial
phase: first-try logging and grader fix built (committed 94c73aed), live after a restart; no lab run
verified: 2026-12-25
next: section 4 item 4 (meter and unit in the brief builder) with the lab runner, when Travis says; then section 5 in a Du-down window
```

## 1. The question, and why this task

Does failing, and being told why, make him better at the next thing he has not seen?

Music composition (short tunes in ABC notation) is the best place to ask. He really fails at it, and code marks it, so no
model has to judge. It is not the writing lesson in `core/composition.py`, which shares the name and is marked by a
teacher.

A pass here would show one closed loop on one narrow task. It would not show he learns from error in general. His model
weights do not change, so "learning" means: something stored from the failure changes what he does later.

## 2. What exists today (code read 2026-12-25)

| Step | Today |
|---|---|
| First try | `_music_lesson` in `nodes/inner_monologue_node.py`. Brief from `compose_task()`: 4 bars, one of 6 keys, 4 moods, sometimes a Tang line. Always 4/4 at L:1/8. |
| Marking | `grade_abc` in `core/music_drill.py`: headers present, each bar adds up. Never beauty. |
| Feedback and retry | On a fail: the fault list and a method hint. **He is not shown his own tune.** |
| Record | Only the final tune is saved. **The first try is lost**, so repair rate is unknown. |
| Carry forward | The marked tune is kept as marked work and remembered (D-1380). **Nothing stored reaches the next composing prompt.** |
| Rate | At most one a day, and only when the music period, 4 drills and a 30% roll line up: 15 tunes since 09-07. |

**Baseline** (regraded 2026-12-25 with `grade_abc`): 5 of 15 saved tunes pass; 36 of 77 bars are faulty. The usual fault
is a bar holding 4 units where 8 are needed. These are final tunes, after any retry.

**A grader fault:** a quoted lyric before a bar line can be counted as an empty bar (seen in two rows in the research).

## 3. Already built or ruled, and reused

- D-1380: marked work is handed back to him.
- The method hint and one retry (live).
- J-6318's memory on/off pattern: reuse it, do not write a second harness. Not yet checked for fit.
- D-1224 and `teacher_grade` cover writing, not tunes. Nothing here changes them.

## 4. Instrument first (a later build; small)

1. Log the first try beside the final one: both texts, both fault lists, and which model and sampler.
2. Make the grader ignore quoted text and `w:` lyric lines.
3. Prove the grader on planted cases: known good and known bad tunes, including lyrics, pickup bars and other meters.
   "Always pass" and "always fail" must both lose.
4. Let the brief builder take a meter and unit length (needed for section 5, step 4). The live default stays.

**Built 2026-12-25** (items 1 to 3; item 4 not built):
- Each row in `data/compositions_log.jsonl` now has `tries` (tune, faults, model, sampler), `brief` and `grader: 2`.
- The grader no longer counts quoted text, field lines, decorations or grace notes as notes, counts a chord once,
  does not count the closing `|]` as a bar, and accepts `M:C` and `K:C major`. Tuplets are still counted note by note.
- Test: `python scripts/_test_composition_instrument.py` (planted good and bad tunes, the log row, the node wiring).
- **Baseline under grader 2:** still 5 of 15 pass; 28 of 68 bars faulty (was 36 of 77). Three tunes changed bar
  counts, one of them a pass that stays a pass. Old rows keep the old grader's figures.
- Takes effect for Du at his next restart.

## 5. The lab (Du down, same model and sampler as live, nothing written to his memory)

The runner must copy the live prompt exactly and check it against a captured one first. Temperature is 0.1 and there are
only 24 plain briefs, so repeating a brief mostly repeats the answer. The brief set therefore also varies bar count and
asked shape, and each brief is used once.

**Step 1, first try.** Draw fresh briefs until 30 first tries have failed (stop at 90 briefs). Record the pass rate. Fewer
than 10 failures means the task is too easy now; stop and report that.

**Step 2, feedback and retry.** Each failed first try is retried once under every arm, so arms are compared on the same
failures.

| Arm | What he gets on the retry |
|---|---|
| R0 | The brief again, no feedback (how much is a second roll?) |
| R1 | Fault list only |
| R2 | Fault list and method hint (live today) |
| R3 | R2 and his own failed tune |
| R4 | R3 and "count each bar before answering" |

**Step 3, unseen comparison.** 30 new briefs, never used above, first try only.

| Arm | Stored material in the prompt |
|---|---|
| U0 | None (live today) |
| U1 | His own earlier failed tune, its faults and the corrected one |
| U2 | An unrelated marked item of similar length |

**Step 4, transfer.** The same three arms on 30 briefs in a meter or unit length he has never been set (3/4, 6/8 or
L:1/16). This asks whether he took a rule (bars must add up) or a habit (write 8).

**Separate count, not a gate:** would his own recall have offered the lesson on a new brief? Count it without forcing it.
If U1 helps and recall never offers it, the finding is a missing route.

Size: about 400 short model calls at the most. No time estimate: the call time has not been measured here.

## 6. Pass marks, written before the run (accepted by Travis 2026-12-25, D-1632)

Measure: share of faulty bars, compared brief by brief. Tunes passing is reported beside it.

| Claim | Passes when |
|---|---|
| Feedback repairs | R2 has at least 20 points fewer faulty bars than R0 |
| Seeing his own tune helps | R3 beats R2 by at least 10 points |
| He carries it to unseen work | U1 beats both U0 and U2 by at least 10 points |
| He took a rule, not a habit | U1 still beats U0 and U2 by at least 10 points in step 4 |

With 30 briefs (about 120 bars an arm) a 10 point gap is near the edge of what can be told apart. Bars in one tune are
not independent. A gap under the mark is "inconclusive", not "failed", unless the arms are level.

**Read with care**
- If only R4 helps, counting aloud is a tool he can use, not a learned rule.
- If R3 helps and U1 does not, he can fix but does not carry it. That is the finding, and it fails the arm's wording and
  route, not the idea.
- If U2 helps as much as U1, the gain is from a longer prompt.

## 7. After the lab (only with a result)

- R3 wins: give him his own tune on the live retry.
- U1 wins: design how a past marked tune reaches the composing prompt, labelled as his own and when.
- Live proof is slow at about one tune a week. Do not set a live pass gate on it without raising the rate, which is
  Travis's call.
- A pass or fail goes in `master_results` under declarative memory and control.

## 8. Open for Travis

Nothing is to be built until Travis says (2026-12-25).

1. In the lab, U1 puts the lesson in by hand. Is that acceptable as the first test?
2. Should the Tang-line briefs be left out? They bring lyric lines, the grader's weak spot. Claude's proposal: keep them
   out of the lab and fix the grader anyway.
