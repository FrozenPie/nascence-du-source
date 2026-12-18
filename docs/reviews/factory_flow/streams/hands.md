# Stream trace: hands (2026-12-01)

Ten streams in `hands.jsonl`. Counts are from `data/hands_trace.jsonl` (73,828 rows) and `data/intentions_log.jsonl`; read-only.

## Short answers

- **Intent whole?** Mostly: dispatch hands get thought + intention uncut (`core/dispatch.py:51,95,125,194`). Exceptions: the `act.kind=world` path passes only "I will <object>" (`dispatch.py:304,342`); `_route_act` observe passes only the act object (`inner_monologue_node.py:6824`); `_author` gets the first non-empty of object / intention / thought (`:6835`).
- **Answer back as an earned percept with source?** It returns as `(you notice) <answer>` in the next idle thought (`core/wandering.py:111-116,466`; `inner_monologue_node.py:3979`). Which hand, which thought and when are dropped at `wandering.py:114`.
- **Deed stored with a link to its thought?** No. The thought is stored with no deed link (`inner_monologue_node.py:6244-6258`); the answer is stored in no memory.

## Worst losses first

1. **The world's answer is never remembered (verified).** `perceive` writes the in-memory trail and a log row. The trail holds 6 items, shows 4, is not saved across a restart, and is cleared whenever Travis speaks (`wandering.py:38,80,458`). After that, what he saw exists only in `wandering_log` (140 chars) and `hands_trace` (160 chars). His memory of a deed is at best one aggregate row, "Looked at the X, N times, most recent D", overwritten on each recurrence (`core/activity_memory.py:133-160`), and hands fired through dispatch do not even write that at the call site (`inner_monologue_node.py:4652-4661`).

2. **A willed deed the hand declines gives silence (verified).** 6,660 `hand-declined` decisions against 4,880 `FIRE`. Nothing is staged and no percept is returned (`dispatch.py:353-373`). He cannot learn by consequence from a deed that produced none.

3. **One world hand per thought; the second deed is staged with no audit (verified lead).** 376 `STAGE-busy`, 572 `STAGE-place`. Table order, not his sentence order, picks the winner (`core/actions.py:105-109`). The staged deed is shown back after 20 minutes, twice at most, 2 per prompt (`core/intentions.py:33-36,139-161`). Nothing executes it. Of 760 staged: 323 done, 387 lapsed, 49 dropped. A lapse is logged and never told to him; the open list is capped at 12 with no log event for what falls off (`intentions.py:77`).

4. **The cat hand runs twice on one thought (verified in the log).** `dispatch._cat` calls `cat.react`, then `_think` calls it again with no guard (`inner_monologue_node.py:4707-4719`). `data/nascence.log` 2026-11-02 05:20:05: `DISPATCH cat` (belly) then `CAT` ("had enough of your hands"). Each call counts against her 4-per-hour handling budget; a feed probably spends two tins (inferred). Feeding, stroking and play write no memory; only naming does (`core/cat.py:3335-3349`).

5. **P-0009 hands him the cat's live location (verified lead).** When Travis's text has a cat word, `cat.status()` location is injected: "she is by the <location>" (`core/orchestrator.py:700-716`), headed THE TRUTH OF YOUR OWN LIFE and grouped under "your own senses, live this cycle" (`nodes/executive_node.py:153-159`). No look, no check that he is where she is, no source. The raw location key is pasted into prose. The same block fires a keyword look from Travis's words and labels it "you just looked" (`orchestrator.py:653-676`).

6. **One look, two percepts (verified).** 623 rows have both `observe` (from `_route_act`) and `look` (from dispatch) for the same thought. Two scenes take 2 of 6 trail slots.

7. **Cuts that reach him.** Activity target `(obj)[:40]` becomes a recallable memory row (`inner_monologue_node.py:6831`). Keepsake name `[:60]` and the mantel list cut to a count (`core/keepsakes.py:186,352`).

8. **Move defaults to the garden** when the world cannot place his object (`inner_monologue_node.py:6792`).

9. **Letter / travis / author have no hand.** 139 `DROP-no-hand`: not fired, not staged (`actions.py:480-485`, `dispatch.py:326`).

10. **Smaller.** Keepsakes run outside dispatch and store no thought with the kept thing (`keepsakes.py:194`). The parcel note is not stored as Travis's message (`core/care_package.py:332-337`). Wrist device speech (live) enters the same `(you notice)` channel as his senses.

## Changes proposed (detail in the jsonl)

Small, no founder call: skip the second `cat.react`; one look per thought; order world deeds by his sentence; stop the 40- and 60-char cuts; add hand, cycle and time to the trail item; log the intentions 12-cap.

Founder questions: keep the world's answer as a labelled memory linked to the thought; tell him at once when a second deed is held; what P-0009 may say of the cat's whereabouts; drop the garden default; tag device speech; keep the parcel note.

## Not checked

Bodies of `garden.act_from_thought`, `sensorium.act/look/move`, `study_life.act`, the letter latches, `wrist_notices`. Streams 4 and 5 are inferred from bindings.
