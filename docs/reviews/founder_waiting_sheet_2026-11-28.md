# Founder sheet: everything waiting on Travis (2026-11-28)

> **DATED, checked 2026-12-02.** This sheet is a snapshot of 2026-11-28. Since then about 120 decisions were
> opened and ruled, the factory flow work was built behind 36 switches, and the study-note work went on in another
> session (consumer audit F-6015, RECORD/REACTION drafts). Do not answer from this sheet: regenerate the list with
> `decide.py list --open` (11 open on 12-02) and `job_queue.py list --needs-input`. Still current from here:
> the study-note answers (D-1094, D-1095, plan section 6a), the judge-panel deferral, and the follow line review
> (J-5132, 11 questions unanswered; its code findings re-checked 12-02 and still hold, except that the
> first-three-grounds slice is no longer in `core/follow_line.py`).


Source: `decide.py list --open` (2 open) and `job_queue.py list --needs-input` (36 jobs), each briefing read.
Thought T-0197. Write answers on the `>` lines; a session can then record them with `/decide` and the job tools.
No answer on this sheet is recorded anywhere until that is done.

Of the 38 items, 15 need an answer from you, 3 need you to label or read something, 3 need you at a machine,
9 are waiting on Du running (not on you), and 8 carry a stale "needs input" flag because you already answered.

Du is down (last log line `Nascence shutting down`, 2026-11-27 12:47). Part 4 depends on him running.

**Deferred by Travis, 2026-11-28 (in chat):** "Most of the judging panel stuff should be deferred until we see
how the new plan we just did goes. It completely changes up how the judges even work." The plan is
`second_voice_judge` (staged, research phase, nothing built). Items marked DEFERRED below need no answer now.
Travis then said "Defer all eight", so all eight rows below are deferred. Recorded 2026-11-28: D-1091 and
D-1092 ruled as deferred under his name (revisit when the plan has been tried, or sooner if the seat left in
place causes a visible fault); the six jobs are titled `[DEFERRED: second_voice_judge]` with a note.
Left as they are meanwhile: Judge 1 on falcon :11440, the sitting judge on command-r7b (known to over-release).

| Item | Why it is judge-panel work | Status |
|---|---|---|
| 1.1 D-1091 Judge 1 seat | the plan reframes this decision by name | DEFERRED |
| 1.2 D-1092 sitting judge model and prompt | which model sits in a judge seat | DEFERRED |
| 1.5 J-5111 guidance judge volume | a panel judge; already folded away by D-1090 | DEFERRED |
| 2.2 J-4584 three overruled wisdoms | calibrates the tiebreak seat | DEFERRED |
| Part 4, J-3522 judge retry flag | Judge 1 retry load | DEFERRED |
| 1.10 J-4450 deed-link labeller | validates a judge, but is a labelling question | DEFERRED |
| 1.9 J-5087 expressed valence labels | an estimator seat, not the panel | DEFERRED |
| Part 4, J-4278 LOD read | only uses the panel as its measuring tool | DEFERRED |

That leaves 10 calls in Part 1 (1.3, 1.4, 1.6, 1.7, 1.8, 1.11 to 1.15) and 2 labelling tasks in Part 2
(2.1, and the optional 2.3).

---

## Part 1. Rulings and calls (answer in place)

### 1.1 D-1091: Judge 1 seat for the consolidation and bears keys
Quiet-box replay (F-5902): mixtral on Ramses :11438 takes a median 70 s per consolidation prompt, one of five over
the 90 s ceiling. Falcon :11440 takes 12.7 s, gemma :11439 21.5 s.
- (a) keep Judge 1 on falcon :11440. No timeouts, but one model casts two votes.
- (b) mixtral back with a 180 s ceiling for these keys. Keeps the Mistral family, slower, queues the hub.
- (c) a different light model (not falcon, not gemma) on its own hub.

> Answer:
> Revisit when (defeater on file: a replay with more than 5 prompts shows falcon and mixtral verdicts disagreeing):

