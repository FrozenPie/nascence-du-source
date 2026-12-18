# DuX1 held-out relational retrieval (J-5178, lab, read-only), 2026-11-30

Question: does DuX1 relational retrieval beat simpler recall when the answer needs a link between separately stored records?
Data: the rebuilt phase-0 volumes (`docs/lab/dux1_phase0/volumes`: 4000 fragments, 1587 observations, 9 hypotheses, 2834 edges).
Code: `scripts/dux1/j5178_{common,build_questions,run,analyse,guard}.py`. Raw: `docs/lab/J-5178_data/` (`results.json`, `tables.md`).

## Protocol
- Questions and answers were written and frozen first: `questions_frozen.json`, sha256 `c3889d8c0aae188e6ed8ff8f5c0984f8bbf2cdb09863ddc6ddc15957433abc26` (sidecar `.sha256`; the run script refuses a changed file).
- **Ground truth was set by Claude (Sonnet 5.5), by rules fixed in the script from stored edges, seeded selection. No human and no founder label.**
- Truth rules: H hypothesis -> its SUPPORTS observations (edges by Du); DR fragment -> fragments sharing a DREAMT_FROM dream; DP fragment -> fragments PART_OF the same dream; OB observation -> other observations of the same object; DAN the J-4566 dandelion key (18 thoughts); CTL fragments with no stored edge (nothing linked).
- Class by a fixed word rule: (i) at least half the answers share a distinctive word with the query text, (ii) fewer, (iii) no answer.
- n = 54: **(i) 27, (ii) 19, (iii) 8.** By family: H 9, DR 20, DP 8, OB 8, DAN 1, CTL 8.
- Methods, candidates limited to the answer record type: A BM25 on query text. B cosine with the model that made the stored vectors (paraphrase-multilingual-MiniLM-L12-v2, offline, cosine 1.00 on 60 stored fragments; observation and hypothesis vectors computed with it). D temporal (+-3600 s) + relational diffusion + bridge (shortest path), min-max fused; the J-4566 routes ported to .dux1. E reciprocal-rank fusion of A, B, D.
- D is run twice. **D_full** sees every edge, including the edges that define the answer (so it is partly circular). **D_hold** has that question family's answer edges removed (H: SUPPORTS; DR/DP: all dream edges; OB: object and same-in edges; DAN: all by=script edges). D_hold is the honest figure.
- **C (Du's recall) was not run.** `core.memory.store.retrieve` works over the 200k live fragments, 8 slots and a tier mix, needs the live DB copy (2.3 GB), and was not shown to be free of side effects. Its numbers would not be comparable to a 4000-record sample. B stands for its embedding part. Not faked.

## Results (mean over questions, 95% bootstrap CI over questions)
Class (i), n=27: P@10 / R@10 / hit@10
- A 0.45 [0.35,0.57] / 0.58 [0.46,0.71] / 0.96
- B 0.38 / 0.47 [0.36,0.59] / 0.93
- D_hold 0.40 / 0.50 [0.37,0.63] / 0.89
- E_hold 0.47 / 0.62 [0.50,0.75] / 0.96
- D_full 0.62 / 0.76 [0.67,0.85] / 1.00

Class (ii), n=19: P@10 / R@10 / hit@10
- A 0.10 [0.04,0.16] / 0.18 [0.07,0.32] / 0.37
- B 0.11 / 0.24 [0.10,0.40] / 0.42
- D_hold 0.11 / 0.39 [0.19,0.58] / 0.47
- E_hold 0.17 [0.12,0.23] / 0.46 [0.29,0.64] / 0.68
- D_full 0.42 / 1.00 / 1.00

Paired R@10 minus A: class (i) B -0.11 [-0.18,-0.05], D_hold -0.09 [-0.21,+0.02], E_hold +0.04 [0.00,+0.10]. Class (ii) B +0.05 [0.00,+0.16], D_hold +0.20 [-0.06,+0.46], E_hold +0.28 [+0.11,+0.49] (E better on 6, worse on 0, equal on 13).
By family R@10 (A / B / D_hold / E_hold): H 0.00 / 0.11 / 0.74 / 0.59; DR 0.37 / 0.34 / 0.23 / 0.38; DP 0.89 / 0.60 / 1.00 / 1.00; OB 0.54 / 0.54 / 0.15 / 0.54; DAN (1 question) 0.33 / 0.28 / 0.22 / 0.44.

Controls (8, nothing linked): A returns something on 8/8, B top-1 cosine mean 0.79 (min 0.67) so any sensible cutoff fires on 8/8, D temporal 8/8, D graph routes 0/8 (the only method that abstains), because a fragment with no edge has no neighbours.

Cases only D/E reach (A and B hit@10 = 0): with held-out edges 7, all hypothesis questions (H: Q02,03,05,06,07,08,09). With the full graph a further 5 (Q04, Q17, Q40, Q41, Q44), which is the circular case.
Where D hurts (D_hold R@10 below A): 16 of 46 (DR 10, OB 5, DAN 1), e.g. five dream questions and three object questions fall to 0.0 where A found 0.43 to 1.0. E_hold falls below the best of A and B on 5 of 46 (all DR).

## What the numbers say
1. Word match is hard to beat when the answer shares words with the query (class i): D_hold does not beat it (-0.09, CI crosses zero); only the fusion E_hold is a little ahead (+0.04, CI touching zero).
2. Where answers share no words (class ii), D_hold and E_hold are ahead, but the gain is in one family: hypotheses to their supporting observations. **That gain is time proximity, not the relation**: the temporal route alone reaches R@20 of 1.0 on 5 of 9 (observations were made shortly before the hypothesis), while diffusion over the graph with the answer edges removed finds almost nothing (R@10 0.11 in class ii). The dream-scene family (DP) is the same: temporal alone scores 0.30 P@10, same as D_hold.
3. With the answer edges present (D_full) retrieval is near perfect, which only shows that a stored link answers a question about that link. It is not a test of discovery.
4. The relational routes hurt on object siblings (OB) and dream sources (DR), where wording and embeddings already carry the signal and the graph removed has nothing left to offer.
5. Verdict: **relational routes do not beat word match** on word-answerable questions, and on relationship-only questions they beat A and B only through a time window that simpler recall could also use. The only distinctive thing D has is abstention on unlinked records. A held-out win for graph structure itself was not found.

## What this does not show
- Small n: 19 class-ii questions, 9 of them one family; family effects and class effects are mixed. The D_hold - A class-ii interval is [-0.06,+0.46]. Intervals are bootstrap over questions, not corrected for 9 methods compared.
- Ground truth is Claude's rule applied to stored edges, not human relevance. Records outside the links may be equally good answers (observations of the same object that Du did not list as support count as misses for H; same-dream fragments from other dreams count as misses).
- Class is a word-overlap proxy, with a frequency cutoff chosen in advance, not tuned.
- The graph has 2834 edges over 5600 records (512 of them dream edges); the sample is 2% of fragments. A richer graph could change the outcome. The temporal radius (3600 s) and diffusion settings were fixed in advance and not tuned.
- DAN is one question and its key is defined by the converter's own word-and-time rule; it proves nothing alone.
- C (Du's recall) is absent. B uses stored vectors for fragments and recomputed vectors for observations, so it is not exactly what Du does.
- Control abstention thresholds (cosine 0.6) are arbitrary; the controls show only that embeddings and words always return something.
- Unchanged-data proof covers the files listed below; nothing else was read.

## Data unchanged
`J-5178_data/guard_before.json` (15:34) and `guard_after.json` (15:36): size, mtime_ns and sha256 identical for `data/memory/nascence.db` (1,557,856,256 B, a488483c...), `-wal`, `-shm`, `data/moments.jsonl` (7433a799...), and the three lab volume files read. No `core` import, so `lab_env` was not needed. No large copies were made (nothing to delete). Nothing committed, no ledger touched.
