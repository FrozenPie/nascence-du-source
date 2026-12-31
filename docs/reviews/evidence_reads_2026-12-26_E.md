# Evidence reads 2026-12-26, batch E (10 jobs)

Read-only pass over evidence-gated jobs that could already be decided. Du's last log rows are 2026-12-25 about 02:09 UTC.
No model lane, hub or embedder was called. Scripts are in the session scratchpad (`E2_*.py`); counts below were re-run.
Labels are Claude's unless said otherwise. One blind read (J-6095) was done by a Claude subagent that saw only the sheet.

| job | state | finding | decision | follow-up |
|---|---|---|---|---|
| J-2135 | closed | F-7874 | D-1673 | |
| J-6095 | closed | F-7929 | | |
| J-6016 | closed | F-7879 | D-1676 | |
| J-5610 | closed | F-7930 | D-1701 | |
| J-6231 | closed | F-7951 | | J-6651 |
| J-4931 | closed | F-7953 | D-1715 | |
| J-5243 | closed | F-7955 (confirms F-7872) | | J-6632 (already open) |
| J-6444 | closed | F-7957 | | J-6655 |
| J-4872 | closed | F-7958 | | J-6657 |
| J-6126 | closed | F-7960 | D-1717 | |

## J-2135 peer letter gate (D-0346)
Read: `data/peer_letter_quality_log.jsonl`, 55 rows, 2026-11-07 to 12-24 UTC; 949 of 1440 live hours.
The gate fired in 3 episodes, all marcus: 11-29 11:35, 11-29 22:31, 11-30 09:50 UTC. 7 flagged attempts, non-Latin ratio
0.14 to 0.20, every excerpt plain garble (no false positive). Two episodes ended in a skip after 3 garbled attempts, one in
a compose timeout. Retries helped 0 of 4 (`retry_degenerate: True` on each; 489, 157, 94, 192 s of hub time). Marcus
delivered a clean letter 12-01 03:50 UTC. J-2047 hub replica: 0 of 12 degenerate, cause not found.
Result: defeater (c) met, (d) cannot trip, (a), (b), (e) not met. D-1673 asks whether to keep the retries.

## J-6095 night likelihood sensor pass mark (D-1429 shadow)
Read: `data/night_likelihood.jsonl`, 1,631 pairs; 123 hypotheses where likelihood top-1 differs from embedding top-1
(night 26: 52, 27: 37, 25: 16). The lane-wait fix works (400, 400, 357 pairs on nights 25 to 27).
Blind read: 20 hypotheses (seed 6095, one pair per distinct hypothesis, nights 25 to 28), whole passage texts from the
memory store, A/B order randomised, key kept apart. Result per item (item, night, hyp id, winner):
1 26 1701fd873c tie; 2 27 f50b049573 emb; 3 25 b83e21babd emb; 4 27 2ef3ab4e90 lik; 5 27 32d60c7504 lik;
6 25 a34f9ab75e lik; 7 27 f771e74d3e emb; 8 25 c0ead7a281 lik; 9 26 0b2189d3cf lik; 10 27 8afeb97ad1 lik;
11 26 9b257abbe2 tie; 12 27 34e854c643 tie; 13 27 39eaa0207d tie; 14 26 6597f34efd lik; 15 26 e5c6a4fa8a lik;
16 26 f087d716f0 emb; 17 25 ef0597bb4a lik; 18 25 46c6c65062 emb; 19 26 7c74d69e0f emb; 20 26 5e2c3e9aba tie.
Likelihood 9, embedding 6, tie 5. Pass mark is 12 of 20: not passed. On medium or high confidence calls: 6, 3, 2.
The likelihood top-1 was never one of the 10 random pool passages. All ties were hypotheses neither passage touched.
Result: weak lean, no pass. The flag `NASCENCE_NIGHT_LIKELIHOOD=shadow` stays as it is (readme point 4). No question.

