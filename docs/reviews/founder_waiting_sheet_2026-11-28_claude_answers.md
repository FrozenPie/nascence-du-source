# Claude's answers to the founder sheet (2026-11-28)

Companion to `founder_waiting_sheet_2026-11-28.md`, same numbering. These are Claude's recommendations.
None is a ruling and none is recorded in the decision ledger. Each carries how sure I am:
**verified** (I read the evidence this session), **inferred** (follows from evidence I read, not tested),
**guessing** (I did not read enough to stand behind it).

Part 2 (labelling) is left blank on purpose: no Claude label counts as yours, and a blind Claude pass on
J-4584 already exists (F-5604).

**Update, same day:** Travis deferred most judge-panel items until the `second_voice_judge` plan has been tried
(see the table at the top of the sheet). My answers to 1.1, 1.2 and 1.5 below are therefore set aside, not
withdrawn: they assume the panel as it works today.

---

## Part 1

### 1.1 D-1091, Judge 1 seat: (c) as the target, (a) until it exists. Not (b). [inferred]
- The panel exists so that a verdict is checked by something other than itself. Falcon casting two votes removes that, so (a) can only be a stopgap.
- (b) fails on the hub, not the ceiling. The quiet-box median is 70 s (F-5902), and :11438 is already lock-saturated: 71% of requests wait over 30 s (F-5761). A 180 s ceiling adds to that queue.
- (c) needs a model chosen. Let the seat benchmark (D-1000) name a light third-family model rather than picking one now.
- Revisit if: the benchmark finds no third-family model that fits beside the current hubs, or a replay of more than 5 prompts shows falcon and mixtral disagreeing (then two falcon votes is costing verdicts now and (b) is worth its slowness).

### 1.2 D-1092, sitting judge: (A). Sit trigger: do not trigger from the commitment scan. [A verified, trigger guessing]
- A is the only option that met the bar at full size: a 95, b 0, c 0, d 8.8, n 80 per arm (F-5922). C misses, B is small-n.
- The slow lane matters little here: the judge ruled on about 28 thoughts a week (F-3697).
- Trigger: a system-written hint about a loss that did not happen is the system leading him. My lean is that a sit should start only from a registered real difficulty. I did not read the trigger code, so treat this half as a lean, not a finding.
- Revisit if: mixtral is too slow or unavailable in live use, or release on arm a falls under 80 on a live re-read.

### 1.3 J-5023, study note [inferred throughout]
1. **His reaction.** The book is the record. One text doing both jobs is how a reaction hardened into a fact.
2. **No.** Grounds and sleep consolidation go back to the book passage; the note is his view of it. Same call as D-1054 for essays. Cost: each note must keep a pointer to its passage, and the consumers in F-5731 (evidence recall, grounded learning, the diegetic learners) need rewiring to follow it.
3. **Chapter or subject heading, who is speaking, and the text that precedes the chunk.** The Pukeko error came from a sitting that began mid-testimony with only a book title (F-5725, F-5731). Better still, start chunks at a section boundary so a passage is never entered halfway.
4. **Yes, by a different model than the writer, shadow first.** If answer 2 is adopted the check matters less, so run it only on notes that are used as grounds.
5. **Leave the memory alone.** It is his, and he learns he is wrong by consequence, not by being told. Re-ground the two frontier findings against the book passage under the new rule and let them fail there.
6. **Not while a note can be its own grounds.** Once grounds are book-only (answer 2), yes: the claim then gets tested against the book, which is the point.

### 1.4 J-5019, Curiosity interests [inferred unless marked]
1. **No, as proposed.** Otherwise his interest is whatever book is open.
2. **Excluded, raised in layered goals.** 17% settled against 41 to 50% elsewhere reads as an unmet need, not a subject.
3. **Discounted as climate.**
4. **Accept as starting numbers, in shadow only.** They are guesses; the shadow log is what sets them.
5. **Questions only.** His essays were just taken out of follow-line grounds for feeding back on themselves (D-1054); titles in block 4 reopen the same loop.
6. **Allowed**, provided it is derived, deletable and rebuilt from the stores, never a store of its own.
7. **Book choice in shadow first.**
8. **Fix all three as separate small jobs.** (b) is a read of a counter nothing writes, a plain defect. (c) contradicts boredom as the loop-break, but it is prompt wording, so it needs your eye on the new text. (a) follows from D-0763 (the standing aim no longer leads).
9. **Yes, carry every idle thought.** The prompt's job is his flow of thought and the idle thoughts are that flow. If it goes over budget, that is a question about splitting the call, not about dropping thoughts. [guessing on how often it would go over; I did not measure]