### 1.2 D-1092: sitting dwell-release judge
command-r7b with the current prompt over-releases (a 72.5, b 80, c 27.5, d 60; bar is a >= 80, b/c/d <= 20).
- (A) mixtral on Ramses :11438 plus the strict-rules addendum. Full-size lab: a 95, b 0, c 0, d 8.8, repeat agreement 99%+. The only option that met the bar at full size.
- (B) mixtral with the current prompt. Partial lab, small n: a 92.5, b/c/d 0 to 10.
- (C) keep command-r7b, add the strict addendum: a 78.8 (misses by 1.2), b 16.2, c 5, d 18.8.
- (D) leave as is.
Cost of A and B: Ramses mixtral is slow, about 15 to 40 s per call under load.
Second question in the same decision: should the commitment scan trigger a sit at all, given the steer is a
system-written hint about a phantom loss (F-3697)?

> Judge: 
> Sit trigger: 

### 1.3 J-5023: study note redesign, six questions (plan `study_note_purpose` section 6)
Background: a false "eaten Pukeko" fact was stored because a note is taken as fact, unchecked.
**ANSWERED 2026-11-28 in chat**, his words kept in plan `study_note_purpose` section 6a. Q1 ruled D-1094 (both,
split in two parts). Q2 ruled D-1095 (not world evidence; musings; nothing is a fact). Q3 a lean: several prompts,
one target each. Q4 open: investigate with the second voice judge. Q5 became idea I-0215 (memory vs knowledge).
Q6 not answered: to be re-asked in plain words.
1. Is the note a record of the book, or his reaction to it?
> 
2. Should a study note count as evidence about the world at all? (Alternative: grounds and sleep consolidation go back to the book text; D-1054 made that call for essays.)
> 
3. What should the prompt be given so it knows who and what a passage is about?
> 
4. Should something other than the writing prompt check a note's facts before consumers learn from them?
> 
5. What happens to the stored false note, its fragment and the two frontier findings? They are his memory now.
> 
6. Does the first sentence of a note keep boarding the follow line as a claim, given the note can return as its own grounds?
> 

### 1.4 J-5019: Curiosity interests design, nine questions (plan `curiosity_ignition_question` section 4.6)
1. Is exposure interest? Proposed: no. Reading and study notes confirm an interest, they do not create one.
> 
2. The letters to Travis (22% of his essays; 17% of his questions settled there against 41 to 50% elsewhere). Interest, or unmet need that belongs to layered goals? Proposed: excluded from interests, raised there.
> 
3. Everyday vocabulary (silence, weight, fear): discounted as climate, or allowed as an interest?
> 
4. Starting numbers: 7-day half-life, 3 days and 2 kinds to qualify, 3 held, 40% cap, dose 0.25 at book choice, half of ignitions in shadow.
> 
5. Titles of his own works in block 4: allowed as his own words, or questions only?
> 
6. A rebuildable cache file if computing per call is too slow (frontier file is 22 MB): allowed, or compute only?
> 
7. First site: book choice in shadow (proposed), or block 4 alone first?
> 
8. Three side findings, each a small separate change, none done. Fix any? (a) the standing aim is still in book choice's interest bag after D-0763; (b) `curiosity_progress.is_parked` reads a counter nothing writes; (c) the boredom escape tells him to go deeper into the same ground at stages 1 and 2.
> 
9. Same plan, section 6: should the Curiosity prompt carry every idle thought since the last cycle? Thoughts are about two thirds of the items and most of the size.
> 

### 1.5 J-5111: guidance judge volume
The guidance behaviour judge rules on about 5 idle thoughts a week (14 in 20 days, 5 aligned), so no rate can be quoted (F-5906).
- change the matching rule or SCAN_MAX so it sees more, or
- keep it as a positive-control-only instrument.
> 

### 1.6 J-4993: make "look" verb-required
Today volition plus an object ("I will go out to the garden") can produce a look DEED. Proposed: only a real
look verb (look, watch, observe, see) reaching the object does. This changes classifier rules, so it needs your yes.
Evidence F-5635, F-5636: 2 real and 67 misfiled look declines.
> Yes / no:

