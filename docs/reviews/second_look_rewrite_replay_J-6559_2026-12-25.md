# Second look: rewritten prompt replayed offline on 120 stored looks (J-6559)

2026-12-25. Du down, lab lease held, lab_env isolation, a copy of `data/second_look.jsonl`. No live store written,
no switch changed, `core/second_look.py` not edited. Labels by Claude, not by Travis.
Decision behind it: D-1656 (a). Earlier reads: F-7608 (J-5677), F-7800 (J-6422).
Plan: `docs/staged/second_voice_paths.md` section B.

## Result in one line
The rewrite **misses its pass bar**: 21 of 60 replies (35%) say one thing in first person, against a bar of 60%.
It fixes what it was written to fix (digits, list talk, reader talk all gone), but the seat now copies a sentence
of what it was given instead of noticing something. The live prompt stays as it is.

## What was run
- Script: `scripts/_lab_J-6559_second_look_rewrite.py` (sample, run, sheet, score). Rows: `docs/lab/J-6559/`.
- 120 produced looks drawn from the 770 stored (seed 6559), 30 a place: study 15 night / 15 day, garden 15 / 15,
  shore 14 / 16, wood 3 / 27 (the store holds only 14 shore and 3 wood night looks).
- Same seat as the live call: deepseek-r1:7b on Ramses :11444, window 4096, reply cap 1400, timeout 90 s,
  temperature 0.2, JSON format, one call at a time. No server was started or stopped.
- Model time: 949 s for the 120 replay calls plus about 160 s for 24 pilot calls. Limit was 60 minutes.

