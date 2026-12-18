# Founder waiting sheet, study-note answers from Travis, follow line review

## Session timing
- **Session started:** 2026-11-28 04:32:51 UTC
- **Last message before wrap:** 2026-12-01 20:50:22 UTC
- **Wrapped:** 2026-12-01 20:50:23 UTC

## Continue with
Goal: get Travis's answers to the 11 design questions in the follow line review, then finish study-note question 6.
First action: `python C:/Users/USER/.claude/skills/estate/estate.py brief J-5132`, then read section 7 of `docs/reviews/follow_line_review_J-5132_2026-11-28.md` and put the four deciding questions (1, 5, 8, 11) to him.
Do not redo: the review itself, the study-note answers (already in plan section 6a, D-1094, D-1095), or the judge-panel deferral. Do not answer from the 11-28 founder sheet; it is dated (banner on the file). This window sat idle from 11-28 to 12-02; later sessions carried the study-note work on (see memory index entry "11-30 Study-note purpose", F-6015), so read that handoff before touching `study_note_purpose`.
No claims held.

## Summary
Built one sheet of everything waiting on the founder (38 items, sorted into calls, labelling, machine tasks, evidence-gated and stale flags), cleared eight stale needs-input flags, and wrote Claude's own answers in a companion file. Travis deferred eight judge-panel items until the `second_voice_judge` plan is tried, answered five of the six study-note questions, and asked for a look at the follow line. A read-only review found the follow line mostly grounds his claims in his own study notes, shows them back unlabelled, and closes almost nothing.

## Decisions
- D-1091 (Judge 1 seat) and D-1092 (sitting dwell-release judge): ruled DEFERRED by Travis, no option chosen. Revisit when `second_voice_judge` has been tried, or sooner if the seat left in place causes a visible fault. Judge 1 stays on falcon :11440; the sitting judge stays command-r7b.
- D-1094: a study note is both, split into what he learnt factually and his reaction (Travis).
- D-1095: a study note is not world evidence; notes are his musings; nothing is a fact; everything is tracked by source (Travis).
- The defeaters on D-1094 and D-1095 were written by Claude and are marked so. Travis has not confirmed them.
- Study-note questions 3, 4, 5 are recorded as his words in plan `study_note_purpose` section 6a, not as rulings: 3 is a lean (several prompts, one target each), 4 is "investigate with the second voice judge", 5 became idea I-0215.

## Builds
- `docs/reviews/founder_waiting_sheet_2026-11-28.md`: the sheet, now carrying a "DATED, checked 2026-12-02" banner (commit 84541e3f).
- `docs/reviews/founder_waiting_sheet_2026-11-28_claude_answers.md`: Claude's recommendations, each tagged verified, inferred or guessing. None is a ruling.
- `docs/reviews/follow_line_review_J-5132_2026-11-28.md`: the review, written by a subagent, four code claims spot-checked by this session.
- `docs/staged/study_note_purpose.md` section 6a: Travis's purpose statement, six answers, his follow-up rules for a note, and the question 6 exchange.
- Jobs: J-5132 added (follow line review, now needs_input). J-5077, J-4058, J-4562, J-5071 closed. J-5017, J-4666, J-5068, J-4875 re-marked ready with the ruling noted. J-5111, J-4584, J-3522, J-4450, J-5087, J-4278 titled `[DEFERRED: second_voice_judge]`.
- Idea I-0215: memory (a snapshot) and knowledge (links that predict an answer) may be two jobs in one store; wrong memories get boxed, not deleted.
- Thought T-0197 (the session's first), carded.
- Memory note `feedback_nothing_is_a_fact_for_du.md`.

## Findings
- F-5953 (verified): recall's `_GROUNDED_ORIGINS` counts his own study notes, essays, compositions, understandings, gists and dreams as experience.
- F-5954 (verified): the follow line's `WORLD_ORIGINS` in `core/evidence_recall.py` lists study, understanding and essay; grounds are shown as "In study, ..." with no mark that he wrote them; a finding is stored with no source ids and no confidence; the closure prompt says "you judged it settled".
- F-5955 (inferred, counts from the subagent, not re-run): 7 days, 506 of 860 grounded runs carry one of his own notes and in 372 every ground is his own writing; 0 of 146 claims grounded by their own note, 100 of 146 by a sibling note on the same book; 5,047 of 5,413 entries that ran faded; 10,064 of 15,883 boarded entries never ran; 4,527 model-written consequences boarded as his claims.
- F-5731's "79 of 242" figure did not reproduce.
- Re-check on 2026-12-02: `WORLD_ORIGINS` unchanged; `_first_sentence(note["understanding"])` still boards the claim (now `core/study_note.py:872`); the `grounds[:3]` slice is no longer in `core/follow_line.py` [INFERRED: removed by the 11-28 to 11-30 no-cut passes; which commit was not traced]. Commit 61f0efb3 raised the follow line cap from 260 to 600.
- `scripts/cut_census.py` cannot see a selection made by a helper function such as `_first_sentence`.
- Judge 1 hub :11439 answered a plain probe correctly on 11-28 ("Paris"). The later handoff of 11-30 reports it junk again (F-6016), so that probe result is history only.

## Open
1. Follow line design questions (11, review section 7). Blocked on founder input. Next: put questions 1, 5, 8, 11 to Travis and open a decision for each he takes up.
2. Study-note question 6 (does a note's first sentence board the follow line as a claim). Blocked on item 1. Next: re-ask once item 1 is ruled.
3. Defeaters on D-1094 and D-1095. Blocked on founder input. Next: ask Travis to confirm or replace them.
4. Eight deferred judge-panel items. Blocked on `second_voice_judge` being tried. Next: none until then.
5. [OPEN] Whether the follow line should stay live, pause delivery or return to shadow. Resolved only by Travis (review question 11).

## Warnings
- `core/closure.py`, `core/evidence_recall.py` and `core/follow_line.py` had uncommitted edits from another session on 2026-12-02 (cycle_shape / cycle_authorship work). This session did not make them and did not commit them.
- All of this session's files except the banner were committed by other sessions' sweep commits (e7ecc5d2, 68638403, 001df029), not by this one.
- No Claude answer in the companion file is a founder ruling.

## Pointers
- `docs/reviews/follow_line_review_J-5132_2026-11-28.md`
- `docs/reviews/founder_waiting_sheet_2026-11-28.md`
- `docs/reviews/founder_waiting_sheet_2026-11-28_claude_answers.md`
- `docs/staged/study_note_purpose.md`
- `docs/staged/second_voice_judge.md`
