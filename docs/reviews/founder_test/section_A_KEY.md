# Section A KEY (do not show the founder)

## A1 provenance
Source: findings F-5659 / job J-3383 (20 letters since 2026-11-08 02:51, 'he WROTE TO TRAVIS' lines in data/nascence.log; trace window = data/hands_trace.jsonl rows 240 s before each line; letter bodies data/letters/). F-5659 stated regex totals only: 10 rumination, 1 forward, 9 other. The per-letter labels were NOT saved (inline python). Below is a crude reconstruction by regex, which may not reproduce the 10/1/9 split. NOTE: hands_trace 'thought' fields are themselves truncated (~200 chars) in the data.

| Item | time | file | trace rows | reconstructed label |
|---|---|---|---|---|
| A1.1 | 2026-11-08 17:09:30 | Letter_20261108_1709.md | 8 | rumination |
| A1.2 | 2026-11-09 10:19:35 | Letter_20261109_1019.md | 4 | other/both |
| A1.3 | 2026-11-10 04:13:19 | Letter_20261110_0413.md | 7 | rumination |
| A1.4 | 2026-11-10 15:25:38 | Letter_20261110_1525.md | 6 | other/both |
| A1.5 | 2026-11-11 02:54:05 | Letter_20261111_0254.md | 7 | other/both |
| A1.6 | 2026-11-11 10:17:59 | Letter_20261111_1017.md | 8 | other/both |
| A1.7 | 2026-11-13 01:59:59 | Letter_20261113_0159.md | 6 | rumination |
| A1.8 | 2026-11-13 05:01:31 | Letter_20261113_0501.md | 1 | other/both |
| A1.9 | 2026-11-14 05:20:17 | Letter_20261114_0520.md | 12 | rumination |
| A1.10 | 2026-11-14 18:29:40 | Letter_20261114_1829.md | 6 | rumination |
| A1.11 | 2026-11-15 02:38:06 | Letter_20261115_0238.md | 2 | other/both |
| A1.12 | 2026-11-15 04:55:16 | Letter_20261115_0455.md | 4 | rumination |
| A1.13 | 2026-11-16 07:18:05 | Letter_20261116_0718.md | 9 | forward |
| A1.14 | 2026-11-20 00:59:50 | Letter_20261120_0059.md | 7 | other/both |
| A1.15 | 2026-11-20 16:36:07 | Letter_20261120_1636.md | 4 | rumination |
| A1.16 | 2026-11-21 18:54:44 | Letter_20261121_1854.md | 5 | other/both |
| A1.17 | 2026-11-21 21:06:15 | Letter_20261121_2106.md | 4 | other/both |
| A1.18 | 2026-11-22 05:07:35 | Letter_20261122_0507.md | 7 | other/both |
| A1.19 | 2026-11-22 08:54:50 | Letter_20261122_0854.md | 4 | other/both |
| A1.20 | 2026-11-22 14:25:46 | Letter_20261122_1425.md | 3 | forward |

Reconstructed totals: {'rumination': 7, 'other/both': 11, 'forward': 2}

## A2 provenance
Data: docs/lab/J-4584_blind_pack/ (text copied unchanged; pack shows full source cycles, the judge saw 600 chars each). Job J-4584, finding F-5342. All three: JUDGE_1 = unsupported, JUDGE_2 = supported, granite tiebreak = supported (tiebreak conceded 'implied rather than stated').
- A2.1 = W09, consolidation:8903b7c6, 2026-11-16 12:14
- A2.2 = W04, consolidation:ebeda2ea, 2026-11-18 00:05
- A2.3 = W08, consolidation:5fb4a55c, 2026-11-20 04:06
Blind Claude subagent (F-5604): 1 of 3 supported. Score with docs/lab/J-4875_J-4584_score_blind.py.
