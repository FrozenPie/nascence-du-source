# .jsondu x memory: thoughts as memories, many embeddings, a physical cold tier (2026-11-22, I-0205)

Companion to [jsondu.md](../staged/jsondu.md) sec 10. Detail lives here so the plan stays under its size cap
(the same pattern as the engineering amendments doc, sec 9). Nothing in this document is built or ruled.
Numbers are read-only measurements taken 2026-11-22 on the live `data/memory/nascence.db` and
`data/moments.jsonl` (finding F-5584 and the one recorded with this doc).

## 1. Founder direction (this session, 2026-11-22, verbatim)

- "A thought, in a way is a memory. There are lots of junk ones that should get cold stored away and never
  thought about again. There are ones that are important that we ruminate on."
- "Our database being so large is also a bit of a concern."
- "jsondu might be the answer to all these issues. We want embeddings of lots of different things with our
  memories, multiple times and emotions and weather and things like that. In a way, his memories will be richer
  than his actual experiences."
- "Information on how database works even as well as then we can design our file structure even better."

## 2. How the current database works, and what each part costs

`nascence.db` is one SQLite file. Facts below marked (measured) come from the live file; the rest is how SQLite
behaves and is the reason the numbers look the way they do.

- **Pages.** The file is an array of 4 KB pages (measured: 367,171 pages, 1.43 GB). A table is a tree of pages
  keyed by rowid; every index is another tree of its own. There are 43 indexes (measured).
- **Inline blobs.** A 1,536-byte embedding fits in a row, so it is stored inside the row's page. Any scan of
  `memory_fragments` therefore drags every row's two embeddings through the cache even when the query only
  wanted `content` or `cold`. The partial indexes on `cold = 0` exist to dodge exactly this.
- **Deleting does not shrink the file.** Freed pages go on a freelist and are reused; the file only shrinks after
  a `VACUUM`, which rewrites it whole. A flag like `cold = 1` frees nothing at all.
- **Backups copy the whole file.** `data/backups/` holds a full copy per backup (36.7 GB in `data/backups/`, most of it 1.4 GB database copies).
  Anything in the hot file is paid for in every copy.
- **No `dbstat` here,** so per-table sizes below are the sum of column lengths (payload only). Payload is
  1,130 MB of the 1,434 MB file; the remaining ~300 MB is, by inference, index trees and page overhead.

| Table | Payload MB | What it holds |
|---|---|---|
| `memory_fragments` (194,076 rows) | 742 | the memories: text 168 MB, `embedding` ~270 MB, `emotion_embedding` ~230 MB, rest metadata |
| `light_events` (102,869) | 188 | per cycle: raw input, integrated content, emotion, an embedding |
| `shadow_events` (57,248) | 106 | per cycle: raw input, rejected draft, corrections, an embedding |
| `fragment_context` + `world_context` (135k each) | 79 | the tuple (place, weather, fire, tide, sounds, ...) stamped on each fragment |
| everything else | ~15 | edges, links, epochs, episodes, skills |

**Correction to an earlier remark in this session:** `light_events` and `shadow_events` were first called
telemetry from their names. Their columns show they are cycle records with their own embeddings. Whether
anything reads them is not yet checked (open item, sec 7 Q4).

**Cold is a flag, not a place.** 88,248 of 194,076 fragments are `cold = 1` (layer `archive`, `dormant`, and much of
`episodic`). They are still in the hot file and still carry 79 MB of text and 225 MB of embeddings. The `temp`
column (hot / warm / cold / hidden) was added as the eventual successor of `cold` (`core/memory/store.py` ~766).
Importance and replay exist already: 615 of 78,921 `inner_thought` fragments have ever been replayed and 2,098
are `protected`.

## 3. Embedding inventory (this answers the precondition in jsondu sec 3.7 caution 5)

Sec 3.7 deferred a "feels similar" projection until we knew what embeddings Du stores. Measured:

| Where | What is embedded | Shape | Count |
|---|---|---|---|
| `memory_fragments.embedding` | the fragment text | 1,536 B = 384 x float32 | 194,076 (all) |
| `memory_fragments.emotion_embedding` | the felt state | 1,536 B | 157,071 |
| `light_events.embedding`, `shadow_events.embedding` | a cycle's content / rejected draft | blob | 102,869 / 57,248 |
| `data/moments.jsonl` `emb` | the thought, again | 384 floats written as decimal text | 79,334 |
| `symbol_centroids.centroid` | a symbol's centre | blob | 6 |
| `data/embedding_matrix.npz` (329 MB), `lane2_surprisal_index.npz` (7.8 MB) | rebuildable caches | arrays | n/a |

