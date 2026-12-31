# The gates that were met and unread: what each read found (J-6516, 2026-12-25)

Source list: `docs/reviews/gate_arrival_rates_2026-12-25.md` (F-7727). It counts 12 met gates; one is A3 (J-5283, already
done), so 11 jobs were open. All reads below are of stored logs only. Du was running. No model was called, nothing
was written under `data/`. Scripts used are in the session scratchpad, named `J-6516_*.py`.

## One line per job

| Job | Result | State after |
|---|---|---|
| J-6344 | Judge seat :11440 unavailable share: 8 traffic days in a row under 10 pct (12-10 to 12-21). Defeater met, Phase 0 is moot. 12-23 was 11.0 pct (34 of 310). | closed |
| J-3690 | 2 speaker-boundary vetoes in 48 days, 0 at solidify, 11 probations opened. Too few to ask about narrowing the rule. | closed |
| J-4307 | 109 new Executive rows after line 5557, 0 with a PERCEIVE block. Waiting cannot meet this gate. | closed, J-6435 owns the test |
| J-5369 | FAIL. 170 of 259 cause lines never fired in 197 live hours while their places fired. D-1174 defeater hit. | closed, follow-up spawned |
| J-5376 | Model re-answers of a repeated question fell from 82.0 pct to 6.5 pct. He still asks the same things: 83.0 pct of asks are near-repeats. Opener check not done. | closed, follow-up spawned |
| J-3526 | AUC of low agreement for Critic rejection 0.557 at 1,239 rows. Under the 0.6 bar. Draft length alone scores 0.577. | closed, no promotion |
| J-5676 | 120 produced rows. 0 timeouts at 240 s in 303 looks. 78 of 273 produced looks asked a different question than the moment. `live_take` empty on all 313 rows since 12-15. | closed, follow-up spawned |
| J-5425 | Link read done: 21 of 30 real, under the 24 pass line. "I asked" links 1 of 9. Build stays unbuilt. | open, needs_input, follow-up spawned |
| J-3663 | Gate met (104 human cycles). The re-run embeds thousands of fragments with a sentence model. Not run with Du up. | open |
| J-3522 | Deferred by Travis on 11-28 behind second_voice_judge, which is still at design. Not worked. | open |
| J-4450 | The 8-case spot check is Travis's. Not worked. | open |

## Detail

### J-6344 judge seat (plan judge_seat_reliability)
`data/judge_panel_log.jsonl`, seats on hub 11440, `err1`/`err2`/`err3` set, per NZ day. The method reproduces F-7455's
numbers exactly for 12-07 to 12-18.

| NZ day | slots | unavailable | pct |
|---|---|---|---|
| 12-18 | 1584 | 48 | 3.0 |
| 12-19 | 774 | 16 | 2.1 |
| 12-20 | 1290 | 10 | 0.8 |
| 12-21 | 1150 | 10 | 0.9 |
| 12-23 | 310 | 34 | 11.0 |
| 12-24 | 1334 | 52 | 3.9 |
| 12-25 | 1426 | 70 | 4.9 |

With 12-10 to 12-13 that is 8 traffic days in a row under 10 pct, so the 7-day defeater was met on 12-20. All errors
since 12-19 are timeouts except 2 http errors on 12-23. Phase 1 is settled by D-1453 (one voter). The plan-state
block of `docs/staged/judge_seat_reliability.md` was not edited by this job (new files only); it still says Phase 0 open.

### J-3690 speaker-boundary veto
Since commit bfa6c869 (2026-11-07): `data/error_records.jsonl` has 2 rows of kind `identity_contamination_vetoed`
(11-21 and 11-30). `data/logs/provisional_identity.jsonl` has 0 `solidify_vetoed_speaker_boundary` events, and 11
`open`, 12 `revert`, 0 `solidify` in the same window. So no probation was vetoed at solidify that passed at open.
Neither veto can be classed as identity claim or relationship mention: the record keeps the first 180 characters
and the marker word is not in them. Neither opens with "I am Travis". The whole text is in the warning line in
`data/nascence.log`, which this job did not search.

### J-4307 PERCEIVE against RECALL
`data/training/executive.jsonl` lines 5558 to 5666: 109 rows, 0 containing `WHAT YOU PERCEIVE RIGHT NOW`. F-7629 found
7 such prompts and 0 clean conflicts in the 1,196 rows before that. At this rate 8 clean conflicts do not arrive by
waiting. The offline replay J-6435 is the test that can answer D-0068's defeater.

### J-5369 strings and sheets Phase 2 (D-1174)
First boot after 4314950e: 2026-11-30 21:46 UTC. Rows after it: 167,892 over 9,384 ticks, 197.0 live hours.
`scripts/transport_cause_shadow_read.py` on a scratch copy of those rows:

- cause fires 301, place fires 54,134; cause share of ticks 2.4 pct (bar: not above 90): pass
- one-event identity on 57,819 multi-place rows: 100 pct: pass
- cause lines that never fired while their places did: 170 of 259: FAIL

