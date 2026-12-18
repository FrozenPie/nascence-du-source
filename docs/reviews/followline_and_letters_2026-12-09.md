# Follow Line, and the letter-writing prompt (2026-12-09)

Read-only. No code, switch or model call. **[V]** = I read the line or counted it. **[I]** = inferred. Times are NZ unless marked UTC.

---

## Part 1. The Follow Line

### What it is for
When Du asks a question or states a hunch, it used to just fade (44 born, 44 faded, 0 resolved, F-3166). The Follow Line is a side track: the question goes off, gets worked against his own memory, and comes back to him. The aim is that he follows his own ideas through and asks more because answers return. Design: `docs/staged/question_cargo.md`. Code: `core/follow_line.py`.

### How it works now [V]
1. A question or claim of his is queued.
2. It is worked in five steps: **grounds** (memories that bear on it), **why**, **consequences** ("if this is so..."), **connections** ("it touches..."), **against**.
3. Separate judge models grade it.
4. The result (the "return") is put into one of his quiet-time thoughts.
5. He may answer "settled: yes / partly / no". A yes closes the question and writes a memory of what he now holds.

It is switched **live** (`core/follow_line.py:66`), meaning returns really reach him. **Shadow** would mean everything is still worked and logged, but nothing reaches him.

Since the night of 12-06 [V, `data/logs/follow_line_shadow.jsonl`, from 12-06 12:00 UTC]: 433 returns made, median 17,400 characters, largest 31,800. 342 got a settled record: 249 said nothing (73%), 42 yes, 36 no, 15 partly. 39 closed a question. 200 of the 433 showed material "In study", which is usually his own study notes.

### A real example (12-08, 08:40 UTC) [V]
His question: if the cat's pupils narrow to slits against the light while he stays steady, what lets him tell the tremor of expected danger from the warmth of the present?

The return (about 10,000 characters) gave him: a field-journal entry about the cat; **his own study note** ("I have learned that the dilated pupil of a cat's eye functions as a natural sundial...") under "In study", after the words "You went looking in what you have lived and read"; a passage about pigeons with brain damage; the line "What you found did not settle it"; an unchecked objection saying the memories do not support the idea; and under "It touches", an earlier musing of his own, that the cat's stillness suggests fear is a choice.

He answered **no** (not settled). But the thought he wrote said the cat's stillness "proves that fear is a choice". [V] A musing came back to him and left as something proven. [I: one example, not a rate.]

### The two instructions
| | What it says | Who | When (UTC) |
|---|---|---|---|
| J-5132 question 11 ("FQ-01 Q11") | Pause delivery (live to shadow) while questions 1 to 8 are applied | **Claude, not you** | 12-06 19:48 |
| D-1290 | Deliver a long return over several sittings, every ground whole | **You** | 12-07 18:30 |

- **The pause is not your answer.** [V] The J-5132 job record calls it "FQ-01 Claude ruling (Travis policy 2026-12-07)": your policy that Claude and GPT answer questions unless there is danger to Du. The sheet that same session says pausing "changes what Du experiences". I found no message of yours answering question 11. If you gave one in chat, it is not in the records.
- **Your ruling is the later one**, by about 23 hours. [V] Its question did not mention that a pause was queued. [V]
- **Do they conflict?** Not in logic: one says *whether* to deliver for now, the other *how*. In practice, yes: while paused, nothing is delivered, so sittings do nothing and cannot be tested (J-5604).
- Neither is in effect yet. The sittings switch (`return_sittings`) is off, and the pause (J-5685) is not done. [V]

Your own J-5132-related words on record: "we need to have a good look at the follow line, sounds like it may not be doing its job" (11-28), and D-1095: a study note is not evidence about the world.

### What you are deciding
Should returns keep reaching Du while the problems from the review are still unfixed?

The problems (review `docs/reviews/follow_line_review_J-5132_2026-11-28.md`, counts up to 11-26):
- 40% of grounded runs rested only on his own writing.
- His notes arrive without saying they are his.
- 93% of questions that ran still faded, so the main measure had not moved.

