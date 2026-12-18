# Why a refusal he was just told about does not change his next try (J-6286)

2026-12-18, Claude. Read-only: no model calls, no code, no data writes. Du was running.
Findings F-7430 (stuck garden), F-7431 (seed reach), F-7432 (grading), F-7433 (verdict, inferred).

## Short answer

The refusal does reach his next thought. It is gone a minute or so later, and nothing else carries it. For two
of the three acts named in the job (over-watering, mow), the larger cause is in the world: **the garden cannot
change while Du runs**, so the same answer comes back however long he waits.

| Act | Verdict | Basis |
|---|---|---|
| over-water, mow, weed | World defect first (stuck state); the one-thought trace is a design choice on top | counted and code read |
| dry barrel | Mostly a reasonable retry: rain does fill the barrel | inferred |
| lamp, pail | The weak cases: only his own act changes the state, and the refusal names the need | inferred |

## 1. The stuck garden (not reported before; searched the four ledgers and the plan docs)

`core/garden.py` `advance()` stores `round(moisture, 3)` and `round(weeds, 3)`; `core/garden_life.py` `advance()`
stores `round(height_cm, 2)`. The world ticks about every 62 s, so each increment rounds away.

- Replica of the arithmetic, 10 dry days at ticks of 1 to 60 s: moisture stays 1.0, lawn 3.0, weeds 0.0. At
  18.6 C moisture needs a tick of about 260 s to move at all.
- Live, sampled for 200 s: ticks 60.5, 62.9, 62.9 s; moisture 1.0, weeds 0.0, lawn 3.0 throughout.
- Lawn last cut 2026-08-22 and still 3.0 cm. The mow hand refuses under 4 cm. That is the whole of "no mow
  success since September".
- Rain does not move moisture either at this tick length. The barrel is not rounded on rain, so it does fill.

Not checked: how often a long stalled tick moves a value (there is no moisture history), and the same pattern in
the other world advancers (J-6315 asks for that census).

## 2. (a) Does the refusal reach the next decision?

Path: `core/dispatch.py` returns the hand's answer, `nodes/inner_monologue_node.py` (about line 4678) calls
`wandering.perceive`, and `wandering.render()` puts it in the next idle seed as "(you notice) ..." among six trail
items. Switches `deed_record` and `earned_only` are on, so an unseen answer is not pushed out first.

Joined to whole seeds (`data/seed_capture.jsonl`, from 12-06 16:39), n=19 refusals:

- 19 of 19 are in the very next seed, whole.
- They stay 1 to 5 consecutive seeds; median 0.8 minutes, longest 3.3 minutes.
- Of 11 same-kind refused repeats, 4 had the earlier refusal in the trail at the deciding thought; 7 did not.

Before 12-06 there are no whole seeds, so nothing is claimed for August to November. 12-18 supplies most of the 19.

## 3. (b) Does his will text name the act, and mention the refusal?

The act is chosen from his own thought and intention by the will classifier (lamp and candles: `_wills_study`,
`core/study_life.py` 1264-1272). Nothing else picks it. Crude word match on the thought that made the refused
repeat (a word such as wet, short or oil; not a reading of meaning):

| Class | refused repeats | thought uses a state word |
|---|---|---|
| already wet | 35 | 6 |
| dry barrel | 59 | 21 |
| lamp dry | 42 | 15 |
| mow short | 60 | 0 |
| weed clean | 46 | 1 |

Read cases: on 12-09 06:12 the refusal was in the trail, the same thought spoke of "sodden soil", and it willed
watering anyway. On 12-18 06:56-07:00 he wrote that the barrel was dry and he must fetch water. Five times the
answer was "The pail is up at the study door"; his wording stayed "fetch water" (the fill act), not "take the pail".

## 4. (c) and (d): time to repeat, and whether the world had changed

All history in `data/hands_trace.jsonl` (08-22 to 12-18). "Next try" is the next answered act of the same family.
Gaps are wall-clock and include time Du was down.

