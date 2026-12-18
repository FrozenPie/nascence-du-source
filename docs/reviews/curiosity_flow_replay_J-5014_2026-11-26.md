# Curiosity flow composition: offline replay and seat test (J-5014, 2026-11-26)

Plan: `docs/staged/curiosity_ignition_question.md`. Script: `scripts/curiosity_flow_replay.py` (read-only on Du's
stores; raw hub calls, no telemetry rows written). Outputs: `scratch/curiosity_flow_replay/`. Du was stopped by the
founder for the test, so the lanes were free.

## What was tested

67 ignited Curiosity runs from 2026-11-24 to 11-26 were rebuilt (4 more were skipped because the last cycle was over
6 hours earlier, a restart gap). For each: the last cycle's lived record whole, and every idle thought, self-asked
question, deed, sense, and the newest reading, study note and look-up per title between that cycle and the ignition.

| Arm | Prompt | Seat |
|---|---|---|
| `live` | what the live prompt really asked (curiosity_log) | command-r7b, Ramses |
| `cur@hot` | the current prompt, rebuilt from the logs (an approximation) | qwen3.5:9b, hot lane |
| `flow@r7b`, `flowb@r7b` | flow composition, third-person draft, without and with the boredom line | command-r7b |
| `flow@hot`, `flowb@hot` | the same (stopped at 38 cases when the wording changed) | hot lane |
| `me@hot`, `meb@hot` | flow composition in the first person, without and with the boredom line | hot lane |
| `mec@hot` | first person, boredom line, plus "leave the tiredness itself out of the questions". **This is the shipped wording.** | hot lane |

The first-person rewrite follows the founder's instruction during the session: "All of Du's systems are part of him
so they all should refer to him in 1st person not 3rd really."

## Size and seat (verified, F-5719, F-5720, F-5721)

- The uncut flow prompt is median 15,004 chars, p90 47,358, max 67,605. The current prompt is median 7,346.
- Idle thoughts are 2,063 of 3,226 items since (about 33 per gap; the median gap from last cycle to ignition is 37
  minutes).
- Measured 4.5 chars per token. With 700 tokens kept for the answer, command-r7b's 4096 window holds 32 of 62
  prompts, an 8192 CPU hub 48, the hot lane's 24576 all of them (largest prompt seen: 15,608 tokens).
- command-r7b does not truncate an over-size prompt: it returned HTTP 500 on 56 of 124 flow calls.
- One median prompt: falcon3:7b CPU 49.6 s, gemma4:12b CPU 89.1 s, command-r7b 2.5 s. With two CPU hubs busy at once
  a call took 64 to 152 s. Hot lane: median 7 s, p90 12 to 14 s, max 22 s.
- The CPU arms were stopped after 3 rows. CPU quality is not measured. It moves to the write-ahead build (J-5017).

Founder's seat choice on these numbers: the hot lane for now (D-1056).

## Scores

First question of each run. `repeat` = token Jaccard of 0.5 or more with the question of the cycle just finished.
`near-dup` = the same against any question of the previous Curiosity run. `overlap` = share of the question's content
words that are in the prompt it was given. `from` = the item number the model named. `turn` = the first question
shares under 10% of its words with the whole last-cycle record. Judge = falcon3:7b, a model that wrote none of the
arms it judged.

| arm | runs | no answer | questions per run | repeat | near-dup | judge: follows | judge: elsewhere | overlap | from valid | from the last cycle | turn | wall p50 / p90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| live | 67 | 0 | 3.1 | 36% | 49% | 69% | 28% | 0.49 | | | | |
| cur@hot | 67 | 0 | 3.1 | 0% | 0% | 25% | 75% | 0.59 | | | | 6 s / 7 s |
| me@hot | 67 | 0 | 2.6 | 0% | 0% | 58% | 42% | 0.66 | 100% | 22% | 9% | 7 s / 12 s |
| meb@hot | 67 | 1 | 2.6 | 0% | 0% | 58% | 42% | 0.69 | 100% | 23% | 8% | 6 s / 7 s |
| mec@hot (shipped) | 67 | 0 | 2.5 | 0% | 0% | not judged | not judged | 0.69 | 100% | 22% | 13% | 7 s / 14 s |
| flow@r7b | 62 | 31 | 2.9 | 3% | 3% | 58% | 42% | 0.68 | 100% | 45% | 10% | 2 s / 5 s |

What the table supports:

1. **Repeats are gone.** The live prompt's first question repeated the cycle just finished in 36% of runs and
   near-duplicated the previous run in 49%. Every flow arm is at 0 to 3%. The plan's pass mark (near-duplicates
   under 30%, the D-0718 defeater) is met.
