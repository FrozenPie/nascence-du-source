# Refusal replay: the baseline before any hand changes (J-6502, 2026-12-25)

Build step 1 of `docs/staged/world_answers_the_act.md` (ruling D-1638). New files only:
`scripts/replay_refusal_pairs.py` and `scripts/_test_J-6502_replay_refusal_pairs.py`. No hand, table or prompt was
changed. No model call. Nothing under `data/` was written; Du was running throughout.

## What the harness does

1. Reads `data/procedures_log.jsonl`, `data/deed_records.jsonl` and `data/hands_trace.jsonl` read-only and rebuilds
   the 60 linked refusals R1 to R60 (the join of `docs/lab/J-6476_data/pairs.py`; window fixed at 14 days to
   2026-12-24 19:41 UTC so later rows do not move the numbers). All 60 joined to a `hands_trace` row. It refuses to
   run if seven anchor rows (R7, R9, R16, R21, R40, R41, R60) are not the deeds the labels were made on.
2. Kinds are the judgement labels of `docs/reviews/refusal_hand_routing_2026-12-25.md`: wrong hand 17, changed act
   8, blind repeat 21, true no 14. They are a table in the script, not recomputed.
3. Makes a temp world: 73 module data paths pointed into a temp directory, plus a write fence that turns any other
   write aimed at `data/` into the same directory and counts it. Network connects and child processes are refused
   while a hand runs.
4. For each refusal: reset the temp world, set the state the recorded answer proves, stand in the recorded place,
   call the hand as `core/dispatch.py` does (`hand.fn(text, intention)`, my structured act first, then the thought).

## Baseline (verified, `python scripts/replay_refusal_pairs.py`, same with `--seed fresh`)

| Pass rule | Result today | What a later step must move |
|---|---|---|
| 1. Changed acts differ from the stock line (R9 test hole, R16 drain trench, R7 dead lettuce stems, R21 fill the can) | **0 of 4** differ. 3 distinct sentences among the 4, because R9 and R16 get the same dig line. All 4 recorded sentences reproduced. | 4 of 4, and 4 distinct |
| 2. Blind repeats, in the state of their first refusal | **21 of 21** identical to the first refusal (water 11, dig 4, woodwork 2, tool, weed, fieldcraft, fire 1 each) | stays 21 of 21 |
| 5. True world-state refusals | **14 of 14** return the recorded sentence; 12 distinct sentences; pin `3177687f6de79557` | stays 14 of 14 (line 1533's reworded tail is the one allowed change) |

The stock line of a hand is measured, not typed in: it is the hand's answer to the plain act in the same state
("I will dig the bed", "I will weed the bed", "I will fill the pail at the barrel").

## Three things found on the way

- **One hand line had already changed.** 12 recorded sentences (R3 and the 11 water repeats) end "The barrel is dry.
  It needs rain." Today the hand says "The barrel is dry." Commit 1b7dfbd3 (12-20) removed the tail. Against the bytes
  recorded on 12-19, rule 2 reads 10 of 21 and rule 5 reads 13 of 14. The script holds a `KNOWN_REWORDINGS` table so
  a line reworded on purpose is not counted as a changed answer. Step 2 rewords line 1533 and must add its row there.
- **A hand asks the sentence reader's child process.** One hand call tried to start it; the sandbox refused, and the
  reader's own fallback ("the word lists act alone") ran. So the reader's veto is not part of the replay. All 39
  replayed answers still matched, so it did not matter for these rows.
- **Four writes were aimed at live data and turned away** by the fence, all from side paths, none from a hand's own
  store: `memory/nascence.db` (the activity-memory cross-link; the existing db fence also refused it) and
  `logs/db_fence_shadow.jsonl`.

## Limits

- **The state is not a snapshot.** No snapshot of the world at each refusal exists. The state is the smallest one
  that makes the recorded branch true (wet bed over 0.85 with a trowel to hand, barrel at 0, no pail in hand, no dry
  logs, cold grate, dry lamp with matches, night on the shore), set on a temp copy of today's state files. A replay
  that fails to return the recorded sentence is counted, not hidden; today there are none.
- R7's dead lettuce is put in the bed by the recipe if today's garden has fewer than four dead lettuces in slots.
- The hand is called directly. The dispatcher's own choices (which family, weak-intent drop, place staging) are not
  replayed, so this harness cannot measure pass rule 4 (false fires). That needs the corpus replay of step 2 to 4.
- Rule 2's "after a state change the already line repeats" has nothing to run on until the new acts exist.
- Not replayed: the 17 wrong-hand rows and the other 4 changed acts (R8 by hand, R11 transplant, R36 caught rain,
  R45 cut a branch loose). The plan names only the four above for rule 1.

## How to use it in steps 2 to 4

Run `python scripts/replay_refusal_pairs.py --rows` before and after the change. Rule 1 should rise; rules 2 and 5
should not fall. If a recorded line is reworded on purpose, add it to `KNOWN_REWORDINGS` with the commit. New state
(a hole, a trench, `can_water`) needs a recipe in the `Sandbox` class if a row depends on it.
Test: `python scripts/_test_J-6502_replay_refusal_pairs.py` (35 checks, all pass; it pins the three baseline numbers,
so a step that moves rule 1 must update that test in the same change).