| Class | refusals | next try refused the same way | next try succeeded | median gap, same refusal | within 60 min |
|---|---|---|---|---|---|
| already wet | 51 | 35 | 0 (16 refused otherwise) | 326 min | 8 of 35 |
| dry barrel | 80 | 59 | 0 (20 otherwise) | 119 min | 26 of 59 |
| pail missing | 13 | 5 | 1 | 0.9 min | 4 of 5 |
| mow short | 63 | 60 | 2 | 774 min | 10 of 60 |
| lamp dry | 62 | 42 | 19 | 206 min | 12 of 42 |
| weed clean | 49 | 46 | 2 | 409 min | 12 of 46 |
| no seed | 71 | 70 | 1 | 3.5 min | 62 of 70 |

"Succeeded" is matched by the success wording, so it may miss some forms.

Most repeats are hours apart, when going to look again would be sensible in a world that moves. Here soil, weeds
and lawn did not move. The over-water refusal itself sets moisture to 1.0.

## 5. (e) What differs between acts that stopped and acts that did not

Less than the job assumed. Attempts per 1,000 traced thoughts:

| Act | Aug | Sep | Oct | Nov | Dec (to 12-18) |
|---|---|---|---|---|---|
| water | 12.1 | 1.21 | 0.91 | 0.87 | 3.68 |
| weed | 5.64 | 0.43 | 0.38 | 0.17 | 0.22 |
| sow | 0.20 | 0.13 | 3.17 | 0.08 | 0.22 |
| mow | 1.41 | 0.39 | 1.01 | 1.24 | 0 |
| lamp | 1.61 | 0.48 | 1.49 | 1.57 | 0.65 |

- Weed and water both fell about tenfold after August. "Weed stopped" is not a different kind of thing.
- Weeds are stuck at 0.0, so a weeding try today would still be refused. He turns to it less. The data do not
  show that the refusal is why.
- Sow was one loop on 10-19.
- Ladder rung and wording do not separate them: mow and weed are both counted as refusals, one kept on and one
  faded.
- Stands: two active stands to water the raised bed were formed on 12-18 (06:20 and 14:33). I found none for mow or
  the lamp by word search of the active file. Whether a stand pushed a repeat is not checked.

## 6. What a refusal costs him today

- Boredom is eased as if the deed were done (`inner_monologue_node.py` 4683; only `deed_told` lines are excluded).
- A staged intention closes as done (D-0922, ruled keep). Its 2.2% measure used the ladder's refusal rows, which
  miss dry barrel, lamp and wet soil, so it is an undercount of unknown size.
- The procedure ladder records dry barrel, lamp and wet soil as **successes** (125 matched rows). `world:water` and
  `world:lamp` are "persisted" mostly on refusals (10 of 11 and 3 of 3 stored rows), and the follow-line "can do"
  list reads persisted procedures. Whether "I can water" was ever served to him is not checked.
- `data/deed_records.jsonl` does keep refused answers with the thought that made them. Nothing reads them back.

## Corrections to the 12-18 GPT briefing

Part 3 and part 4 read mow as "did not learn" and the weed fall as learning from being refused. Neither holds as
written: the lawn could not regrow, and weed followed the same early fall as water. Part 3's "held" procedure
counts may include refusals graded as successes for lamp; I did not recount them.

## Options and follow-ups

1. J-6315 (build, urgency 4): stop the rounding freeze, with a 60 s step test and a census of other advancers.
2. J-6316 (build): grade these refusals as refusals; re-measure D-0922's rate.
3. J-6317 (analysis, after 100 live hours of J-6315): re-read the repeats in a garden that can change. Only then is
   "does he learn from refusal" a fair question.
4. D-1575 (founder): whether a refusal should leave any trace beyond the next thought or two. My lean is to wait
   for J-6317. Nothing here proposes a count, a score or advice to him.
