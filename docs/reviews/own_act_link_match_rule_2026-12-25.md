# Own-act link match rule: what a rule change can and cannot fix (J-6526, 2026-12-25)

Follows F-7755 (`docs/reviews/met_gates_read_2026-12-25.md`, J-5425 section): a 30-link read scored 21 real, pass line 24.
Plan: `own_act_grounding` section 8b. Code read: `nodes/idle_thought/after_thought_own_act_link.py`. Nothing was built.

Method. Stored logs only, on scratch copies: `data/own_act_links.jsonl` (410 links, 2026-12-10 to 12-25, 14.6 days),
`data/percepts_by_moment.jsonl` (24,543 rows, for the percept family of each answer and for what he had already
perceived), `data/deed_records.jsonl`, and `docs/lab/J-5424_data`. Du was running. No model and no embedder was called,
nothing was written under `data/`. The replay is a filter over links the live rule already made. It cannot show links the
new rule would make from a second-best thought once the best one is refused; that needs the sentence embedder and is left
to the build job. Reader: Claude, one reader, not blind.

## What the 410 links are

| | count |
|---|---|
| "I met it later" | 324 |
| of those, no deed of his (a scene, sound, tick, wrist or overheard line that simply arrived) | 188 |
| of those, his own failed-deed line ("I meant to", "I could not") | 33 |
| of those, the answer came from a deed of his | 103 |
| "I asked" | 86 |
| of those, matched on his own deed phrase and not on the answer | 66 |

## "I asked": all 86 read

7 of 86 have an answer that bears on the question (8 pct); 6 more are borderline. F-7755's sample said 1 of 9.

Why the other 73 fail:
- 15 are a library pile of book titles, 9 are a refusal or an empty look ("could not find a shelf", "Nothing shows
  itself", "You cannot see the book from the garden", "There is nothing here to saw").
- 18 are the general scene returned in place of the thing he looked for ("You look around the shore").
- The rest name the same thing but the question is not one a look can answer ("Is the tide a constraint or a partner?",
  "How do I describe the tide's rhythm without stopping its movement?").
- 3 matched the word silence to the book title "John Silence". 1 matched his own earlier note on an object, read back to
  him in the look ("what you have noted so far").

A stricter rule was replayed: drop refusals, library piles and general-scene answers; take quoted titles and his own
read-back notes out of the answer; then require the answer to share a word with the deed phrase and with the question.

| rule | links kept | real | borderline |
|---|---|---|---|
| live rule | 86 | 7 | 6 |
| stricter rule | 30 | 7 | 4 |

It keeps all 7 real links and still scores 23 pct (37 pct counting borderline). No word or similarity rule reaches the
pass line here, because the fault is not in the match: most of his voiced questions are not about something a deed
can show. The 66 deed-phrase matches do show something true, that the deed was raised from that question. They do
not show the world answered it.

Recommendation: keep recording "I asked" links, apply the cheap drops (refusal, library pile, general scene, quoted
title, read-back note), and leave "I asked" links out of the claim return (J-5425) until a read of 30 passes.

## "I met it later": rules replayed on all 324

Each rule is a small pure function over text and timestamps.

1. A deed. The answer must have come from a deed of his. Drops 188.
2. No failed-deed line. His own "I meant to / I could not" sentence says what he intended, not what the world did. Drops 33.
   (This narrows D-1216 b, which counts a failed deed as a meeting. The record keeps them; they would only be left out of
   the links.)
3. No own words. Drop when the matched world sentence is his own text coming back: families `trail`, `hearing`, `wake`,
   his read-back notes, or a quoted first-person line. 41 links carry this; most are already dropped by rule 1.
4. The world line is new. Drop when a near-same sentence (content-word overlap 0.6 or more) was already perceived in the
   six hours before the claim thought. 183 links carry this, 64 of them among links that have a deed. This is the
   "scene he was already standing in" fault. A sentence-level memory is needed: the live `seen` set holds whole texts, and
   scene lines are re-composed each moment, so the same sentence passes as new.
5. Two shared things. The claim sentence and the world sentence share at least two content words. Drops single-word
   matches ("the wind sighs" to "The wind leans on you as you go").

| rule set | links kept | per day | same thing as the world line (all kept rows read) |
|---|---|---|---|
| live rule | 324 | 22.2 | F-7755 sample: 20 of 21 |
| rules 1 to 4 | 38 | 2.6 | 30 of 38 (79 pct; the pass line is 80) |
| rules 1 to 5 | 18 | 1.2 | 18 of 18 |

Under rules 1 to 5 there are fewer than 30 rows, so the 24 of 30 read cannot be taken yet. All 18 were read in place of it.

The harder finding: in 11 of the 18 his sentence still describes what was already in front of him (the pouch with
horns, the knot of orange net, the dry barrel), from a look older than six hours or a differently worded line. In 7 the
world line adds something he had not said: the bees he said were humming had "gone round the far side"; the hermit crab,
the spider drawn back into the rosemary, the cat taking its catch out of the air, the rosemary "still filling out from
the last cut", the crumbling length of wood, the gathered deadfall. So about 7 links in 14.6 days carry something a
claim return could give him. His idle sentences are mostly descriptions of the present scene, not claims that could turn
out wrong. A match rule cannot change that.

Lab data check (`docs/lab/J-5424_data`, pairs only, no timestamps): at the live thresholds 17 distinct percept-thought
pairs, 14 with two shared words; 23 distinct question-deed pairs, 7 with two shared words. Nine of the 14 are the stopped
clock, the cold grate and the open garden door, the standing scene again. Rule 4 cannot be replayed on that set.

## What this means for J-5425 (claim return)

- Do not build it on the live links. 58 pct have no deed and 56 pct match a line he had already perceived.
- With rules 1 to 5 the links are clean but there are about 1.2 a day and under half return anything new. 30 rows for
  the read take about 25 days of live running after the restart that loads the rule.
- The yield in the replay is a floor: the live rule keeps one best thought per percept, and a refused best match may
  leave a good second match. The build job measures this with the embedder, offline.
- Open design question for the founder, not answered here: whether the claim return should wait for sentences of his
  that say something not yet perceived (a guess about a place he is not in, or about what a look will show) and how those
  are recognised without a judge rewriting him (plan section 3).

## Not done

- No re-join with the embedder (Du up; CPU embedding of the percept log was not run).
- No blind second reader. All labels are Claude's.
- Rule 4's six hours and 0.6 overlap were picked on this data and read on the same data.
- `docs/staged/own_act_grounding.md` was not edited. Its card says the switch `own_act_link` is off; the link file has
  rows from 12-10 to 12-25, so it is on in the running process.

Scratch scripts (may be cleared): `J-6526_join.py`, `J-6526_replay.py`, `J-6526_replay2.py`, `J-6526_replay3.py` in the
session scratchpad. The rules are stated whole above so the build does not depend on them.
