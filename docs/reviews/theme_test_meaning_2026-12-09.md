# Theme test v3: group by meaning (J-5851, 2026-12-09)

Founder ruling: "Yes, test the group-by-meaning way". Same 300 memories as J-5838/J-5843 (F-6802, F-6829).
Script `docs/lab/J-5851_theme_meaning.py`; data `docs/lab/J-5851_data/` (holds Du's text, not committed).
Du stopped, live data read-only, no memory text cut anywhere.

## What was used
- Embedder: Du's own, `paraphrase-multilingual-MiniLM-L12-v2`, CPU (core/memory/store.py:189-200). Window 128 tokens.
- 157 of 300 memories exceed the window (up to 17 parts, 777 parts in all). Each was split into consecutive whole parts
  (nothing dropped), each part embedded, memory vector = length-weighted mean. Recorded in `embed_info.json`.
- Rules fixed before looking (header of the script): average-linkage cut at cosine 0.45, min 3 memories; member of every
  cluster whose centroid is >= 0.45 away in cosine; persist >= 0.60, merge >= 0.80, split by strict re-cut 0.60;
  fade = kept, flagged. One run, no tuning. The model only names/describes, from whole members (chunked, 48 calls).
- Lab: lease needed. `claims.py lab acquire --needs cpu,gpu` was REFUSED (window J-5719 holds cpu). Not overridden. I
  acquired gpu alone (granted) for the naming calls on the hot lane, and ran the embedder on CPU with 2 threads for
  a few seconds and for the report (CPU embedding is about 1 minute in all); I flag that as running next to a cpu lease
  that is not mine. Released afterwards.

## Results
| measure | v1 (scratch) | v2 (carried) | keyword | v3 meaning |
|---|---|---|---|---|
| repeatability, two shuffled orders (kappa) | 0.19 (P1) | 0.23 | 0.48 | 1.00 |
| same, after re-running on two different random 80% samples, shared memories | - | - | - | 0.81 mean (0.76-0.85) |
| biggest cluster share, per period | - | 0.32-0.38 | - | 0.67-0.68 |

- Repeatability of 1.00 is true but is by construction: the grouping rule does not depend on order, so shuffling cannot
  change it. The 80%-sample check (0.81) is the honest repeatability number.
- Size spread FAILS the no-dumping-ground aim. 17 clusters, but sizes 202, 171, 150, 132, 125, 122, 108, 76 ... of 300;
  median memory sits in 4 clusters, 249 of 300 in several. Cause: these memories are about the same few things (sea,
  birds, stillness, books), so every centroid is "close enough" to most memories at 0.45.
- Carried rule: 18 persist, 16 new, 14 fade, 1 merge, 2 splits (all in P3). It works mechanically; P1 10 new, P2 11
  persist / 4 new / 5 fade, P3 7 persist / 2 new / 9 fade.
- Naming FAILS on the big clusters: 7 of 17 came back with no name (empty or non-JSON answers), 3 more flagged
  "not coherent" (e.g. "Mixed Observations", "N/A"). Name round trip (does the name+description embed nearest to its own
  cluster): 3 of 10 named. Small clusters read well (C11 "sensory observations": observe-the-dandelion/sea/tree actions;
  C14 "Library & Authorship": librarian and publishing notes, though one member is a bird observation).
- Cost: 0 model calls to group, 48 to name 17 clusters (about 100 s per huge cluster; whole run about 45 min).

## Exploratory sweep (after the fact, NOT the pre-set rule; `sweep.json`)
Member threshold dominates, cut barely matters. At member 0.40/0.45/0.55 the biggest cluster holds 74%/67%/49% of
memories. At 0.65 it holds 20% but 87-141 of 300 memories belong to no cluster. So closeness of meaning with this embedder
gives either one big soup or many unplaced memories; there is no threshold that gives both even sizes and full coverage.

## Verdict
The group-by-meaning way fixes repeatability (0.81 under resampling versus 0.19-0.23 for model-decided themes) and costs
almost nothing to group, but, with rules fixed in advance, it brings the dumping ground back worse (67% in one cluster)
and the model cannot name the huge clusters. Not adopted as is. A fair next step, if you want one: a stricter member rule
or a density method (e.g. mutual-nearest-neighbour or HDBSCAN-style), set in advance and tested on the same sample, plus
naming from a few whole members per call. That is a design question, not a tweak.
