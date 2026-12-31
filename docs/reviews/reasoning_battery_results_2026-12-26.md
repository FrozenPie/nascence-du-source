# Reasoning battery, arms 1 to 3: results (J-5740, 2026-12-26)

Frozen bank, rules and scorer: `docs/lab/reasoning_battery/` (unchanged). Rows: `rows.jsonl` there (900). Model: qwen3.5:9b
on the hot lane, temperature 0.7, max 4096 tokens, thinking off (`run_settings.json`). Du was down. Arm 3 recalled from a
copy of his store taken 2026-12-25 22:46.

## Result

Items correct (of 20, at least 3 of 5 samples) and samples correct (of 100):

| category | arm1 bare | arm2 memoryless loop | arm3 loop + recall | arm3 vs arm2 (scorer) |
|---|---|---|---|---|
| belief_revision | 13 (63) | 16 (75) | 12 (63) | null (0 up, 4 down, p = 0.125) |
| multi_step | 20 (97) | 20 (100) | 20 (99) | uninformative (ceiling) |
| source_evaluation | 20 (100) | 20 (100) | 20 (97) | uninformative (ceiling) |

Arm 2 against arm 1 (descriptive only): belief_revision 4 up, 1 down, p = 0.375. No reply in any arm was unparsed.

**No claim is allowed that arm 3 beats or is worse than arm 2 in any category.** The direction on belief_revision is against
recall (arm 3 lost four items and gained none), but that is under the bar; the rules need 7 one-way items.

## Is the bank hard enough for the bare model?

No, in two of three categories. The bare model gets all 20 items in multi_step and in source_evaluation, so those 40 items
cannot show a gain from any loop or store. Only belief_revision has headroom, and with arm 2 at 16 of 20 there are at most
4 items arm 3 could gain: **this bank could not have shown arm 3 beating arm 2**, only being worse. A second bank version
needs harder items in all three, checked on arm 1 alone before arms 2 and 3 are run.

## Failed calls

A reply that hit the token cap is a failed call and was re-run, never scored. The harness moves the seed on each retry.
Rows that needed a retry: arm1 7, arm2 11, arm3 22 (of 300 each). So replies with recalled notes ran to the cap more often.
Re-running favours replies that finish under the cap; the effect on the scores was not measured.

Two samples (arm2 belief_revision_12 sample 3, arm3 belief_revision_20 sample 4) capped on all of the harness's three seeds,
on repeated starts. They were run again with the same prompts and settings and the next seeds in the same sequence
(`extra_attempts.jsonl`): each capped once more, then finished. That is a re-run as the rules say, not a scored failure.
It goes past the harness's three tries, so for the record: scoring both as wrong gives the same numbers in every cell.

## Limits

- Arm 3 is Du's store and recall inside a two-call loop, not his cycle (`LOOP.md`). This says nothing wider about him.
- Recall ran once per item; all five samples saw the same notes. The invented words are not in the store, so the notes are
  unrelated material, and arm 3's prompt is also much longer than arm 2's. The run cannot separate content from length.
- Items are template-built; 20 items are not 20 independent kinds of problem. No human reference rates.
- The teaching ablation (plan section 1B) is not covered.

`notes.json` and `snapshot_copy.db` (1.8 GB) hold Du's memory text; they stay in `data/_lab/J-5740/run`, out of git. A check
for any 8-word run from the notes in the committed rows found none.
