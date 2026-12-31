---
name: correspondent_portfolios
description: I keep a portfolio on each one I deal with, built at night from our letters and talk, and I write from it instead of from my last letter
---
# Correspondent portfolios (draft 2026-12-31, step 1 built)

> **Status: ⚪ PARTIAL — steps 1-4 built and switched on 2026-12-31; no live sleep or letter yet; step 5 not started**

```plan-state
stage: partial
phase: steps 1-4 built and switched on 12-31 (Travis) for Travis; no live sleep or letter yet
verified: 2026-12-31
next: after the next start, read the first night notes and letters (J-6785); step 5 not started
```

## 1. Why
Travis, 2026-12-31: "he does not need the full last letter, he needs a recap. Maybe letter writing needs an overhaul."
He described: various bits of information collated, which Du then writes from; something that reads all the letters,
sums them up and links to them; a portfolio per entity (the cat, Travis, Claude, Darwin, the teacher) built at night;
when we were last in contact and how (sent, talked, received); what we were discussing and why; what he wants to
tell, ask, debate or deny; what knowledge holds that up; what he thinks they might say and whether that changes his view.

The fault that raised it: the Travis letter prompt (`nodes/idle_thought/attempt_letter_context.py`
`_founder_context`) carries the newest earlier letter whole, and Du copies from it. The letter of 2026-12-31 00:57
repeats 12 of its 23 sentences from the two letters of 12-25. Read from the files; the actual prompt was not captured.

## 2. What already exists (searched 2026-12-31 by one read-only agent, not exhaustive)
- `core/letter_store.py`: every letter with its state. `core/memory_edges.py`: wrote_to / received_from links.
- `core/identity_estate.py`: a "bond" node per friend, the cat and Travis, with counts and first/last time.
- `core/peer_model.py`: per friend, last topics and reflections (friends only; D-0395 keeps it out of letters).
- `core/peer_letter_notes.py`: the friends' notes on Du (asked, unanswered, differed). The same shape, other way round.
- `attempt_letter_in_parts.py` (D-1639, D-1737, J-6777): Du's own notes on a long thread, one letter at a time.
- `core/common_ground_shadow.py` (shadow): per Travis exchange, claims accepted or corrected, questions left open.
- Night stages: `core/night.py`, `core/night_mind.py`. No per-entity stage seen.
- Missing: one record per entity across letters and talk, what was discussed and why, intentions, backing, expected
  reply, the night step, and letter writing that reads any of it. No record of Claude or the teacher as entities seen.

## 3. Design
One portfolio per entity, four layers. It is one part of him, not a voice per person.
1. **Contacts** (code, no model): every letter and spoken exchange, when, which way, linked to the original.
   "When did we last deal with each other, and how" is answered from here exactly.
2. **What was said** (his own night notes): for each new letter or talk, read whole, one at a time: the points,
   who made each, why it came up. Each note links to its original. Notes are never rebuilt from earlier notes.
3. **Open threads**: questions to me I have not answered, questions of mine not answered, disagreements standing.
   Also points I have already made to them.
4. **What I want**: tell / ask / debate / deny; what I know that bears on it, with sources; what I guess they would
   say, stored as my guess and never as their words; whether that guess changes my view, and why.

Writing then: he picks who and what for, and gets the contacts line, the open threads, what he already said, the one
matter he is writing about with its backing, and can open any original. Deciding there is nothing new to say yet is
a valid end.

## 3a. Provenance on the pieces of a thought (Travis, 2026-12-31)
"This is where I thought we can use dux1 to have confidence and provenance tags on pieces of a thought." The night
process is part of the confidence and provenance system, not a separate one. His example: Du writes a passage about the
cat on the wall. The passage is Du's. Its pieces each have their own source: it was a cat; its colour (he looked and saw
it running away); it had been on the wall (Travis told him; he did not see that). The pieces make up a whole that has a
provenance of its own. (Travis also wrote "fence" once in the example, read here as the wall.)

| Level | Says | Example |
|---|---|---|
| Passage | who wrote it, when, with what model, from what inputs | Du wrote it |
| Piece: the cat | how known, from what | saw it |
| Piece: its colour | how known, how good the look was | saw it, briefly, running away |
| Piece: on the wall | who said so, when | Travis told him; not seen |

- How known: saw, heard, told (by whom), read, inferred, guessed, imagined, unknown.
- Two separate confidences: how sure the record of the source is, and how far he holds the content true. Sure that
  Travis said it is not sure that it happened. Neither reaches 1. A whole passage takes no single truth score from
  its pieces.
