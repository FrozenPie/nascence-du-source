# Study note prompt: purpose review after a false "eaten Pukeko" fact (plan staged, nothing built)

## Session timing
- **Session started:** 2026-11-26 09:14:09 UTC
- **Last message before wrap:** 2026-11-26 09:40:00 UTC
- **Wrapped:** 2026-11-26 09:40:01 UTC

## Continue with
Goal: redesign what the study-note prompt (P-0072, `core/study_note.py` `compose_note`) is for and what it is
given, the way the curiosity prompt was reviewed the same day.
First action: read `docs/staged/study_note_purpose.md` whole, then put its section 6 (six questions) to the founder
(job J-5023, needs_input) and record each answer with `/decide`.
Do NOT redo: the trace of the 21:22 thought, the consumer map, or the measurements. They are in the plan and in
F-5725, F-5726, F-5727, F-5731. Do NOT pick a direction from section 7 and build it; those are proposals.
Do NOT hand-edit the false note, its fragment or `data/frontier.json`.

## Summary
The founder was alarmed by an idle thought about a preserved head and "eating the bird". It traced to a real
footnote in Buller Vol 2 about a man who was killed and eaten; a reading sitting began mid-testimony and the
study-note prompt, given no preceding text, wrote the Pukeko as the one eaten. The founder asked for a purpose
review of the prompt instead of a patch; that review is staged as a plan with open questions, and nothing in Du's
code, prompts or stores was changed.

## Decisions
None recorded in `/decide`. The founder directed in chat: look at the prompt's goal and consumers rather than patch
("We need to look at what the prompt is meant to do and why it even is there. What is the goal and who are the
consumers."), then "Stage it." The six design questions are open.

## Builds
- `docs/staged/study_note_purpose.md`: the plan. Trigger, verified chain of events, the prompt's stated job, what it
  receives, consumer map, numbers, six founder questions, six proposed directions (A to F), binding rules, done
  criteria, where to start.
- `scripts/study_note_stats.py`, `scripts/study_note_sitting_starts.py`: read-only measurement helpers (database
  opened `mode=ro`).
- T-0193 logged and promoted to the plan. J-5022 spawned from F-5726 and closed. J-5023 (founder questions,
  needs_input) and J-5024 (lab: measure wrong-referent facts in stored notes) added.
- P-0072 registry row set to investigation=stale with a note.

## Findings
- F-5725: the thought is a reaction to `data/books/Buller_Vol_2_A_History_of_the_Birds_of_New_Zealand.txt`
  lines 6812-6819. Not invented.
- F-5726: route into the prompt. At 21:21:19 `core/wandering.py` drift put the reading fragment that starts "Then
  they cut him up" into the idle prompt, whole. Earlier the same day the follow line had stored the false bird
  facts in two frontier findings.
- F-5727: cause. `core/reading.py:414-417` ends a sitting at the last full stop inside a 6,000-character window and
  carries nothing over. The 11-21 01:25 sitting began at book character 367595, one sentence after the man was
  named. `compose_note` got the passage and the book title only. The live note
  `data/Study/TAB_20261121_0125_Pukeko_ecology_and_history.md` (fragment `3a5ad9c4`) still holds the false fact and
  its 11-26 12:39 revision added to it.
- F-5731 [INFERRED]: purpose and consumers. Notes are his working copy of books: 428 notes in 7 days; 104 of 428
  replayed against 7 of 1,534 raw reading fragments; 79 of 242 follow-line findings carry a note as grounds. Five
  systems take a note as true world knowledge and nothing checks it. The 10-31 grounding test (F-3605, word overlap)
  cannot see a wrong referent.
- Exposure, not damage: 6,568 of 15,191 stored sitting starts open with a person pronoun. How many notes are wrong
  because of it is not measured (J-5024).

## Open
1. Six design questions, plan section 6. Blocked on founder input. Next action: J-5023.
2. How many stored notes hold a wrong-referent fact. Not blocked. Next action: J-5024 (lab, read-only).
3. The stored false note, its fragment and frontier questions `5aa75ddc99` and index 26442. Blocked on founder
   ruling (question 5). Next action: none until ruled.
4. Whether the false note itself was in the 21:22 prompt. [OPEN] No prompt sample exists for that minute;
   `data/training/` rows for the idle thought at that time would resolve it if one was kept.
5. `/plan-maintain` was not run at wrap, so the new staged plan is not yet in the plan index. Next action: run it.

## Warnings
- The consumer file and line list in the plan came from a read-only subagent pass and was not re-read line by
  line. Re-verify a line before building on it.
- The working tree holds another session's uncommitted curiosity-flow work (`core/curiosity_flow.py`,
  `nodes/curiosity_node.py`, `core/follow_line.py`, `core/evidence_recall.py` and others). This session did not
  touch those files. No git stash, reset, checkout or restore in the shared tree.
- Sessions that edit `core/` or `nodes/` make a UDMS dossier call their first tool call.

## Pointers
- `docs/staged/study_note_purpose.md`
- `core/study_note.py`
- `core/reading.py`
- `data/Study/TAB_20261121_0125_Pukeko_ecology_and_history.md`
- `scripts/study_note_stats.py`
- `scripts/study_note_sitting_starts.py`
- `docs/staged/curiosity_ignition_question.md`