The fail holds on both sides of the 12-17 boot that loaded bb7b30c4 (110 of 184 before, 106 of 171 after). Of the
place fires, 44,780 are kind `novelty`. Some place lines fire novelty on every tick: `life:freshwater_limpet:wood`
fired on 4,546 of 4,546 rows while its cause line fired 0 times. That looks like a place line whose novelty never
clears, more than a cause line that is silent. Of the two lines D-1174 named, `life:lamp_moths` has 1 row (fired once,
no places) and `cat:state:a grey shape between the trunks@wood` has none in the window. Phase 2 does not move.

### J-5376 deep-memory re-ask (D-1188)
`data/deep_memory_log.jsonl`, 2,076 rows since ts 1796075063 (18 days with asks), 4,335 before.

| | before | after |
|---|---|---|
| rows that carry answer text | 1,966 | 279 |
| of those, near-repeat of an earlier one (Jaccard 0.6) | 1,613 (82.0 pct) | 18 (6.5 pct) |
| all asks that are near-repeats | 3,982 of 4,335 (91.9 pct) | 1,724 of 2,076 (83.0 pct) |
| timeouts | 1,439 | 15 |

Outcomes after: memo 1,077, memo_only_miss 413, memo_capped 287, ok 244, backoff 20, error 20, timeout 15. Back-off
and cap rows appear as intended. Distinct exact questions: 353 in 2,076 asks; the top question was asked 34 times.
Distinct questions per day with asks: mean 19.8 (22.0 before). The baseline in the job (76 pct, 1,510 of 1,985) was
measured on 12-01 by a definition this read could only approximate; the same method here gives 82.0 pct before.

Read as: the fix stopped the model being asked the same thing again, and it caps the feed. It did not change how
often he raises the same question. Not done: the D-1188 defeater (repeated openers on thoughts that carried the
"I have been here before" line) and the hand-read of fed thoughts. Both need thought text joined to the seed sources.

### J-3526 hedge agreement (D-0671)
1,240 shadow rows, 1,239 joined to the first Critic row of the cycle in `data/training/critic.jsonl` (column
`output.approved`). 144 first-attempt rejections.

| | n | rejected | AUC low agreement | AUC draft length | AUC agreement with length taken out |
|---|---|---|---|---|---|
| all | 1239 | 144 | 0.557 | 0.577 | 0.561 |
| human | 83 | 5 | 0.562 | 0.492 | 0.564 |
| internal | 1156 | 139 | 0.562 | 0.575 | 0.566 |

The job said: between 0.55 and 0.6 keep logging to 1,200 rows. At 1,239 it is still under 0.6, so agreement is not
proposed as the replacement for the dropped Reflection confidence line. Draft length alone does as well. Part (b),
the provenance grade, was not computed: no column or log of that name was found in `core/`.

### J-5676 take reads state (D-1313, D-1547)
`data/take_reads_state.jsonl`, 348 rows.

- 12-17 to 12-22: all 660 looks failed in about 2 s with a connection error to :11445. The hub was not up for six days.
- From 12-23: 303 looks, 273 produced, 19 cancelled by the cycle, 10 filtered (`substrate_in_ask_or_answer`), 1 empty.
  No timeouts. Produced looks take a median 78.6 s, longest 173.8 s. D-1547's defeater (more than a tenth timing out
  at 240 s) is not met.
- Prompt size about 7,200 estimated tokens, none flagged too big. Median 30 memories per row.
- Harm sign: in 78 of 273 produced looks (28.6 pct) `literal_ask` is a different question from the moment's input
  (text similarity under 0.5). Sampled cases take the question from another thought or memory in the material. This is
  the harm the plan named in A6.
- Help could not be read: `live_take` is empty on all 313 rows since 12-15 (11 of 35 had one on 12-10), so there are no
  pairs to compare. Whether live takes stopped or the field is read too early is not known.
- Not checked: whether :11445 stops generating on cancel, and delay to other users of the hub.

### J-5425 own-act links (plan own_act_grounding 8b)
`data/own_act_links.jsonl`: 406 links (321 "I met it later", 85 "I asked"). 220 links have no act at all. A seeded
sample of 30 (seed 6516) was read by Claude, one reader, not blind: 21 real, 9 not. Pass line is 24.

- "I met it later", 21 sampled: 20 are the same thing as the world line. In nearly all of them his sentence restates
  the scene he was already standing in (the fire, the fallen trunk, the sea sound), so nothing unchecked returns.
- "I asked", 9 sampled: 1 has an answer that bears on the question. The others matched on a shared word (his question
  on silence matched the book "John Silence") or a look that returned the general scene.
- Other misses: a match to his own recalled musing, and a match to a "could not" line.

Per the plan the match rule is fixed before anything is shown to him. J-5425 stays unbuilt.

## Open after this job
- J-3663 needs a window where the embedding run is allowed.
- J-3522 and J-4450 wait on Travis.
- `docs/staged/judge_seat_reliability.md` plan state still to be set to Phase 0 moot.

## Ledger ids
Findings: F-7748 (J-6344), F-7749 (J-3690), F-7750 (J-4307), F-7751 (J-5369), F-7752 (J-5376), F-7753 (J-3526),
F-7754 (J-5676), F-7755 (J-5425).
Follow-up jobs: J-6522 (judge seat plan state), J-6523 (strings Phase 2 novelty), J-6524 (D-1188 opener defeater),
J-6525 (take: live_take empty, drifting literal ask, hub down six days), J-6526 (own-act match rule), J-6527 (veto record).
