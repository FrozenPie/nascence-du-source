# J-5198 (dir J-5037b): what makes a Lane 2 payload empty-prone (ablation replay, 2026-12-12)

Seat: live Witness hub :11444 (deepseek-r1:7b, Ramses), Du down, request body identical to core.lane2._ask (replay.ask reused from ../J-5037).
Set E: the 14 payloads empty in both J-5037 replays. Set N: 14 never-empty payloads matched on place, stratum, length.
11 conditions x 3 rounds x 28 payloads = 924 calls, 10 timeouts (excluded). Live DB unchanged (db_unchanged true). core/lane2.py not changed.

| condition | E empty (Wilson 95%) | N empty (Wilson 95%) |
|---|---|---|
| baseline | 30/42 0.71 (0.56-0.83) | 4/40 0.10 (0.04-0.23) |
| shorten (place, standpoint, 3 sounds) | 0/41 0.00 (0-0.09) | 0/42 0.00 (0-0.08) |
| reverse line order | 8/42 0.19 (0.10-0.33) | 8/42 0.19 (0.10-0.33) |
| drop body + somatic | 11/40 0.28 (0.16-0.43) | 4/42 0.10 |
| drop sounds | 14/42 0.33 (0.21-0.48) | 0/42 0.00 |
| drop weather | 22/41 0.54 | 1/41 0.02 |
| drop smells/warmth/tide/cat | 30/42 0.71 | 15/42 0.36 (0.23-0.51) |
| drop sky/light | 33/41 0.80 | 7/42 0.17 |
| drop standpoint | 30/42 0.71 | 6/40 0.15 |
| + hint line | 17/42 0.40 (0.27-0.56) | 31/42 0.74 (0.59-0.85) |
| + avoid line | 40/42 0.95 (0.84-0.99) | 33/42 0.79 (0.64-0.88) |

Paired per-payload change from baseline (mean, bootstrap 95% over 14 payloads), E set: shorten -0.71 (-0.86,-0.55), reverse -0.52 (-0.71,-0.29), drop body -0.45 (-0.67,-0.21), drop sounds -0.38 (-0.62,-0.12); hint -0.31 (-0.67,+0.07).
N set: avoid +0.69 (0.48,0.88), hint +0.64 (0.45,0.83), drop misc +0.26 (0.10,0.45).

Reading:
- No single percept line is the trigger. Emptiness moves with the whole payload: shortening removes it, and reordering the same lines cuts it by about half on E. So it is not the content of one line.
- Anything appended after the percept block (hint, avoid) turns most good payloads empty. The avoid result agrees with F-5309 (it is OFF). The hint line is live in core/lane2.py.
- Limits: at temperature 0.2 the "always-empty" payloads are not deterministic (6 of 14 were empty in all 3 baseline trials, so part of their selection was chance). The hint and avoid lines were constructed (hint topic = first sound; avoid terms fixed). Reply quality of shortened or reordered payloads was not judged. 11 conditions, no multiple-comparison correction. Live data was not used to confirm the hint effect.

Files: ablate.py (run), ablate_runs.jsonl (every call), summarize.py (the table).
