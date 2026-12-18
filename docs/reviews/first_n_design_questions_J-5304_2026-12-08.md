# First-N list limits and embedding cuts: design questions (J-5304, 2026-12-08)

Follows D-1103. Docs only; no code changed. Read from code and `data/flow_switches.json` while Du was live; not traced
end to end. Row numbers are those of `no_cut_followup_J-4962_2026-11-29.md` section 4; line numbers are current.
J-5153 (tier C reading) had not finished, so its sites are not included.

## For the founder (changes what Du's own parts read)

| Row | Site | Shown now | Decision |
|---|---|---|---|
| 6 | core/journal.py `_pick_deeds` | 12 deeds spread over the day | D-1282 |
| 24 | nodes/inner_monologue_node.py:5374 | 4 of 6 chapter members | D-1283 |
| 27 | nodes/subconscious_node.py:1581 | 2 newest tension texts | D-1284 |
| 29 | nodes/subconscious_node.py:3061 | 6 most recent world rows | D-1285 |
| 31 | nodes/subconscious_node.py:3534 | first 6 of the cluster | D-1286 |
| 32 | nodes/subconscious_node.py:3898 | first 6 of the cluster | D-1287 |

Token figures in those decisions assume about 4 characters per token. The lane of each prompt was not traced, so fit
against the window must be checked before any change.

## Ruled by Claude, no change now (D-1288)

| Row | Site | Why |
|---|---|---|
| 1 | commitment_ledger `_judge_defeater` deeds | whole, switch `whole_text` is on |
| 3 | curiosity_worth `grade` recent questions | whole, same switch |
| 8 | left_lane self-revision evidence | whole, same switch |
| 10 | left_lane claim test | whole, same switch (count and characters) |
| 12 | closure line-settled grounds | whole, same switch |
| 2 | curator.py:74 commitments[:6] | its only caller, `shadow_voice`, has no caller |
| 4 | follow_line.py:1011 consequences[:3] | caps the model's reply, not its input |
| 11 | left_lane.py:1571 facts[:3] | the parser (line 272) already holds 3 |
| 26 | subconscious T2 world material [:6] | path off while `T2_ONE_PASSAGE_ON` |
| 14 | reentry_p2.py:575 dissonances[:3] | shadow settle; ask again before promotion |
| 30 | subconscious_node.py:2602 evidence[:14] | fallback input to an embedder (identity_cost), not a prompt |

## Embedding sites

The embedder (paraphrase-multilingual-MiniLM-L12-v2) has `max_seq_length` 128 word pieces and drops the rest itself.

| Site | Slice | Used for |
|---|---|---|
| nodes/dream_node.py:524 | first 400 chars | memory usage note |
| nodes/dream_node.py:1105 | first 400 chars | similarity of two scenes |
| core/follow_line.py:1211 | first 1,500 chars | memory usage note |
| nodes/inner_monologue_node.py:6294 | first 600 chars | alignment with the conversation |
| core/dream_met.py:269 | last 260 chars | measure of how a dream ends |
