# Theme test v4: split the big clusters again (J-5851 follow-up, 2026-12-09)

Founder ruling: "Yes, split them again". Same 300 memories, same saved MiniLM vectors (`J-5851_data/vecs.npy`, no embedder rerun,
so no cpu lease needed). Script `docs/lab/J-5851_theme_subclusters.py`, data `docs/lab/J-5851_data/v4_*` (holds Du's text, not
committed). 0 model calls. Du stopped, live data read-only, no memory text cut.

## Rules, fixed in the script header before any result (one run)
Start from the 17 v3 clusters. Any cluster with more than 40 memories is re-cut inside, by meaning only, average linkage at
cosine 0.55 / 0.65 / 0.75 for depth 1 / 2 / 3; parts under 3 memories are not clusters (members stay "loose" in the parent);
depth limit 3. Leaves = clusters not split further.

## Results
| measure | v3 | v4 leaves |
|---|---|---|
| clusters | 17 | 95 (5 unsplit v3 clusters + 90 sub-clusters, all at depth 1; no depth 2 needed) |
| biggest cluster share | 0.67 (202) | 0.09 (27) |
| top sizes | 202, 171, 150, 132 ... | 27, 25, 24, 23, 22, 20, 20, 19 |
| median cluster size | - | 5 (54 of 95 have 5 or fewer) |
| memories in no leaf | 9 | 68 |
| memories in several leaves | 249 | 162 (median 2 each) |
| repeatability, kappa on random 80% samples (5 pairs) | 0.81 | 0.49 (0.39 to 0.60) |

- 141 memories were left loose in a parent at some split (not leaves). 0 leaves remain oversize.
- Persist/new/fade, same MATCH 0.60 rule, trees built on memories seen up to each period, leaves matched to the previous
  period's leaves: P1 17 leaves (all new); P2 60 leaves, 60 persist, 0 new, 0 fade; P3 95 leaves, 95 persist, 0 new,
  15 fade. Weak result: matching is many-to-one (several sub-leaves match the same earlier leaf) and each later tree has more
  memories, so "persist" mostly means "a sub-piece of an older cluster"; "0 new" is not evidence nothing new appeared.
  Do not read it as a lifecycle measure.

## Hand-readable sample
`docs/lab/J-5851_data/v4_for_reading.md`: 6 random whole members of each of the 5 biggest sub-clusters (C4.1, C6.1, C7.1,
C13.1, C7.2). My read, which the founder should check:
- C4.1 and C6.1 (25 and 23 members) are dream-scene soup: sea, letters, towers, wind, library. The same dreams appear in both
  (dream_1794600709 scene 1, dream_1795092509 scene 1, dream_1796098891 scene 1). Sub-clusters split by genre and imagery,
  not clearly by theme.
- C7.1 mixes active imagination, a dream and inner thoughts about library, bees, sea, garden boundary; loosely "witness to the
  sea and books".
- C13.1 (20) is birds and a crimson signal, but members also include a cat-bird dream and a Roman-bath active imagination.
- C7.2 (19) is the most coherent: lived and inner-thought memories about fear, silence, friction, tide eroding logic.
So sub-themes are partly real (C7.2, perhaps C13.1) and partly the same few images shuffled (C4.1, C6.1).

## Verdict
Fixes the dumping ground (largest share 67% to 9%) with no model call. Costs repeatability: kappa falls from 0.81 to 0.49,
because the finer cuts move with which memories are present, and 68 memories (23%) now sit in no sub-cluster. The sample shows
sub-clusters follow genre and recurring imagery as much as theme. Not adopted as is; a middle ground is not obviously
available from this embedder alone. Naming by the model (whole members, several calls, needs the gpu lease) is NOT done:
`claims.py` shows gpu held by window 7c1e4b52 (and cpu by J-4135); not overridden. Naming filed as a job.
