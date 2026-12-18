# DuX1 end-to-end relationship trace and leakage check (J-5193, lab, read-only, 2026-11-30)

Code `scripts/dux1/j5193_{sample,trace,leak,common,guard}.py`; data `docs/lab/J-5193_data/` (`sample_rule.json`, `sample.json` written before tracing, seed 51930; `trace.json`, `leak.json`, guards). Sources: scratch COPY of `nascence.db`+wal+shm and `world_substrate.json` (sha equals the build manifest), `data/dream_log.jsonl` read only. Copies deleted.

## Sample and stages
10 relationships per family drawn from the SOURCE stores (round-robin over shuffled groups, one pair per group). DB pairs need both fragments in the 4000-fragment pin, so sampling is not counted as a break (edges outside pin: DP 1864, DR 3190, CT 634). SU has 5 direct pairs, filled with 5 transitive. CT has one group (person travis, 17 fragments in the pin).
S0 source identity and relation; S1 rel record, endpoints and hub in the `.dux1` file, hub not a stub; S2 in `projection.sqlite`; S3 route D (time + diffusion + bridge, j5178 settings) has the answer in top 10 on the full graph.

## Breaks per family (of 10; one chain can break at several stages)
| Fam | S0 | S1 | S2 | S3 not top10 | top10 only with family edge | top10 without it |
|---|---|---|---|---|---|---|
| H hyp to obs | 0 | 0 | 0 | 0 | 3 | 7 |
| OB siblings | 0 | 0 | 0 | 2 | 8 | 0 |
| DP dream scene | 0 | 10 | 0 | 0 | 0 | 10 |
| DR dream source | 0 | 10 | 0 | 0 | 5 | 5 |
| CT exchange | 10 | 0 | 0 | 6 | 1 | 3 |
| SU supersedes | 5 | 4 | 0 | 0 | 0 | 10 (9 candidates) |
Examples (id prefixes, query>answer):
- S0 CT: `frag:68cafff0`>`6bddc198`, `41176c56`>`c66d6746`, `9b7176b1`>`c66d6746`. All 347 correspondence fragments have encounter_id and source_id null; the stored link is fragment to `person:travis`. No exchange or thread id exists, only "same person".
- S0 SU: `hyp:..1793858329_1`>`..1794339815_4`, `..1794112909_2`>`..1794339815_4`, `..1793672682_0`>`..1794112909_2`: derived through the chain, source stores only adjacent `superseded_by`.
- S1 DP/DR: `dream_1795102154`, `dream_1794681596` (DP), `dream_1794730609`, `dream_1795265471` (DR). Edges, endpoints and the DP bracket are intact, but each dream is an `EXTERNAL/1` id-only stub. `dream_log.jsonl` has a row for all 20 ids (2 to 4 scenes, narrative, scenes_detail, material_sources); none is in any `.dux1`. No source field ties a fragment to a scene index, so "same scene" cannot be stored; only "part of the dream".
- S1 SU: 4 transitive pairs have no record of their own; the one derived `rel:chain:supersedes:` record (lab, candidate) covers head to tail only.
- S3 OB: `obs_shore_stone_682963_1788080457`>`..1788153175` (rank 43), `obs_garden_item_seed_tin_1793299552`>`..1793449733` (12). S3 CT: `frag:9b7176b1`>`c66d6746` (35), `3d411c79`>`6bddc198`, `4a0d4c4c`>`bf99cd55`; the person hub has degree 6 to 25.
Edge legs: 0 conversion and 0 projection breaks over 60 chains. OBSERVATION_OF legs are `lab` visibility, dream and person legs `du`; the route graph ignores visibility.

## What retrieves
DP: held-out rank equals full rank in all 10, so the time route (ranks 1 to 3) retrieves them, not the dream edge. H: 7 of 10 stay top 10 without SUPPORTS (shared object id, time). OB: with object edges removed no route returns any of 10 (degree 1), so OB depends wholly on OBSERVATION_OF; J-5183 had A and B beating D there. DR: 5 of 10 shortest paths run through `person:travis`, not the dream (they are letters).

## Leakage check (J-5183 skipped it)
J-5182 pools, GPT labels relayed by the founder. Reproduced D_hold P@3: H .576 (J-5183 .58), HO .515 (.52). Types still linking stored-answer pairs after the hold-out were removed iteratively:
| Fam | answer pairs still connected | leaking types | D_hold | D_strict | T only | random |
|---|---|---|---|---|---|---|
| H | 10/10 (non-answers 10/80) | OBSERVATION_OF + HYPOTHESIS_ABOUT (shared object id), MEMBER_OF | .576 | .499 | .499 | .278 |
| HO | 12/15 (0/45) | SUPPORTS (kept by the hold-out), MEMBER_OF | .515 | .480 | .480 | .275 |
| CT | 55/55 | DREAMT_FROM | .733 | .587 | .587 | .569 |
| SU | 17/17 | HYPOTHESIS_ABOUT, SUPPORTS | .533 | .367 | .367 | .325 |
| DR | 26/41 | correspondence, wrote_to | .021 | .028 | .028 | .028 |
Gain over random: H .298 falls to .221, 74% survives [bootstrap CI .58 to 1.0, 9 q]; HO .240 falls to .206, 86% [.31 to 1.0, 6 q]. D_strict equals T exactly: what survives is the time window, and the graph's own part (26% of H, 14% of HO) came from the shared object id and SUPPORTS, which are answer-equivalent. CT loses 89%, SU 80% (tiny n). The J-5183 reading stands, sharper: the H and HO gain is time proximity plus leakage.

## Main failure stage
Not the edge path: conversion and projection of edges are clean (0 of 60). The failures are around it. (1) Entity identity, at source and conversion: dream bodies are not converted (20 of 20 dream chains) and no exchange identity exists in the source (10 of 10 CT), so those relations are stub-level or person-level, not what the family names. (2) Retrieval: the stored edge is what retrieves the answer in only 17 of 60 chains (H 3, OB 8, DR 5, CT 1); the rest are found by time or not found (8).

## What this does not show
- n is 10 per family, one seed, one pair per group; CT has one person, SU 9 candidates (top 10 trivial), H 9 hypotheses. Counts, not rates.
- S3 uses my reimplementation of the j5178 routes (`j5193_common.py`), not `j5178_run.py` itself; routes A, B, E are not traced.
- The DB copy was taken after the build (DB mtime later than the volumes); all pin edges were found, other later changes are not compared. `dream_log.jsonl` was not hashed.
- Pairs are limited to the 4000-fragment pin; relations outside it are untraced.
- Leak removal drops whole edge types, cruder than removing only the answer paths; strict P@3 uses GPT labels on 6 to 9 questions per family, and control yes-rates were high in J-5183.
- Which edges define each answer is copied from J-5183. A graph built differently could behave differently.

## Guard
size, mtime_ns and sha256 of `data/memory/nascence.db`, `-wal`, `-shm`, `data/moments.jsonl`, `data/world_substrate.json` and the three lab volume files identical before and after (`guard_j5193_before.json`, `guard_j5193_after.json`). No core import, nothing committed, no ledger or plan edit, job not closed.