- Tie pieces to sources that code recorded when they happened (the sighting, the message), not to a model's memory of
  them. A piece with no matching source stays "unknown"; nothing is guessed from likeness.
- A note from a letter says "I wrote that this happened", never "this happened". Only contacts, percepts and received
  words count as what took place.

What exists: `core/source_record.py` (switch `source_record`, on) records sources and writer per whole item;
`core/provenance.py` holds the label words; D-1467 / `provenance_labels.md` phases 1-2 built, phase 3 not. DuX1 can
link a part of a text (`dux1_live_essay_box.md`), but its live door `core/dux1n_door.py` is off and nothing reads it.
Missing: splitting a passage into pieces and tying each to its source. `cat_dux1_subject.md` already asks for his own
account of an entity beside the entity's own.

## 3b. Added from GPT's review (2026-12-31)
- Positions are dated and appended, never overwritten: disagreeing on the 10th and agreeing on the 20th both stay.
- Entity identity: different names for one entity reach one portfolio; two entities never merge.
- He may change his mind while preparing, including deciding not to argue.
- Relationship observations (recurring subjects, disagreements, misunderstandings, what they taught me), each dated and
  linked to what it rests on, so a later one can contradict it. Known, believed, observed and inferred are kept apart.
- No quick patch for today's repeats; the existing letters are the baseline. Capturing the Travis letter prompt needs
  new logging (none found in the 12-31 idle capture).
- A letter is one model call, so he cannot look something up midway. Writing needs two: choose the matter, then put
  the linked originals for it in whole.

## 3c. Restart safety and the night run (GPT's second review, 2026-12-31; Claude's design, not ruled)
Step 1 already holds this: `core/portfolio.py` rebuilds contacts from the originals and replaces the file in one move.
The night notes (step 2) must hold it too.
- **Key:** the original's own id (letter file name; memory fragment id for a spoken exchange), the same `ref` pair step 1
  writes. One original, one set of notes: running again never makes a second.
- **Status per original:** received, not processed (worked out as "a contact with no row", so nothing can be lost by a
  missed write); processed, awaiting check; checked; failed, awaiting retry (with attempt count and reason).
- **Provenance per row:** the original's id, writer, model, time, and the checker and its verdict once checked.
- **Whole or nothing:** all notes for one original are written in one atomic write, after the reply is complete. A part-done
  original stays "not processed". The portfolio shows how many originals are still unprocessed or unchecked.
- The notes are stored apart from the contacts file, so rebuilding contacts never touches them. A later note is appended
  beside an earlier one, never over it. The checker reads one original and its notes, not the whole history.
- **Night run:** in the night window, one call at a time, stops between originals when a person speaks or Du shuts down,
  and resumes at the next unprocessed one. It must not crowd out other night work: watch the lane waits
  (`post_restart_checks.md`, J-6752).
- Kinds stay apart: a letter, a spoken exchange and something the ear only overheard are different. Overheard speech
  (`core/real_ear.py`) is not a contact. Spoken replies stay outside version 1 (step 5, D-0016).

## 3d. Baseline
`docs/reviews/flags_running_2026-12-31.md` is the state of Du just before portfolios (what was on, what was not yet
loaded, counts for one boot). Keep it unedited, so later changes can be told apart from the other switches. Two of its
readings are corrected in `post_restart_checks.md` section 3. The letter figures in section 7 are the writing baseline.

## 4. Other things to hold
- Source and confidence on every line; nothing is a fact. A teacher is labelled and fallible.
- First person throughout ("I / my"). The portfolio is material, never an instruction on what to write.
- Matters close: an answered or dropped intention stays in the record and leaves the writing prompt.
- Entities differ: the cat sends no letters (contacts and what happened only). Who "you" (Claude) are to Du, and
  where our contact is stored, is not yet checked.
- Cost: night model calls grow with new contacts only, not with the length of the history.
- A judge other than the writer checks notes against originals (wrong speaker is the known failure, D-1737).

## 5. Order (each step useful alone)
1. Contacts and already-said, Travis only, record only. Replay past letters offline against it.
2. Night notes and open threads; same entity, with the restart safety of 3c. Before it changes anything Du reads, the
   checks in `post_restart_checks.md` section 1 are done, so its effect is not mixed with switches that had not loaded.
3. Letter writing reads the portfolio instead of the last letter (switch, off until the replay reads better).
4. Intentions, backing and expected reply.
5. Other entities; later, spoken replies (separate ruling, D-0016).

