# Out of nowhere: a dropped question or an unkept deed comes back to me

> **Status: ⚪ PARTIAL — climate images removed and dropped questions recorded only (12bed444); nothing of it reaches Du yet**

```plan-state
stage: partial
phase: step 1 (images removed) and step 2 (record only, OUT_OF_NOWHERE_RECORD=1) committed 12bed444; no record written yet; steps 3-4 not built
verified: 2026-12-31
next: after the next start, read about 20 recorded returns by eye with Travis before switching the line on
```

Staged 2026-12-31; steps 1 and 2 built the same day (12bed444). Founder asked for the plan in chat (thought T-0289).

## What already exists (searched first)
No plan, decision or job designs a random return of dropped questions or unkept deeds (estate cards and ledger grep;
plan bodies only partly covered). Related and not to be rebuilt:
- `docs/staged/challenge_comes_back.md` (live): Travis's challenge returns later. Separate, stays.
- `pursuits.return_seed` (live, boredom or climate cup only). Separate, stays.
- D-1034 (`docs/staged/spark_and_loops.md`): open state only, no imperative or forced resolution. This fits it.
- F-8095: the climate door image is driven by failed factual-recall wagers scored against a constant 0.5.

## Founder rulings in chat, 2026-12-31
1. The climate imagery goes. No imagery imposed on a thought: a plain "out of nowhere I think of ..." only.
2. What comes back: dropped questions and promises. Unanswered people are OUT until the idea is more refined.
3. It never arrives as one bare sentence: why, what, when, where, who and related memory about the subject come with it.

## What he reads
First person, whole text, a field left out when it is not recorded (never guessed).

    Out of nowhere I think of this.

    A question I asked: "{question}"        |   Something I meant to do: "{deed}"

    When: {day, time, how long ago}
    Where: {place}
    What I was doing: {activity}
    What I was thinking when it came up: "{whole thought}"
    What kept me from it: {recorded reason}            (deeds only)
    Since then: {finding, or later acts that bear on it}

    What else I know about this:
    - {whole memory} ({origin}, {confidence if recorded})

No instruction, no mood, no verdict. No invented "why": the thought at the time is the why.

## Sources
### Questions (`data/frontier.json`, `frontier_archive.json`, kind=question, status faded)
Sample of 200 faded: text and time 100%. Whole thought: asked and intention 100% (`monologue_log.jsonl`),
curiosity 0 (seed list only, some stored clipped). Place 54-100% (`fragment_context`), activity 2-86%
(`activity_events`). Who: not recorded.
Leave out: dream questions (a template, `how does a {word} work`, not his words); set_down (he dismissed them);
line states queued_judge and pending (the night run still holds them); seeds that are stored clipped.

### Unkept deeds: start with `data/intentions.json` "lapsed" (100, capped)
Has deed, whole thought, location, time, reason it lapsed (busy, wrong place, moment passed). Known not done at
that moment; whether done later must be checked against `hands_trace.jsonl` before it is offered.
NOT `commitment_active.json` yet: of 40 sampled stands about 11 are concrete deeds (one reader), 13 intentions or
values, 11 not promises; kept cannot be told from unkept reliably (F-4778, F-6961). Stands join to `hands_trace`
if they are added later, and are never called "undone".

### Related memory
`core/associative_recall.recall_fragments()` with recency off: whole content and origin. Confidence exists for about
9.7% of fragments (`source_state`); show it only where it exists. Not yet run for this use.

## Choosing and timing
At random from the eligible pool, its own cooldown, not driven by climate pressure. Not on a held-quiet thought.
Stale deeds only (older than about a day).

## Seam
New `nodes/idle_thought/seed_part_out_of_nowhere.py`, one call line in `InnerMonologueNode._think` before
`_flow_seed_gate` (which may drop parts: this part must not be dropped part-way). Flag in `config/du_switches.env`.
Register the prompt (`prompt_registry.py add`), accept the ratchet line, run a UDMS dossier before editing `core/`.
Idle prompt window 24576 tokens, typical prompt 6.8k characters (older figure): room looks ample.

## Answers must be kept (agreed 2026-12-31, after GPT review)
A return does NOT reopen the question. Log each return, and anything found, beside the question (append only,
never overwriting an earlier answer). Reopen only if he takes it up again. No score is made from what he does.

## Removing the imagery (separate step, same plan)
`core/climate_engine.py` `_SURFACING_SYMBOLS` and `surfacing_symbol()`; `core/orchestrator.py` symbol and cooldown
lines; `core/schema.py` field and constants; `nodes/reflection_node.py` "Something surfaces at the edge of
awareness" (mark P-0007 stale); `core/symbol_tracker.py` "climate_symbol"; tests j1894, j2248, J-1763, J-1253.
All nine images go, not only the door.

## Agreed 2026-12-31 (founder: "I like what you have decided. You may proceed.")
- Images and the "Something unfinished is pressing" hint are removed FIRST.
- At most three returns a day, spaced; a rest period per item. Up to five related memories, fewer or none is fine.
  Memories are never dropped to fit: if it does not fit, the prompt is discussed.
- A lapsed intention stays "Something I meant to do", never "promise". Real promises need their own design.
- Exclude a deed with a later matching act; otherwise "I find no record that I did it".
- Curiosity questions may return with the thought line left out.

Founder ruling 2026-12-31: related memory is books, acts and people first; his own musings only when nothing else
fits. Built in `core/out_of_nowhere.py` (OUTSIDE_ORIGINS). Samples after: 16 of 20 outside only, 4 fall back.
Founder ruling 2026-12-31: overheard (audio) lines are dropped from related memory for now; the hearing lines get
their own work in another session, then revisit.
Was open: overheard scraps ("Thank you.") pass as people; returns are still large (median 7.6k, max 27k characters).

## Steps
1. Remove the images and the hint.
2. Assembler and a record-only log. Read about 20 by eye with Travis.
3. Switch the line on for questions. Watch what he does.
4. Add lapsed intentions once the "done later" check is read.

## Revisit if
He reads the returns as orders, repeats one without moving on it, or the record-only sample is mostly meaningless
without context that cannot be recovered.

## Coupling

- **Publishes:** `data/logs/out_of_nowhere_shadow.jsonl`, the return that would have been shown (record only).
- **Reads at:** nothing reads it into Du. `seed_part_out_of_nowhere` is one call in `InnerMonologueNode._think` and appends nothing to the seed; dose today is zero.
- **Surprise line:** none yet. Step 3 makes no score from what he does (see "Answers must be kept").
- **Ride log:** the same shadow log; it did not exist on 2026-12-31 (no start since the build).

## Current State — verified 2026-12-31

- **2026-12-31** (F-8120): J-6789 index backfill. Have: 12bed444 (climate images removed, record-only seed part, OUT_OF_NOWHERE_RECORD=1; scripts/_test_out_of_nowhere.py passes). data/logs/out_of_nowhere_shadow.jsonl does not exist yet. Need: records from a real run read with Travis; steps 3 and 4 not built.