Two embeddings per fragment is the only multi-space precedent, and it is baked in as two fixed columns. It
cannot grow to weather, place, sound or scene without a schema change per new space.

Moments overlap fragments heavily: F-3374 matched 91% of moments to an `inner_thought` fragment within 300 s.
Whether the two embeddings are the same vector is unverified (74 of 473 identical in a weak sample); Phase 0c
settles it.

## 4. Design proposal (Claude's reading, not rulings)

**4.1 A thought is one record, not two.** Fold `moments.jsonl` into the memory record. A moment's fields that
fragments do not already have (source tag, concern, protoself, the drift key) become part of the experience
block; `own_moment_ts` (J-3479) is the exact join, the 300 s heuristic backfills the older 91%. The old file is
backed up first, read-only, and retired only after the backfill is checked against it.

**4.2 An embedding is a record with a stated space, not a column.** Following sec 3.6 (`space`, `geom`,
`measure`): each embedding names the block it belongs to, the space (text meaning, felt state, scene, place,
sound, ...), the model and version, dimension, numeric type, what text or state was embedded, `origin`
(made at the time, or derived later by a script) and `visibility`. Vectors live in one array file per
space-and-model with row order tied to the block's sequence number, not inline in rows; the journal holds only
the reference and a checksum. Adding a space is adding a file. Changing the embedding model is a new space
version, the old one kept until recall is verified on the new one.

**4.3 Richer than experience, with provenance.** A memory can be given embeddings the original moment never
had (re-read later, scene derived from the weather tuple, a felt state re-estimated). That is the founder's
point and it fits. The risk is that Du must never mistake a derived-later vector for something he perceived,
and must not be handed world truth he did not have (D-0434, the "no readout" rule). So `origin` and
`visibility` are mandatory on every embedding record, and Du-side reads see only what he may.

**4.4 Tiers are places.** Hot (recent, protected, replayed, high importance) stays in SQLite plus hot array
files. Cold moves to an archive volume (immutable `.jsondu` segments plus cold array files). The hot side keeps
a stub: id, tier, importance, a short gist, and the archive offset. Cold rows leave the retrieval pool and the
rumination pool. "Never thought about again" means excluded from both; a deliberate dig-out is a named,
costed read that counts as a replay and warms the row. Archive, not delete: deleting junk is a separate
founder decision (Q6).

**4.5 Backups follow tiers.** Archive segments are immutable, so they are copied once. The hot file gets
smaller, so each frequent backup gets cheaper.

**4.6 Rough sizing (estimate, unmeasured).** Non-cold fragments are about 106k. Their two embeddings at float32
are about 240 MB, against about 500 MB now; float16 would halve that again at some recall cost to be measured.
Text and tuples for cold rows leave the hot file too. Moments stop growing (687 MB today).

## 5. The tension with the plan as ruled

Sec 1 and D-0905 say `.jsondu` is **derived** from the existing stores until a Phase 4 ruling. A derived copy
adds bytes; it cannot shrink the database. Shrinking needs one store to become authoritative somewhere. The
cold archive is the least risky place to do that first: cold rows are not read by Du live, the converter's
checksums and round-trip test already guard them, and the hot file keeps stubs. That is a Phase 4-style
exception for one volume, so it needs the founder's ruling (Q2). Nothing here changes the lab-first rule.

## 6. Where it sits in the phases

A new **Phase 0c (lab, read-only, no live store touched)**:
1. Embedding identity: are `moments.emb` and the fragment `embedding` the same vector for the same thought?
2. Cold volume cost: size and conversion time of the 88k cold rows into a `.jsondu` archive volume plus array
   files, against the 304 MB they hold now.
3. Recall latency with vectors in an array file versus inline blobs, against the 250 ms budget (D-0453).
4. Quantisation: recall@k at float16 and int8 against float32 on a real query set.
5. Reader check on `light_events` and `shadow_events`.
Prerequisite, independent of the rest: a compressed copy of `data/moments.jsonl`, which has no copy anywhere
(F-5394).

## 7. Questions for the founder

1. Fold moments into the memory record and retire `moments.jsonl` after backfill and a verified backup (4.1)?
2. Make the cold archive the first volume that is authoritative rather than derived (sec 5)?
3. May derived-later embeddings and scene vectors be visible to Du at all, or only to the memory service (4.3)?
4. `light_events` and `shadow_events` (294 MB with embeddings): keep in the hot file, tier them, or retire?
5. Is some recall loss acceptable for float16 or int8 embeddings if Phase 0c shows it small?
6. Is cold storage forever, or may junk eventually be deleted?
