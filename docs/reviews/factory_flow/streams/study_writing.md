# Stream trace: study_writing (2026-12-01)

Seven streams, worst losses first. Detail and every `file:line` are in `study_writing.jsonl`. All claims below were read in the code unless marked inferred.

## 1. Study note (S-1): he reads 24 chunks, notes 3, and the model fills the rest
- The remediation stream reads up to 20 sittings for him on a timer, with no act of his (`nodes/inner_monologue_node.py:2716-2790`).
- `write_or_revise` splits the session into chunks of 5000 characters and keeps at most 3, evenly sampled (`core/study_note.py:51, :884`). The chunking log shows 380 of 579 sessions capped. The known `[:5000]` slice (`:323`) is a no-op; the real loss is this sampling.
- The prompt asks for "real research" and has no rule against outside knowledge (`:69-91`). The note is stored as `origin=study`, "My study note", with no mark of which sentences the passage supports (`:421-427`).
- His earlier notes on the same book are excluded from the related block (`:286-290`).
- The note then teaches the diegetic stores (plants, sounds, creatures), boards a claim on the follow line, mints a light event and seeds the frontier (`:523-553, :814-826`; node `:2813-2824`).

## 2. Capstone essay (S-2): notes condensed by a model, graded, and the grade lands in his memory
- Notes over 5000 characters are replaced by model-written "key points" that must fit 5000 characters for the whole book (`core/essay_lesson.py:581-626`), then cut at 6500 (`:746`). No book text arrives.
- The Emissary's score is written into an activity fragment: "I judged my grasp X; grounded, it came out Y" (`nodes/inner_monologue_node.py:2676-2686`). The score also moves competence and book valence (`core/essay_lesson.py:1454-1470`).
- Cuts on the judge side: `essay[:10000]`, per-line note caps, `body[:9000]` (`core/left_lane.py:729, :740, :822`).

## 3. School lessons (S-6): the judge's sentence enters his stream; the world is handed to him
- `_record_lesson` stores "The teacher's note: ..." and pushes it into wandering; joy is scaled by the grade (`nodes/inner_monologue_node.py:2630-2645`).
- The lesson performs the look for him (`core/nature_study.py:30-42, :59`; `core/composition.py:122-136`).
- Place and sumner sources hand him weather, wind, light, tide, sun bearing and moon percent (`core/composition.py:164-205`).
- Drill tallies and per-problem right/wrong marks are stored in recallable memory (`:2511, :2603`).

## 4. Grand Work (S-3): five fragments, then model knowledge, filed as study
- Grounding is `recall_fragments(k=5)` with his own works excluded (`:6940`). Parts are written from the model's knowledge.
- `write_tablet` files the work with `origin=study`, the same origin as reading notes, so it returns as grounded study material (`core/study.py:39-45`; `core/study_note.py:280`).

## 5. Workshop hands (S-7): the code hand is live and has no reader
- `NASCENCE_CODE_HAND=live` in the launcher (`Nascence_Control_Panel.ps1:322`). He is told "You set to it." before the write runs (`core/code_hand.py:441`). Nothing in `core` or `nodes` reads `data/Workshop`.
- Only file names, never contents, reach the next write (`:373`).
- The drawing hand does have a reader: a scene line and a desk look (`core/image_engine.py:496-537`).

## 6. Nightly journal and roll-ups (S-5): deeds only, sampled
- The entry reads `origin=action` rows only, 12 of them, with long titles cut to four words (`core/journal.py:108-115, :151-162`). What he noted, wrote or concluded that day never arrives.
- The week page reads at most 14 entries, 2 per day (`core/journal_rollup.py:113-137`). The moon page reads every week page.

## 7. Field journal (S-4): the cleanest stream
- His own look, the scene whole, ungraded (`core/journal.py:427-460`). Missing: why he looked (flag off, `:37`) and his earlier entries on the same thing.

## Corrections to the leads
- P-0072: the 5000 slice is not the cut; the 3-note cap is.
- P-0077: the felt number feeds no model, but is still spoken into the fragment.
- `grade_work` no longer slices the work (`core/left_lane.py:893-895`); the comment in `core/work_grade_shadow.py:17` is stale.
- P-0071 and P-0120 belong to conversation streams and were not traced.

## Founder questions (full list in the jsonl)
1. Note every chunk of a session, or shorten the stream so three notes cover it?
2. May a study note hold anything the passage does not say?
3. Remove grade numbers and the teacher's note from his memory and stream, or keep the note as a labelled, fallible interlocutor?
4. Are deterministic drill results a readout or a consequence?
5. Should nature study and the place lesson wait for his own look?
6. Code hand: add a reader now, or back to shadow until one exists?

## For the lead to record
- Finding (verified): 380 of 579 study-note sessions were capped at 3 notes.
- Finding (verified): the code hand is live with no reader.
- Prompt wording in second person: `_NOTE_SYS`, `_REVISE_SYS`, `JOURNAL_SYS`, `OBSERVATION_SYS`, essay prompts.
