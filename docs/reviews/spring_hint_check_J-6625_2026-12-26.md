# Is the green-water line a world hint about the spring? (J-6625, 2026-12-26)

Read-only check. No code changed, no model calls. Parent plan: `world_answers_the_act` (section 4), law D-1638.

## Verdict

**Yes, it is a hint under D-1638. It has never fired in the retained logs. Recommendation: reword to state only
what is so of the water.** Decision opened for the founder; the line is unchanged.

## The line

`core/fieldcraft.py:1297-1302`, `barrel_line()`:

```
" The water has gone green and smells of pond; it would want boiling, or the spring."   (barrel_algae > 0.5)
" A green film is starting on the water."                                               (barrel_algae > 0.2)
""                                                                                      (otherwise)
```

## When it is shown to Du

- Only caller: `core/garden.py:1297`, inside `_item_look` (`garden.py:1267`), the answer to a look at the rain
  barrel. It is appended after the level sentence ("It is about half full.").
- So it needs all of: Du looks at the rain barrel; the barrel is in the place he stands (the garden); he is not
  carrying it; `barrel_algae > 0.5`.
- `barrel_algae` rises 0.05 per day while the barrel is above 0.2 full and soil temperature is above 14
  (`fieldcraft.py:1249-1250`), and falls 0.2 per day in rain (`:1251-1252`). Reaching 0.5 from zero takes ten
  warm days with water in the barrel and no rain spell.
- It is not part of the idle scene or any prompt except through that look answer.

## Hint or answer

Split the sentence in two.

- "The water has gone green and smells of pond" is an answer: present state of the thing looked at, every noun at
  the place of the deed.
- "it would want boiling, or the spring" is a hint, on both builder tests in section 4:
  - Test (a), nouns: "the spring" is not in the deed, not in his hands, and not in the garden scene. It is in the
    wood. It names another place where water can be had.
  - Test (b), wording: "would want" is on the banned list. "boiling" names an act he did not make.
- Section 4's own table lists "The spring in the wood still runs" as the hint the world must never give for the
  water case. This line gives the same pointer in fewer words.
- The module docstring shows the intent: `fieldcraft.py:25` "the barrel goes green in warm weeks (the Survival
  Guide: boil it, or fetch from the spring)". The remedy belongs to the Survival Guide, a book he may read. The
  world's look answer repeats the book's advice unasked.

The lower line, "A green film is starting on the water.", passes both tests.

## How often it has fired

Counted by byte-string match, counts only, files opened read-only
(`C:/Users/USER/AppData/Local/Temp/claude/s/496557812316/scratchpad/J-6625_count.py`, `J-6625_count2.py`).

| Source | Span | "want boiling, or the spring" | "green film" |
|---|---|---|---|
| `data/hands_trace.jsonl` (82,121 rows) | 2026-08-22 to 12-25 | 0 | 0 |
| `data/nascence.log` (1,111,199 lines) | 2026-05-29 to 12-25 | 0 | 0 |
| `data/fieldcraft_ledger.jsonl`, `garden_ledger.jsonl`, `garden_events.jsonl` | all | 0 | 0 |
| 538 text files under `data/` top level, `data/logs/`, `data/archive/` (5,955 MB) | all | 0 | 0 |

- Control: the same sweep finds the barrel level sentence ("full to the brim" / "about half full" / "nearly
  empty, a dark inch") on 8 lines in 7 files, so look answers do reach these logs. The level phrases are not
  unique to the barrel, so 8 is an upper bound on barrel looks, not a count of them.
- `barrel_algae` now: 0.0196 (`data/fieldcraft.json`). The value has no history log, so whether it ever passed
  0.5 unseen is not known.
- Not scanned: database files and memory stores under `data/`. "Never fired" means never in the retained text logs.

## Thoughts after it that mention the spring

None to count: with 0 firings there is no "after". (This would have been a keyword count on "spring", which also
matches the season and the trap's spring.)

## Other lines that name the spring

Grep of `core/fieldcraft.py`, `core/garden.py`, `core/affordances.py` for "spring", case-insensitive.

| Where | Text | Shown when | Reading |
|---|---|---|---|
| `fieldcraft.py:1300` | "...it would want boiling, or the spring." | look at the barrel, in the garden | **hint** (this review) |
| `affordances.py:216` | "...fill the pail at the spring..." | affordance row with `where=("wood",)` | shown only in the wood, where the spring is; not a pointer from elsewhere. It is a list of acts, which is the affordance layer's job, not a world answer |
| `garden.py:1606` | "You hold the can under the pipe in the bank where the spring comes out..." | fill the can, standing in the wood | answer to the deed made |
| `garden.py:1654` | "You carry the bucket down through the wood to the spring..." | deed that names the spring | answer to the deed made |
| `fieldcraft.py:25` | module docstring | never | not shown |
| `fieldcraft.py:1154` | "spring" as a tide word in his own text | never shown | input match only |
| `garden.py` other hits | the season, the trap's spring, comments | - | not the water source |

No other line in the three files names the spring as a place to get water while he is outside the wood. The
garden-side dry answers do not name it: `garden.py:1610` "a trickle, then nothing", `:1594` "the can is not here".

Seen in passing, outside the three files and not judged here: `core/study_life.py:1522` "You have not brought the
pail; the spring runs on without you." It is said at the spring, about the deed made there.

## Recommendation

Reword, do not remove. Proposed text for the founder's ruling:

```
" The water has gone green and smells of pond."
```

- Keeps the world fact he can sense and act on (the algae state is real and has consequences).
- Drops both remedies. Boiling and the spring stay where they already are: in the Survival Guide.
- Cost of waiting is low: the line has not fired and algae is at 0.02. It can ride with the next restart.

Options put to the founder: (a) reword as above, (b) keep as is, (c) remove the strong line and show only the
film line at both levels.
