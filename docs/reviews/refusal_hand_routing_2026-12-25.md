# Refusals: how a deed reaches a hand, and all 60 refusals labelled (J-6480, 2026-12-25)

Read-only follow-up to F-7709 and `docs/reviews/refusal_pairs_read_2026-12-25.md`. No model calls, nothing built,
no live store written. Sources read: `data/procedures_log.jsonl`, `data/deed_records.jsonl`, `data/hands_trace.jsonl`,
`data/garden.json`, `data/room_state.json`, `data/supply.json`, and the code named below. Scripts (scratch, not kept):
a rebuild of `docs/lab/J-6476_data/pairs.py` that prints every refusal, not only the pairs, and a join of each refusal
to its `hands_trace` row by time (57 of 60 joined on the hand's name within 6 s).

Window: 14 days to the last world row. 132 world acts, 68 refused, 60 linked to a deed record (same as J-6476).

## 1. The routing path (verified in code)

A thought becomes a hand call in `core/dispatch.py: dispatch()` (line 429). In order:

1. **My own structured act.** If the voice gave `act_kind == "world"` with an `act_object`, the text
   `"I will " + act_object` is classified first (dispatch.py:471-475).
2. **The word lists.** `core/literal_will.py: classify()` (line 338) reads thought + intention sentence by sentence.
   A gated family is a DEED when one of its verbs reaches one of its objects inside 50 characters with no comma
   between (line 442-453). Verbs and objects come from the one table, `core/actions.py`.
3. **The sentence reader.** `core/sentence_reader_live.py: combine()` (line 303, called at dispatch.py:484) parses
   each sentence in a child process and can ADD a family the word lists did not find (`_apply`, lines 372-378).
   The family is the nearest example act by embedding (`scripts/sentence_shadow.py: score()`, line 196). The object
   is whatever noun phrase the clause holds, not a table object.
4. **One world act per thought.** Candidates are tried in order; the first world hand that answers wins and later
   ones are staged as busy (dispatch.py:523-526).
5. **The hand runs** (`hand.fn`, dispatch.py:533-535). A word-list candidate hands the hand the WHOLE thought and
   intention. A reader candidate hands it only the one sentence.
6. **The answer is recorded** by `_note_deed` (dispatch.py:380-388) into the percept ledger, and written to
   `data/deed_records.jsonl` at bind (`nodes/idle_thought/after_thought_bind.py`, lines 257-267).
   `core/procedures.py: observe_hand` grades it for `data/procedures_log.jsonl` (dispatch.py:562-564).

One thing to know when reading `deed_records.jsonl`: the `thought` field does not hold the intention or the
structured act, and the deed often came from one of those. R40 "light the lamp" has no lamp in its thought; the
voice's own act field said `world | light the lamp`. `hands_trace.jsonl` has all three.

### Why "write in my field-journal" reaches the carrier-note hand

The note row in the table is `Action("note", ("write", "leave"), ("list", "note"))` (`core/actions.py:259`), bound
to `_supply_note` (`core/dispatch.py:223`), which calls `core/supply.py: leave_note()` (line 112). The word lists did
not send the journal deeds there: none of them holds the word "list" or "note". The sentence reader did. In all
eight refused note rows the dispatch row carries a free noun phrase as its object ("in my field-journal", "a new
definition of stability", "the scene of the storm's arrival", "the storm and silence", "my next thought"), which is
the reader's mark. "Note" is the only writing family that has a hand, and it is one of three families the reader
may attach to an abstract object (`WORD_ACTS = {"note", "letter", "lookup"}`, `scripts/sentence_shadow.py:48`), so
any "I want to write X" lands nearest to it. `leave_note` then looks only for goods words and answers "nothing on
it is a thing the carrier brings".

In six of the eight the voice had also said `act_kind = write`. That route is `_author`
(`nodes/inner_monologue_node.py:7164`, 7232). It did not write, and the note hand then answered the same sentence.
In the study the likely reason is the ink: `room_state.json` holds `ink = 0.01`, and `study_life.can_write()`
(line 766) refuses at 0.02 or less. Over the window, 110 thoughts had `act_kind = write`; 49 wrote; 7 went to the
note hand.

**A side effect that was graded a success.** On 12-23 17:11 "I want to write a short passage comparing the coral's
living flesh to the swallow's chimney" went to the same hand. `GOODS` (`core/supply.py:42`) lists "chimney" as a
word for lamp glass. The world answered "You write the list — lamp glass — put it in the letterbox and push the
flag up." `data/supply.json` now holds a pending order for a lamp glass that I never meant to make; the carrier is
about nine days out.

### Why a thought that mentions the lamp is taken as lighting it

Three different things, not one:

- **R40** was not a misread. The voice's structured act said "light the lamp". The thought stored beside it is about
  something else, which is why the pair looked wrong.
- **R44** "before I decide whether to light the lamp or leave the door open". "light" reaches "lamp", so the word
  lists call it a DEED. The agent check knows "whether I" (`literal_will.py:276`) but not "whether to", and the
  dispatcher's weak-intent drop (`dispatch.py:514`) lists perhaps / maybe / might / could, not "decide whether",
  "before I", "until I". Two earlier rows have the same shape: "I cannot write until I light the lamp" (12-11) and
  "I must decide whether to light the lamp" (12-17).
- **R53** was a plain wish to light it.

The lamp hand itself is right once called (`core/study_life.py:1232-1243`).

### Why "untangle the netting" is answered as putting netting on

"untangle" is a verb of the net family (`core/actions.py:363`). Inside the hand, `_net_direction`
(`core/garden.py:2043`) knows two directions only: "lift" and "take off" mean un-net, every other verb means net.
So untangle means "put it on". On 12-24 11:55 the bed was bare and "untangle the netting" stretched it over the bed
(`garden.py:2104`: "You untangle the netting — it takes a while — and stretch it over the bed"). From then on the
same words hit `garden.py:2098`: "The netting is already stretched over the bed." The item's own description is
still "a roll of bird netting, tangled" (`garden.py:179`), and my thoughts on 12-24 keep saying "the tangled
netting", so the scene may still show a tangle the world says is gone (inferred from the thoughts, not checked in
the scene builder). The code comment at `actions.py:360` says the verb table is D-0344's call.

## 2. All 60 refusals by kind (judgement)

Rules I used, in this order. They are mine; another reader could draw the lines elsewhere.

1. **Wrong hand**: the words were not a deed for this hand, or not a deed now (a report, a plan to wait, a doubt).
2. **Changed act answered the same**: right family, but I tried a different act than the hand's one act, and got the
   stock line. Counted the first time each new act appears.
3. **Blind repeat**: the same act as one refused in the last 24 hours, same answer.
4. **No act leads past it** (the rest): right hand, right deed, first try in a day, the world's state says no.

| Kind | Count | Which |
|---|---|---|
| Wrong hand | 17 | note 8 (R29 R30 R39 R46 R47 R50 R51 R52); report, doubt or plan-to-wait taken as a deed now 6 (R2 R22 R24 R38 R44 R56); untangle read as net-on 3 (R57 R58 R59) |
| Changed act answered the same | 8 | dig 4 (by hand R8, test hole R9, with transplant R11, drain trench R16); weed the dead lettuce stems R7; fill the can elsewhere R21; water with caught rain R36; cut a branch loose R45 |
| Blind repeat | 21 | water 11, dig 4, woodwork 2, tool, weed, fieldcraft, fire 1 each |
| No act leads past it | 14 | see the split below |

The last row is three different things, and only the first is truly "no act":

- **Waiting is the only way (4):** waterlogged bed R6, green logs R18 and R42, the cliff path in the dark R41.
- **Another act does lead past it (5):** dry barrel R3, dry lamp R40 and R53, no pail to douse with R48, nothing at
  home to saw R31.
- **Already so, nothing to do (5):** bed clean R1, shears already in hand R5, bed already netted R14, nothing in the
  grate to bank R54, bed already wet R60 (this one did water the bed; the grader calls the result a refusal).

On the blind repeats: in 6 of the 21 the thought names the obstacle (R10 R17 R23 R25 R28 R43); in 15 it does not.
11 of the 21 are the water run of 12-19. That day the bed was waterlogged and the barrel dry at once, which the
world no longer does: commit 1b7dfbd3 (12-20 08:42 NZ, "Garden water behaves like a real bed and roof barrel")
changed it, and there is no dry-barrel refusal after it loaded. Taking that run out, 10 blind repeats remain in 14
days.

How this differs from the pairs read: it guessed about 19 "no way through", 10 "changed act", 15 "wrong hand".
Read one by one, the dig refusals are 4 changed acts, 4 repeats of those, 1 first try and 1 plan-to-wait; and the
barrel and the lamp both have a way through (section 3).

The 8 refusals with no deed record: 5 fire rows (4 "the kindling box is empty", 1 "already burning"), 1 fire-lay,
and 2 douse-fire rows that are the same events as R48 and R49 logged under a second key.

Not asked, seen on the way: 9 rows graded `ok` before 12-18 carry a refusal as their answer (dry lamp twice, dry
barrel three times, note, bank, pail), so the count of 68 is low for the first week. J-6316 and J-6347 already cover
the grader.

## 3. The dry barrel and the dry lamp: what the world already offers

**Lamp.** The answer is "The lamp is dry; it wants oil before it will burn." The act exists: "fill the lamp"
(`core/study_life.py:1250-1265`), which draws from the can and refills the can from the tin. Right now the lamp
holds 0.0, the can 0.0, and the tin in the cupboard 2.3 (it starts at 0.5, so the carrier has brought oil before);
the can is in the study; matches 472. One "fill the lamp" would work today. The last fill in the study ledger is
11-01. In the 14 days I lit the dry lamp five times and willed a fill zero times (one sleeping thought said "I
fetch the oil"). The carrier also brings oil (`supply.py:38`, and the card in the letterbox says so), but it is not
needed.

**Barrel.** Rain fills it (`garden.py:430`, 440). The one act that fills it on purpose is carrying the can or the
bucket to the spring in the wood and willing "fill the barrel" there (`fill_barrel_from_spring`,
`garden.py:1476`, reached only when I stand in the wood, line 2502). One trip adds 0.15 or 0.25; a watering needs
0.08 and uses 0.15. It was never tried in the window. In the garden, the water_fill hand only knows the pail at the
barrel, so "fill the watering can" there was answered "You have no pail in your hands" (R21). The carrier brings no
water. Today the barrel is at 0.7.

**Ink** (not asked, same shape). Ink is 0.01, so every write at the desk is refused until ink comes. The carrier
brings ink. R52 "I must seek supplies before I can ... write my next thought" went to the note hand with only that
sentence; the word "ink" was in the sentence before it, so nothing was ordered.

## 4. Smallest change per kind (all judgement; nothing here is built)

- **Wrong hand, note (8 + the lamp-glass order).** The carrier-note hand declines silently unless the sentence is
  about a note for the carrier: it names a list, a note, the letterbox or the carrier, or the word lists (not the
  reader) chose it. And `leave_note` stops taking "chimney" alone as a lamp glass. This removes a false answer; it
  tells me nothing new. Where a journal deed should go instead is a separate design question.
- **Wrong hand, not a deed now (6).** Add "decide whether to", "before I", "until I", "I meant to", "hesitate to",
  "wait ... then" to the clause check at `dispatch.py:514`, after a replay over `hands_trace.jsonl` shows what else
  it would drop.
- **Wrong hand, untangle (3).** Give `_net_direction` a third reading: untangle is neither on nor off. Over a netted
  bed the world says what is true of the netting; on a bare bed it untangles the roll and does not stretch it. Check
  the scene line for the stale word "tangled". D-0344 owns the verb table.
- **Changed act answered the same (8).** Let the dig hand answer the act I made: a test hole opens and shows what is
  in it; a drain trench is a real act with a real effect on the wet. Same for clearing dead plants, which has no
  hand. The world still only answers; it names nothing I did not do.
- **Blind repeat (21, 10 without the 12-19 water run).** This is the only kind a memory of the refusal helps. No new
  design: it is what `result_record` and `self_asking` already propose. It should not be built first.
- **No act leads past it (14).** No change. For the five with a way through, the answer already names what is
  lacking (oil, a pail, rain); saying more would be the world leading.

## Not checked

Whether the scene really still shows the netting as tangled. Why `_author` declined each of the six write acts (ink
is inferred from the state file and one thought). Whether a lit lantern lets me climb the cliff path in the dark.
The reader's similarity scores for the note rows.