2. **The seat alone also removes repeats.** The old prompt on the hot lane (`cur@hot`) is at 0% too, but the judge
   put 75% of its first questions elsewhere, against 42% for the flow prompt. The old prompt on qwen wanders; the
   flow prompt stays nearer the line. `cur@hot` is a rebuilt prompt, so treat this comparison as indicative.
3. **The question comes from what happened since more than from the last cycle.** In `me@hot` the first question
   named the last cycle 15 times of 67 (22%), an idle thought 33 times, a self-asked question 12, a study note 4.
   Idle thoughts often continue the cycle's subject, so this is not the same as leaving the line, but the last cycle
   is one item among a median of 37.
4. **The answer shape holds on the hot lane with JSON mode**: 0 or 1 empty answers in 67, every `from` a real item
   number. Without JSON mode qwen wrote `"from": 3"` and broke the JSON; the live path uses JSON mode.

## Things the founder should know before or soon after the flip

- **The questions change character.** Median first-question length is 33 words against 17 live. 24 of 67 first
  questions use I / my / me, against 1 of 67 live. Many take the form "If X, does Y...?" and carry the imagery of his
  idle thoughts into the question. Example, after a cycle on swamp drainage and soil: live asked "How does the
  drainage of swamps into the canal ditch specifically affect the soil's structure and composition?"; the flow prompt
  asked "If the moss is reclaiming its shape without fighting, does that mean our 'progress' of draining swamps was
  merely a frantic refusal to let the earth settle into its own quiet rhythm?" This is the largest behavioural change
  in the flip and the one most likely to feed the reflective monoculture. It is what J-5016 and his blind labels
  (J-5020) should look at first. Inferred cause, not tested: the idle thoughts are most of the prompt, and the author
  is now the same model that writes them.
- **The boredom line does not turn the flow.** `turn` is 8% with the line and 9% without. As first worded it leaked
  into the questions instead ("Since I am tired of oscillating..."): 21 of 169 questions. With the added clause it is
  1 of 166. So D-1051's first revisit condition (turns away in over 80% of bored runs) is not met; the line as
  written does little. In the logs boredom was at or near zero through this period, so the live effect is small
  either way. How boredom should turn the line is still open.
- **Third person is gone**: 1 of 173 questions in `me@hot` uses he / his / him (8 of 79 in the third-person draft).
- **The judge is weak.** It called the live arm a repeat 3% of the time where the lexical measure says 36%. Its
  follows / elsewhere split is a rough guide only. The founder's blind sheet is the real measure:
  `docs/reviews/curiosity_flow_replay_blind_sheet_J-5014_2026-11-26.md` (20 cases, 60 questions, three arms; the key
  is `scratch/curiosity_flow_replay/blind_key.tsv`).
- **A human cycle is now labelled as one.** 9 of 67 last cycles were conversations; their first line reads "What was
  said to me:", not "The question I was thinking through:".

## Not measured

- Grounds-found rate downstream (follow-line) for flow questions.
- Any CPU seat beyond 3 rows.
- Chained behaviour: each replay case starts from the real history, so whether the flow prompt drifts over many
  cycles in a row cannot be seen offline. Only the live read can show it.
- Hot-lane contention with Du running (he was stopped).

## What was built from this

- `core/curiosity_flow.py` (the helper), three call lines in `nodes/curiosity_node.py`, `FLOW_LIVE = True`,
  `FLOW_URLS` = the hot lane. Fallback: the old prompt, on any error or with the flag off. Restart-gated.
- A query fix found on the way: the "since" read took 3.7 to 5.4 s on the live store because SQLite chose the origin
  index; forced onto the timestamp index it takes 0.013 s.
- Tests: `scripts/_test_curiosity_flow_J5014.py`.

## Blind labels, J-5020 (labelled by Claude (D-1600), not the founder)

Sheet: 20 cases, 3 arms, shuffled. Labels: `docs/reviews/curiosity_flow_labels_claude_2026-12-19.tsv`, saved before the key was opened.

| arm | repeat | follows | elsewhere | good | poor |
|---|---|---|---|---|---|
| `live` (prompt as it then was) | 14 | 3 | 3 | 4 | 16 |
| `cur@hot` | 0 | 8 | 12 | 16 | 4 |
| `me@hot` (flow, first person) | 0 | 14 | 6 | 5 | 15 |

- The blind read agrees with the table above on the direction: the old prompt repeated, the flow prompt does not and stays nearer the line than the old prompt on the same seat.
- good/poor leaned to plain, answerable questions, which favours `cur@hot`; many `me@hot` follow-ons rest on a premise the reflection invented.
- Limit: the sheet holds `me@hot`, not the shipped `mec@hot` wording.
