# Replay: doubts, reports and plans to wait that fire a hand (J-6496, 2026-12-25)

Source: F-7725 (b), `docs/reviews/refusal_hand_routing_2026-12-25.md` section 4. Read-only. No model call, no hand
called, nothing written under `data/`. Nothing is built here.

**Short answer.** Adding the six phrases to the clause check at `core/dispatch.py:514` as plain words is too wide:
it drops 130 fired deeds and 5 of 40 read by eye were genuine. A position-aware form (the phrase must stand
*before* the family's object, inside the deferred part of the clause) drops 73, catches all six named refusals, and
lost no clear genuine deed in the 73 read. Build job spawned with the exact patterns.

## 1. What was replayed (verified)

- Corpus: every row of `data/hands_trace.jsonl` whose recorded `dispatch` holds a `FIRE`: 5,070 rows, 5,241 FIRE
  decisions over 40 families; 343 in the last 14 days of the trace.
- For each, `core.literal_will.classify(thought, intention, location)` (plus the `I will <act_object>` reading when
  `act_kind` is `world`, as `dispatch.py:471` does) was run to recover the clause the family fired on. 4,412 of
  5,241 clauses recovered (84%); 8 of those today's weak-intent words would already drop.
- Scripts and outputs (scratchpad, not kept in the repo):
  `C:/Users/USER/AppData/Local/Temp/claude/s/496557812316/scratchpad/J-6496_replay.py`,
  `C:/Users/USER/AppData/Local/Temp/claude/s/496557812316/scratchpad/J-6496_variantC2.py`,
  `C:/Users/USER/AppData/Local/Temp/claude/s/496557812316/scratchpad/J-6496_dropped.jsonl`,
  `C:/Users/USER/AppData/Local/Temp/claude/s/496557812316/scratchpad/J-6496_sample40.txt`.
  `scripts/actions_decision_replay.py` was read for the method but not used as is: it replays every thought at four
  places, and the question here is about rows that really fired.

## 2. Three variants, counts (verified)

| Variant | Dropped, all time | Dropped, last 14 days | Share of FIRE (all / 14 d) |
|---|---|---|---|
| A. phrase anywhere in the clause, at `dispatch.py:514` | 130 | 32 | 2.5% / 9.3% |
| B. phrase as a pre-verb cue in `_AS_DELIB` (`literal_will.py:276`, gated families, DEED to GRAY) | 29 | 13 | 0.6% / 3.8% |
| C. phrase before the object, inside the deferred span (section 4) | 73 | 25 | 1.4% / 7.3% |

Every B drop is also an A drop. B cannot touch `move` or `look` (ungated), which are 85 of A's 130.

Variant A by phrase (a clause can hit two): before I 77, whether to 41, hesitate to 10, I meant to 4, until I 3,
wait ... then 1. Last 14 days: before I 13, whether to 11, meant to 4, hesitate to 3, until I 2, wait ... then 1.

Variant A by family (all / 14 d), B in brackets: look 44/6 (0), move 41/7 (0), harvest 8/1 (7), lamp 8/3 (6),
fire 6/5 (2), water 5/3 (3), sow 4/0 (4), gather 3/0 (1), fieldcraft 2/1 (1), beachcomb 1/0 (1), shore 1/1 (1),
mow 1/0 (0), note 1/1 (1), dig 1/1 (0), book 1/1 (0), climb_tree 1/1 (1), net 1/1 (1), candles 1/0 (0). 22 of the
40 families lose nothing.

Variant C by family (all / 14 d): move 28/7, look 12/2, harvest 6/1, lamp 6/3, fire 4/3, sow 4/0, water 3/3,
fieldcraft 2/1, gather 2/0, beachcomb 1/0, note 1/1, dig 1/1, climb_tree 1/1, shore 1/1, net 1/1.
By phrase: whether to 33, before I 30, hesitate to 8, meant to 3, until I 2, wait ... then 1.

## 3. Forty of variant A's dropped rows, read by eye (judgement, one reader)

Sample: 20 of the 32 recent rows, then 20 older drawn evenly across phrases (seed 6496).

- **False fire removed: 32.** A doubt ("I must decide whether to light the lamp ..."), a report ("I meant to water
  the herbs, yet the tap yields nothing"), a hesitation ("yet I hesitate to strike the flint"), or the fired act is
  the thing put off ("I must test Herbart's math against the sea's chaos before I untangle the netting").
- **Genuine deed lost: 5** (12.5%). All five have the deed standing outside the deferred part:
  "I want to tend the fire and let the heat settle before I answer ..."; "Before I can map the horse's refusal ..., I
  must fetch fresh ink or open the book"; "I want to step out of the room and tend the bees ..., before I return";
  "I want to watch the fire's light for a moment before deciding whether to read or search"; "I meant to bank the
  fire ..." with the intention "I want to bank the fire before the night fully darkens".
- **Unclear: 3.** "decide whether to stand still ... or move to the wood to gather dry logs" (the voice's own act
  field said gather logs); "I cannot write until I light the lamp"; "before I can just watch the light on the cat's fur".

Variant C on the same 40: drops 25 false and the 3 unclear, keeps all 5 genuine, keeps 7 false fires (the object
stands before the phrase, so the rule cannot tell). The other 45 C drops were also read: 44 false, 1 genuine
("... before I try to name it ag[ain] I want to stand at the gap and watch the sea", an old 200-character row where
thought and intention ran together). The intention exception in section 4 keeps that one; with it C drops 73 and I
found no clear genuine deed among them (3 unclear).

All six refusals named in F-7725 (b) are dropped by C: light the lamp (4 rows), wait for the bed to drain then dig
(1), before I untangle the netting (1), meant to water the herbs (3), hesitate to strike the flint (1).

## 4. Recommended rule (for the build job; not built)

Place: one helper called from one line beside the weak-intent check at `core/dispatch.py:514`, with its own decision
name (`DROP-deferred`) so `hands.decided` rows can be counted apart from `DROP-weak-intent`. Not `_AS_DELIB`: that
path is gated families only and misses `move` and `look`. Mirror it in `scripts/actions_decision_replay.py`
`_decide_fate`.

On the lower-cased clause, for each phrase, take the text after the match up to the stop; drop the candidate when
the family's object stands in that text as a whole word.

| Phrase | Pattern | Deferred span ends at |
|---|---|---|
| whether to | `\bwhether to\b` | end of clause |
| before I | `\bbefore i\b` | next `,` or `;` |
| until I | `\buntil i\b` | next `,` or `;` |
| I meant to | `\bi (?:had )?meant to\b` | next `,` or `;` |
| hesitate to | `\bhesitat\w* to\b` | next `,` or `;` |
| wait ... then | `\bwait\b[^.!?;]{0,80}\bthen\b` | end of clause |

Exception: keep the candidate when the intention is not empty, holds the object, and holds none of the six phrases
(I said plainly what I want; the doubt was only in the thought).

"decide whether to" needs no pattern of its own: "whether to" covers it.

## 5. Not checked

- 829 FIRE decisions (16%) gave no clause under today's `classify` (acts added by the sentence reader or
  `look_find_verbs`, rows cut to 200 characters before 2026-10-04, code changed since). They are untested.
- `classify` was run against today's code and today's room state, not the state at the time of each row.
- Rows that were staged, not fired, were not replayed; a staged doubt can fire later from the stage.
- The labels are one reader's judgement, no second reader.
- What Du does after a dropped doubt (whether the deed comes back as a plain will) is not measurable from a replay.
