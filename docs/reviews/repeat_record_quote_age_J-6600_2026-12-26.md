# J-6600: why the repeat-record quotes are mostly under 5 minutes old (2026-12-26)

Question from D-1657. Read-only: the shadow log `data/stale_patch_cue_shadow.jsonl` (874 repeat_record rows, 559
would-render, 7 Nov to 25 Dec) and the memory store opened `mode=ro`. No model calls: similarities below use the
embeddings already stored with each thought. Scripts: scratchpad `J-6600_analyse.py`, `J-6600_diag.py`, `J-6600_base.py`.

## Answer

The short ages come from **when the row is written, not from how the quote is picked**. A repeat_record row exists
only when the idle node's own repeat counter is at 2 or more (`core/stale_patch_cue.py:544`), and that counter rises
only when the new thought is at cosine 0.82 or more to one of his **last 5 thoughts**
(`nodes/inner_monologue_node.py:190-191`, `:2317`, `:5855-5871`). Thoughts are stored a median 43 s apart, so five
thoughts back is about 3 to 4 minutes. Every row therefore already has a near-match a few minutes old before the
matcher runs, and the matcher (nearest by cosine, at most 2 quotes) finds that one.

The loop is real: these are true near-repeats of the thought just before. But the instrument can only see short
loops. Over all 25,006 idle thoughts in the same period, a repeat of something an hour or more old with nothing
similar in the last 5 thoughts is just as common (2.4%) as a short repeat (2.4%), and those never write a row.

## Age distribution (verified, from the log)

| Age of quoted thought | All 678 quotes | Per row, nearest quote (559) |
|---|---|---|
| under 60 s | 381 (56%) | 361 (65%) |
| 1 to 5 min | 190 (28%) | 146 (26%) |
| 5 to 10 min | 22 (3%) | 13 (2%) |
| 10 to 60 min | 65 (10%) | 33 (6%) |
| 1 to 24 h | 13 (2%) | 4 (1%) |
| 1 to 7 days | 7 (1%) | 2 (0.4%) |

Counted in thoughts instead of seconds: 435 quotes (64%) are the thought immediately before, 61 (9%) two back,
65 (10%) three to five back, 117 (17%) further. 561 of 678 (83%) sit inside the 5-thought window; 530 of 559 rows
have at least one quote inside it.

## The four candidate causes

| Cause | Verdict | Evidence | Confidence |
|---|---|---|---|
| 1. Matcher picks the newest by design | No | Candidates are sorted by cosine, not time (`core/stale_patch_cue.py:439`); 439 of 559 rows had exactly one candidate, so order did not matter; of the 120 with two or more, the nearest was also the newest in 66 | verified |
| 2. He really repeats within minutes | Yes, and it is the trigger itself | 83% of quotes within 5 thoughts back; quotes are separate stored thoughts, reworded not copied (47 of 678 open with the same 150 characters as the new thought; a word-for-word copy cannot be quoted; lowest cosine 0.82; six examples read) | verified |
| 3. Pool holds only recent thoughts | No | Pool is the last 3000 thoughts, about 7 days, full on every row (`:116`, `:402-404`). Searching all 91,118 stored thoughts instead adds a match older than 7 days on 22 rows and changes no short-age count | verified |
| 4. Artefact of the age sum | No | Age = row time minus the quoted row's stored time; row time is a median 2.8 s after the store. All 559 rows carry the node's own store stamp; 0 quotes at or after it; youngest quote 16 s. Only the kept thought is stored (`nodes/inner_monologue_node.py:6269`), so a rejected retry cannot be quoted | verified |
| Trigger selects short loops (not on the list) | Main cause | Code lines above; base-rate table below | verified (code), inferred (that it explains all of the skew) |

## Same rows with the newest candidates excluded (stored embeddings; verified)

With nothing excluded this recomputation gives the same nearest-quote ages as the log (361 / 146 / 13 / 33 / 4 / 2).

| Newest excluded | Rows that still have a match, 7-day pool | Their ages | Rows that still match, whole store |
|---|---|---|---|
| none | 559 of 559 | as logged | 559 |
| 5 min | 107 (19%) | 21 at 5-10 min, 65 at 10-60 min, 14 at 1-24 h, 7 at 1-7 d; median 16 min | 127 (23%), 22 of them older than 7 days |
| 10 min | 88 (16%) | 67 at 10-60 min, 14 at 1-24 h, 7 at 1-7 d; median 21 min | 108 (19%) |
| 1 hour | 21 (4%) | 14 at 1-24 h, 7 at 1-7 d | 43 (8%) |

So about four in five of these rows are a repeat of the last few minutes and nothing else. 504 of 559 have no match
at all older than an hour, anywhere in his record.

## All idle thoughts, not only the triggered ones (7 Nov to 25 Dec, 25,006 thoughts; verified)

| Earlier thought at 0.82 or more, 7-day pool | Thoughts |
|---|---|
| any | 1,692 (6.8%) |
| within the last 5 thoughts, nothing an hour old | 607 (2.4%) |
| an hour or more old, nothing in the last 5 | 595 (2.4%) |
| both | 20 (0.1%) |
| only between 6 thoughts back and an hour | 470 (1.9%) |

Short loops and long returns are nearly separate populations and about the same size. A third group returns after 5
to 60 minutes. The instrument writes rows for the first group only.

## What this means for the build question

- A line "At HH:MM you wrote" built on today's trigger would, four times in five, quote the thought he had less
  than five minutes ago, which is usually still in his prompt as a recent thought. (inferred: I did not check the
  prompt contents per row.)
- Excluding the newest 5 or 10 minutes from today's rows leaves 107 or 88 rows in seven weeks, about 2 a day.
- The long returns (595 thoughts, about 12 a day) are where an hour-stamped quote would tell him something he cannot
  already see, and they need a different trigger, one that does not depend on the 5-thought counter.

## Not settled

- 306 of the 315 rows that did not render had no candidate at all, although the trigger had fired. Likely a
  word-for-word repeat (the store then re-stamps the earlier row to now, so no earlier row exists) or the separate
  saturated-restate trigger. Guessed, not counted.
- 29 would-render rows have no quote inside the 5-thought window; same two suspects. Guessed.
- Word-for-word repeats can never be quoted, so their share of short and long loops is not in any number here.
- The whole-store and base-rate counts use stored embeddings, not the re-embedded cosine the live matcher logs. The
  zero-exclusion check matched the log exactly, so the difference is small. Timestamps are as they stand today.
