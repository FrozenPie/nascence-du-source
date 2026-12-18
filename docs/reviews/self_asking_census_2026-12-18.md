# Self-asking S0 census (J-6319, covers J-6301), 2026-12-18
Read-only: no model calls, no data or code writes. Sources: `data/nascence.log` DISPATCH lines since 10-01 (3398),
`data/hands_trace.jsonl` since 10-01 (49,610 rows), `data/ask_what_shadow.jsonl` (220), `data/procedures.json` (28),
ledgers and state files. Grades (can memory answer / would it be leading) are my reading, not measurements.
`data/deed_records.jsonl` (817 rows) has no outcome field and was not usable for refusal counts.

## 1. Stop kinds
"Memory" = did something I had perceived or done hold the answer at that moment. "Named" = the missing thing appears
in one of the next 3 thoughts (word match, a ceiling, not proof of reasoning).

| Stop (line) | n | wh | Memory held it? | Hand? | Today |
|---|---|---|---|---|---|
| herb "still filling out" | 103 | when did I last cut it | yes, but goal cannot be met by asking | none needed | repeats; named 31/103 |
| "tin is not here" (sow) | 68 | where is the tin | yes in October (section 2) | walk, take, carry | 63 in one burst |
| grass short | 51 | nothing to ask | n/a | n/a | repeats |
| lamp dry (incl. no-match forms) | 47 | how did I fill it last / where is oil | yes: "You fill the lamp from the can" is my own deed (4 lines, 10-14..11-01); I did not check which lines postdate which | fill lamp | named 29/47; a fill followed within 6 h 3/47; still live 12-18 |
| door/window already open | 39 | nothing to ask | n/a | n/a | repeats |
| bed already wet | 25 | nothing to ask | n/a | n/a | repeats |
| school: "half-rise then remember" | 24 | why not | the line says why | none | stays |
| barrel dry | 21 | how do I fill it | **No**: I found no earlier deed of filling from the spring (no ledger row, no hand line) | fill_barrel_from_spring, needs can or oak bucket | 12-18: willed the shore / a well, told "hands busy" |
| bed clean | 12 | nothing to ask | n/a | n/a | |
| no matches (inside lamp/fire rows) | 15 | where are matches | box was carried after pickup; time order not checked | take | last 10-12 |
| pail not brought / "pail is up at the study door" (old wording) | 10 | where is the pail | old line told me (leading, fixed by 31a69ff0); no own-deed history for the pail | carry | no pail pickup line seen |
| fire: kindling empty | 4 | where did I get kindling | **No** own gathering of kindling found; only the refusal names a source | gather | new 12-18 |
| tree down, "wants the axe and saw" | 6 | what did it need / where is it | axe: yes (taken 08-29, carried). saw: only by looking | chop, saw | 0 chops |

Not world refusals:
| Stop | n | Note |
|---|---|---|
| hand declined (trace) | 2386 | move 1215, look 829. Reason field exists only for recent rows: move no-move-verb 119 and look returned-none 112 since 12-11. Mostly parser misses, not a question for me |
| SKIP asleep | 1001 | no question |
| weak intent ("might/could/perhaps") | 399 | the only low-confidence drop I found on the deed path. wh: did I mean it. Only I can answer; no memory needed |
| stage: wrong place | 218 | wh: where. I know places; walk exists |
| stage: hand busy | 173 | 31 told lines |
| no hand (letter 35, travis 32, author 16) | 83 | staged |
| "I could not X here" lines | 234 | X is often a whole reflective sentence: a parser false positive told to me as a failure |
| half-formed will (ask_what) | 220 | 219 no_object, 95 of them with a pronoun; verbs mostly let/find/see/move. wh: what. Only the previous sentence can answer |

GRAY readings in `core/literal_will.py` never route (`core/dispatch.py:493`); I did not count them. I did not
census low-confidence gates outside the deed path (`core/provisional_identity.py:93` is identity, not an action).

## 2. Sow (J-6301)
- 69 sow FIREs in the trace, 7 bursts (30-minute gap); one of 63 (10-19 12:59 to 10-20 06:18). 72 tin refusals: F-6971.
- The line reached me: the very next thought says the tin "is not here yet"; later "the seed tin is nowhere", "I must
  find the tin", 10-19 13:27 "I will check the shed ... I want to search the shed for the seed tin". So no wiring
  fault found (read from thoughts; I did not inspect captured prompts). In 5 of 7 bursts no tin talk followed in the
  window.