Step 1 built 2026-12-31: `core/portfolio.py` (test `scripts/_test_portfolio.py`), record only, not wired into Du; run
`python -m core.portfolio --replay` to rebuild `data/portfolios/travis.json`. It matches sentences word for word, so a
reworded point counts as new, and it takes "said to me" from the founder prefix. Running it on a schedule is Claude's
to wire at step 2 (the night notes).

Step 2 built 2026-12-31: `core/portfolio_notes.py` (test `scripts/_test_portfolio_notes.py`), prompts P-0193 (notes) and
P-0194 (check), started by `core/night_mind.py` beside the night thought, behind the switch `portfolio_notes`, on since 12-31 in
`config/du_switches.env` (Travis: switch it on and deal with any consequences; ahead of the order in 5.2).
The night run rebuilds the contacts record first. Claude's choices, not ruled: a talk (his words and my answer) is one
original; only originals from 30 days before the first run are noted (36 of 1,935 on 12-31;
`NASCENCE_PORTFOLIO_NOTES_DAYS` changes it); notes the judge rejects are kept and open no thread; if the open list no
longer fits the window the original is held and logged, which is then a design question. Trial on three real originals:
all written and passed; the checker refused swapped speakers and invented lines 3 of 3 each. One note said Travis warned
my world might be diminished, following a missing "not" in his words, and the checker passed it. Closing of open threads
has been tested with stubs only; the three originals held no questions.

Steps 3 and 4 built 2026-12-31: `nodes/idle_thought/attempt_letter_from_portfolio.py` (test
`scripts/_test_letter_from_portfolio.py`), prompts P-0195 (choose) and P-0196 (write), switch `portfolio_letters`, on. It
falls back to the old letter call when it cannot serve. Claude's choices, not ruled: the writing call gets Travis's words
whole and my own side only as note points; choosing shows points from the last 30 days plus whatever is open; originals
not yet noted are read whole when choosing; a choice of nothing new to say ends without a letter.
Trials on real notes, nothing sent: with old letters handed back whole, one of three letters was 49 of 54 sentences
copied. With points instead, five letters had 0, 0, 0, 1 and 3 sentences already said; one of the five ran to 27
sentences restating old points in new words. All eight trials chose to write, from the same thought. Catch-up of the
30 days: 35 noted, 1 failed, 27 passed the check, 8 rejected (not yet read one by one).

Prompt round, 2026-12-31 (Travis): "valid answer"; no fixed line about who the recipient is, he draws on his own views;
every prompt works for any name. Built: each note carries `about` lines, and `portfolio_notes.views` takes them from
talks only (from his own letters he mostly quoted himself). Not yet run on any note: the wording "only from what they
said". Open: the views are rough; 12 of 33 notes were rejected in the last catch-up and not read; other recipients need
their contacts gathered (step 5). Prompts in full: `docs/reviews/portfolio_prompts_2026-12-31.md`.

## 6. Rulings needed
- D-1210: ruled 2026-12-31, D-1746 (Travis): "Latest letter plus notes: their newest letter whole, history as notes,
  originals for the matter at hand." Current behaviour stays until step 3 is built. Claude's reading, not ruled: with
  Travis, who mostly speaks, "their newest letter" is his last words whole, and my own earlier letters appear as points
  I made, not as text.
- D-0395 keeps peer_model out of letter writing. Proposed: leave it, and build portfolios from the originals only.

## 7. D-1210, the discussion behind D-1746
Ruling: "he writes a letter with the whole thread with that friend in view". Defeater: letters go flat or repetitive,
or the thread pushes the prompt over the window.
- It was about friends. The Travis branch of `attempt_letter_context.py` does not carry a whole thread: it has the last
  spoken exchange, letter counts, undelivered letters and the newest one. So the Travis fix does not wait on D-1210.
- Over the window, friends already get notes plus the newest letters (D-1639, D-1737).
- Sentences repeated in Du's last five letters to each friend (2026-12-31, from `data/Correspondence`): darwin 14 of
  71, lovelace 3 of 70, the other six 0. To Travis: 10 of 16 (12-25) and 12 of 23 (12-31). So the whole thread alone
  does not make him copy. Guess, not tested: with a friend there is a new letter to answer; with Travis there is mostly
  his own last letter.

## Current State — verified 2026-12-31

- **2026-12-31** (F-8118): J-6787 index backfill. Have: steps 1-4 built and the switches portfolio_notes and portfolio_letters on in config/du_switches.env. Need: a live night and a live letter (J-6785). Step 5 not started.
