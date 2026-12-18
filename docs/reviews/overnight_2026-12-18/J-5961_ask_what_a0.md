# J-5961: ask-what A0 read (2026-12-18, Claude)

Judge: Claude, not Travis (founder ruling 12-16: Claude judges eval labels). Read-only on `data/ask_what_shadow.jsonl`.
The 60-row pack (30 pronoun, 30 not, seed 5961) with row text is at `data/night/J-5961_pack.jsonl` (not committed) if
Travis wants to mark it himself; my labels are in `J-5961_labels.json` beside this file.

## Counts (SEEN)
231 rows over two live days (12-13: 74, 12-18: 157), 225 distinct sentences. 100 pronoun (43 pct). Top families:
lookup 65, cat 55, wrist 43, move 36, look 33. A row can carry several families. The letter family has 1 row (answer 1,
write 0, reply 0), so F-6987's over-count caveat does not matter here.

## Judged sample (Claude's reading)
| | world act | inquiry act (recall, find out, check, reconcile) | figure of speech | not a will |
|---|---|---|---|---|
| pronoun (30) | 7 | 7 | 11 | 5 |
| no pronoun (30) | 7 | 2 | 11 | 10 |

Real wills 23 of 60 (38 pct) if inquiry acts count, 14 of 60 (23 pct) if only world acts do. The kill line is one in
three, so the result turns on that reading.

**22 of the 23 real wills name their object in the same sentence** ("refill the bottle", "strike the match", "check my
memory"). Only one stands on an unresolved "them". So the pool recorded as "no named object" is mostly the reader
missing the object, not a half-formed will.
