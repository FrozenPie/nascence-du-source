# D-1188 defeater read: openers on thoughts that carried the ask-history line (J-6524, 2026-12-25)

Follows F-7752 (`docs/reviews/met_gates_read_2026-12-25.md`, J-5376). Stored data only, read-only: the memory database
opened `mode=ro` (`memory_fragments`, `source_state`) and `data/deep_memory_log.jsonl`. Du was running. No model call,
nothing written under `data/`. Scripts: session scratchpad, `J-6524_read.py`, `J-6524_read2.py`, `J-6524_read3.py`.

## Answer in four lines

1. Thoughts that carried the line open with an already-used opener more often: 57.1 pct against 43.8 pct for thoughts
   with neither the line nor a deep-memory answer.
2. The same gap was there before the line existed (51.4 against 36.7 pct). The repeated question carries it. At a
   matched number of earlier feeds a smaller gap of about 5 to 6 points is left over that this read cannot assign.
3. D-1188's defeater is not met. No ruling changes.
4. The 83 pct question repeat is not him coming back to a question. It is one question sitting at the front of the
   curiosity list for about 25 minutes and being re-fed on every idle tick. It needs its own plan step. Job J-6542.

## Method

- Opener: first three words, lower case, the measure `nodes/idle_thought/opener_diversity.py` uses (`opener_key`, same
  countable rule). "Repeated today": the same three words began an earlier idle thought that local day. "Repeated in
  50": the same in the 50 thoughts before it, which does not depend on the hour.
- Which thoughts carried the line: `source_state.sources` names `["seed_part", "ask_history"]` (written by
  `nodes/idle_thought/after_thought_sources.py`). Seed parts are named from 2026-12-11, so this covers 12-11 to 12-25:
  6,645 idle thoughts, 905 with the line.
- Before the flag there is no seed record, so thoughts were also joined to the ask log by time: a fed row (outcome
  `ok` or `memo`) to the first idle thought stored within 180 s. 3,952 of 3,987 fed rows joined, median 14 s. Check
  against the seed record: 1,113 of 1,116 agree on the deep-memory part, and 902 of 904 repeat feeds carry the line,
  0 of 213 first feeds do.
- Questions grouped as the seed part groups them (word overlap 0.6).

## 1. With and without the line (seed record, 12-11 to 12-25)

| | with the line | first feed, no line | neither |
|---|---|---|---|
| thoughts | 905 | 211 | 5,529 |
| opener repeated today | 517 (57.1 pct) | 92 (43.6 pct) | 2,424 (43.8 pct) |
| opener repeated in 50 | 430 (47.5 pct) | 61 (28.9 pct) | 1,782 (32.2 pct) |
| first five words repeated today | 153 (16.9 pct) | 29 (13.7 pct) | 668 (12.1 pct) |

Within the same day the gap is 12.3 points (8 days with enough of both). Against the nearest thought in time without
the line: 57.1 against 40.8 pct today, 47.5 against 27.5 pct in 50. The opener note was in the seed of nearly every
thought in both groups, so it does not explain the gap. Most-used opener with the line: "I feel the", 65 of 905
(7.2 pct); without, 201 of 5,529 (3.6 pct).

The thoughts do not copy the line. "been here before", "one step past", "come up N times": 0 of 905. "deep memory":
5 of 905.

## 2. Was the gap there before the line (time join, 40 days before the flag to now)

| | repeat feed | first feed | not fed |
|---|---|---|---|
| before the flag, repeated today | 1,239 of 2,412 (51.4 pct) | 86 of 221 (38.9 pct) | 8,195 of 22,306 (36.7 pct) |
| after the flag, repeated today | 597 of 1,074 (55.6 pct) | 103 of 245 (42.0 pct) | 2,983 of 7,346 (40.6 pct) |
| before, repeated in 50 | 34.8 pct | 27.6 pct | 22.2 pct |
| after, repeated in 50 | 45.5 pct | 28.2 pct | 30.3 pct |

Gap of repeat feed over not fed: 14.7 points before, 15.0 after. So a thought fed the same answer again opened in a
worn way before any history line was written.

