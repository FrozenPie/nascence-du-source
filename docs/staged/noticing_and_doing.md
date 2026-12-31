# Noticing, doing, and what happens around me

Status: STAGED 2026-12-19. Built: part 1 (switch `doing_line`) and "looking goes through" (core/hands.py `_LOOKS`,
core/deed_vote.py). Parts 2 and 3 are design only. Related idea: I-0250 (notice the out of the ordinary).

```plan-state
stage: built
verified: 2026-12-26
evidence_read: 2026-12-26
next: D-1694 ruled: part 2 held until the set-out words pass the bar. Fix built and merged (J-6689; offline words 94%, about-walk 87% against a 90% bar); J-6717 re-reads on captured prompts after 72 live hours.
```


## The founder's words (12-19)
"'I watch the cat demand food outside while the letter waits.' This is something I think should trigger something.
If I thought something like this it would go through a process. Do I get the cat some food, do I get the letter, I
wonder who the letter is from?, do I do nothing because I am lazy, etc, etc. Looks should go through, thinking about
looking can cause an automatic reaction when looking. And I think a large part of all of this should not stop his
other loops. If he is performing an action, he still should be able to think, the thoughts should know what he is
doing e.g. 'going to the beach to beachcomb', he should have events that happen around him should be known e.g. 'The
tui flew across, I don't see them very often, it landed on the fallen tree and then took off.' this should not be
his next thought, but his thought stream should know about it."

## What exists (checked by reading code, not a live run)
| Want | Exists | Missing |
|---|---|---|
| Noticing opens a choice | the "you can ..." list of hands (core/affordances.py); willed but undone deeds staged and shown again (core/intentions.py) | nothing turns something described into choices |
| Think while busy | journeys are timed legs, thinking runs on (core/locomotion.py); `in_transit()` | no standing "I am going to X to Y" line; a journey stores no purpose; other deeds are instant |
| Events in the background | "(you notice) ..." trail (core/wandering.py) fed by weather, fire, arrivals; sound, smell, cat lines | trail holds 6 and shows about 4, shared with memories; no bird sequences; no "I don't see them often" |

## Order
1. **What I am doing, and why.** Store a purpose on the journey (his own words that started it). While in transit,
   one standing first-person line in the thought's context. Own switch. Small.
2. **Events that pass.** Short bird happenings of a few beats through the existing `perceive` path, with how often I
   see that bird taken from the sighting record. Background only, never the subject. Room for them in the trail so
   they are not pushed out. Own switch.
3. **Noticing opens a choice.** New. When a sentence describes something that has an open want in it (a hungry cat, a
   waiting letter), the things in it are held as open matters he can see: feed her, fetch it, wonder about it, leave
   it. Nothing is done for him and nothing is picked for him; leaving it is a real choice. Shadow log first: which
   sentences would open what, hand-read before it reaches him.

## Rules for all three
- None of it stops or delays the other loops.
- Events and noticings are things he knows, not instructions; the world answers and never leads.
- Text reaching the model is whole.

## Open
- How long does a deed like beachcombing take? Today only walking takes time.
- Does an open matter fade, and after how long?

## Current State — verified 2026-12-26

- **2026-12-26** (F-8000): J-6642 found the cause (F-7999: the walk started before this thought's words were noted); J-6689 fix built on jobrun/J-6639 (1c55e1d7), live after merge and restart. Replay: words on 94% of walks, about the walk about 87% by the author's read; part 2 still waits on the re-read (J-6717).
- **2026-12-26** (F-7877): Case handed over from wood_upgrade (D-1674, J-6679): he meets an obstacle on every garden-wood crossing and never acts on it. The fallen macrocarpa has lain across the path since 2026-09-28, the consequence line (live since 11-21) reaches him (11 of 14 crossings), and there are 0 chop rows ever. No world hint at the trunk is to be added without the wider noticing-and-doing work.

- **2026-12-19**: Part 1 built and switched on (doing_line): nodes/idle_thought/seed_part_doing.py, journey keeps his own words. Takes effect at next start. Parts 2 and 3 not built.
