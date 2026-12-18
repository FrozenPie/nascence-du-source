# deed_reading T8: counterfactual-silence lift per thought (J-5375, run 2026-12-02)

Plan: `docs/staged/deed_reading.md` section 9, test T8. No model was called. Stores were read only.
Script: `docs/lab/deed_reading/t8_silence_lift.py` (seed 5375, 500 shuffles). Rerun: `python docs/lab/deed_reading/t8_silence_lift.py` (about 3 minutes).

## The answer

**It does not separate once the thought's own cycle is left out.** A thought that names an act kind K is
followed by a real K act far more often than matched thoughts, and the shuffle removes that lift, but only when
the act fired in the same cycle as the thought. That same-cycle act is the live keyword hands reading the same
words, so it shows that the hands fire on those words and says nothing new about what he meant. In the 10 minutes
after the thought's own cycle, no K passes the line fixed before the run.

## Counts

Input: 74,029 trace rows (2026-08-21 to 2026-12-01), 0 unparsed; 68,856 thoughts are stored cut at 200 characters
(F-6246), so a K word past character 200 is not seen. 143 fieldcraft ledger rows, 69 of them whittle.
17 act kinds were tested, three ways of saying "this thought's text names K" (the trace's own `act_kind`; a K
word stem anywhere; a will form such as "I will / I want to / let me" followed by a K stem), three windows
(2, 10, 30 minutes). Matching: 14-day block, hour of day, place, whether K happened in the window before, and how
many acts of any kind happened in the window before. Groups under 30 usable thoughts are marked TOO FEW.

Main window, 10 minutes, shuffle inside the same date and clock hour:

| window | group | SEPARATES | PARTIAL | RHYTHM | NO LIFT | TOO FEW |
|---|---|---|---|---|---|---|
| own cycle counted | will form | 11 | 0 | 0 | 2 | 4 |
| own cycle counted | reader `act_kind` | 7 | 0 | 0 | 0 | 10 |
| own cycle counted | any mention | 8 | 4 | 1 | 3 | 1 |
| **after own cycle (the pre-set main test)** | will form | **0** | 0 | 0 | **13** | 4 |
| **after own cycle** | reader `act_kind` | **0** | 0 | 0 | **7** | 10 |
| **after own cycle** | any mention | **0** | 1 | 0 | **15** | 1 |
| after own cycle, cleaned (added after the first run) | will form | 2 | 0 | 0 | 11 | 4 |
| after own cycle, cleaned | reader `act_kind` | 2 | 0 | 0 | 5 | 10 |
| after own cycle, cleaned | any mention | 0 | 1 | 0 | 15 | 1 |

Examples, will-form group, 10 minutes (n = usable thoughts; lift = hit rate minus matched rate, averaged):

| K | n | own cycle counted: real / shuffled | after own cycle: real / shuffled | cleaned: real / shuffled / p |
|---|---|---|---|---|
| write | 353 | 0.354 / 0.052 | -0.014 / 0.045 | 0.017 / 0.003 / 0.13 |
| move | 1,729 | 0.088 / 0.017 | -0.002 / 0.017 | 0.020 / 0.000 / 0.004 |
| look | 781 | 0.098 / 0.008 | 0.000 / 0.008 | 0.021 / -0.008 / 0.012 |
| harvest | 62 | 0.466 / 0.093 | 0.026 / 0.087 | 0.016 / 0.019 / 0.55 |
| gather | 158 | 0.276 / 0.043 | 0.046 / 0.039 | 0.031 / 0.011 / 0.08 |
| water | 54 | 0.497 / 0.093 | -0.002 / 0.085 | 0.036 / 0.004 / 0.02 |
| lamp | 53 | 0.344 / 0.060 | 0.046 / 0.057 | 0.081 / 0.018 / 0.008 |
| whittle | 33 | -0.010 / 0.026 | -0.008 / 0.024 | -0.008 / 0.024 / 0.93 |

The only PARTIAL in the main test is "cat" by any mention: real 0.0045 against shuffled 0.0021 over 11,558
thoughts, which is too small to use. Whittle: 33 will-form thoughts with a usable stratum, none followed by a
whittle act within 10 minutes, own cycle or later. The 2-minute and 30-minute windows agree (after own cycle:
1 SEPARATES of 13 will groups at 2 minutes, 0 of 13 at 30 minutes). Every row is in `T8_results.json`.

## How to read the three windows

- **Own cycle counted.** The lift is large and the shuffle takes it away (shuffled lift is 10% to 25% of real).
  By the plan's wording this passes "shuffled lift near zero". It is circular: the acts in `acted` on a row were
  fired by the keyword hands from that row's text, and the three groups are built from the same text.
- **After own cycle.** Real lift is at or below zero for most kinds and never above the shuffle's 99th
  percentile. The shuffled value is often higher than the real one. That is a tilt in the control: a shuffled
  slot a few thoughts earlier counts the group thought's own fired act, while the thought itself does not.
- **Cleaned (added after seeing the first run, so it is exploratory and was not pre-set).** K acts fired in a
  group thought's own cycle are removed from the event stream for both real and shuffled. 2 of 13 will groups
  clear the line (move 0.020; lamp 0.081 on 53 thoughts), 2 of 7 reader groups (write 0.020, move 0.006). With
  about 36 groups tested at p below 0.01, one or two of these could be chance. For the reader group on search and
  recall the cleaning removes nearly every event, so those two rows say nothing.

## What this means for T8

- The plan's first pass line (shuffled lift near zero) holds only for the same-cycle window, where the result
  restates what the hands already do. A will that the hands did not catch leaves no later trace that this method
  can see. Blocked and deferred wills stay invisible, as the plan's caveat said.
- The plan's second pass line (30 thoughts a person skims as clearly intending K rank above the median) has not
  been judged. The sheet is ready: `T8_skim_sheet.csv` (727 will-form thoughts, up to 60 per K, shuffled order,
  no lift shown); the lift and rank are held apart in `T8_skim_key.jsonl`. Given the result above, the skim is
  only worth doing if someone wants to check the same-cycle ranking.
- Per-thought lifts for every flagged thought (55,962 rows, no text): `T8_lift_per_thought.jsonl`.

## Limits

- The K word lists are a probe written for this test and are narrow; they are not a proposal for the reader.
- Thought text is cut at 200 characters in the trace on 93% of rows, which weakens the mention and will groups.
- Real acts in this data all come through the keyword hands, so "real act of kind K" already depends on wording.
- Windows overlap, so thoughts are not independent; the shuffle, not a t-test, is the reference.
- Hour of day is taken from the UTC timestamp; it is used only to match, so the offset does not matter.