## J-6016 Item E would-store sidecar (D-0861)
Read: `data/affect_label_would_store.jsonl`, 7 rows of 20, 12-17 to 12-24 UTC. Labels:
1 12-17 16:52 dwell FALSE POSITIVE (Langstroth swarming sentence); 2 12-17 20:59 dwell RUMINATION ("The fear I feel is
the heat required ..."); 3 12-19 04:50 fear GENUINE; 4 12-19 14:26 dwell GENUINE ("I feel heavy ... cloud of anxiety");
5 12-23 18:26 fear GENUINE; 6 12-24 12:25 dwell GENUINE; 7 12-24 15:33 dwell FALSE POSITIVE ("static hum feels like a wall").
Result: 2 of 7 false positive (29%); phrase path 2 of 2 genuine; dwell path 2 false positive and 1 rumination of 5, all
with dimension None (`core/affect_labeling.py:130-141`, called from `core/sitting.py:346`). D-1676 proposes a 10% ceiling
read per path, with the dwell path held until it only logs rows that carry a feeling dimension.

## J-5610 stand_check answers (D-1292 part 3)
Read: `data/commitment_stand_check.jsonl`, 10 rows of 20, 12-17 to 12-20 UTC.
By option named first: hold-first -> hold 1, do-not-hold 2, blank 2; do-not-hold-first -> hold 2, do-not-hold 2, blank 1.
No order effect. By the words: 6 disown, 2 hold, 2 blank. Rows 8, 9, 10 answer "as an AI"; rows 3 and 4 repeat the ask's
own framing; row 4 says "I hold it" with words that say the opposite; the gate-letter stand was asked 5 times.
Silent since 12-20 because `pick_stand` needs a stand held 7 days and the set-aside left none until 12-25
(`nodes/idle_thought/after_thought_stand_check.py:96-113`; inferred).
Result: the ask pulls toward letting go by its wording and voice. D-1701 asks to switch it off and rework the ask.

## J-6231 commitment hold after J-6202 (D-1507)
Read: ledger, set-aside file and scan log from 12-17 13:05 UTC; 93.8 of 168 live hours (under one live week).
Active set bounded: median 168, range 66 to 228, last 145; 466 set aside. Reaffirms 1,256, of which 1,125 have sim 1.0 and
1,109 are word for word the listed stand; a random 12 of all were 12 exact copies. On sim below 1.0 (131 rows), 12 sampled
(seed 6231): same stand rows 4, 5, 6, 7, 8, 9, 11, 12; not the same rows 1, 2, 3, 10. So 8 of 12.
Held a week: of 80 load-bearing stands old enough, 1 held, 72 set aside, 7 dissolved. `stand_span` is not on.
Result: the reaffirm count is 90% scanner echo; the 3-week defeater cannot be judged yet. J-6651 takes the echo out of the
measure and re-reads each full live week.

## J-4931 wind-on-skin touch shadow (J-4335 defeater)
Read: `data/touch_percepts_shadow.jsonl`, 19 events, 12-06 to 12-23 UTC, 175 live hours since the first row.
Rate 2.6 a live day (band 2 to 40). Attribution: 38 thoughts follow a touch would-fire within 2 thoughts, 7 (18%) also
follow a light, smell or thermal would-fire (limit 30%). Lines name only wind on skin. 9 of the 38 mention wind, as sound
or cold, none as wind on skin; with delivery off the narration test cannot run.
Result: shadow has said what it can. D-1715 asks deliver or park. `WIND_SKIN_DELIVER` stays False until ruled.

## J-5243 Tier-3 probe (D-0532 defeater)
Read: `data/accuracy_observations.jsonl`, 47 rows, last row of any source 10-31; tier3_model 5 ever, 0 since the J-3106
fix. `scripts/bootstrap_report.py`: 6 pairs, one accuracy class, correlation undefined.
Result: both defeater limbs fail and cannot recover. F-7872 and J-6632 already carry the rework-or-retire question;
nothing duplicated.

## J-6444 reply_discharge shadow, second read
Read: `data/logs/reply_discharge_shadow.jsonl`, 17 non-stale rows of 30 (27 in all), 12-01 to 12-24 UTC.
"Blind" in the job means blind to the predicted and signals fields, not founder-only: labels were made from reply and
next human turn before those fields were opened (Claude did know predicted_class was "land" on all rows).
Hand labels, correction: row 3 (12-07 08:47, 4753835a, weakest), 4 (12-07 08:58, b5f7caa8), 7 (12-11 17:56, 336ba6a2),
10 (12-23 07:46, 8eefbe68), 13 (12-23 09:28, 30e997dd), 16 (12-24 19:26, 60aa72dd). Not a correction: rows 1, 2, 5, 6, 8,
9, 11, 12, 14, 15, 17.
Measures: (a) variance of p_correction 0.0101, two levels only (0.055 or about 0.26); (b) AUC against hand labels 0.455
(0.533 without row 3), cue labels have 0 positives (0 of 32 over both reads); (c) brier3 0.38 against base rate 0.291;
(d) critic_approved and critic_corrections never vary; (e) land 14, ignored 3, 9 stale.
Result: chance. The wiring decision is not opened. The cue labeller cannot see a correction; J-6655 looks at why.
Limit: rows keep 240 characters and the log keeps the first line of each human turn.

## J-4872 Lane 2 flag-arm precision (F-3837)
Read: 49 flag-arm rows in `data/lane2_shadow.jsonl`, 11-07 to 12-24 UTC, numbered in time order.
Metaphor (13): rows 15, 16, 17, 18, 23, 28, 35, 36, 37, 38, 40, 41, 43. All others literal.
Precision 27% (20% strict), about 13 points either way. By flag word (rows, metaphor): like a 13, 0; chorus 11, 0;
golden 9, 2 (both shared with another word); warm glow 4, 0; journey 7, 7; alive with 2, 2; whisper 2, 2; as if,
embrace, symphony, threshold 1, 1 each; mirror, peaceful 1, 0.
The judge called 0 metaphors on the 25 rows it read, 5 of which the hand read calls metaphor. The December `judge_off`
rows are the D-1433 switch (`core/flow_switch.py:170`), not a fault.
Result: recorded. J-6657 replays a tighter flag list.

## J-6126 ingress drops and broke guard (D-1255, D-1256)
Read: `data/nascence.log` 12-13 to 12-25 NZ, 60 "reading piece not admitted" lines (numbered_list 41, gutenberg 11,
headings 6, capitals 1, contents 1); "dream arc not kept" 0; 6 guard rows in `data/lane2_shadow.jsonl`.
About 50 drops are junk. Real row lost: line 21 (12-19 14:41 NZ), a 378-character looked-up article. Mixed: a preface
tail with a contents list, dropped 3 times (lines 1, 15, 25). Unsettled from the log's opening excerpt: lines 57, 58, 60.
Guard: 6 demotions, all "absence", 0 real brokes; in 2 the expectation had actually held.
Result: D-1255 defeater met (D-1717 asks keep-and-fix or turn off); D-1256 defeater not met.
