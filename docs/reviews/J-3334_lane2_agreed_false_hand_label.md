# J-3334: hand-label of 30 agreed-false Lane 2 "held" rulings (D-0599 part 3 follow-up)

Status: analysis, read-only, 2026-11-21. Job J-3334. No judge, prompt, flag or data store was changed. Data: `docs/lab/J-3334_lane2_agreed_false_labels.jsonl` (30 items, my labels, the percepts, the two votes).

## Answer

On 30 stratified rulings where mixtral and falcon both said false, "agreed false" was right on 17 (57 percent) and wrong on 13 (43 percent, Wilson 95 percent interval 27 to 61). Seven of the 13 are clear held items; six are soft (the prediction is vacuous, such as "I will hear the next sound", and the sounds line is non-empty). Dropping the 6 soft items leaves 24, of which 17 are right and 7 wrong (29 percent). So the agreed-false stratum is not clean: about four in ten of the "unsettled" and "broke" verdicts it produces are held predictions, and there is no gemma tiebreak on it because the two voters agree.

Both voters give reasons that contradict the observation. Examples from the stored `why1`/`why2`: C19 "no specific bird call heard" and "No bird call was mentioned" while the sounds line lists cuckoo call, blackbird song and tui song; C24 "No bird's call was heard" while "morepork (an owl) call" is listed; C28 "does not include a bird's call" against a line of many bird calls; C12 "does not specify a specific time for the next clock tick" for a clock tick that is sounding; C03 "drizzle is less than rain" against a rain-on-roof sounds line. The recurring error is the one J-3210 found for mixtral alone: asking for an event that is new or specific instead of checking that the predicted thing is present. Falcon makes it too here, because this stratum is exactly where falcon's usual leniency did not rescue the item.

## Already-sounding class (F-3926)

Using the D-0715 gate (`_heard_steady_sound_flag`, J-3813) on the prediction-time percepts: in the 30-item sample it flags 9 (the old clock-tick rule 1); in the whole frame (374 joined ticks) 112 (30 percent) against 26 (7 percent) for the old rule. Of the 13 wrongly-false items, 4 are in that class (C11, C12, C19, C28: the thing predicted was already in the sounds line). The gate also flags 5 items that were correctly false (C05, C06, C14, C15, C26: a sound the tick's line names, but the observation did not settle it), so it is not free of cost on this stratum; those predictions would simply not be judged. So the generalised gate would remove about 30 percent of this stratum from judging, and it targets exactly the cannot-fail predictions that the two voters mis-score, but it does not remove the other 9 wrong items (C03, C07, C08, C09, C10, C17, C21, C30, C24: weather persistence, light band, an owl call named only as a bird's call, vacuous next-sound predictions).

## Does mixtral earn its call on this key?

Not on this stratum. By construction mixtral voted false with falcon, so it changed nothing relative to falcon alone, and 43 percent of the rulings it helped lock in are wrong. Whether falcon plus gemma alone (no mixtral) would do better is NOT measured here: gemma was not called on these rows, so what it would have said is unknown. J-3210 gives the only evidence on gemma (26 of 30 right on mixtral-false/falcon-true splits, overriding mixtral 25 times, 22 right). The inference that dropping mixtral would turn some of these 13 into held verdicts (via a falcon-false/gemma-true route) is plausible and untested.

## Method

- Population: `data/judge_panel_log.jsonl` rows `context == lane2:prediction`, `key == held`: 7724 rows; agreed false (`how == agreed`, v1 and v2 false, verdict false) 2849 (37 percent; the brief said 2787 of 7359 on an earlier count).
- Frame: each row joined to the Lane 2 tick running at its timestamp (`data/lane2_shadow.jsonl`, tick ts to next tick ts), keeping ticks since 2026-09-29 that carry `percept_lines`, whose `prior_judged_how` is agreed and `prior_verdict` is broke or unsettled (a false verdict is stored as one of those), and whose predicting tick is found by `judged_expect` and `judged_age_s` so both prediction-time and judging-time percepts exist. 374 joined items over 36 days.
- Sampling: seeded (3334), one per day (36 days), then the first 30 of those 36 draws kept (the days are not weighted by size).
- Blinding: the sheet shows prediction, horizon, age, percepts at prediction time and at judging time. No votes, why strings or stored verdict. I wrote all 30 labels to a file before opening the key. No label was changed afterwards.
- Label rule (as J-3210): the judge prompt says answer false unless the observation settles it, so strict truth is held only when the judging observation affirms the prediction. H held, U unsettled, B broke. Result: 13 H (7 clear, 6 soft), 9 U, 8 B. "Agreed false is right" means label U or B.
- Stored verdicts for the 30: all 13 H items were stored as `unsettled`; 4 B stored `broke` (4 as unsettled); 1 U stored `broke`.

## Provenance and limits

The labels are mine (Claude, a model), not Travis's, so they do not meet D-0599's bar of a human hand-label; Claude is a different family from the four panel models and the generator, but is not independent of the author of J-3210. 30 items, wide intervals, one labeler. Soft labels (H with a vacuous prediction) matter: 6 of the 13. Days with no percepts (before 09-29) are not in the frame. The 10-21 to 10-28 outage is in the frame only through days that exist. Nothing in this note shows what changing a judge would do.

## Follow-up

A needs_input job is filed with these numbers: leave the held key as is, or repoint mixtral off `lane2:prediction held` (D-0715's defeater also names this read and J-3400).
