# Sentence reader W1: which places can switch (2026-12-18, J-6335)

Preparation only. No production code, flag or launcher was changed. Du was down.
Plan: `docs/staged/sentence_reader_rollout.md`. Data: `docs/lab/sentence_reader_w1_2026-12-18/`.

## Verdicts, in order

"Switch" below always means **veto only**: the old words still fire the deed, and the reader may stop it. The reader
cannot yet fire deeds here (of the old hits it kept, it named the act for garden 20/52, book 60/172, move 56/128,
letter 4/12, cat 0/20).

"Vetoed" counts old-fired sentences the reader would stop (sample of up to 200 per place).

| # | place | vetoed / tested | hand-read vetoes: right | verdict |
|---|---|---|---|---|
| 1 | Garden deeds: `core/garden.py:1566` `_wills` and `_wills_*` | mow 15/16, trap 12/12, water_fill 14/14, feed_birds 13/13, weed 9/13, sow 11/19, harvest 39/55, water 21/38 | 14 of 16 (1 wrong, 1 debatable) | **Switch now** |
| 2 | Cat tend and call: `core/cat.py:2804` `_TEND_RX`, `core/cat.py:3158` `wants_call` | tend 65/83, call 5/7 | 11 of 12 (1 unclear) | **Switch now** |
| 3 | Letter to Travis: `nodes/inner_monologue_node.py:5394` | 35/47 | 10 of 12 (1 debatable, 1 was a missing verb, since added) | **Switch now** |
| 4 | "Another book": `nodes/inner_monologue_node.py:5536` | 6/12 | 6 of 6 | **Switch now** (small) |
| 5 | Letterbox errand: `_letter_fetch_wanted`, line 1140 | 17/32 | 10 of 12 (wrong: "drawn to fetch", "pull to collect") | Needs labels |
| 6 | Move latches: lines 4830-4885 | 72/200 | 6 of 12 (5 wrong, 1 unclear) | Needs labels |
| 7 | Read the book: `_wants_read`, line 5442 | 34/200 | 4 of 12 | Needs labels |
| 8 | Look, fire, tea, water, beachcomb, gather latches: lines 4932-5112 | look 7/59, the rest 2 to 5 of 5 to 13 | not judged except look and fire (mixed) | Needs labels (little to gain) |
| 9 | Move destination guard: `_move_dest`, line 1042 | replay not meaningful | - | Leave alone |
| 10 | Friend letters: `peers.reply_intent`, `initiation_target`, `question_to_friend`; record player; browse; drive off the tom | 0 to 4 hits each | - | Leave alone (too little text; already grammar-aware for letters) |

## What the reader can answer

| question the old code asks | reader record |
|---|---|
| Is this my clause with this verb, or only a mention ("cut grass", "the unsent letter lingers")? | Yes. This is where it wins. Needs the clause list, which `decide()` does not return today. |
| Negated or asked as a question? | Mostly. Negation sometimes leaks in from a neighbouring clause. |
| Who? | Only as a filter (it reads I and imperative clauses). No field. |
| When? | No field. Past tense is unreliable: "I cut", "I stroke", "I let" read as past. |
| Wish or pull ("I feel the pull to open the book")? | Reads it as weak. The old places accept it as a will. Needs the founder's or labelled answer per place. |
| From or to, which place? | No. One thing per clause. |
| Which object or which cat? | No (`thing` is one head noun). Keep the old matching. |
| Truth, quality, topic | Not asked by these places. |

## The exact change for 1 to 4 (not made)

One helper, next to the shared reader process the hand-gate work is building, for example
`veto(sentence, verbs) -> reason or None`:

- veto when no I or imperative clause in the sentence has a verb from `verbs`, or the sentence is a question, or
  every such clause is negated;
- **never** veto on past or weak;
- no veto when the reader is down or slow (old behaviour stands);
- log each veto with the sentence, and give each place its own flow switch.

The record must expose per-clause `verb, neg, mod` (`ReaderC.decide` in `scripts/sentence_shadow.py` drops them).
Call it from `garden._wills` (and `_wills_dig`, `_wills_trap`, `_wills_tool`, `_wills_compost`, `_wills_net`), from the
tend and call gates in `cat._react_impl`, and at lines 5394 and 5536 of the monologue node. Each caller tests the
sentence the old words matched, not the whole thought. Check first that the hand-gate wiring does not already veto the
same deeds through `core/dispatch.py`.

Verb lists must be wide: my first lists missed climb, step, tend, fetch and draft and produced false vetoes.

## Has this done harm already?

Among replayed sentences whose cycle did record that deed, the reader would have stopped 28 of 59 garden cycles,
4 of 5 cat cycles, 8 of 44 move cycles and 3 of 27 look cycles. Mowing fired on "The salt air mixes with cut grass".
Of the 4 cat ones, 3 are the past-tense misread, which is why past must not veto. The trace does not say which path
fired the deed, so these are not proof that the old words alone did it.

## Liveness

Seen in code: the monologue latches and letter, book and errand triggers have no flag. Garden is `ENABLED = True`.
Cat tend runs from the monologue (line 4734) and `dispatch._cat`. The wide reply matcher is shadow (log only);
`PEER_CONTRARY_MATCH_WIDE` is live. Place and cooldown gates (in the garden, letter waiting, two hours between letters)
still apply after the words.

## Method and limits

- Text: a random 14,000 of 77,792 thoughts in `data/hands_trace.jsonl`, thought plus intention. Old checks ran from a
  throwaway worktree at HEAD (04117ac2), pure functions only. Counts are about wording; place gates were ignored.
- `_wants_read` was replayed without its book-title branch. `_move_dest` is only called after a move is decided, so
  replaying it on all thoughts says nothing about it.
- The hand judgements are mine, about 12 per place, one reader, not blind.
- Verb sets were widened after the first hand reading (`fix_verbs.py`), so those numbers are not held out.
- Not replayed: keepsakes, creature naming, study, shore, wood, fieldcraft, drawing, code, web, hum and wrist hands,
  library topic. Most ask which object, which this reader does not answer.
