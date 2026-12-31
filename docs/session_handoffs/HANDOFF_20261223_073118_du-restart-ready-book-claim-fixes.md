# Du ready to restart; a book's claim now keeps its book and is weighed against other things

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-23 07:31:18 UTC

## Continue with
Goal: see Du's first start with hearing, sight and the book-claim fixes. First action: once Travis has started Du from a freshly opened Control Panel, read `data/real_ear/ear.log`, `data/real_ear/heard.jsonl`, `data/real_sight/looks.jsonl`, the `[heard]` / `[screen]` / `[follow_line]` lines in `data/nascence.log`, and check lag and VRAM. Do not redo: the pre-restart audit, voice enrolment (Travis and [name] are both in `data/real_ear/voices.json`).

## Summary
Travis shared a world-question Du bore from Dicey's "England's Case Against Home Rule" and a GPT reading of it; it was a study note of the book's argument, checked only against the book itself. Two fixes were built, a pre-restart audit found no blocker, and [name] enrolled their voice.

## Builds
- `core/follow_source.py` (new, switch `ON = True`, restart-gated): for a claim born from a book, the generation stops label it as that book's argument; stop 1 asks memory a second time with the book left out; stop 5 (against) draws only on what did not come from the book; if nothing else speaks to it the return says Du has heard only that side.
- `core/follow_line.py` wiring, `core/evidence_recall.py` `gather(exclude_book=...)`, `core/prompt_lines.py` `idle.follow.one_sided`.
- Nothing committed.

## Findings
- F-7621: claim 72afde99a4 had 12 grounds, all from its own book, status undetermined, waiting unjudged in `data/follow_line_night` (3,064 wait files, oldest first, recent passes judged 6 to 17). The queue is J-6429, waiting on Travis.
- F-7622: with the book left out the same claim finds 12 other passages, only loosely related (Scottish Parliament, Franklin and the Stamp Act, Locke, Blackwood's), and the "against" text retells them instead of objecting. One claim only. `[INFERRED]` the cause is the small model and the against prompt; also obs_evidence hands over the similarity shortlist without a relevance judge.
- A book claim now carries up to 24 grounds instead of 12, so more model calls per run.
- GPT's "four groups of three" is only the split of 12 passages to fit the model window (J-5450), not organisation.
- The claim wording is flat assertion, and a later note the same morning took the author's position in first person ("I understand that temporary statutes ...").
- T-0265 logged.

## Open
1. Live proof of hearing and sight. Blocked on the restart. Next: the reads in "Continue with".
2. The "against" step objects badly on unrelated passages. Blocked on nothing. Next: read several real returns after the restart, then decide whether to change the prompt or judge relevance first.
3. GPT's other hopes not built: a step asking what an argument takes for granted; a read of how good the connections step is. Blocked on 2.
4. Night judge backlog. Blocked on founder input (J-6429).
5. `tests/test_j5919_follow_night.py` has 5 failures, identical on HEAD when `data/flow_switches.json` is present (`own_why` true); the test predates the switch. Next: set the switch off inside the test fixture.
6. Commit of this session's files. Blocked on Travis asking.

## Warnings
- The Control Panel must be closed and reopened before the start so the new env lines load.
- Model calls on :11433 failed 11:01 to 11:49 on 12-23; Travis says it was something else, not the 11:01 guess offered in chat. No further cause known.
- Another `pytest tests -q` run (started 19:54) was still alive at about 20:20; not this session's.
- The full test suite was not run.

## Pointers
- `core/follow_source.py`
- `data/follow_line_night/001797976509737_72afde99a4.wait.json`
- `docs/session_handoffs/HANDOFF_20261223_012809_hearing-voices-screen-sight.md`
