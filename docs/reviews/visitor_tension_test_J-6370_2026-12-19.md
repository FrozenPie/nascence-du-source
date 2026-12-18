# Visitor letter pair picker: tension tests compared (J-6370), 2026-12-19, by Claude

Offline, Du down, his own dated text for 2026-07, 09, 11. No core/ edit, nothing delivered.
Scripts and data: docs/lab/J-6370_data/ (prereg.md written before reading any pair).

## Seen (labels are Claude's, one labeller, arm hidden while reading; not the founder's)
| arm | what it is | real tension |
|---|---|---|
| A | today's rule: shared rare words, one side has a negation word | 0 of 12 |
| B | embedding cosine 0.45-0.80, one side has a negation | 1 of 12 |
| C | same band (20 per month), then gemma-4-26B asked | 2 of 7 (it said yes to 7 of 60) |

Today's pairs are mostly two book quotes from separate sittings or two near-identical garden reports.

## Inferred
- No arm reaches the pre-set 50 percent, so nothing replaces the current rule on this run.
- The finding about today's rule supports J-5850: the "possible tension" mark in the letter prompt is not earned.
- Real tension between two of his passages looks rare in this corpus; asking a model finds more of it than word or
  negation rules, at about 40 s a pair on CPU.

## Guess
- A letter with no tension mark (returned-to plus random passages) would read more honestly than one that claims a
  tension. That is a change to the letter's design and is the founder's, with delivery still held.
