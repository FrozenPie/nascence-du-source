# Take reads state: why live_take is empty, where the drifting asks come from, why :11445 was down (J-6525, 2026-12-25)

Follow-up to F-7754 (`docs/reviews/met_gates_read_2026-12-25.md`, J-5676). Plan: `docs/staged/second_voice_paths.md` part A.
Stored logs and code only. Du was running. No model was called, nothing was written under `data/`, nothing was built.
Scripts are in the session scratchpad, named `J-6525_*.py`. Days below are NZ local.

## Short answers

1. **`live_take` is empty because the live take is paused, not because delivery broke.** No live fault.
2. **The drifting asks come from two places: the standing question (concern) and question-shaped memories.** None come
   from the self-concept, mood, dream or latest thought, which are the sources plan A6 named.
3. **:11445 was down because the supervisor process that was running had started while both take switches were off,**
   and it only read the switches at its own start. The fix was written on 12-20 but loads at a supervisor start, and
   the next one was 12-23 12:20.

## 1. live_take empty on every row since 12-15

- `core/left_lane.py:333-372`: the live take's model call is behind the switch `live_take` (founder pause 2026-12-11,
  D-1466). While it is off, `start()` returns a take only for explicit digit arithmetic, else None, and writes no
  outcome row.
- `data/flow_switches.json` has no `live_take` key (default off). `data/flow_switch_log.jsonl` has no `live_take` row.
  `take_reads_state`: on 12-09 13:36, off 12-11 14:48, on 12-15 15:29.
- `data/left_take_outcomes.jsonl`: the last rows are on 12-11. `delivered` rows: 1 on 12-10 and 10 on 12-11.
- `data/take_reads_state.jsonl`: rows with a `live_take`: 1 on 12-10 and 10 on 12-11, 0 after. The 11 match the 11
  delivered takes one for one, so the field at `core/take_reads_state.py:348` is read after the take is set
  (`core/orchestrator.py:1226`), not before.

So the record is right. What follows from it: the help test in A6 (blind pairs of bare take against the take that
reads state) cannot be run on any row since 12-15 and will not be while D-1466 holds. J-5943 (repurpose or retire the
live take) owns that call. The only pairs that exist are the 11 from 12-10 and 12-11, when the record step timed out
on half its looks.

## 2. Where the different questions come from

Rows from 12-23 (hub up) to 12-25 14:37: 278 produced looks in 113 rows. 80 have a text similarity (difflib) under 0.5
between `literal_ask` and the moment (F-7754 counted 78 of 273 a few hours earlier).

### Hand read of 30 of the 80 (seed 6525, one reader, Claude, not blind)

| Source of the ask | n | Notes |
|---|---|---|
| A memory | 13 | 8 are "My own earlier idle thought and reply" lines, which hold an earlier question of his whole; 3 are "What spoke: ..." lines; 1 his own written work; 1 his own earlier reply |
| The standing question (concern) | 9 | the concern text returned as the ask, usually word for word |
| The moment itself (not a drift) | 7 | a fair restatement; similarity is low because the moment is a statement, or long |
| Nothing ("What is the speaker asking?") | 1 | human cycle, no content |
| Latest thought, dream, self-concept, mood | 0 | |

22 of 30 are real drifts. Scaled to the 80, that is about 59 of 278 produced looks (21 pct), not 29 pct.

Examples. Moment: "Your world, or reality, should not be diminished at all Du." Asks returned by three looks of that one
cycle: a fair restatement; "What is the key to economic prosperity?" (from an essay of his in the memories); and the
"Thank you" voice question (from an earlier idle thought in the memories).

### All 278 by rule (share of the ask's content words found in each part of the stored prompt)

| | on the moment | concern | memory | unclear | drift share |
|---|---|---|---|---|---|
| All produced looks | 200 | 28 | 41 | 9 | 69 of 278 (24.8 pct) |
| Concern is a question | 65 | 28 | 10 | 1 | 38 of 104 (36.5 pct) |
| Concern is "working through 'Book'" | 135 | 0 | 31 | 8 | 31 of 174 (17.8 pct) |
| Internal cycles | 193 | 27 | 31 | 5 | 58 of 256 (22.7 pct) |
| Human cycles | 7 | 1 | 10 | 4 | 11 of 22 (50 pct) |

