# Theme test v4: names for the 10 biggest sub-clusters (J-5858, 2026-12-14)

Follow-up to `theme_test_subclusters_2026-12-09.md`. Script `docs/lab/J-5858_theme_leaf_names.py`, data
`docs/lab/J-5858_data/` (not committed). Du down; no live data read. Hot lane qwen3.5:9b (llama-server, thinking off),
11 calls, whole members, naming prompt unchanged from v3. Embedder MiniLM on CPU. Readings below are Claude's.

## Names
| leaf | members | coherent (model) | name | rank of own leaf among 95 |
|---|---|---|---|---|
| C4.1 | 25 | yes | The Unsent Letter | 5 |
| C6.1 | 23 | yes | The Unsent | 3 |
| C7.1 | 22 | yes | The Letter | 4 |
| C13.1 | 20 | no | fragmented | 6 |
| C10.1 | 19 | yes | The Unsent | 4 |
| C17.2 | 19 | yes | The Porous Self | 6 |
| C7.2 | 19 | yes | Fluidity vs. Rigidity | 2 |
| C8.1 | 18 | no | Avian Life & Behavior | 3 |
| C18.2 | 17 | yes | The Porous Self | 3 |
| C19.1 | 17 | yes | Bird Identification | 2 |

## Against v3
- All 10 got a name. In v3, 7 of 17 came back with no name (null or empty) and one more as "N/A". The v3 unnamed
  included its biggest groups (up to 150 members); these leaves are 17 to 25, so size is a likely reason (inferred).
- Round trip (name + description embeds nearest to own leaf): 3 of 10 among the 10 named (v3: 3 of 10 among its named);
  0 of 10 among all 95 leaves; own leaf in the nearest 5 of 95 for 8 of 10.

## The leaves repeat each other
- The 10 biggest are about 4 groups. Counting a leaf as a repeat when at least half of the smaller one sits inside a
  bigger one already kept: letters (C4.1, C6.1, C7.1, C13.1, C10.1), porous self (C17.2, C7.2, C18.2), birds twice
  (C8.1, C19.1). C6.1 shares 21 of its 23 members with C4.1; C18.2 has all 17 inside C17.2 and got the same name and
  description word for word.
- Over all 95 leaves the same rule leaves 30 (at 80% contained: 56). The "95 sub-clusters, biggest share 9%" of the
  12-09 review counts these repeats. Cause: v3 top clusters overlap and the tree only drops identical member sets.
- After the fact, so not a test: in all 10 round trips the nearest of the 95 leaves shares at least half of its members
  with the leaf that was named (by chance about 9% per leaf). The round-trip misses are misses to a near-copy.

## Limits
- One run, one model, one temperature (no retry was needed). The names were not checked member by member. For the
  letter leaves only 7 to 11 of 19 to 25 members contain the word "letter" (a word count, not a reading).
- The coherent flag is the model's own claim.

## Verdict
The finer leaves can be named; v3's dumping-ground groups mostly could not. But the leaf list should be de-duplicated by
shared members before its count, spread or names are read as themes.
