# Reading what a sentence means before judging it

Status: 🟢 S3 LIVE FOR HIS HANDS 2026-12-18 (J-6342; founder D-1578: "I say we roll with it and then look at fixing any issues
it causes later"), takes effect at his next start. See section S3. Before that: S2 SHADOW NOW RUNS READER C2 2026-12-18 (J-6334: 395 non-look sentences labelled; held-out 23 of 48 right
against 8, false 4 against 4; `docs/reviews/sentence_meaning_s2_labels_2026-12-18.md`). Before that: S2 SHADOW BUILT (J-6331; founder: "Yes, build it"). Log only, not wired into Du, the launcher or
any flag. Run by hand; follow-up job reads it after 50 live hours. S3 (live) not started: live precision is too low
for non-look hands. Earlier: S0 + S1 (J-6330, F-7448, `docs/reviews/sentence_meaning_s1_2026-12-18.md`). Founder ruled
12-18 (D-1576): "I watch the X" is looking.

```plan-state
stage: live
phase: S3 reader drives his hands, takes effect at his next start
verified: 2026-12-24
evidence_read: 2026-12-24
next: Read data/logs/sentence_reader_live.jsonl after he has run; S2 shadow read after 50 live hours
```


## The founder's words (12-18)
"We should not be checking just for specific words, we should be working out the meanings of a sentence and using that
to make judgements (A trigger is essentially a judgement). We need to somehow first parse the sentence for its purpose.
Potentially, a model could do this to a statement and then have concept of a paragraph also with each sentence it looks
at. Would be even better if no llm was used at all."

## What exists
- `core/hands.py` `wants()`: a verb word, not blocked in its clause, with an object word in the same clause. Each fix has
  added another word or guard. `core/literal_will.py` `classify` uses the same grammar.
- `core/dispatch.py` `_look` / `_move`: per-hand verb lists; "find", "check", "retrieve" reach only the letterbox or gate.
- A multilingual MiniLM embedder is installed and runs on CPU (no LLM). No grammar parser is installed.
- Related: J-5765 (guidance matcher, meaning-based), J-6043 (keyword shadow log), I-0194.
- Case evidence: `docs/reviews/self_ask_loop_test_2026-12-18.md` (his hands miss what he says).

## The shape
One record per sentence, then judgements read the record, not the words:
purpose (doing now / means to / remembers / asks / reports / imagines / cannot or refuses), who, act, thing, place,
negated or not, when. A paragraph pass carries "it", "there" and the purpose across sentences.

Three readers, each for what it can do without an LLM:
1. Grammar parser: who, verb, object, negation, tense, modal ("should", "cannot").
2. Embedder: which known act a verb and object mean ("retrieve" = take).
3. His memory and the current place: what "it" and "there" refer to.
Where they disagree or are unsure, the sentence is marked unsure. Unsure is allowed to lead to him asking himself
(plan `self_asking`), not to a guess.

## First probe (12-18, nine sentences, five acts, two examples each; indicative only)
Embedder alone: "retrieve the tin" -> pick up (0.42) and "check on the oil" -> go and look (0.41) are right.
"I search the shadows near the fence for my seed tin" -> poetic image (0.47) over go and look (0.39).
"I will not go back for the tin" -> tie between remember and pick up (0.32): negation is lost.
"Climb the fallen trunk" -> pick up. So the embedder cannot be the whole reader.

## Order
- S0: sample about 300 of his real sentences from the log, label purpose/act/thing/negation (Claude labels; blind to
  which reader said what).
- S1 offline: compare the current word lists, grammar + embedder, embedder alone, and an LLM arm as a reference.
  Measure missed acts and FALSE acts separately: a false act changes his world.
- S2 shadow: the winner logs its record beside the word lists.
- S3 live: one hand at a time.

## Laws
- The reader decides only whether his hands act. It never blocks, edits or scores his thought; metaphor is not suppressed.
- No readout of the record to Du. Text passed to any model stays whole.
- The world answers and never leads: the reader reads his words; it does not add a wish he did not state.

