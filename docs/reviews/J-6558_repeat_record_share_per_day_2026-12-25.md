# J-6558: repeat_record would-render share of idle thoughts per day since 12-13, and the verifier on the v3 rows

Date 2026-12-25. Read-only, on copies taken 15:5x of `data/stale_patch_cue_shadow.jsonl` (13,223 rows) and
`data/grounding_injection_shadow.jsonl` (37,643 rows, one per idle thought: the denominator J-3698 and
`stale_patch_cue.status()` use). No model was loaded. Feeds the open Stage 1 decision D-1657. Nothing was switched.

## Share per day (D-0663 stop line: more than 5 percent of idle prompts)

| local day | idle thoughts | repeat rows | would-render | share | 5 percent line |
|---|---|---|---|---|---|
| 12-12 (F-7032) | 893 | 99 | 48 | 5.38% | over |
| 12-13 | 411 | 45 | 20 | 4.87% | held |
| 12-18 | 883 | 69 | 35 | 3.96% | held |
| 12-19 | 704 | 81 | 40 | 5.68% | over |
| 12-20 | 1,395 | 123 | 75 | 5.38% | over |
| 12-21 | 958 | 83 | 42 | 4.38% | held |
| 12-23 | 150 | 7 | 2 | 1.33% | held |
| 12-24 | 419 | 36 | 17 | 4.06% | held |
| 12-25 (to 15:06) | 656 | 58 | 39 | 5.95% | over |

- 12-13 onward, pooled: 270 of 5,576 = **4.84%**. Under the line, by 9 rows (5% would be 279).
- By day: 3 of 8 days over (12-19, 12-20, 12-25), 5 held. With 12-12, four of the last nine days are over.
- All time since the first repeat row (11-07): 559 of 25,160 = 2.22% (F-7032 had 1.48% to 12-12).
- The shipped measure, `status()`, over the last 2,000 shadow rows: 135 of 2,972 = 4.54% (rows from 12-20 09:05);
  over the last 5,000: 3.85%. Its `stop` would read False on share today.
- The 5.5 to 9.6 percent in F-7799 was a share of the shadow log's own rows, a smaller denominator. Against idle
  thoughts the same days are 1.3 to 5.9 percent.

Reading: the line is held on the pooled and the shipped measure, but only just, and not on every day. The rate has
roughly tripled since the 11-07..12-12 period (1.48% to 4.84%) and sits at the line. If Stage 1 renders live at this
rate, about one idle prompt in twenty carries the cue, and on a busy repeating day it goes past the line. This is a
number for D-1657, not a pass.

## Verifier on the version 3 rows

Rows by version: v1 211, v2 161, v3 502 (would-render 189, 100, 270).
`core.stale_patch_cue._verify_repeat_row` over the 502 v3 rows:

- **498 pass, 0 fail**; 4 not checkable here. All **270 of 270 would-render v3 rows pass**. Language problems: 0.
- The 4 not checkable are rows whose own thought has no stored row with a vector in the memory DB, so its vector could
  not be looked up; none of them is a would-render row.
- How it was run without a model: `fetch` read a small extract of `memory_fragments` (292 quoted rows plus 498
  own-thought rows) taken through a read-only connection; `embed` returned the STORED vector of the text instead of
  embedding it again. So this run confirms id, origin, timestamp, whole-quote text, time form, line join, the 0.002 cosine
  tolerance against stored vectors, quote count and streak. It does not re-run the embedder. The full run, for a session
  that holds the lab lease, is:
  `python -c "import core.stale_patch_cue as s; print(s.status(n=13223, verify_repeat=True)['repeat_record'])"`
  (checks the last 200 repeat rows; loads the CPU embedder).

## Files
- `docs/lab/J-6558_data/J-6558_share.py`, `per_day_share.json`, `J-6558_verify_v3.py`.
- One fault of mine in the run: the first extract issued one query per row and the planner scanned the origin index each
  time; it ran 5 minutes of reads on the live DB (read-only) before I stopped it and replaced it with one range read on
  the timestamp index (seconds).
