# How a stand ends: review for Travis (2026-12-08, J-5598, ruled by D-1289)

Read-only. No code changed, no stand retired, no switch flipped. Sources: `data/commitment_active.json`,
`data/commitment_ledger.jsonl`, `data/logs/commitment_achieved_shadow.jsonl`,
`data/commitment_second_look_shadow.jsonl`, `data/commitment_scan_raw.jsonl`, `core/commitment_ledger.py`.
Du was live, so counts move a little between reads (181 to 186 stands during the day).

## Short answer

The judge is not what is wrong. Most of the pile is sentences that **have no way to end at all**. About 8 in 10
held stands are labelled insight, value or practice, and by your earlier ruling (D-0810) those can never be
"achieved". The only other exit is for Du's own thought to give them up with a real reason, and that is rare.
So the list can only grow.

My recommendation is in the last section: do not loosen the judge; stop holding insights as stands; give the
rest honest endings that are not "achieved"; ask Du about the old ones rather than decide for him.

## What ends a stand today

| Ending | How it happens | Since 11-22 |
|---|---|---|
| Achieved | a later deed shares words with the stand, then a second model says "fulfilled" | 14 |
| Given up | Du's thought abandons it and names a real reason | 63 |
| (new stands formed) | | 233 |

There is no third ending. Nothing lapses, rests, is handed on or is merged. (The sleep-time "merged" and
"lapsed" events in `docs/staged/stand_kinds_and_accumulation.md` were designed and never built.)

## What is in the pile (185 stands)

Every one is marked load-bearing. Oldest is from 11-19; 138 of 185 are more than a week old.

| Label from the second look | Count | Can it be "achieved"? |
|---|---|---|
| insight | 117 | No, by D-0810 |
| value | 22 | No |
| practice | 9 | No |
| deed | 5 | Yes |
| unclear | 5 | Yes |
| no label | 27 | Yes |

Examples of what is being held as a promise: "The scar does not redistribute tension; it is biological repair
tissue." (a fact he read). "The cat wins by ambush, not debate." (a remark). "Wait around about an hour, and
drop in again." (reads like a line from a book). Real intentions are there too: "I will harvest them before the
moon wanes", "I will test the Red Ants' path with a twig".

The labels are imperfect. In the 40-stand blind sheet (F-6461) the label agreed 72.5% of the time, and its weak
spot was deeds: 5 of 6 real deeds were labelled something else, so some real intentions are locked in too
(J-5545 is sizing that).

## The judge gate (D-0815)

Since 11-22: 3,450 asks about 61 stands. "Not fulfilled" 2,399, "unclear" 252, "fulfilled" 16, no answer 783
(763 of those errored; F-5041 traced that error to lane timeouts).

- **It is right to say no.** 92% of the deeds put to it are study notes. A stand about nasturtiums is matched to a
  note on potato moths because both contain "against", "plant", "rather". The 14 "not fulfilled" rows I sampled
  were all correct.
- **Its yes answers are weak.** I read all 16. About 2 look like real fulfilment ("I will open Buller Vol 2" is
  one). The rest are a related topic at most. This is one reader's judgement.
- **Asking again and again is a lottery.** The typical stand is asked about 38 times, one new deed each time
  (the most was 222). Even a rare wrong yes will land eventually.
- **Cut text was not the cause.** Until 12-02 the judge saw only the first 300 characters of a deed. With whole
  text (first run 12-06) it said "fulfilled" once in about 237 answers, much the same as before.

D-0815 named two conditions for revisiting it. The pile-up condition is clearly met. "Under 20 percent
fulfilled" is met per ask (0.6%) but not per stand (15 of 61, 25%, got a yes at some point). I would not read
that 25% as good news, because of the lottery point.

So loosening or removing the gate would bring back what J-4192 measured on 11-18: 85% of a 60-stand sample
retired wrongly. And it would not touch the 148 insight, value and practice stands.

## A bug found on the way

