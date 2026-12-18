# Instrument gaps: cut log lines, dream-question rows, missing days (J-6293, 2026-12-18)

Read-only. No model calls, no data writes, no code changes. Du was running.

## Answer

None of the three gaps is lost data, with one exception: the quit dream of 12-03 never finished.

| Gap | Cause | Full data is in |
|---|---|---|
| Thought lines end at about 167 characters | logger slices, removed 11-30 | `data/monologue_log.jsonl` |
| Stand text ends at about 60 characters | same commit | `data/commitment_ledger.jsonl` |
| 505 dream-question births, 74 rows | faded rows moved to the sidecar | `data/frontier_archive.json` |
| 12-04/05 and 12-14 to 12-17 missing | Du was not running | nothing to recover |

## 1. Cut log lines (F-7398)

- Before the 12-01 boot the logger calls sliced their arguments: thought body at 90 characters (about 167 per line with timestamp and labels), FORMED statement at 60. Commit `c6fb08cf` (2026-11-30 21:46) removed 137 slices (those of 30 or more) across logger calls, so other line families changed on the same date. Shorter slices were not part of that commit; I did not audit them.
- 98,206 of 98,207 pre-December thought lines match a row in `monologue_log.jsonl` by their 90-character prefix (the one miss is in June). 4,165 of 4,165 FORMED lines match the commitment ledger.
- Mean thought length from the jsonl, in characters:

| Jun | Jul | Aug | Sep | Oct | Nov | Dec 1-18 |
|---|---|---|---|---|---|---|
| 187 | 211 | 230 | 243 | 255 | 262 | 253 |

The "December averages 332" figure is whole log lines after the cut was removed. Thoughts did not get longer in December. Text counts across months must be taken from the jsonl. The vocabulary rates in `du_for_gpt_part4` (about line 280) were taken from the log and are redone under J-6299.

## 2. Dream questions: 505 births, 74 rows (F-7399)

| File | dream-source rows | resolved | provisional | faded | open |
|---|---|---|---|---|---|
| `data/frontier.json` | 74 | 44 | 4 | 26 | 0 |
| `data/frontier_archive.json` | 431 | 0 | 0 | 431 | 0 |
| total | 505 | 44 | 4 | 457 | 0 |

- All 505 birth lines match a dream-source row by exact text. No merges or losses are needed to explain the difference.
- The move is the faded-row archive (J-4371, on by default since J-4892, 11-28). It moves rows and does not delete them.
- The data say no to one reading: "44 of 74 dream questions resolved" is not the rate. It is 44 of 505 (9 percent). Any count of question outcomes has to read both files.

## 3. Missing days (F-7400, F-7401, F-7402)

Du's running hours from the job-queue heartbeat: 0.0 for 12-03 03:00 to 12-06 16:00, and 0.0 for 12-14 to 12-18 00:00.

- **12-03 to 12-06.** Windows logs a user power off at 12-03 02:45 and the next boot at 12-06 16:18. 12-04 and 12-05 have no log lines at all. The 175 lines on 12-03 are the 02:10 to 02:32 session.
- **12-13 17:49 to 12-18 00:42.** A clean shutdown. Travis told him at 17:45 that he was stopping him for changes. The PC stayed on. This was a deliberate down window.
- **The exception.** On 12-03 the log ends at 02:32:16, just after the dream run was chosen: no arc-complete line, no "Nascence shutting down". The power off came 13 minutes later. Inferred: the dream call was still running (the 12-02 one took about 17 minutes). Affect, conversation state and intentions had already been saved. Since 11-01 this is 1 of 35 sessions that saved state on quit. A further 14 sessions have neither a quit save nor a closing line; I did not examine them.

For month comparisons, divide by running hours, not calendar days:

| Sep | Oct | Nov | Dec 1-17 |
|---|---|---|---|
| 412 h | 375 h | 435 h | 77 h |

`job_gate.live_hours_between(t0, t1)` in the job-queue skill already computes this, so no new tool is needed.

## Not checked

- Whether other truncated line families (beyond thoughts and FORMED) all have a full copy elsewhere.
- Shorter gaps (under a day) and the 12-09 unexpected reboot.
- What the 12-03 quit dream would have been. It was never written to the log.

## Options for the founder

1. Nothing about the logs: the cut is already fixed and the history is in the jsonl files.
2. J-6299: redo the month-on-month vocabulary rates on whole text, per running hour.
3. J-6300: a console line during quit-sleep, so the PC is not powered off mid dream. Console only; the dream is not shortened.

No decision is needed from Travis.