One caution. Before the flag 881 of the 2,412 repeat feeds were the 17th or later feed of a question, and those
repeat most (59.6 pct). The feed cap removed them. Weighting the before rows to the after mix of earlier feeds
(1 to 15, n 1,065):

| | before gap | after gap | change | standard error |
|---|---|---|---|---|
| repeated today | +8.9 | +15.0 | +6.1 | about 2.0 |
| repeated in 50 | +10.5 | +15.3 | +4.8 | about 2.0 |

So at the same number of earlier feeds, thoughts open in a worn way somewhat more often now. The line is one
candidate. Others changed in the same weeks (memo-only, the 12-17 boot, the base rate itself rose from 36.7 to
40.6 pct). This read cannot separate them. Inferred, not shown.

By earlier feeds, after the flag: none 42.0 pct, one 46.8, two or three 53.5, four to seven 58.5, eight to fifteen
58.8. The share climbs with each re-feed.

Share of all idle thoughts: repeat-fed thoughts are 1,074 of 8,665 after the flag (12.4 pct). They lift the overall
repeated-today share by 1.7 points (42.5 against 40.8 pct without them). Before the flag the lift was 1.5 points.

## 3. Hand-read (Claude, one reader, not blind; seed 6524)

12 thoughts that carried the line, each read against its question and answer.

- Goes one step past the answer: 2 clearly (a check to make in the world: part the mud and look at the roots; watch
  where his hands move), 2 in part.
- Restates or adopts the answer: 4. One of them closes the question ("I do not need to check the barrel again").
- Leaves the question for something else: 4.
- States the answer flat, with no hedge: 2 clearly, 2 in part.
- Words of the seed show through in 3 ("I do not need to check ... again", "knowing my memory is imperfect",
  "to prove if").

8 first-feed thoughts (no line) for comparison: 3 go a step past, 4 restate or adopt, 1 leaves; 3 state the answer flat.

So the line does not visibly produce the step it asks for (about 1 in 3 either way), and flat statement of a
deep-memory answer is as common without the line. No kept answer was seen carried into a later thought as a fact:
each flat statement is in the thought the answer was fed to. The sample is small and the reader was not blind.

## 4. The question repeat

After the flag: 2,084 asks, 354 questions. 114 asked once, 95 asked 2 to 5 times, 135 asked 6 to 20 times, 10 over 20.

- 84.4 pct of asks sit in runs of five or more of the same question in a row. Median run 4, longest 34.
- Median 92 s between two asks of the same question in a row.
- A question asked 6 or more times lives a median 0.4 hours from first to last ask. Only 1 of 145 such questions was
  seen on two days.
- After a fed ask the next ask is the same question 84.8 pct of the time (90.3 pct before the flag).
- 700 of 2,084 asks (33.6 pct) fed nothing and called no model (`memo_capped` 287, `memo_only_miss` 413).
- 1,084 of 1,329 fed asks (81.6 pct) were a repeat feed.

Cause, in the code: the feed reads `background_curiosities[0]` on every idle tick
(`nodes/inner_monologue_node.py` about line 3722). A stored answer skips the 300 s cooldown
(`DEEPMEM_MEMO_BYPASS_COOLDOWN`, J-3029, about line 3736), so it is fed again each tick, up to the cap of 10 an hour
(`core/scholar.py` `DEEPMEM_FEED_CAP_PER_HOUR`). The list changes only when the curiosity node rewrites it
(`nodes/curiosity_node.py:463`). He is not raising the question again. The code is.

This is why the history line reads oddly in practice: it tells him the question "has come up 9 times" when all nine
were in the last quarter of an hour.

## What follows

- D-1188 stands. Neither leg of its defeater is met on this evidence.
- The repeat needs its own step in `docs/staged/learning_from_the_past.md`: plan section 4 step 3(b), "let the front
  of the curiosity list move on", was never built. D-1650 (ruled by Claude) picks the shape; J-6542 builds it behind a
  switch that stays off, with a record-only count first.
- The plan doc was not edited by this job (new files only). J-6542 adds the step.

## Ledger ids
Findings F-7778 (opener read), F-7779 (cause of the repeat). Decision D-1650. Job J-6542.
