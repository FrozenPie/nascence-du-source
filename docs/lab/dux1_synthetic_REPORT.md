# DuX1 synthetic known-structure retrieval test (J-5194, lab, 2026-11-30)

Question: when every relationship is known by construction, which routes retrieve it, and are the J-5183 failures data or machinery?
Code: `scripts/dux1/j5194_generate.py`, `j5194_run.py` (seed 5194, re-run reproduces the same hash). Raw: `docs/lab/J-5194_data/` (`volumes/`, `truth_frozen.json`, `results.json`, `tables.md`).
Nothing under `data/` read or written; no `core` import; written by Claude (Sonnet 5.5), no human labels.

## What was built
- 100 objects (3-8 observations each, 20 of them identical-wording twins of another object, varied synonyms per observation), 30 hypothesis chains (1-4 long, `supersedes`, each `supports` 2-4 observations), 12 dreams x 6 scenes (a scene is near-identical to the same slot in other dreams; only 3 of 6 carry the dream's own word), 10 correspondence threads (4-6 letters, shared people, similar topics), 15 exact-duplicate pairs (no edge), 20 edge-only pairs whose text is unrelated (10 close in time, 10 far), 130 unlinked background fragments (30 are control queries).
- Converted by the real path: `convert.world_records` / `memory_records` / `sameness_records` -> `journal.run_conversion` -> `projection.build` -> `validate` (validate ok, 2363 records, 1321 edges, 0 converter issues).
- Truth frozen from the construction before conversion or any method: 515 questions, sha256 `4176c4a5fde1f9d440aaac18bef48ecfee8156cd0421a547b29ff13a5697f876`; the run script refuses a changed file.
- Methods as J-5178: A BM25; B embeddings (offline paraphrase-multilingual-MiniLM, same as J-5178); T time window (+-3600 s); G diffusion and bridge (shortest path); D = T+G min-max fusion; E = rank fusion of A, B, D. Held-out: the family's answer edges removed (OB: observation_of; HS: supports; HV: supersedes; DP: part_of and dreamt_from; DR: dreamt_from; CO: answers; UN: kept_from). Time variants: normal, scrambled (timestamps permuted across all records), equalised (all identical).
- Families: OB siblings of an observation, HS hypothesis -> its supporting observations, HV hypothesis -> the one it supersedes, DP scene -> other scenes of its dream, DR scene -> its waking source, CO letter -> rest of thread, DUP duplicate twin, UN edge-only partner.

## Results, answer edges held out, normal time (P@3 / R@5 [95% bootstrap over questions])
| family (n) | A word | B embed | T time | D (time+graph) | E (A+B+D) |
|---|---|---|---|---|---|
| OB (100) | .11 / .09 [.06,.12] | .10 / .10 [.07,.14] | .58 / .57 [.48,.65] | .63 / .61 [.52,.68] | .41 / .32 [.27,.37] |
| HS (75) | .09 / .14 [.09,.19] | .08 / .13 [.09,.18] | .35 / .50 [.41,.60] | .56 / .84 [.79,.89] | .37 / .47 [.40,.54] |
| HV (45) | .09 / .29 [.16,.42] | .13 / .44 [.31,.58] | .13 / .40 [.27,.53] | .33 / 1.00 | .28 / .87 [.76,.96] |
| DP (72) | .02 / .01 | .00 / .01 | .70 / .74 [.65,.82] | .70 / .74 [.66,.81] | .33 / .22 [.18,.27] |
| DR (72) | 0 / .01 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| CO (51) | .14 / .14 [.10,.18] | .22 / .24 [.19,.30] | .01 / .01 | .37 / .40 [.27,.53] | .33 / .32 [.25,.39] |
| DUP (30) | .33 / 1.00 | .33 / 1.00 | .18 / .53 [.37,.70] | .18 / .53 | .33 / 1.00 |
| UN near (20) | 0 / 0 | 0 / 0 | .33 / 1.00 | .33 / 1.00 | .08 / .50 [.30,.70] |
| UN far (20) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Graph alone (diffusion = bridge on all but CO): HS .53 / .82 [.77,.88], HV .33 / 1.00, CO .37 / .40 (bridge .08 / .10), OB .22 / .20, DP 0, DR 0, DUP 0, UN 0. P@3 is capped by truth size (HV and UN have one answer; max .33).

## Scrambled time, answer edges held out (R@5 [CI])
T alone falls to 0 everywhere (equalised: 0 to .09). D: HS .83 [.77,.88], HV 1.00, CO .40 [.27,.53], OB .18 [.12,.25], DP 0, DR 0, UN 0 (near-time UN fell from 1.00 to 0). E: DUP 1.00, HV .87, HS .46, CO .32, OB .18, others ~0. Equalised time gave the same picture.
Full graph (answer edges present, scrambled time; circular): graph diffusion R@5 OB .91, HS 1.00, HV 1.00, DP .80, DR 1.00, CO .88 (bridge .43), UN 1.00; DUP 0 (no edge). E sits far below the graph alone there (OB .41, HS .48, DR .26) because equal-weight rank fusion dilutes it with A and B.
Controls (30 unlinked records): A and B return something 30/30 (B top-1 cosine mean .76, min .63); graph routes abstain 30/30; time fires 8/30.

## Which routes work when the data is sound
- Graph routes work when the stored structure still has a path after the answer edge is gone: hypothesis -> object -> observation (HS .82 R@5) and chain neighbours (HV 1.00), independent of time. Precision is limited by what the path cannot tell apart (HS P@3 .53: all object observations, not only the supporting ones; HV P@3 .33: whole chain). Participants (CO) give some thread recall (.40) but the bridge route drops to .10 because many threads share people.
- With the answer edge present, diffusion and bridge answer almost everything linked (.80 to 1.00), as expected; that is a lookup, not discovery.
- Word match and embeddings work for exact duplicates (1.00) and fail where wording varies (OB .09/.10) or where scenes are near-identical across dreams (DP .01).
- Time carries OB, DP and near-time UN when stamps are sound, and nothing when scrambled.
- Still fail even with sound data: DR and UN far (no text path, no surviving graph path, no time path: 0 for every method), DP held-out without time (0), and anything that depends on an edge the method is not allowed to see. These are by construction impossible, so they set the floor, not a defect.
- Fusion: E (equal-weight RRF) is often worse than D alone (OB .32 vs .61; DP .22 vs .74) and better only where A/B carry the answer (DUP). Graph abstention on unlinked records works (30/30); word and embedding never abstain.

## J-5183 failures: data or machinery
Evidence from this test points mostly to data. The machinery recovers links whenever a path exists (HS, HV, CO, full-graph families) and abstains correctly. J-5183/J-5178 held-out dream failures (DR, DP) reproduce here exactly when the structure offers no route besides time, which happens for the real dream edges too once they are held out. So low DR/DP scores say the answer edges were the only link, not that diffusion is broken. Two machinery points the test does show: (1) the bridge route is no better than diffusion and worse on CO; (2) equal-weight rank fusion damages a good graph or time signal. Whether the real graph has surviving paths is a data question this test cannot answer.

## What this does not show
- It cannot show the routes work on Du's real memories: real text, edge density, noise and label quality are absent.
- The generator's design shapes the result: the hypothesis -> object -> observation path exists because I built it; near-identical dream scenes, twin objects and edge-only pairs are my chosen traps; their strength (synonym sets of 4, a dream word in half the scenes) is my choice and moves A and B up or down.
- Ground truth is the construction, which is exact but narrower than relevance: other observations of an object count as misses for HS though a reader might accept them.
- Time is the single clean signal in the normal variant because I clustered related records; real timing may be messier or cleaner. The scrambled variant removes it only for the routes, in memory, not in the stored volume.
- One seed, one dataset; intervals are bootstrap over questions only, not over datasets, and not corrected for the number of methods.
- Embeddings are the real MiniLM model, but observation/hypothesis vectors are computed from rendered text, as in J-5178.