## The rewrite
User message: the stored percept lines as plain first-person sentences, no header, no bullets, no field names.
Every stored line is carried whole. The four number fields become a word band: clock ("the small hours of the
night" ... "late evening"), tide ("low" ... "high"), moon ("almost dark" ... "full"), wet ("almost dry" ... "wet
through"). Example:

> I am in the study, at the door. It is night, and it is dark here. The sky is clear. The air is mild. The fire is
> out. The clock shows late evening. I hear morepork (an owl) call and wall scratch. I smell wet earth.

System text (draft 4, the one replayed):

```
I am standing in one place, and I look again at what is around me. What I am given is what I see, hear, smell and
feel on my skin right now, in plain words; it is all I know of this moment. Out of all of it, one thing holds my
attention. I say that one thing in one short sentence that begins with I, the way I would say it to myself. I leave
the other things unsaid. Then I say one thing about that same thing that I cannot make out from where I stand: where
it comes from, or what is making it, or how long it has been going on. I speak only about what is around me, in words
and never in figures. I add nothing that I was not given. No metaphor, nothing about who I am, no question, no plan
for what to do. If nothing holds my attention, I answer with empty strings.
I answer only with JSON: {"noticed": "I ...", "cannot_tell": "I cannot tell ..."}
```

Four drafts were tried on the same 6 pilot looks (not in the 120) before the replay; the differences are in the
comment above `SYSTEM_NEW` in the script. Adding "a single sound, or a single smell, or a single sight, never two"
raised the empty replies from 1 of 6 to 2 and 3 of 6, so it was taken out again.

## Pass bar (fixed in the job briefing before the run) and what came back
| bar | result | |
|---|---|---|
| zero digits | 0 of 86 produced | PASS |
| zero body words | 0 of 86 | PASS |
| at least 60% one thing, first person (blind read of 60) | 21 of 60 (35%) | **FAIL** |
| under 10% talk about a list or a reader | 1 of 60 (2%); by rule 1 of 86 | PASS |
| clean replies not dominated by a line his seed carries | 9 of the 21 clean replies are "I smell wet earth"; 6 of 21 have every content word in his seed | see below |

## Blind read (90 rows: 60 of the rewrite, 30 stored replies of the live prompt on other looks of the same sample)
The sheet showed only the prose percepts and the two reply fields, shuffled; the arm key was opened after the
labels were written. Not blind in practice: the live prompt's replies say "the list" and "light band", so the arm
is visible from the text.

| | rewrite (60) | live prompt (30) |
|---|---|---|
| one thing | 21 (35%) | 4 (13%) |
| several things (two or more, or a whole sentence of sounds) | 30 (50%) | 4 |
| recites everything it was given | 9 (15%) | 15 (50%) |
| essay | 0 | 7 |
| one thing and first person | 21 (35%) | 4 (13%) |
| talks about a list or a reader | 1 (2%) | 26 (87%) |
| adds something not given | 1 (2%) | 7 (23%) |
| cannot_tell is about a thing in the world and does not contradict what was given | 35 (58%) | 3 (10%) |

"First person" was read loosely: a plain statement such as "The fire is out" counted, a line about "the list" or
"the person" did not. Read strictly (the sentence begins with I) the live prompt arm would score lower, not higher.

## Whole replay, by rule (120 calls)
- 86 produced, 34 empty (28%), no timeout, no error. Empty by place: study 1 of 30, garden 11, shore 9, wood 13.
  The empties are the looks with long sound lines; the live prompt gave 2 empty in 856.
- Median 7.6 s a call (live prompt: 22 s).
- 59 of 86 `noticed` lines are a sentence of the user message word for word; 13 of 86 return the whole message.
- 39 distinct `noticed` texts in 86 (0.45). The live prompt had 648 in 770 (0.84).
- Most common: "I smell wet earth." 11, "I smell wet earth and sea." 6, "I hear a robin song" 5, the whole shore
  sound sentence 5. The seat mostly returns the last sentence it was given (the smell line).
- 25 of the 60 read `cannot_tell` lines are empty, contradict what was given ("I cannot tell if the air is mild or
  if the clock shows late evening", 7 times in the 60) or are the three example questions returned unchanged.

## Does a reply only repeat his seed?
Each replayed look was joined to the first idle seed built after it (`seed_parts` of its offer row; 119 of 120
looks have one). For each `noticed` line, the share of its content words that already stand in that seed:
- all 85 produced replies with a seed: median share 0.44; 10 have every content word in the seed.
- the 21 blind-clean replies: 6 (29%) have every content word in the seed. 9 of the 21 are "I smell wet earth" (one of
  them without the full stop).
This is a word rule, not a reading of sense, so it is a floor for repetition. It does not need to be finer: the
clean replies are copies of one percept sentence, and percept sentences are what the seed's own world lines are
made from.

## Test pre-check (`scripts/test_precheck.py`, run before the scores were read)
`docs/lab/J-6559/scored.jsonl`, arms new (60) and old (30), minimum 30 a arm:
one_thing_first_person PASS (modal share 0.72), list_or_reader PASS (0.70), clean PASS (0.74).

## What this means
1. The form faults named in F-7800 came from the wording and the layout: with prose in and first person asked,
   digits, field names, "the list" and "you" all stop. That part of D-1656 (a) is confirmed.
2. What is left is not a second look. Given plain sentences, this seat picks one of them (most often the last)
   and hands it back, or hands back all of them, or nothing. No prompt wording tried changed that; asking harder
   for one thing produced more empties.
3. A copied percept sentence is the redundant case B6 names as a reason to drop, and it is redundant by
   construction, whatever the word count says.
4. So the pass bar is missed (35% against 60%) and the D-1656 defeater has fired. D-1656 is reopened and ruled
   by Claude: the second look as a model call on this seat is dropped; the live step is not built; the prompt in
   `core/second_look.py` is not changed. The idea (something of his own noticing reaching him) is not retired by
   this: what failed is this seat doing the noticing.

## Held for Travis
- The record switch `second_look_record` is still on. Its rows are no longer needed and it costs Ramses time on
  every Witness tick, but turning it off changes live behaviour. It is a flow switch (`core/flow_switch.py`,
  state in `data/flow_switches.json`), not a launcher line.

## Not done
- No other seat was tried (the job fixed the seat).
- No second labeller.
- The seed comparison is by word overlap only.
