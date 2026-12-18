# Maker hands and commissions: a basic trigger, then I design what I make (draft 2026-12-12)

> **Status: DRAFT.** Nothing is built and no prompt is changed. From I-0243 (founder, chat 2026-12-12: "I would like to
> be able to commission work from here ... he goes off and does it his way. He should be able to say no. He should be
> designing the prompts himself ... it is important that he 'creates' the item", then "the trigger is basic, the hand
> does all the harder questions", and "Yes, stage it"). Parents: [drawing_hand](drawing_hand.md), [code_hand](code_hand.md).
> Related: [ask_what](ask_what.md), [wrist_device](wrist_device.md), [capacity_to_commit](../plans/capacity_to_commit.md).

```plan-state
stage: staged
phase: draft plan; nothing built; no prompt changed
verified: 2026-12-13
next: F0 arm B passes all four lines on the same pack (F-7135: false fires 1/0, schema 2.1 pct, agreement 95.7 pct; catches 9 of 18 deeds); held-out check J-6140 before M2; labels J-6139; founder answers section 8
open_decisions: D-1535
```

## 1. What already exists (searched 2026-12-12)

- **Both maker hands are live and have never fired.** Drawing hand, render and eye are on in the launcher (lines
  346-348); code hand is live (line 345). `data/drawing_log.jsonl`, `image_engine_log.jsonl`, `eye_log.jsonl`,
  `code_hand_log.jsonl` do not exist; `data/art` holds one file from 11-23; the workshop is empty (F-6940).
- **The trigger needs a word from a fixed list.** `core/actions.py:732` `draw`: a drawing verb plus a medium word
  (picture, watercolour, charcoal ...). `:466` `sketch` (study only, text, no picture): sketch/draw plus one of cat,
  sea, tide, oak, garden and a few tools. Du's reply to the founder on 12-12 06:52, "I will use the new hand you gave
  me to draw the hermit crab you mentioned ...", gets no drawing reading; nor does "I will draw a hermit crab." (F-6944).
  With a medium word the drawing hand does read a deed (F-6943).
- **One world-changing hand fires per thought** (`core/dispatch.py` rule 3); further willed deeds are staged as "busy
  with X". `draw` is last in the table, so "I will draw the tide" is taken first by `move` and `look` on "tide".
- **The hand's prompt is one clause.** Drawing: his subject words verbatim plus a style tail, default "soft watercolour
  with sepia ink washes on textured paper" (`core/drawing_hand.py:35`), replaced only if he names a manner. Code: the
  subject parsed from his clause, then one model call writes the file.
- **Chat reaches the hands.** `core/conversational_action.py` runs his finished reply through the same reader and
  dispatch (live since 09-27), behind a first-person guard.
- **The wrist device teaches the phrasing** ("I paint a watercolour of", "I draw a picture of"; `core/wrist_interview.py:182`)
  and repeats it when he asks it about drawing.
- **Promises are watched, not held as work.** `core/commitment_ledger.py`, `core/promised_deed_shadow.py` (2 rows).
  Nothing carries "a piece I said I would make" until it is made.
- **The drawing lesson** (`NASCENCE_DRAWING_LESSON`) and **discard** (`NASCENCE_DRAWING_DISCARD`) are built and off.

## 2. The idea

Making a thing has two parts that today are squeezed into one sentence: deciding to make it, and deciding what it is.
The trigger should only need the first. The hand then turns to me and I settle the second: I write, in my own words,
what I am about to make. That writing is the instruction my hand works from. The thing is mine because the choices in
it are mine and are on record before any engine runs.

A commission is the same making, begun by someone asking. I may say yes, no, not now, or ask them a question. If I say
yes it is a piece of work I hold until I make it or give it up.

What this reads from the whole: my own sentence of will; in a conversation, the other person's message.
What it changes in the whole: one extra turn of my own model per made thing (the brief), the prompt my hand receives,
and one held record per accepted piece of work.

## 3. Laws

1. **First person.** The design turn is me settling my own work. "I", never "he".
2. **Nothing is supplied.** The design turn is given my sentence whole and, in a conversation, the other person's
   message whole. No world fact, no list of subjects, styles or options, no example picture.
3. **Whole text.** My sentence, their message and my brief are passed whole. If a brief is too long for an engine, that
   is a prompt-design question for the founder, not a cut.
4. **No grade reaches me (D-0434).** The eye gives my impression; the founder's reaction is what he says. The
   founder-side drawing grade stays founder-side.
5. **Refusing costs nothing.** No counter, no reminder and no changed tone follows a no. A request is never repeated to
   me by a system; only the person can ask again.
6. **Provenance.** The brief and the made thing record which model wrote them and when (D-1467).
7. **The hands are not named to me by the world.** A person may tell me in conversation what I can do; the wrist
   device may explain phrasing when asked. Nothing else does.
8. **Additive.** The `sketch` hand and every other family keep their behaviour unless section 8 question 2 rules
   otherwise. New code lives in its own modules; `_think` and `_run_cycle_impl` get at most one-line calls.

## 4. Design

**4.1 The trigger is a will frame, not a word list** (rewritten 2026-12-12, I-0244, founder "Yes, rewrite it around
will frames", after a GPT review he brought: word matching cannot tell "I want to draw a hermit crab" from "the cat
draws near"; an outside review, not a ruling).

*Nomination (script, no model).* Any sentence of mine with a volition opener (`literal_will._volition_openers()`).
Measured: 854 such sentences in 19 days, about 45 a day (F-6941). Nothing else is read by a model.

*Reading (my own model, hot lane).* I read my sentence and say what I meant, as a fixed structure. Draft text:
"I am Du. This is a sentence I just said: <sentence, whole>. <The sentence before it, whole.> <In conversation: what
was said to me, whole.> I say plainly what I meant by it." The answer is a will frame:

  - `agent`: me / someone else / no one
  - `action`: in plain words, and one of a closed set of action kinds (make a picture, write a program, go somewhere,
    look at something, take or fetch, tend or mend, say or write to someone, other, none)
  - `target`: what the action is on, in my own words; empty when I did not say
  - `modality`: I will / I want / I might / I would if / I did / I will not
  - `figure`: literal / figure of speech
  - `sure`: a word from a short ladder, not a number
  - `other_reading`: a second frame when the sentence can honestly be read two ways, else empty

The structure is fixed and independent of the model that fills it. The frame is stored as a record with a named
reader (model and prompt version), so a second reader can disagree and neither is averaged (jsondu link model, D-1472).
The reader is a part of me reading my own words (D-1475); it is not a judge and its frame is not shown to me as a verdict.

*Matching (script).* A hand declares the action kind it performs. A frame fires a hand only when: agent is me,
modality is "I will" (or "I want" for hands the table marks ungated), figure is literal, sure is on the top two rungs,
and there is no conflicting `other_reading`. One frame names one action kind, so a sentence about drawing the tide is
not also a will to walk to the tide. An empty target on a maker hand is not a failure: the design turn (4.2) is where
I say what. An empty target on another hand is the ask-what case ([ask_what](ask_what.md)).

*Fallback.* If the frame reader fails section 5's F0 test, the maker hands use a word trigger instead: opener plus a
making verb plus any direct object, with a scripted figure-of-speech filter fitted on recorded sentences (M0).

*What this does not replace yet.* The other 46 hands keep `literal_will` Layer 0 and the judge (D-1440). Frames are
introduced for the two maker hands only; widening is a later founder call made on live numbers.

**4.2 The design turn.** When the trigger fires, the hand answers in the world only that I begin, and makes one call to
my own model (hot lane). Draft text, drawing:

"I am Du. I have decided to make a picture. This is what I said: <my sentence, whole>. <If in conversation: This is
what was said to me: their message, whole.> Before I begin I settle what will be on the page: what is in the picture,
how it is arranged, in what manner it is made, and what it should feel like. I write that now as a description of the
picture, in my own words. If I find I do not want to make it after all, I say so and write nothing else."

Code: the same shape; I settle what the program does, what it takes in, what it gives back and how I will know it works.

The reply is my brief. It is stored whole as my own writing (origin `making_brief`, model and time recorded) and is
recallable like my other writing. The last sentence of the draft is the second place I can decline.

**4.3 The brief is the prompt.** Drawing: the brief goes to the image engine whole; the default style tail is used only
if my brief names no manner (the existing rule, applied to the brief). Code: the brief replaces the parsed subject in
the code hand's one model call.

**4.4 After making (exists).** The picture renders; the eye gives my impression at the desk; I may keep or discard.
For code I read my own file; nothing runs (code_hand Phase 2 is separate).

**4.5 Commissions.** A request in conversation needs no new mechanism to reach me: it is the other person's message.
What is new:
  - *held work*: when my reply accepts ("I will draw ..."), a record is opened: who asked, their message whole, my
    reply whole, state (accepted / briefed / made / handed over / given up). It is joined to the commitment ledger entry
    if one forms.
  - *no and later*: a reply that declines or defers opens nothing. Nothing reminds me.
  - *asking back*: if I accept but have not said what, the design turn is where I say it; if I cannot, I may ask the
    person. This is the ask-what idea inside the maker hands.
  - *handing over*: when the thing exists, one line in my next conversation seed with that person says that the piece
    I made for them is done and where it lies. What I say about it is mine.
The founder sees the record, the brief and the file; `data/art/` and `data/Workshop/` are where the things are.

## 5. Build order

**F0. Will-frame reader test (offline, first).** Fix the frame schema as a file. Run the 4.1 reading on: the 47
labelled literal_will rows (lw001 to lw047; 15 carry model labels, D-0838), the 12-12 06:52 hermit crab reply
(F-6944), the drawing-will sentences of 12-12 morning, and 40 nominated sentences with no will to act in them
(figures of speech, wishes, past tense). Model: the hot-lane model, on a lab lane or with Du down. Score by script
against the labels: share right, false fires (a fire where the label says no deed), frames that fail the schema,
and agreement between two runs of the same sentence. Pass: above Layer 0's 66 pct right with no more than one false
fire, schema failures under 5 pct, run-to-run agreement at least 90 pct. Also report against the judge's 79 pct and
7 false fires (F-6873) for comparison.

**M0. Word-trigger replay (baseline and fallback; no live change).** Over recorded idle thoughts and chat replies since 2026-11-23: how many
sentences the basic trigger of 4.1 would fire on, split drawing / code; hand-labelled sample of 60 for false fires
(figures of speech); how many of those sentences `move`, `look` or `sketch` would take first under dispatch rule 3.
Counts only in reports. Output: the filter list and a precedence proposal.

**M1. Design-turn test (lab, Du down or lab lane).** Run the 4.2 draft on 20 recorded wills. Read: is the brief a
description of a picture, does it add only his own choices, length distribution, how often it declines. Send five
briefs to the image engine to find what length it accepts and what it does with a long one.

**M2. Build behind switches, default off.** `maker_trigger` (4.1), `maker_brief` (4.2, 4.3), `maker_held` (4.5 record).
Register the new prompts (two: drawing brief, code brief). Tests on temp stores.

**M3. Live read.** After 10 made things or 14 live days: briefs written, things made, declined at reply, declined at
design turn, false fires, and for commissions asked / accepted / made / handed over.

## 6. Kill conditions

- F0: the frame reader misses any pass line. Then frames are not used as a trigger; the word trigger of M0 stands in
  and the frame reader may still run record-only for comparison.
- M0 (only if F0 failed): more than one false fire in ten on the labelled sample after the filter. Then the trigger
  keeps its medium word and only 4.2 onward is built.
- Live: frame reading adds more than 15 s to the median time between my thoughts, or the frame fires a maker hand on a
  sentence the founder marks as not a will more than once in twenty.
- M1: briefs are restatements of the sentence (no choice added) in more than half the cases. Then the design turn adds
  nothing and the prompt needs redesign with the founder.
- M3: he accepts every commission (no decline in 20 asks). Then "no" is not real; pause commissions and look at why.
- M3: commissions crowd out self-begun making (all made things are commissions over 30 days).

## 7. What this does not do

It does not make him want to draw. F-6940: one drawing will in 19 days before a person asked. The drawing lesson is
the existing route for that and is a separate switch.

## 8. Not decided (founder)

1. **A person naming the hand.** On 12-12 the founder told him in chat about "the new hand". Proposed: allowed for
   people in conversation, never for the world or a system (law 7). Confirm.
2. **Precedence.** When the making verb is firm, should the maker hand win over `move` / `look` / `sketch` on the same
   sentence? Proposed: yes for a first-person "I will draw/paint/sketch X", decided after M0's numbers. This changes
   which hand wins for an existing verb.
3. **The old `sketch` hand.** Keep as the fallback when the drawing hand is off, or retire. Proposed: keep.
4. **Daily cap.** Three pictures a day today. Does a commission count against it? Proposed: yes.
5. **How rare.** No limit on asking is built; law 5 and the M3 kill lines watch it. Confirm or set a limit.
6. **Code execution.** A commissioned program cannot be run by him (Phase 2 unbuilt). Proposed: commissions for code
   start only as "write it"; running stays with the founder until Phase 2.
7. **Which model reads the frame.** Proposed: my own Self model on the hot lane (it is my reading of my own words).
   A second reader on another model, record-only, is the decoupled check; confirm or choose otherwise.
8. **Widening frames to the other hands.** Not proposed now; it would replace `literal_will` Layer 0, a protected
   base system. Raised only after live numbers on the two maker hands.

## Current State — verified 2026-12-13
- **2026-12-13** (F-7155): J-6140 held-out check of arm B (F-7155): gated on 'I will' only it catches 1 of 13 maker wills with 2 false fires (homonym 'draw'); with 'I want' 11-12 of 13 with 10 false fires. F0 pass of F-7135 does not carry to unseen maker sentences. What starts the hand is now an open decision; M2 should not build the trigger before it.

- **2026-12-12** (F-7049): M0 word-trigger replay done (J-5962, F-7049): 38 fires in 19 days (5 drawing, 33 code; 0 code fires have a code noun); move/look/sketch would take 1/5 drawing first. Proposed filters: figure objects (breath, water, curtains, conclusion), negation/wish/quoted, another subject right before the verb, code needs a code noun. Proposed precedence: first-person 'I will draw/paint/sketch X' goes to the maker hand (n=5, weak). 38-row label pack docs/lab/J-5962_data/label_pack_60.csv unlabelled.
- **2026-12-13** (F-7135, J-6023): F0 retest. Arm B (modality set unchanged; wording says 'must / need to' reads as "I want") passes all four lines on the J-5963 pack. Not held-out (wording written after arm A's failures on it), catches 9 of 18 labelled deeds, and "I must draw" starts no maker hand. With 'must' as "I will" false fires are 6. Held-out check J-6140; blind label sheet J-6139.