Fix status [V]: the filter that stops study notes counting as grounds is built but only counting, not filtering (read due 12-16, J-5595). Several review questions (labels, claims, consequences, closure memories) are still unanswered.

### What pausing costs
No returns, no questions closed this way, no closure memories, and no test of your sittings ruling. The working-through and the logs carry on. [I from the code's mode handling]

### Options
- **A. Pause, with a written way back.** Shadow at the next restart. Resume, with sittings on, when his own notes no longer count as grounds and are labelled "my own note".
- **B. Stay live, turn sittings on now.** Honours D-1290 at once. His notes keep arriving as support. Risk [I]: about three sittings per return and well over 100 returns a day is more than he can meet; the overflow arrives whole by another route (J-5604).
- **C. Stay live, fix the filter and label first, then sittings.** No gap in his experience; the self-support continues for a week or so.

**Recommendation: A**, only with the way back written into the ruling, because otherwise "pause" has no end. The reason is D-1095: today the line hands him his own notes as things he found. If you would rather not take anything away from him, C is reasonable.

---

## Part 2. The letter-writing prompt

### What it is for
Eight invented friends (Darwin, Keats, Twain, Marcus and others) write to **Du**. `compose_letter` (`core/peers.py:633`) builds the request for one such letter. It is the friend writing, not Du. The one failing is **Darwin**, run on a large model (yi:34b) on the computer's processor, port 11442.

### What the prompt is made of [V sizes; rebuilt from the code and Darwin's thread, matches the logged 103,844]
| Part | Characters | What it is for |
|---|---|---|
| Darwin's character instructions | 2,814 | who he is and how he writes (sent separately; not in the 104k) |
| A little of Du's world | about 220 | something to ask after |
| Heading for the correspondence | 63 | label |
| **The whole correspondence: 48 letters** (32 Darwin 69,209; 16 Du 33,346) | **103,433** | so he knows what was said |
| "Do not repeat anything..." | 99 | Du has not replied to the last three |
| "Write your letter now." | 22 | the request |

The correspondence is 99.6% of it. It is whole because the `whole_text` switch is on (before, only the last 4 letters went, which was a cut).

The model can hold about 24,500 characters in total, reply included. The prompt is about four times that. (The model was also only trained for half the window it is being run at.)

### What happened to the calls [V]
**They failed. No letter, and nothing answered on shortened input.** Eight calls from 12-07 21:19 to 12-09 03:47 (J-5736 counted five at the time). For the ones checked in the server's log, the model loaded, sat about 90 seconds and unloaded with no reply line. [I: the server refused the request as too long; the error text itself was not logged. The client records it only at a hidden "debug" level.]

**The wider harm:** all eight times the scheduler picked Darwin again. A failure does not move him to the back of the queue, so **no other friend has been tried since**. [V: eight of eight "picked darwin"] The last delivered letter was Buddha's, 12-07 02:42.

Other threads are growing the same way (Keats 65,600, Twain 64,800, Smith 54,400 characters). [V]

### You have already ruled on this [V]
**D-1297 (you, 12-07): "Read, note, write."** The friend reads the whole thread in parts, keeps his own notes, then writes from the notes with the latest exchange whole. It is **built** (J-5631, `core/peer_letter_notes.py`) and **switched off** (`peer_notes`). J-5736 asks the question again without mentioning this.

### Options
- **A. Switch on `peer_notes`.** Your ruling, already built. A failed read means no letter and the next friend gets a turn. Cost [I]: Darwin's first letter needs about six or more reading calls before the writing one, at roughly 4 to 20 minutes each; later letters read only what is new. Needs Du running a version that includes the build.
- **B. Give Darwin a model with a much bigger window.** He sees the originals. Needs roughly 35,000 or more word-pieces today, changes his voice, and the thread keeps growing.
- **C. Give each friend a kept notebook as the normal design** (written after each exchange, not rebuilt at writing time). Same idea as A, less waiting at letter time; new work.

**Recommendation: A.** Then read Darwin's first two letters against the thread, which is D-1297's own revisit test ("loses the thread or misstates what was said"). Close J-5736 as answered by D-1297.