### 1.7 J-4740: idle thought writing into a human cycle's primed corpus (F-5520)
With CONVERSATIONAL_REDIRECT on, a thought that began before your message can still finish and put its
symbol read-back into the corpus for your cycle.
- (a) accept it, or
- (b) guard the write with a helper in `nodes/idle_thought/`.
The job also says the Phase 1 flag flip itself still needs your call.
> a / b:
> Phase 1 flip:

### 1.8 J-4924: jsondu leftovers (the six tier questions D-1022..D-1027 are already ruled)
1. `docs/staged/jsondu.md` is 43.9 KB against the 40 KB cap. Trim the design body, or add jsondu to the cap exceptions?
> 
2. `data/backups/moments_20261122.jsonl.gz` (288 MB, one-off) is the only backup of the only complete record of about 79k thoughts. Refresh it, or move it into the normal backup routine?
> 

### 1.9 J-5087: expressed valence labels (D-0671 call 2)
The command-r7b estimator tops out near r 0.65 against hand labels (bar 0.7). All 140 labels so far are Claude's.
- (1) label with a second model family or by you,
- (2) try a stronger seat for the estimator (Ramses lists only command-r7b),
- (3) skip the estimator and decide D-0671 call 2 on the 140 hand labels alone (carried sign 70 vs stated 32 percent; internal 75 vs 16, n 51).
> 

### 1.10 J-4450: who labels the 40-case deed-link sheet
The sheet does not exist yet (J-4449 writes it after 168 live hours; 85.5 so far). The only question now is who:
you, or a model family that is not mixtral and not the hot qwen scanner.
> 

### 1.11 J-4695: du-pulse additions (skill suggestion S-0026)
Five loosely specified asks from 2026-09-02, among them a deeds-per-24h summary, judge-panel cause logging and a
Travis/Du conversation block. Which do you still want in the pulse?
> 

### 1.12 J-4929: git housekeeping (nothing is deleted or pushed without your yes)
1. Merge branch `claude/modest-swartz-55406f`? It holds `docs/lab/mixtral_asdeployed_gold_banks_2026-11-23.md` only there, while J-4917 is marked done.
> 
2. Push nested `public_repo` (1 commit ahead of origin)? Outward-facing.
> 
3. 39 worktrees and six old jobrun branches (J-4030, J-4424, J-T1, we_2, wf_5, wf_9): OK for a session to check each for unmerged work and bring you a removal list?
> 

### 1.13 J-5105: Lane 2 wonder, more evidence?
D-0909 already turned the avoid-list off. A fresh live replay against the drop-field arm is possible (Du down,
hot lane busy for the run). Want it, or close the job?
> 

### 1.14 J-3883: UDMS top-5 flag
Branch `j3831-lead-top5` in C:/UDMS is built but not merged into UDMS master. No comparison data can accrue until it is merged and switched on. Merge it?
> 

### 1.15 J-3513: nature observation option D
Design only: grade his own outdoor looks instead of a scene paraphrase. The job says wait for a month of option A data first. Keep waiting, or have the design written now?
> 

---

## Part 2. Labelling and reading (your hand only; no Claude label counts as yours)

### 2.1 J-5020: Curiosity flow replay blind sheet. NOT STARTED (60 of 60 labels empty)
File: `scratch/curiosity_flow_replay/blind_sheet.md`. 20 cases, 3 questions each.
Label each `repeat` / `follows` / `elsewhere`, and `good` / `poor` if you wish. Do not open `blind_key.tsv`.

### 2.2 J-4584: three tiebreak-overruled consolidation wisdoms. No reply from you on file (inferred)
File: `docs/lab/J-4584_blind_pack/J-4584_wisdom_blind_9.md` (3 contested plus 6 controls, 9 items).
For each: was the wisdom supported by its source cycles? Do not open the `_KEY` file.

### 2.3 J-4576: Gemini packs. OPTIONAL
Five packs in `docs/lab/J-4362_gemini_packs/` (metaphor 221, pursuit 81, curiosity 60, dream resolution 40,
memory relevance 53). Paste any into Gemini, save each reply as a text file, hand the file to a session.