### 1.5 J-5111, guidance judge volume: change nothing; close the job. [verified]
You ruled D-1090 yesterday: the positive control failed (echoed true-rate 1.00 against a bar of 0.20), so the judge is folded into the D-0141 read and the HUD label stays closed. Raising the volume of a judge that cannot tell enacted from ignored buys nothing.

### 1.6 J-4993, look verb-required: yes. [inferred]
"I will go out to the garden" is a move. Run the replay over the labelled file first and report how many of the 2 real and 67 misfiled declines flip before it goes live.

### 1.7 J-4740: (b), guard the write. Phase 1: build it shadow-first. [inferred]
- An idle thought marking a symbol as primed for your cycle corrupts what the symbol tracker measures. The guard is one small helper.
- The flag is off in code today (`CONVERSATIONAL_REDIRECT = False`), and with it off a thought can even start mid-cycle (F-5520).
- Phase 1: the judged read you asked for in D-0440 came back 20% on-topic, under the plan's own half-way line for building.

### 1.8 J-4924, jsondu leftovers [inferred]
1. **Neither trim nor exception: move.** Put the format reference material in its own spec file under `docs/guidelines/` and leave the plan under the cap. Nothing is lost and the cap keeps meaning something.
2. **Into the normal backup routine.** It is the only complete record of about 79k thoughts and the one-off copy is six days old.

### 1.9 J-5087, expressed valence: (1) on a blind subset of about 40, then (3). Skip (2). [inferred]
All 140 labels are from one family (mine). A second family on a blind 40 is cheap as a paste pack. If it agrees, decide D-0671 call 2 on the hand labels. No stronger estimator seat exists on a non-hot lane (F-5859).

### 1.10 J-4450, deed-link labeller: gemma4:12b, with you labelling 10 of the 40 as a check. [inferred]
Gemma is neither the judge nor the scanner, and you already have 69 labels owed in Part 2.

### 1.11 J-4695, du-pulse asks [guessing on what is already built]
Keep (2) judge-panel null cause, (5) the Travis/Du conversation block, (1) deeds per 24h (reuse `scripts/intent_action_census.py`) and (4) the age window, which is a bug. Drop (3) unless the essay self-grade still runs. The pulse has been reworked since September, so step one is checking which of the five already exist.

### 1.12 J-4929, housekeeping
1. **Yes, merge.** One lab document that a closed job points at. [inferred]
2. **Your call; read it first.** The unpushed commit is `45b45bc` "Verify flagged August claims against code and logs; eight correspondents; diagram label fix (J-4667)". It is public. [verified title only]
3. **Yes**, check-and-list only.

### 1.13 J-5105, more wonder evidence: no, close. [verified]
The avoid-list is already off (D-0909) and the log read supports that (F-5894). A fresh replay could not change the ruling.

### 1.14 J-3883, UDMS top-5 flag: merge, default off. [inferred]
Flag only, no behaviour change, and no data can accrue until it is in.

### 1.15 J-3513, option D: keep waiting. [inferred]
The job was created 11-05, so the month of option A data lands around 12-05. A design written before then would be redone.

---

## Part 3

- **3.1 Start Du: yes.** The judge hub answers correctly and nine reads are waiting on him running. [verified hub probe]
- **3.2 J-5071:** closed today with the probe result.
- **3.3 J-4928:** put the three questions in one share note. I can draft it; it changes nothing on Ramses.

---

## What I would do in what order

1. Start Du (3.1). Everything in Part 4 is idle until then.
2. The quick calls: 1.5, 1.6, 1.13, 1.14, 1.15, 1.10, 1.12.
3. The two decisions: 1.2, then 1.1.
4. The blind sheet (2.1) before the two design blocks, while you are fresh.
5. The design blocks: 1.3, then 1.4.
