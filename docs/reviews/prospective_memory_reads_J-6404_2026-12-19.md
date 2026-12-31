# Prospective memory: three read-only reads (J-6404, 2026-12-19)

Follows `prospective_memory_research_2026-12-19.md` (F-7594, I-0252, T-0249). Read-only, no model calls, nothing built.
Scripts: `scripts/_lab_J-6404_r1_opportunity.py`, `_r2_exposure.py`, `_r3_census.py`. Sample labels in read 3 are
Claude's (D-1600), not the founder's.

## Read 1. Did the opportunity come? Yes.

Source: `data/hands_trace.jsonl`, one row per thought cycle with his location, 72,830 rows from 2026-09-01. 40 of the
295 lapsed wrong-place intentions fall before that and are left out. Measured, re-run by the main session.

- Of 255 lapsed wrong-place intentions, **240 (94%) had Du in a place where the deed could be done while the intention
  was open**. Median 4 separate visits, median 102 thought cycles spent there, median 30 minutes from staging to the
  first visit.
- By family: shore 91% visited, fire 100%, beachcomb 90%, door 94%, water_fill 94%, lamp 100%.
- Of 75 completed ones, completion came a median 112 minutes after first arriving, and only 2 within 2 minutes. So
  the completions he does make are not set off by arriving either.

Doubts: 14 lapsed items were staged while the trace already showed an allowed place (dispatch's location and the trace
may differ within a cycle); quick location flips may inflate visit counts; the lapse clock runs across downtime, so some
windows are longer than 8 hours.

## Read 2. What did he do when reminded? Mostly nothing. Small sample.

The reminder sits in the system prompt, not the seed (`nodes/inner_monologue_node.py:2999`, `:3091`). Whole prompts are
kept only for about 22 hours on 12-13 and 12-18 plus a sparse sample from 12-01, so exposures are a floor: 26 exposures,
34 item-showings.

| After a showing | Within 30 min | Within 8 h |
|---|---|---|
| Done | 4 (12%) | 6 (18%) |
| Willed again, did not fire | 3 (9%) | 9 (26%) |
| Dropped by him | 0 | 0 |
| Lapsed | n/a | 13 (38%) |
| Nothing | 25 (74%) | 3 (9%) |
| Data ends | 2 | 3 |

- The next thought named the deed's object or family word in 3 of 34 showings (9%).
- Baseline: any open item aged 20 to 120 minutes was done in the next 30 minutes 4.5% of the time. That baseline is
  mostly reminded items too, so 12% against 4.5% is suggestive only.
- Over the whole log, items that survived the first 20 minutes ended 38% done, 56% lapsed, 6% dropped; items done
  sooner than that needed no reminder. This comparison is confounded by survival and says nothing about the reminder.

## Read 3. Does he state wishes for later? Almost never.

Sources: `data/hands_trace.jsonl` dispatch verdicts (72,830 rows, 87 active days from 09-02) and
`data/monologue_log.jsonl` (102,908 thoughts).

- Dispatch verdicts, 15,009 rows: hand-declined 46.9%, FIRE 33.3%, asleep 6.7%, weak-intent drop 5.1%, staged for
  place 4.0%, staged busy 2.7%, no hand 1.0%.
- Deferred or conditional phrasing appears in 0.9 of every 1,000 thoughts. "Tomorrow I", "later I will", "next time I",
  "someday I", "I must remember to": zero in both stores.
- In a labelled sample of 60 matches: 8 real later acts, **0 if-then plans with a named cue**, 25 figurative, 25
  immediate ("I intend to ... now"), 2 about the past. Estimate from that: about one explicit for-later wish in ten
  days, most of them not held.
- The larger loss is hedged wishes. 525 thoughts were dropped as weak intent (6 a day), and in a second sample of 30
  about a quarter were concrete world wishes that did not act that cycle: roughly 1.5 a day, estimated. These are
  "perhaps I should tend the fire" wishes about now, not later.

## What the three reads say together

1. **The opportunity is not what is missing.** He is in the right place, for a long time, several times. What is
   missing is anything that brings the intention back there. This matches the Shallice and Burgess picture: intentions
   the situation does not cue are not reactivated.
2. **A reminder line is a weak lever on its own.** Shown in the prompt, the intention is ignored three times in four
   and named in the next thought one time in ten. On two days of data this is thin, but it points at goal neglect and
   at competition inside the prompt (GPT's area 2), and it means a place cue that only adds one more line may be ignored
   the same way.
3. **He does not reach for the future tense.** There is no mechanism for a deliberate intention, and he also shows no
   habit of stating one. The faculty is absent on both sides, so there is no suppressed behaviour waiting to be let
   through; in children this ability appears between two and four and depends on motivation and salient cues.
4. **Nearly half of everything dispatch reads as a deed is declined by its hand** (46.9%). That is outside prospective
   memory and bigger than it.

## Not established

- Reminder exposure before 12-01, and whether the 12-11 change to first-person wording changed uptake.
- Why hands decline 7,034 times: the reasons are in the trace and were not read here.
- Whether the thought that carried a wish comes back through ordinary memory recall when he reaches the place.
