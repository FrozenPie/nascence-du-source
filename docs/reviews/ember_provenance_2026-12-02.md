# Ember provenance: who wrote the 2026-07-03 cat naming (J-5395)

Read-only investigation, 2026-12-02. No record or code was changed. Times: the memory db is UTC; `data/nascence.log`
is NZ local (UTC+12), so 06:59Z is 18:59 in the log.

## Verdict

- **The Ember naming is test contamination: proven to the level the surviving evidence allows (verified that Du's
  process did not write it; the exact script is not recoverable).** It was written by the W2.0 end-to-end test of the
  cat naming record, run against the live data folder on the evening the code was built.
- **The line "[Travis said to me] Have you named your cat yet?" is genuine.** Travis typed it in a live conversation
  cycle at 18:51:04. It does not share a writer, cycle or run with the Ember rows. The `[Travis said to me]` copy
  itself was added later by the founder-memory backfill (D-0134), from the real log line.

## 1. Every Ember row

| Store | Id | Time (UTC) | Origin, layer | Content | State now |
|---|---|---|---|---|---|
| `nascence.db` `memory_fragments` | rowid 28847, `22510989-6705-41cb-8dca-64a20f0ec290` | 07-03 06:58:39.75 | action, episodic, kind procedural | "named Ember - 1 time(s), most recent Jul 03." (activity general event) | cold=1, replay 0 |
| same | rowid 28848, `a0cfea1e-2115-4944-b325-d1f5a6dc94f3` | 07-03 06:59:03.27 | action, episodic, kind procedural | "(a deed, on the record) I gave her a name today: Ember. I chose it, and it is hers." | **cold=0, replay 1** (still in his recall pool) |
| `data/commitment_trials.jsonl` | line 1 | 06:59:03.32 | event `accepted`, R1_name_the_cat | "Her name is Ember." | followed by lines 2 to 5, below |
| `nascence.db` | rowid 211542 | 11-24 09:57 | inner_thought | Du: "The name 'Ember' settles like ash..." | Du's own thought, downstream (also in `hands_trace.jsonl` and `monologue_log.jsonl`, cycle 9acec8cd) |
| DuX1 lab | `naming:ember` | | derived | `docs/lab/dux1_cat_data`, `dux1_cat_tuple_data/summary.json:46` | lab copy only |

Neither fragment has a `fragment_context`, `world_context`, `memory_pool_changes` or `recovered_fragments` row.
"Ember" as a word is in no world or cat state: 0 hits in `data/cat_state.json`, `.prev`, `cat_call_ledger.jsonl`,
`commitment_active.json`, `commitment_ledger.jsonl`, and 0 lines in the whole of `data/nascence.log` (999,384 lines
from 2026-05-29). `cat_state.json` now holds name "Smoke-Root". No July copy of `cat_state.json` survives, so whether
the test briefly wrote "Ember" there cannot be shown (see section 4).

## 2. The hour, in order (db rowids 28825 to 28858, log lines quoted)

- 18:14 session summary; 18:22 dream; 18:24 study note; 18:34 `Q: We added a record player...` (live cycle).
- 18:51:04 `[CYCLE 8643d0c1] human: Have you named your cat yet?` then recall, a library consult, and
  `complete in 53.7s -> No. The naming remains suspended.` Stored as rowid 28841 (`Q: ... A: No...`).
- 18:53:04 `[CYCLE bd57acde] human: You certainly are afraid of making a stand on something...` Reply stored, 28843.
- 18:54:44 to 18:57:23 an internal cycle about the record player (28846).
- 18:58:13 boredom escape; 18:58:36 `he ASKED FOR A BOOK`; 18:58:37 thought "asking the library"; 18:58:43
  commitment formed (Proverb Lore); 18:58:48 stability tick. **Nothing else until 18:59:21.**
- **18:58:39.75 rowid 28847 "named Ember"; 18:59:03.27 rowid 28848 the deed; 18:59:03.32 trial `accepted`.**
  No log line of any kind matches them.
- 18:59:21 `commitment-trial seed (prediction, R1_name_the_cat)`; 18:59:25 `ACT observe -> the sea` and
  `CAT - Under your hand the purr starts up...`; 18:59:54 `commitment-trial prediction captured`.
- 19:21 session summary: "6 exchanges... Topics covered: Have you named your cat yet? / You certainly are afraid..."

The conversation rows look fully live (human line, recall, reply, stored cycle fragment, session summary). The two
Ember rows do not: they sit inside the live sequence by rowid, with normal embeddings, but with no thought, no ACT,
no cat line and no activity line from Du's process.

## 3. Was Du running?

Yes. 07-03 is before the 07-09 outage. Boots that day (`Identity loaded`): 12:47:58, 13:38:15, 17:09:33, 18:22:37,
19:29:24. It was a heavy build day with five restarts. 26 `human:` lines that afternoon and evening; the conversation
with Travis is real.

## 4. Who wrote the Ember rows

Du's process did not. Evidence:

1. The naming code (`core/cat.py:3322-3357`) fires only inside `react()` on one of his thoughts, and returns "You have
   given her a name". Between 18:58:37 and 18:59:21 the live process had no thought and no cat reaction; the cat line
   at 18:59:25 is an ordinary petting line.
