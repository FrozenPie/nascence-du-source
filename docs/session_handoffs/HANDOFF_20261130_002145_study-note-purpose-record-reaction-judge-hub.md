# Study-note purpose: follow-line fern-clad claim, consumer audit, RECORD/REACTION drafts, judge hub fault

## Session timing
- **Session started:** 2026-11-29 21:49:51 UTC
- **Last message before wrap:** 2026-11-30 00:21:45 UTC
- **Wrapped:** 2026-11-30 00:21:45 UTC

## Continue with
Goal: get J-5023 (study-note purpose) to founder rulings and unblock J-5099 (wrong-referent lab).
First action: have the founder (or Control Panel / `scripts/start_supervisor_detached.ps1`) fix the judge hub on :11439, then re-run J-5099. Put Q4/Q5/Q6 and the 11b rows to the founder one at a time with `/decide open`.
Do not redo: the consumer audit (F-6015), the joins of claims to notes, or the section 11 drafts.

## Summary
Started from one follow-line log line (`I have traversed fern-clad hills…`, judge a=yes b=no) and traced it to a weak single ground and an invented "why". That led to pass-rate stats, a claim-to-note join, the existing plan `docs/staged/study_note_purpose.md`, the consumer audit, and a drafted RECORD/REACTION prompt split in section 11. J-5099 was blocked by a junk-output judge hub (F-5826 / F-6016).

## Decisions
None ruled this session. D-1094 and D-1095 are the standing rulings the drafts rest on. Q4 (second-voice judge), Q5 (boxed memories) and Q6 (first-sentence claim) are still unanswered.

## Builds
- `docs/staged/study_note_purpose.md` section 11: job statement, 11a RECORD and REACTION prompt drafts, 11b consumer table with the four-permission correction, 11c claim options, 11d offline test plan, 11e open items, 11f outside-review notes. Staged only, nothing in production.
- F-6015 (verified): consumer audit. A note is treated as world-grounded input by 6 consumers, plus about 14 more that list it as a world origin.
- J-5099 session (separate) committed 9210eabd: candidate pool of 1,514 notes and the judge script. F-6016 and its job note are on disk, uncommitted.

## Findings
- Fern-clad claim: one weak ground (Zosterops sentinels), invented Woodhen half in the "why", vague objection. Judge a is lenient there, not systematically; first-person claims pass slightly stricter than others. The claim type is about 2% of claims since 11-28.
- All 694 joined claims come from Du's own persona-voice study notes (an earlier statement that Buller's sentence was taken as Du's was wrong and was corrected).
- Judge hub :11439 is gemma4:12b via `scripts/nascence_cpu_server.py` (llama.cpp CPU, PID 31496, started 11-27 12:07, ctx 8192). It returns mixed-script junk, answers take 130-370 s, queued requests are dropped. Supervisor probes pass (239/239), so the sweep cannot see the fault. [INFERRED] a plain restart won't fix it, since the fault persisted after the 11-27 restart. [OPEN] an idle one-word test with Du paused would separate model fault from overload.

## Open
1. Judge hub fault (F-5826, F-6016): blocked on founder restart or fix. Next: idle test, then reread `scripts/nascence_cpu_server.py` for ctx overflow and queue handling.
2. J-5099: blocked on item 1. Next: re-run the judge script on `docs/lab/J-5099_data/`.
3. J-5023: needs founder answers to Q4/Q5/Q6 and the 11b rows. Next: `/decide open` one at a time.
4. Offline RECORD/REACTION replay (11d): not run, needs a working judge.
5. Follow-line review (question_cargo) state unchecked.

## Warnings
- Do not restart the hub from a Claude tool (job-object rule, F-0704).
- Shared ledgers (`findings.jsonl`, `job_queue.jsonl`, `session_events.jsonl`) hold other sessions' edits; commit only by explicit path.
- Plan stays staged; no production change was made.

## Pointers
- `docs/staged/study_note_purpose.md`
- `docs/lab/J-5099_data/`
- `data/logs/cpu_tier_11439.log`
- `core/model_client.py`
- `scripts/supervisor.py`