## Open
- Does the unsure case need a small model? Decide on S1 numbers.

## S2 shadow (J-6331)
- Run: `C:/Users/USER/venvs/nascence_parse/Scripts/python.exe scripts/sentence_shadow.py` (catch up);
  `--summary` for numbers; test `scripts/sentence_shadow_test.py`. Log `data/logs/sentence_shadow.jsonl`.
- Backfill 12-07..12-18 live days: 3,587 thoughts, 9,913 sentences, 54 s. Reader acts on 152 (114 look).
  Thoughts: neither 3334, reader only 132, word lists only 103, share a hand 13, different hands 5.
- Claude's own reading, one labeller, not blind: 40 random reader acts 29 right (look 25/29, non-look 4/11);
  30 random word-list-only thoughts 14 right. S1's "no false acts" does not hold on live text.
- Second labelling sample for non-look hands: `docs/lab/sentence_meaning_2026-12-18/s2_candidates.jsonl` (395; labelled and used 12-18, J-6334).

## S3 live (J-6342)
- `core/sentence_reader_live.py`, called once from `dispatch.dispatch()`; reader C2 runs in a child process
  (`core/sentence_reader_worker.py`, parser venv, CPU). Not ready, dead or over 2 s: the word lists act alone.
- The reader's act adds its hand after the word lists'; never staged, never a second world hand. Look and walk take the
  reader's verb; other hands still parse the sentence themselves and may decline. `letter` has no hand in the registry.
- Negated, remembered, imagined or another's sentence: the word lists' act from it is dropped, in dispatch and in
  `hands.wants()` (so the thought-loop latches too). Unsure stays with the word lists.
- Two reader rules fixed on replay: "I stop X-ing and watch Y" no longer negates the watching; "...; do I ...?" no
  longer makes what came before it a question.
- Off: `python scripts/flow_switch.py off sentence_reader_live`. Log: `data/logs/sentence_reader_live.jsonl`.
- Replay (1500 thoughts, throwaway copy): acts 88 -> 137 (look 42 -> 91), 7 vetoes. Known wrong: "listening" read as look.

## Current State — verified 2026-12-24

- **2026-12-24** (F-7696): J-6462 built D-1629: vote-added deeds must name their hand's thing; undecided keepsake thoughts do not latch. Takes effect at next start; dropped adds are logged as 'unnamed' in data/logs/deed_vote.jsonl (read for lost real deeds).
- **2026-12-24** (F-7695): J-6461 (D-1628) built: a present act of his own ('I cut a thyme sprig') drives the hands via core/present_act.py inside the deed vote; dream, memory or story anywhere in the thought holds it; climbing over the fallen trunk is its own act, not the oak. Flow switch present_act ON, takes effect at his next start. Read data/logs/deed_vote.jsonl rows with 'present' after he has run; D-1628 defeater: dream/memory/story acted out, or moved where he did not mean to go.

- **2026-12-24** (F-7685): J-6419 (12-24, F-7685): deed vote adds often go to the wrong hand (the thing need not be named). Offline helper docs/lab/deed_reading/J-6419_family_fit.py, not wired; apply or not is D-1629. If ruled yes: move family_fits beside the vote and call it in deed_vote.judge where family is set; keepsakes.keep_act skips deed_vote._OPEN_CHOICE sentences; also log the model's verb in the vote row.
- **2026-12-24** (F-7676): J-6343 (2026-12-24, F-7676, Claude labels): 3,433 live thoughts. Fired reader acts 25/41 right. Open-choice sentences ('I must decide whether ...') no longer give a hand (core/deed_vote.py, next start, uncommitted). Own present-tense acts stopped as narration: D-1628.

- **2026-12-24** (F-7666): J-6332 (2026-12-24): read done on fresh shadow rows, 75 live hours. Look acts 32/40, other acts 47/60, band 0.60-0.75 only 9/40 real (keep the cut-off), word-lists-only real deeds 16/30. Main false act is harvest on "stand among / tend the herbs". F-7666. Nothing wired or changed.
