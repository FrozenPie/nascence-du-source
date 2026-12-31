# DuX1 against Lance, XTDB, Iceberg, RocksDB, Arrow/Parquet (J-5179, 2026-11-30)

Reading only, no rewrite. D-0905 stands (text journal plus SQLite, measure first). Public pages read 2026-11-30: lance.org table and transaction specs, docs.xtdb.com 2.x concept pages, iceberg spec, RocksDB MANIFEST wiki, Parquet metadata page.

## Already in the plan (not missing)
Per-volume `seq`, per-record `sum`, header, append-only (SPEC L36, L103); run manifest with counts, seq ranges, digest, completed marker (amendments rows 3.4); quarantine of incomplete segments (plan 6c); projections report snapshot/seq/stale (row 3.7); payload versions with carry-through (row 3.3); tombstones; embedding records with space, model, version, dimension, dtype, origin (memory-tiers 4.2).

## Per project

**Lance (table spec).** Held: immutable versioned manifest listing schema, fragments, version number, index pointer, writer, reader/writer feature flags, transaction file; fragment = row partition with optional deletion file (Arrow IPC for sparse, Roaring for dense) so deletes never rewrite data; fields have unique integer ids, add-column appends files, dropped ids are tombstoned (-2) and never reused (`max_allocated_field_id`); commit by put-if-not-exists on the manifest, retry with rebase via stored transaction files.
Borrow: (1) reader/writer feature flags in the header, so an old reader refuses cleanly rather than misreads; (2) field ids that are never reused, for the `schema` volume; (3) the transaction file idea is what our run manifest plus quarantine range already is, so nothing new there. Leave: fragments, Roaring deletions, object-store commit, binary files, vector index (D-0905; our tombstone is the deletion file). Physical spec: header gains a feature-flags field (change 2). Nothing else.

**XTDB.** Held (2.x docs): four temporal columns `_system_from/_system_to/_valid_from/_valid_to` (closed-open), system time automatic, valid time user-set for backfill and out-of-order data, updates are new versions never overwrites; single-writer, serial deterministic transactions, atomic, mid-transaction writes invisible. NOT confirmed by the pages fetched: an "immutable log as source of truth" and "independent indexes rebuilt from it". The 2.x concept pages do not describe the log, recovery or index derivation (they describe column-oriented object-store blocks and a temporal index). Those claims are true of XTDB 1.x from memory, but unverified here.
Borrow: the two-clock discipline. Our typed times (plan 3.2-3.6) and `seq` already separate "when it happened" from "when we wrote it"; make explicit that `seq`/written-time is the system axis and never edited, and a backfilled fact carries only a valid-time field. Also single writer per volume (already: lock file, plan 6c). Leave: engine, temporal index, blocks. Physical spec: no change; one sentence in SPEC naming the two axes.

**Iceberg.** Held: snapshot = table state at a time; manifest list -> manifests -> data files; commit by atomically swapping the table metadata pointer, optimistic retry; each commit gets the next sequence number; columns matched by field id so rename and reorder are safe; format-version v1/v2/v3 with new features (deletion vectors, row lineage) only in higher versions. (Only first 200k of 357k read.)
Borrow: `format_version` integer on the header; field ids as in Lance. Pointer-swap we already have. Leave: partitions, metrics, manifest lists. No physical change beyond the header version.

**RocksDB.** Held: MANIFEST is a log of version edits, CURRENT points at the live manifest; on growth a new manifest with a full snapshot is written, CURRENT updated and the file system synced, only then old manifests purged; "atomic group" = a set of edits applied entirely or not at all; the file system is not trusted for consistency after a crash. WAL recovery modes are not on the page read.
Borrow: ordering rule "write and sync the data, then the pointer, then delete the old" and atomic groups (our run segment plus closing checkpoint is the same). Our SPEC does not state sync order or fsync. Leave: LSM, compaction, WAL. Physical spec: add the sync order (change 1).

**Arrow / Parquet.** Held (thinly): Parquet metadata is a Thrift `FileMetaData` structure (TCompactProtocol); the page read did not cover footer, checksum, magic bytes or stats, which I know from general knowledge, not from this fetch.
Borrow: self-describing typed array header (dtype, dimension, row count) for the vector file. Leave: Parquet, Thrift (D-0905). No physical change.

## Cross-cutting
- Snapshots/manifests: plan matches the shared pattern; gap is only a version/feature field.
- Transaction order: gap is fsync and directory-sync order, not stated; no test kills a writer between data flush and checkpoint line.
- Vector metadata: record lacks normalisation, distance metric, generated time, source id (4.2 has model, version, dimension, dtype, origin). Lance's vector-index page 404'd, so Lance's own list is unverified.
- Old readers: no header-level "refuse if feature unknown".
- Portability: text lines are far more portable than Lance or Parquet, but `sum` uses an ad hoc canonical form (SPEC L104); RFC 8785 is cited in amendments but not adopted or excluded. A third party cannot reproduce checksums for floats or non-ASCII.

## At most five spec changes (each additive, none a rewrite)
1. **Sync order (RocksDB).** SPEC states: flush and fsync the segment, then write and fsync the closing checkpoint line, then fsync the directory; never the reverse. Test: kill a writer at each of the three points (fault-injecting wrapper); every case reloads to the previous complete checkpoint with the orphan range quarantined, none loses a committed record.
2. **Header `format_version` and `requires` feature list (Lance, Iceberg).** Reader refuses a volume whose `requires` names an unknown feature, with a named error. Test: fixture volume with `requires:["x9"]`; the loader returns refusal, not partial data; a v1 volume still loads.
3. **Embedding record completeness (Lance, Arrow).** Add `normalised` (none/L2), `metric`, `generated_at`, `src` (block id and seq of the embedded text) to memory-tiers 4.2, plus dtype, dimension, row count in the array-file header. Test: validator rejects an embedding record missing any field; two embeddings of one block under different models both load and the recall door picks by named space.
4. **Canonical checksum rule written down (portability).** SPEC fixes the byte form (UTF-8, sorted keys, no spaces, numbers as shortest decimal, `\u` escapes rule) or adopts RFC 8785 outright, with published test vectors. Test: a 40-line stdlib-only script, no repo imports, recomputes every `sum` in a fixture volume including floats and non-ASCII and matches.
5. **Never-reused field ids in the `schema` volume (Lance, Iceberg).** Each field gets an integer id; a dropped id is tombstoned and never reissued; readers match by id. Test: rename a field and drop another in a v2 payload; v1 records still read by id; reissuing a dropped id fails the validator.

## GPT claims that did not hold or are unverified
- Unverified: XTDB's immutable log as source of truth with independent indexes. The 2.x docs fetched do not say it (1.x did, from memory only). Do not cite XTDB for crash recovery.
- Unverified: Lance vector index metadata (metric, dimension). The vector-index page 404'd; the table spec defers to it.
- Partly overstated: "Lance-style fragments/deletion files" as something to adopt. They exist, but solve object-store-scale rewrites, which D-0905 says we have not measured. Our tombstone record already does the job.
- Not checked: Parquet footer/checksum, RocksDB WAL modes (pages did not show them).
- Held: Lance versioned immutable manifests, fragments, deletion files, field-id schema evolution, transaction files; XTDB bitemporal columns and single writer; Iceberg snapshots, manifests, atomic pointer swap, field ids; RocksDB MANIFEST/CURRENT ordering.
- GPT implying the plan lacks manifests, seq numbers, tombstones or projection staleness: those exist.
