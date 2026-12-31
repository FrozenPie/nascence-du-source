# DuX1 retrieval, scored on the labelled sheet (J-5183, lab, read-only, 2026-11-30)

## Provenance of the labels (read first)
Labels are **GPT's, relayed by the founder (travis)**. They are NOT the founder's own labels and NOT Claude's. They come from `docs/lab/J-5178_followup/labels_frozen.json` (sha256 `0b620f2e...b38c5`, checked against the `.sha256` sidecar before use; the script aborts on a mismatch). GPT judged from visible text only: no ids, scores or edges. Q021 c7 was corrected yes -> unsure. Q047 c10 has no label and is excluded everywhere (not counted as no). Totals: 218 yes, 341 no, 138 unsure, 1 unlabelled (698 candidates, 73 questions).
Code: `scripts/dux1/j5183_eval.py`, `j5183_guard.py`. Raw numbers: `docs/lab/J-5178_followup/results_eval.json`.

## How scored
Each method scores only the pooled candidates of a question (8 to 10), using the same code as J-5178/J-5182 (A BM25 on query text; B stored-model cosine; D_hold = time window +-3600 s, diffusion and bridge fused, with that family's answer edges removed; E = RRF of A, B, D_hold; components T, G_diffusion, G_bridge scored separately). Candidates a method never retrieved score 0 (ties split evenly in expectation). `random` = labelled pool order with no information. Precision@k and recall@k are over labelled pooled candidates; **recall is relative to the pool, not the database**. Intervals: bootstrap over questions (2000 resamples), shown only when n >= 5 questions; every family has n <= 12, so intervals are wide and indicative only. Per family, never pooled. No family has n >= 15.

## Per-family table (unsure excluded, P@3 mean [95% CI]; R@5 below)
| Fam | n q | yes/no/unsure (unsure rate) | A | B | D_hold | T only | random |
|---|---|---|---|---|---|---|---|
| H | 9 | 22/54/14 (.16) | .22 [.07,.38] | .15 [0,.30] | **.58** [.31,.80] | .50 [.27,.70] | .28 |
| HO | 6 | 14/33/13 (.22) | .24 [.08,.42] | .17 [0,.39] | **.52** [.26,.75] | .48 [.25,.69] | .28 |
| OB | 8 | 28/25/27 (.34) | **.92** [.79,1] | **.92** [.83,1] | .54 [.34,.77] | .53 | .58 |
| OK | 5 | 32/9/9 (.18) | **1.0** | **1.0** | .75 [.58,.92] | .75 | .77 |
| CT | 10 | 53/25/16 (.17) | .80 [.5,1] | .77 [.5,1] | .73 [.5,.97] | .59 | .57 |
| SU | 5 | 13/27/0 (0) | .47 [.07,.87] | .53 [.2,.8] | .53 [.2,.87] | .37 | .33 |
| DR | 12 | 2/53/55 (.50) | .04 | .04 | .02 | .03 | .03 |
| DP | 8 | 0/79/0 (0); 1 unlabelled | no yes labels | | | | |
R@5 (pool-relative, unsure excluded): H A .44, B .56, D_hold .86, T .79, G_diffusion .86, random .59. HO A .50, B .61, D_hold .83. OB A 1.0, D_hold .74. OK A .82, D_hold .61. DR has 2 yes in 1 question: no result is possible. DP has no yes label: no recall exists, only that every method's top candidates were labelled no. Pool yes-rate by how a candidate was found: filler 10%, D_hold-only 52%, B-only 47%, A-only 54%, A+B 86%: pooling by A and B enriches yes.

## Unsure sensitivity (unsure counted as not relevant, P@3)
Direction never changes. H: A .19, B .15, D_hold .56. HO: A .20, D_hold .49. OB: A .80 (from .92), B .92, D_hold .37 (from .54). OK: A, B 1.0, D_hold .51. CT: A .80, D_hold .73. DR: all methods drop to 0 to .03. The unsure rate is high in OB (.34) and DR (.50): same-object and same-dream cannot be settled from text, as the sheet warned. DR and DP are not usable as tests of any method.

## Controls (10 fragments with no stored edge)
All 10 controls have at least one yes label: 54 yes of 94 candidates (57%), 4 unsure. Yes found in the top 3: A 26, B 24, D_hold 22, E 27 (of 54). So "no stored edge" is not "no relationship by text": GPT judged many unlinked fragments as belonging with the query. Either the generic wording "belong with the query record" invites yes (a labelling-protocol weakness), or real relations are missing from the graph, or both. This cannot be separated here. It also weakens every family's yes labels; the control yes-rate is the nearest thing to a noise floor and it is high.

## Structural comparison (kept separate; stored edge = the family's own answer rule)
Rule per family: H SUPPORTS; DR shared DREAMT_FROM dream; DP shared PART_OF dream; OB same object; HO the hypothesis's object; CT shared person edge (CORRESPONDENCE_WITH, WROTE_TO or RECEIVED_FROM, no exchange id); OK same id-kind different object; SU SUPERSEDES chain; CTL any direct edge.
| Fam | label yes, no stored edge | stored edge, label no | yes and edge | unsure and edge |
|---|---|---|---|---|
| H | 15 | 1 | 7 | 2 |
| HO | 4 | 0 | 10 | 5 |
| OB | 18 | 0 | 10 | 0 |
| OK | 26 | 0 | 6 | 0 |
| CT | 13 | 1 | 40 | 14 |
| SU | 3 | 7 | 10 | 0 |
| DR | 2 | 9 | 0 | 32 |
| DP | 0 | 23 | 0 | 0 |
| CTL | 54 | 0 | 0 | 0 |
Examples (ids, candidate of question): yes/no edge: H Q020 `obs:obs_garden_stone_36d383_1794251018`, Q031 `obs:obs_garden_plant_dandelion_b443_1794160673`, `...1794237247`, Q048 `obs:obs_garden_plant_thyme_1791572632`, `...1790680031`. OB/OK: OK Q007 `obs:obs_shore_bone_0f61a5_1788635709`, Q062 `obs:obs_shore_stone_682963_1787776716`. CT Q018 `frag:5848b004-a5da-4c2a-9b40-4ad481ab9229`, `frag:bf71ad32-8116-4514-b34c-4b4c7c62e439`, `frag:94bee092-4304-4043-9643-e3163743ff46`. SU Q013 `hyp:inf_garden_item_compost_heap_1794049170_0`, Q035/Q072 `hyp:inf_garden_plant_rosemary_1794175189_0`. Edge/no: DR Q065 `frag:53c2624f-00d8-40fe-9aea-3b67da7715a8` (more in results_eval.json); H Q045 `obs:obs_garden_item_compost_heap_1794048749`; SU Q001 four dandelion hypotheses (`hyp:inf_garden_plant_dandelion_b443_1793858329_1`, `..._1794339815_4`, `..._1794112909_2`, `..._1793672682_0`). Reading: the edge-but-no pairs in DR and DP (32 of 55 DR candidates with an edge were unsure, 23 DP were no) mean dream co-membership is invisible in the text, not that the edges are wrong. The yes-without-edge pairs in OB, OK and CT are same-thing-by-text relations Du never stored, candidate missing relations.

## Time window ablation
Is graph better than word match without the time window? Compare A and B (no time) with G_diffusion and G_bridge (graph only, no time) and with T alone. H P@3: A .22, G_diffusion .58, G_bridge .53, T .50, D_hold .58. HO: A .24, graph .52, T .48, D_hold .52. In H and HO the graph routes beat A, and T alone is almost as good as D, so most of the gain can be had from time (and the graph, run after dropping SUPPORTS and the object edges, still pulls in same-day observations). Elsewhere D loses: OB .54 vs .92, OK .75 vs 1.0, CT .73 vs .80, SU tied at ~.5. E (RRF) tracks the best of A, B, D in most families but adds nothing over A in OB/OK/CT.
Cases where only D_hold finds a yes in top 3 (A and B both miss): H 13 of 22, HO 8 of 14, CT 12, OK 4, SU 1. Where A or B finds a yes that D misses: OB 19 of 28, OK 16 of 32, CT 29, H 3. D top-3 holds a no that A and B did not: DP 6, OB 6, CTL 7, DR 4.

## Verdict
Partial and narrow. Graph routes beat word match without the time window only in the two families whose candidates are garden observations of one object around one time (H, HO): P@3 about .5 to .6 against .2, intervals only barely separated (n 9 and 6). They lose to word match and to embeddings on same-object (OB), same-kind (OK) and message exchange (CT) questions, where text finds the answer. In H and HO, time proximity alone gets most of the way, and the stored edge types left in the graph (cluster membership) are not shown to be independent of the answer edges: I did not test that. Nothing here shows a graph route adds relational value that word match plus a time window would not.

## What this does not show
- Small n per family (5 to 12 questions); intervals are wide; no family reaches 15. DR and DP are untestable (2 and 0 yes labels).
- Recall is relative to the pooled 8 to 10 candidates only. The pool was built from A, B and D_hold plus fillers, so it favours those methods and says nothing about recall over 4000 fragments.
- The labeller is an AI, not the founder, working from text only. Same-dream, same-object and same-exchange often cannot be settled from text; 138 unsure labels. Controls were labelled yes 57% of the time.
- Candidate-pool bias: SU pools are all 8 other hypotheses (no pooling); pools were trimmed (see below).
- Controls here are no-stored-edge, not proven unrelated.

## Pools, caps, duplicates
Pools: 13 of 8, 6 of 9, 54 of 10. 14 non-SU pools are below 10 (the 9,000-character cap dropped fillers, then last picks; text is never cut); 7 pools still exceed 9,000 chars at the 8-candidate floor. 28 of 73 pools contain duplicate candidate texts (or a text equal to the query); duplicates were kept as separate candidates with their own labels and scored independently, no merging.

## Guard
size, mtime_ns, sha256 of `data/memory/nascence.db`, `-wal`, `-shm`, `data/moments.jsonl` and the 3 lab volume files are identical before and after (`guard_j5183_before.json`, `guard_j5183_after.json`). No core import, nothing committed, no ledger or plan edit, job not closed.