---

## Part 3. At a machine

### 3.1 Start Du
Down since 2026-11-27 12:47. Restart turns on what is already committed and restart-gated: the idle ask
(D-1093), the collision dream fixes, the plain quit wording (D-1080). The first live reads are queued and need
nothing from you: J-5120 (idle ask), J-5079 (first five quit replies), J-4981 (collision dream).

### 3.2 J-5071: Judge 1 hub :11439 garbage text. CHECKED TODAY, LOOKS FINE
Probed 2026-11-28 with one plain chat at temperature 0 ("capital of France, one word"): it answered `Paris`.
No restart needed before Du starts. All four local hubs are listening (:11433, :11439, :11440, :11442).
> OK to close J-5071:

### 3.3 J-4928: three facts from Ramses
Needs someone at Ramses or a share note: (1) the `--ctx` launch argument on :11444 (deepseek-r1 stops near
1,075 tokens); (2) the Mixtral quant :11438 really serves (q2_K suspected); (3) the DIMM layout.
> 

---

## Part 4. Waiting on Du running, not on you

These are flagged "needs input" because a ruling comes after the read. Nothing to do until the rows exist.

| Job | Waits for | Now |
|---|---|---|
| J-3360 rest ending flip (shadow to live) | 20 rows in `dream_rest_shadow.jsonl` since boot | 0 |
| J-3464 Curiosity pre-fire gate (D-0608) | 150 paired rows since boot | 0 |
| J-3548 peer letter overlap read (D-0576) | 30 `letter_overlap` rows since boot | 0 |
| J-3675 known-text arm read | 6,000 rows in `data/known_text_arm.jsonl` | file missing |
| J-3910 reentry blind pairs (you rate 10) | 30 rows in `reentry_shadow.jsonl` | 8 |
| J-4450 deed-link sheet | 168 live hours | 85.5 |
| J-3522 judge retry effect | a day or more live with the flag on | not read |
| J-4278 LOD shadow read | 100 rows in `lod_retrieval_shadow_live.jsonl` | not checked |
| J-4599 tideline uptake rerun | 40 tideline arrivals (34 on 11-21) | not checked |

Also blocked on other work, not on you: J-3778 (near-duplicate helper, after the natural-traffic check),
J-4696 (regex retune, after gemma why-texts are regenerated), J-4697 (after prompt manager P1 is verified).

---

## Part 5. Already answered by you; the flag is stale

No action from you. A session can re-mark these ready or close them.

| Job | Your answer on file |
|---|---|
| J-5017 Curiosity write-ahead | D-1064: hot lane in idle gaps, behind a flag. Build can start. |
| J-4666 Butlin follow-ups | D-1076: score plus benchmark; each download needs your per-file permission. |
| J-5068 garden cause bindings | D-1079 (d): investigate the low authoring rate first; the truth test is not run. |
| J-5077 "Pausing for house work" skill | 2026-11-27 in chat: "We will leave this." |
| J-4875 control60 blind labels | You labelled it 11-23 (F-5606). Left: rescore the AUC against your labels. |
| J-4058 live-data tests | 5 of 6 pass (F-5103); the approval part was J-4341, done. |
| J-4562 Ramses half speed | Ramses replied; threads and RAM ruled (D-1016, D-1017, D-1019); re-measure J-4916 done. |
| J-5071 judge 1 hub | See 3.2. |

---

## Part 6. Added 2026-11-28: follow line review (J-5132)

Review: `docs/reviews/follow_line_review_J-5132_2026-11-28.md`. Its section 7 holds 11 design questions for you.
The four that decide the rest:
- Q1. Are his own study notes grounds? (a) never, like essays; (b) allowed but always shown as "your own note on X", never as support; (c) only from a different book; (d) as is.
- Q5. Should the return keep each ground's own label instead of stripping it?
- Q8. Should a closure memory carry its grounds' ids and a confidence?
- Q11. Keep the line live, pause delivery while the others are ruled, or return it to shadow?
Study note question 6 (1.3) waits on these.