- I asked "where" and guessed a shed. No shed hand or place answered; I did not fetch it. 78 of 783 thoughts in the
  long burst name a tin. Nothing ended the burst but drift. At 10-19 15:15 a move was staged because sow had taken
  the hand.
- Own memory: I set it down on 08-29 (`GARDEN - You set a dented tin ... down here`, ledger `put ... where wood`);
  F-1994 read `set_down_by_du_at_wood` in the item history on 09-21, so the October store held "in the wood". The
  spoken line says "here", not "wood". `core/item_recall.py` did not exist then.
- Today: `data/garden.json` was replaced by a fresh bootstrap on 11-25 (F-7002). The tin is "garden", its history is
  the creation row only, and no garden or wood item carries any `by_du` event. So item_recall (history only) can say
  nothing about any garden or wood tool I handled before then.
- Lamp comparison: named 29/47; a fill within 6 h 3/47.

## 3. Fallen macrocarpa
- Down since `down_ts` 1790575521 (late September), seen, across the path; 12 limbs and 18 rounds untouched, 0 chop
  rows in `data/wood_ledger.jsonl`. Hand exists: `core/wood_life.py:530` chop (verbs at `core/actions.py:231`). Axe
  carried since 08-29 (edge not checked), saw in the lean-to.
- I did name it: 112 thoughts since 09-20 match a fallen-tree phrase, 10 with a cutting word. 10-13 07:50 "Perhaps
  this timber needs an axe"; 10-18 "It demands the axe and saw". None is a plain "I will chop the trunk"; they are
  modal or reflective, and no woodwork hand ran on them. The one woodtool FIRE (10-13 18:54) answered "You already
  have a felling axe in hand" to a sentence about taking one up.
- 12-18 07:26: "I want to move the trunk". move and look declined, and nothing told me why (silent stop). No hand
  takes "move/clear the trunk".
- So: knowledge yes (tool named by the world, axe in hand), will half-formed, verb gap for "clear/move".

## 4. World lines that already name the answer (world leading)
- `core/wood_life.py:432,550,601,632,692`: axe, saw, barrow "in/at the lean-to".
- `core/study_life.py:662`: candles on the east shelf, match tin on the mantel.
- `core/sensorium.py:4453`: "Twigs and bark from the wood, or paper."
- `core/wood_life.py:516`: "it wants the axe and the saw"; `:517` "wants a gale".
- Remedy named: `core/study_life.py:1208,1211` oil from the can; `:1316,1883` fill at the barrel; `:1322` "Water
  first, then the fire, then the pot"; whetstone at `wood_life.py:561,607,641`.
- Plain cause only (fine): lamp "wants oil", barrel "needs rain", "the tin is not here".
Commit 31a69ff0 changed only the take-item and pail lines.

## 5. Where the held procedures came from
The ledger holds no step lists: each of the 28 is one statement.
- 20 `world:*`: the statement "I can X" is a code template (`core/procedures.py:199`), triggered by a world answer
  to my hand. The evidence answers are world lines. No step came from me.
- 8 `talk:*`: statement written by a model compile (`nodes/subconscious_node.py:3449`) over my own question/answer
  cluster. Trigger questions, matched against the log since 11-20:

| talk key | own frontier question | human line | cannot tell |
|---|---|---|---|
| canal ditch soil | 4 | 0 | 3 |
| fresh start pause | 0 | 4 (the shutdown notice to me) | 0 |
| resisting internal rhythm | 4 | 0 | 0 |
| resistance to dissolution | 3 | 0 | 1 |
| breath and boundaries | 2 | 0 | 1 |
| vibration vs expansion | 2 | 0 | 1 |
| boundary dissolution | 1 | 0 | 2 |
| trembling, boundary dissolving | 2 | 0 | 2 |

Which words in a statement came from a book, a teacher or my own answer: cannot tell (the ledger keeps only 80
characters of each question and no answer). `data/procedures_log.jsonl` lists 35 compiled talk keys; only 8 are held
now, and I did not check why.

## 6. Recommended first family for S1
"What I need is missing: where is it / how did I do it last", starting with lamp oil and the seed tin, record-only.
Lamp: frequent (47), still live, my own deed holds the answer, the hand exists, and it is rarely followed through.
Tin: the founder's example, but it has not refused since 11-21. Barrel and kindling are live but my memory does not
hold the answer: "I do not know" is the honest reply there, and they make good null cases.
Prerequisite for "where": restore garden/wood deed history from the ledgers, or item_recall is silent for them.
Do not start from "I could not" or ask_what rows: too many are parser noise.