- 39 asks are a word-for-word copy of text in the material that is not in the moment.
- 48 of 113 rows have at least one drifted look; in 12 rows every look drifted.
- Drift by look position: first look 22 of 112, second 26 of 101, third 17 of 52, later 4 of 13. It is not only the
  later, memory-heavy looks.
- 1,347 of 9,339 memory lines shown to these looks contain a question mark.

### Why, from the prompt's shape (inferred, not tested)

- The concern is in the core, so it is in every call (`_CORE`, `core/take_reads_state.py:39`). When it is worded as a
  question, about one look in four answers it instead of the moment. When it is a book title, none do.
- Memories of his earlier idle turns begin "What set this turn going, from inside me (no one spoke):" and then carry a
  whole question. The model is told the moment is "a question I asked myself", and it finds a better-formed question
  further down.
- The moment is at the top and about 190 characters; the material after it is about 7,200 estimated tokens. On an
  internal cycle the moment is often a statement, not a question, while the system line says it is a question.

### Against A6

- Harm, as written (copies of self-concept or mood into the ask, repeats of thought or dream, more filtered takes): not
  seen. 0 of 30 from those sources. Filtered looks are 10 of 303 since 12-23.
- Harm, as found: the ask is replaced by the concern or an old question in about a quarter of produced looks, and in
  half of the looks on human cycles (22 looks only). A6 did not list this. A take that states the wrong question, if
  ever delivered, would hand Reflection and the Executive a wrong reading of what was said.
- The A6 drop rule "its text starts carrying self-narrative" is not what happens. The live stage stays unbuilt either way.

## 3. Why :11445 refused connections

`data/logs/supervisor_events.log` (timestamps in the file):

- 12-11 14:48 both take switches off. 12-11 21:30 supervisor starts with 3 servers (no take_hub), again 12-13 11:16 and
  12-13 11:57. `_apply_take_pause()` (`scripts/supervisor.py:855`) drops the hub at process start when no take switch is on.
- 12-15 15:29 `take_reads_state` switched on (J-6225). The supervisor from 12-13 11:57 kept running and never read
  the switch again. The J-6225 note said the hub "starts at the next server start"; there was no supervisor start for
  eight days.
- 12-18 to 12-23 morning: 660 looks, all `ClientConnectorError` in about 2 s (220, 88, 165, 173, then 14 on 12-23).
- 12-20: `_sync_take_hub()` written (`scripts/supervisor.py:838`), which re-reads the switches on every watch pass. It
  could not help the running process.
- 12-23 12:20:03 supervisor starts with 4 servers; 12:20:06 `launched take_hub (pid 47700)`. Looks produce from then.

So nobody failed to start it: the switch was flipped under a process that had already decided. With `_sync_take_hub`
loaded, a later flip is picked up within one watch pass (15 s). Not tested here.

## Other things seen

- `docs/prompt_registry.jsonl` row P-0165 (this prompt) says DORMANT. It has made 61, 105 and 153 calls on the three days since 12-23.
- First rows after the 12-15 switch-on are dated 12-18; why the two days between have none was not looked into.

## Not verified

- The hand classes are one reader's. The rule-based table is a word-overlap rule with a 0.5 and 0.8 line chosen by me.
- That moving the concern out of the core, or restating the moment last, lowers the drift: no model was called.
- Whether the bare take (no state) drifts too. The 11 live takes of 12-10 and 12-11 were not classed.

## What I recommend (nothing built)

A lab replay with Du down: the rows hold every look's whole prompt, so the same 278 moments and material can be sent
again to the take model under two or three wordings, and the drift counted by the same rule. Candidates: the concern as
one item in one call instead of the core; the moment repeated after the material; the internal line changed from "a
question I asked myself" to what it is. No text is cut in any of them. Only a wording that gets the drift under about
5 pct of produced looks goes on as the record-only prompt. This is spawned as a job; it is moot if J-5943 retires
the take.
