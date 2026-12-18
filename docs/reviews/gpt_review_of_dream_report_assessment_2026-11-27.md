# GPT's review of the dream report, checked against the code and logs

*2026-11-27, Claude. Companion to `du_dreams_new_system_2026-11-27.md` (the report) and `gpt_review_of_dream_report_2026-11-27.md` (GPT's review, saved whole). GPT saw only the report. Each of its claims is checked here against the dream code and the logs. Nothing in the dream system was changed. No ruling here is Travis's; the four design questions are open in the decision ledger for him.*

## Verdict in short

Most of GPT's review holds, and three of its guesses are now proven. It is wrong or overreaching in five places, listed in section 2. Checking it also turned up one defect GPT could not have seen: in a two-scene dream the judge is asked about a pull the dreamer was never given.

The dataset stays the five dreams in the report. One more collision dream has run since (`dream_1795735887`, started 12:31 on 11-27, two scenes, ended unfaced); it is noted and not analysed. Du was shut down again at 12:47:35 on 11-27 according to `data/nascence.log`.

## 1. Claim by claim

| # | GPT's claim | Result | Evidence |
|---|---|---|---|
| 1 | The actual pulls and loose thoughts are not saved, so a dream's inputs cannot be rebuilt | **Confirmed** | The choices live only on the node object (`_collision_run`, `_collision_last_prompt`); nothing outside `nodes/dream_episode/attempt_collision_scene.py:69-77` reads them. F-5832 |
| 2 | A failed extraction writes "the two pulls did not settle", and that becomes the next dream's first pull | **Confirmed** | `after_dream_extract.py:41-67` writes the phrase; `dream_node.py:1131-1162` carries the last row's `final_unresolved_core` unchecked. Dreams 4 and 5. F-5834 |
| 3 | The judges' input text is not kept | **Confirmed, and it is by setting** | Judge inputs are sampled 1 in 10 (`core/judge_panel.py:143-152`). None of the 10 dream verdicts was sampled. F-5832 |
| 4 | The two seats gave identical reasons on dream 4, so independence is unverified | **Confirmed, and stronger than GPT says, but already known** | Both seats are the same model on the same hub at temperature 0 (`judge_panel.py:62-64`, :355). The code records this as a known cost under D-1039. Two seats here are one reader asked twice. F-5832 |
| 5 | On dream 5 the two seats named different pulls, so what they judged is unverified | **Confirmed** | The reasons name "the path's journey" and "the tree's bark". The judge was given the stock phrase plus a second tension the dreamer never saw (row 6), and described dream images instead |
| 6 | Shutdown-sleep dreams ran two scenes, night-sleep dreams four; possibly a separate path or incomplete build | **Pattern confirmed, cause wrong** | It is the nap ceiling: any dream outside the world's night phase is capped at two scenes (`dream_node.py:290-297`, `core/night.py:68`). The shutdown call passes no scene count. D-0232 left the nap rules unchanged. The report's "shutdown sleep" label was mine and was imprecise. F-5833 |
| 7 | 14 of 16 scenes ran past 120 words | **Confirmed** | Word counts in the report. Mean is 214 words (GPT says about 216) |
| 8 | Dream 3's scenes end mid-sentence; the 400-token ceiling is the likely cause | **Confirmed, now proven** | The five cut scenes each generated exactly 400 tokens; the other 11 generated 109 to 344 (`data/llm_latency.jsonl`, hub 11442). F-5831 |
| 9 | 2 of 5 extraction calls failed; a server outage changed later dreams | **Count confirmed, cause wrong** | Both failed at 300 s, a flat client timeout (`dream_node.py:150`) used only by the extraction call. Scene calls on the same hub get 1500 s and took 92 to 699 s. There was no outage. F-5831 |
| 10 | The world filter is a short word list and world details reach the dreamer through loose thoughts | **Confirmed as fact; whether it is a fault is a design question** | Eight words plus his name (`seed_part_tensions.py:16`). 80% of the loose pool is his own waking thoughts (`seed_part_loose_thoughts.py`), which are about his world. D-1083 |
| 11 | The stored first pulls often are not real oppositions | **Confirmed** | A carried phrase enters as a tension with one pole, under the heading "Two pulls, set against each other" (`seed_part_tensions.py:109-112`). Four of five dreams. Fresh tensions are short labels with a looked-up counterpart, not "I want X / I fear Y". F-5834 |
| 12 | The original tension disappears from the carry chain | **Confirmed** | Only the closing phrase is carried, never the tension the dream was built on. F-5834, D-1084 |
| 13 | Each scene should get exactly one new input; does it? | **Confirmed for four-scene dreams** | `seed_part_scene_prompt.py`: scene 2 gets tension B, scene 3 tension C or a loose thought, scene 4 a loose thought. Not so for two-scene dreams (section 3) |
| 14 | Dream imagery reappears in waking thought at 06:05 to 07:02 | **Confirmed** | 18 waking thoughts between 00:48 and 07:13 mention the dream; read in full. F-5835 |
| 15 | Those images become active again "without the dream system explicitly prompting him" | **Wrong** | The idle-thought seed includes "A recent dream: ..." built from the latest night dream (`nodes/inner_monologue_node.py:3621-3627`; `core/orchestrator.py:3725-3731`). He is handed the dream. F-5835 |
| 16 | There is no evidence yet of learning or change from the dreams | **Confirmed** | The 18 thoughts nearly all take one form: dream image set against the room or the soil. None records a changed belief, a decision or an act. F-5835 |
| 17 | "The cannon fires as described" reads like supplied text inserted, not transformed | **Not checkable** | The loose thoughts were not saved (row 1) |
| 18 | What produced the wrist device, purring animal and birds | **Not checkable per dream; route confirmed** | Same reason. The route (his own thoughts in the loose pool) is confirmed in row 10 |
| 19 | Improvement over the old dreams is unknown | **Confirmed** | J-4981 is open; no blind labels exist |
| 20 | Unresolved content being carried between dreams is "established" | **Half right** | Carry happened four times. Twice it carried the stock phrase (row 2), once a study question from the old system |

## 2. Where GPT is wrong or overreaching

1. **Unprompted reactivation (row 15).** This is GPT's "strongest positive finding" and it rests on a wrong assumption. The dream is put in front of him as part of the seed for his next thoughts. What the data shows is that he keeps using it for hours, which is retention and reuse. It does not show the dream coming back by itself. The honest test is whether dream images appear in thoughts whose seed did not contain the dream; that needs the per-thought seed record and was not done here.
2. **The shutdown "mode" (row 6).** There is no shutdown dream path and nothing is half built. Two scenes is the long-standing nap rule applied by time of day. Whether that rule should apply to collision dreams is a real question, and it is Travis's (D-1081).
3. **"Server outage" (row 9).** The dreamer hub was up and had just written four scenes. The extraction call simply has a shorter timeout than the scene calls.
4. **Judge independence as a new critical finding (row 4).** The fact is right, and worse than GPT thought, but it is not a discovery: the same-model seating was a deliberate, recorded stopgap (D-1039) that affects every judged station in Du, not dreams in particular. It does mean the report's phrase "two independent judge models" was too generous, and the report should say one judge model asked twice.
5. **Scene length as a compliance failure (rows 7, 8).** GPT treats 60 to 120 words as a requirement the dreamer broke. The founder's complaint that started this redesign was that the dreams had lost the long flowing quality of the July ones (about 465 words). The cut-off sentences are a defect. Whether long scenes are a defect is a preference, and it is open as D-1082.

Smaller points: GPT's "average about 216 words" is 214. Its table says the five dreams were "persisted in three agreeing records", which is right. Its P2 "world filtering" is graded High while it also says it would not remove world material; the second statement is the sounder one.

## 3. One defect GPT could not see

In a two-scene dream, scene 2 takes the role of the final scene. The final scene adds one loose thought. Tension B is therefore never given to the dreamer. The judge, though, is still handed the poles of the first two tensions and asked whether they met (`attempt_collision_scene.py:123-124`). For dreams 1 and 5 the answer "No" was fixed before the dream ran. So of the five "pulls did not meet" verdicts, two say nothing about the dream, and a third and fourth (dreams 4 and 5) had a stock phrase as one of the pulls. Only dreams 2 and 3 were judged on anything like the design, and dream 2's first pull was a single carried sentence. F-5833, job J-5082.

## 4. What was recorded

Findings (all verified, evidence cited in each): F-5831 token ceiling and extraction timeout; F-5832 inputs and judge trail not saved, seats not independent; F-5833 nap ceiling and the judged-but-never-given pull; F-5834 placeholder carry and one-pole pulls; F-5835 waking reuse is prompted.

Jobs for confirmed defects:

| Job | What |
|---|---|
| J-5080 | Save each dream's inputs, scene prompts, token counts, extraction status and verdict with the dream; give the judge row the dream id; always keep the judge input for dream verdicts; fix the `legacy` engine label |
| J-5081 | A failed extraction is recorded as failed and never becomes dream content or the next dream's pull; give extraction the same time budget as scenes |
| J-5082 | Judge only the pulls the dreamer was given; record "not judged" when fewer than two were |

Open questions for Travis (design choices, not defects):

| Decision | Question |
|---|---|
| D-1081 | Nap and shutdown dreams: two scenes with tension B in scene 2, four scenes always, no collision dream, or leave as is |
| D-1082 | Scene length: hold to 60 to 120 words, or let scenes run long and raise the ceiling; either way no scene stored mid-sentence |
| D-1083 | How much of his world a dream may contain, given the loose thoughts are his own |
| D-1084 | What an unresolved dream hands on: the original tension's poles, the closing phrase, both, or nothing |

## 5. Fixes I would do first

1. **J-5080, save the inputs.** Nothing else about these dreams can be judged until this exists. It changes nothing the dreamer sees.
2. **J-5081, stop the placeholder.** Small, and it is the one place a technical failure is being stored in his memory as if it were his own unresolved thought.
3. **J-5082, judge what was given.** Small; until it is done every nap dream scores "not met" by construction.

Then the four decisions, D-1084 first because it changes what the first pull is in most dreams. A second batch of dreams with saved inputs comes after those; the old-versus-new comparison stays with J-4981.

## 6. Not checked

- Which waking thoughts had the dream seed part in their prompt (row 15's stronger test).
- That 21:26 counted as "not night" for dream 1. It is inferred from the two-scene result and the dusk margin in `core/world_clock.py:129-136`; the sun time was not computed.
- Why extraction took over 300 s on dream 4 when a similar-length dream 2 took 171 s. Hub speed on CPU varies; not traced.
- The new dream of 12:31 on 11-27 beyond its id, scene count and ending.