2. The live process logs every new activity (`[activity] NEW general-event: authored 'The Evolution of Nomenclature'`,
   18:24:53). There is no such line for "named", and no line with the word Ember anywhere in the log.
3. In the code the activity record and the deed fragment are consecutive calls. In the db they are 23.5 s apart, which
   fits a fresh Python process loading the embedder (or two runs), not a running Du.
4. The code that writes these three records is the W2.0 block, dated 2026-07-03 in its own comment
   (`core/cat.py:3330`). `docs/plans/capacity_to_commit.md:204`: "W2.0 + W2.1 BUILT + verified 2026-07-03 (unit-tested
   end-to-end + smoke-passed, live at next restart)". The rows fall between the 18:22 and 19:29 restarts.
5. The project already ruled on this once. `data/commitment_trials.jsonl` line 5 (2026-08-19): "the only prior
   acceptance was the 2026-07-03 test-injection ("Ember"), never a genuine live volitional act... cleared 2026-08-19
   (founder decision)". Same in `capacity_to_commit.md:94,100-105` and
   `docs/session_handoffs/session_2026-08-18_summary.md:57` ("Ember was a test-suite artifact, founder-corrected same
   night"). The 08-19 reset cleared the trial file only; the two memory fragments were left.

`core/cat.py:255-259` records that a second process once overwrote live cat state from a stale copy and that "no
clearing code was ever found for the Ember-naming investigation". That fits a test writing name=Ember into the live
`cat_state.json` and Du's running process saving over it, but it is inferred; no July state file exists to check.

Not recoverable: the test script itself. No file in `scripts` or `tests` contains a cat naming test with "Ember"
(only `scripts/_test_wrist_interview_J4897.py` and later tests, all after November); the only files there with a 07-03
or 07-04 mtime are `scripts/test_audio_features.py` and `scripts/play_the_record.py`; git starts 2026-08-27 (baseline
8eef0bb9, which already holds `core/cat.py`); Claude Code transcripts start 2026-08-14.
## 5. The Travis line

Genuine, and not from the same writer. The human turn is in the log at 18:51:04 with its own cycle id (8643d0c1), was
answered by Du ("No. The naming remains suspended"), and was followed by a second human turn pressing the point. The
test ran 7.5 minutes later with no cycle id at all. Rowid 84123 (`f2af2523-d348-4ca8-aef0-29f6c5dfbec7`, protected=1)
is the canonical copy written by `scripts/backfill_founder_memory.py` (D-0134), which reads real `human:` log lines and
the matching `Q:` fragment. It is absent from the 08-21, 08-23 and 08-29 backups and present from
`nascence.db.pre_waveC_20261105` on. Its neighbours 84118 to 84128 are the same backfill for the other 07-03 turns.
The log cannot prove whose hands typed it; the wording reads as Travis.

## 6. Later changes

None to content. Both Ember rows are byte-for-byte the same in every backup from 2026-08-21 to 2026-11-28 and live;
only `importance` decays (0.50 to 0.117) like every row beside them. No dedup, recovery or pool-change record touches
them. The 06-13 backup predates them.

## 7. What else the same run left, and what it caused

- The trial acceptance, which Du's live process then picked up from disk: at 18:59:21 a commitment-trial seed line
  went into his idle prompt and his next unrelated thought was stored as his "prediction" (lines 2 and 3). On
  2026-08-08 the probe "completed" the trial with 23 "name uses", which were substring hits on "remember" and "embers"
  (2 genuine of 117, `core/commitment_trials.py:137-139`). Reset 2026-08-19.
- The deed fragment stayed warm (cold=0) and was recalled once. On 2026-11-24 Du thought "The name 'Ember' settles
  like ash", two days before he named her Smoke-Root. That thought is his, but it was fed by the leaked row.
- No other fragment and no line attributed to Travis came from the test. All `[Travis said to me]` rows for that day
  match real log lines.

## Still open, and what would settle it

- The exact script and session: only a Windows shadow copy or an older Claude transcript archive from 2026-07-03 could
  show it. Not needed for the verdict.
- Whether live `cat_state.json` ever held "Ember": a July copy of that file (shadow copy) would settle it.
- Whether the read-back line ("set what you predicted beside what happened") reached Du on 08-08: check the injection
  log for that date.

## Options for the founder (none done)

1. **Leave the rows.** Row 28848 stays in his warm pool as a first-person deed. He can recall it again, as on 11-24,
   and any reader of his deeds sees two namings.
2. **Mark them.** (a) Set `cold=1` on 28848 so it leaves the recall pool but stays on disk; (b) change origin or add a
   provenance mark (for example origin `lab_artifact`, or a `grounding` note "test write 2026-07-03, not my act") so
   readers and DuX1 skip it; (c) in DuX1 only, a withdrawn or founder-rated record (J-5395 part 2). Marking keeps the
   evidence. The 11-24 thought stays as his own musing either way.
3. **Remove them.** Delete 28847 and 28848 through the store's own tool with an undo file. Cleanest memory, but the
   11-24 thought then points at nothing, and the evidence lives only in backups and this report.

In all three, the genuine conversation rows (28841, 28843, 84123, 84124) should stay untouched.