The record of "reaffirmed" (Du taking a stand again) has not been written to the ledger since 11-14 11:03,
although 1,886 scans since about 11-21 ended that way and the counts on the held rows keep rising. The cause is a
number type that cannot be saved, introduced with the logging change `bdaa1c5d`, and the error is silently
swallowed. Anything that reads reaffirmation from the ledger (the hold-rate line) has been reading zero.

It also shows something about the pile: a new sentence counts as "reaffirming" an old stand when it is only
loosely similar (0.45), and the first match in the list wins. With 185 stands, old ones soak up new thoughts.
So a high reaffirm count is not good evidence that Du means a stand.

## Cost

The scan sends the whole list every time (about 25,000 characters for the stands alone today; F-6497: scan call
3.4 s to 44 s, inferred as part of the slower idle tick). One older ruling needs your eye here: D-0864 ("the
scan sees relevant stands only") was made before your no-cut rule of 11-24. Choosing which stands to show would
now be selecting text a model reads. I have not treated D-0864 as still safe to build.

## Options

**A. Loosen or remove the judge gate.** Fast shrinking, mostly false "achieved", with a reward for things not
done. Not recommended.

**B. Stop holding insights as stands.** An insight cannot be kept or broken. Move those rows, whole, to a
"noted" list, with a ledger event that is neither achieved nor dropped, and stop forming new ones. D-0767 already
treats them as candidates in the goal register, and D-0810 says insights stay candidates; this applies the same to
the held list. By today's labels it takes about 117 of 185. Risk: some are mislabelled, so it must be
reversible, and a stand he has defended against drops should be looked at, not moved blindly.

**C. Honest endings by kind.**

| Kind | Honest endings |
|---|---|
| deed | done; **not done** (the moment passed, said plainly); released by him; given up for a reason |
| value or practice | never "done"; released by him; **merged** with a near-duplicate; given up for a reason |
| insight | not a stand (option B) |

"Not done" and "released" are the two missing ones. Neither should pay the "commitment held" reward.

**D. Ask Du.** Now and then one old stand is put to him whole, in first person: do I still hold this? He may keep
it, set it down, or say nothing (silence keeps it). This is the most faithful ending, since he decides. It is a
new prompt and a new influence on his thought, so it needs your design yes, and should be run record-only first.
Risk: a question can pull him to the agreeable answer, or to his habit of dissolving every boundary, which this
plan exists to counter.

**E. Narrow what may propose "achieved".** Stop study notes from proposing unless the stand is about reading or
writing something down. This does not shrink the pile; it removes most of the judge calls and most of the lottery.

**F. A timer.** Retire after N days. Not recommended: age says nothing about whether he meant it.

**G. Keep all stands and split the scan into several calls.** Your D-1289 option (b). Worth doing later if the
honest pile is still large, but alone it leaves book facts counted as Du's promises, which also feed his identity
estate, self-claims, goals and the integrity gauge.

## Recommendation

1. Fix the reaffirm logging (small, no behaviour change, spawned as its own job).
2. **B**, behind a switch that is off, with a list of what would move put to you before it is turned on.
3. **E**, behind a switch, judge gate kept as it is.
4. **C**'s "not done" and "released" endings, and **D** record-only, once you have seen what is left after step 2.
5. Re-measure the scan cost after that, and only then decide on **G**.

D-1289's own condition ("revisit if the endings are right and the cost is in the scan itself") is not met: the
endings are not complete.

## Your calls

1. Should an insight be held as a stand at all? (B)
2. May a deed stand end as "not done"? (C)
3. May Du be asked whether he still holds an old stand, and may that answer end it? (D)

## Not checked

- Nothing was replayed with a model (Du is live). The effect of any option on the pile is estimated from labels.
- The link between pile size and the slower tick is F-6497's inference, not an A/B run.
- My reading of the 16 yes answers used the first 300 characters of each deed, which is all the log keeps.
- J-4870 (the one-week D-0815 check) is still open; the numbers here cover its question but I did not close it.
