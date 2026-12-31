# scripts/dux1n: DuX1 native format N1, lab reader and writer (J-5950, step S1)

Built from `docs/reviews/jsondu_format_spec.md` section 4. Lab only: nothing in `core/` or `nodes/` imports it,
no live store is touched. The prototype `scripts/dux1/` is unchanged.

## Module map

| File | What it holds |
|---|---|
| `jcs.py` | RFC 8785 canonical JSON (copied from the prototype's `canon_jcs`); a record's text line |
| `model.py` | Spec 4.1: kinds, envelope, link ends, readings, `TypeRegistry` (`LINK_TYPE/1`), validator (V22 to V25 and the envelope rules), the Du rule, weight decay, constructors (`link`, `reading`, `member_link`, `text_block`, `revise`, `tombstone`) |
| `fmt.py` | Spec 4.2 bytes: tail header and frames, segment header / footer / trailer, `SEGMENTS`, the chain, blocked zstd streams, sets, the pair filter, vector files |
| `encode.py` | Text records to columns (`encode`), the segment file (`build_segment`), columns back to records (`render`) |
| `engine.py` | The reader: memory-mapped `SegmentUnit`, in-memory `TailUnit`, `Engine` (cur, admission, the five questions, as-of), and the merged cross-segment indexes held in memory (J-5951, deviation 27) |
| `views.py`, `duview.py` | The questions by id; `DuView` (no widening argument, attribute or method) |
| `lab.py` | `LabView`, `verify_volume`, `leak_test`. Never imported by the Du modules; a test checks `core/` and `nodes/` too |
| `writer.py` | `Writer`: lock, appends, group-commit fsync, seal with the round-trip check, crash recovery, proving journal |
| `textview.py` | `export_text`, `import_text`, `read_cold` |
| `prove.py` | The proving-period agreement checker (`check_volume`), one line to `text/check.log` |
| `convert.py` | Prototype volume to N1 (spec 4.7) |
| `measure.py` | The measurements below; output in `docs/lab/J-5950_data/measurements.json` |

Entry point: `from scripts.dux1n import open_volume`; `open_volume(path, "du" | "lab", registry=None, others=None)`.

## Tests

```
python -m pytest scripts/dux1n/tests -q        # 88 tests, about 40 s, pytest 9.0.3
```

Every test volume is in a temp directory. Proof conversion (3 real prototype volumes, 4.1 MB):
`docs/lab/J-5950_data/volumes/`, report in `docs/lab/J-5950_data/conversion_report.json`.

## Where this build deviates from the spec, or decides beyond it

Writer and tail
1. **The live tail is not kept as growable arrays.** A reader decodes the whole tail once through the same `encode`
   the seal uses and gets the same arrays and indexes as a segment, so one code path answers both. A view is a
   snapshot: reopen it to see later appends. Cost: the decode is repeated per open (measured below).
2. **Sealing is synchronous under the writer lock.** Appends wait during a seal; the new tail file is started at
   the commit, not before the build. Appends are written by the calling thread; only the timed fsync runs on a
   writer thread. A live door needs the background seal the spec describes.
3. **`SEGMENTS` truncation is limited to the last entry.** Spec 4.3.6 says truncate a short or failing entry. If a
   failing entry has whole entries after it, the writer refuses to open rather than orphan sealed segments.
4. **The seal-time leak test asks about an even sample of at most 5,000 ids first seen in the new segment**
   (`leak_ids`), not the whole volume. `prove.check_volume` runs it over every id. Reason: about 2 to 4 ms per id.
5. **A reading's `about` must already exist in the volume** unless it carries `vol`. Otherwise the pair filter of a
   segment could miss a reading written before its link.
6. Kind ownership per volume (V17) and the full V01 to V21 set are not ported; the envelope rules, V11, V12 and
   V22 to V25 are enforced. The prototype door's named questions and its five "unreachable" reasons are not ported.

Format details the spec left open
7. Absent `n` is stored as `0xFFFFFFFF` in `RD_N`. Absent `rev` (tombstone, checkpoint, quarantine) is 0.
8. For a set section (id 90) the footer `codec` field holds the set codec (1 row list, 2 packed bits).
9. `about.vol` has no column: it stays in `REST` as `{"about":{"vol":...}}` and is merged back on render.
10. `src` may be an object as well as a string (converted records keep the prototype's source object).
11. `rev`, `status`, `origin` are optional on tombstone, checkpoint and quarantine; `src` is required only on the
    seven defining kinds (the spec's own tombstone example has none of them).
12. A `vec` record needs its embedded record visible to be `du_ok` (stricter than 4.5 item 1).
13. `du_ok` for a link end looks at the latest revision of the end at write time, also when the end has a `pin`;
    the Du reader then checks the pinned revision itself.
14. The pair filter is skipped for the whole volume once any link has more than one revision (its ends may have
    changed); the exact path answers. The tail has no filter.
15. Section checksums are verified the first time a section is used, not at open. A damaged index column
    (`REC_RID`, `LINK_ROW`, a kind set) stops the volume opening with `SegmentDamaged(segno)`; a damaged body block
    raises on the read that needs it. `DuView` answers such a read as absent and logs a warning.
16. Vector files have a header checksum only; damage in their body is caught by `verify_volume` (content hash for
    f32, recomputation for q8). No similarity query is built: the files are written, rendered and verified.
17. Registry: `open_volume` loads `LINK_TYPE/1` blocks from a sibling `schema.dux1n` when none is passed. A reader
    of a tail without the registry relies on the writer's V11 check alone for `lab_only` types.
18. The dictionary is per volume: trained at the first seal with 10,000 or more `REST` items, reused after.
19. `LabView.history` and `record_at` return rows a quarantine set aside; no other call does.
31. **Du-view mask (J-5953, D-1473/D-1475; spec 4.5 item 1 rewritten).** Sources are declared with `model.source_block`
    in the schema volume; `space`, `vec`, `tombstone` and `checkpoint` records need no declaration. `LabView` and the
    converter are unchanged (converted volumes are all `lab`).

Converter (spec 4.7)
20. JSON `null` cannot be stored: a null object member is dropped and its pointer listed in `body._p0_nulls`; a
    null list item becomes `{"$null":true}`; an integer above 2^53 becomes a string (`body._p0_bigints`).
21. `at` is the conversion time (the prototype has none); the prototype's `times` is carried whole.
22. A `measure` or `assess` with no number and no vocabulary verdict, or whose target is free text, stays a
    `block` with `body._p0_kind` (all 27 real `measure` records). A `pattern` with fewer than two ends stays a block.
23. An id written again after its tombstone gets `~2` (ids are never reused); the old id is in `body._p0_id`.
24. An end found in another prototype volume gets `vol`. A link of an unregistered type is forced to
    `candidate` / `lab`, with the old status in `body._p0_status`.
25. `EMBEDDING/1` becomes `vec` only when the vector is inline; the prototype's sidecar array files are not read.
26. Anything the door refuses is written as a `P0_UNCONVERTED/1` block holding the original (0 in the proof run).

Reader indexes (J-5951)
27. **Three lookups use indexes merged across segments, held in memory and built on first use; nothing on disk
    changed.** As first built, id to rid, links on a record and readings on a record each walked every segment, so
    their cost grew with the segment count (spec 4.3.3 allowed 5 microseconds a segment; measured 40 to 50). The
    engine now builds one id dictionary (`_merge_ids`), one link table with a reverse index by rid (`_merge_links`),
    one readings-about index (`_merge_reads`) and a Du bit per sequence number (`_merge_duseq`) over all its units,
    tail included. An as-of view shares them. The per-segment code is kept and answers when `Engine.merged` is False,
    when a column a merged index needs fails its checksum (so deviation 15 holds: other segments still answer and
    the read that needs the damaged block raises), and for a link with an end in another volume.
    `tests/test_merged.py` holds the two paths to the same answers. Cost: about 105 bytes of memory per link and a
    build pause on the first lookup after opening (numbers in `docs/lab/J-5951_dux1n_benchmark.md`). Keeping these
    indexes on disk (a rebuildable sidecar, as spec 4.8 item 3 suggests for `cur`, or the merged segment of 4.3.5)
    would remove the pause; that is a format decision and was not taken here.
28. **A search of a u4 column casts the needle to u4 first** (`engine._find`). `np.searchsorted(column, x)` with a
    Python int or an int64 array copies the whole column to a common type on every call: 48 microseconds for
    100,000 entries, 1.7 ms for a million, against 1.3 microseconds. This was most of the cost of a lookup as first
    built and would have made converter-size segments (1,048,576 records) unusable.
29. **The pair filter is consulted only on the per-segment path.** With the merged link table the exact answer
    (links on a, links on b, readings on the shared links) costs 0.1 to 0.3 ms whatever the segment count; testing
    one filter per segment cost 0.5 ms at 20 segments. Deviation 14 (filter off once any link is revised) therefore
    no longer costs anything on the merged path. The filters are still written at seal.
30. `link_revised` at open is found by marking rids, not `np.unique` (which took 445 of 481 ms of an open at
    1.3 million records); opening and an as-of view dropped from about 370 and 165 ms to 24 and 9 ms there.

## Spec 4.8 open points, measured (2026-12-11, this machine)

| Point | Result |
|---|---|
| 1. Fresh reader's tail decode | **1.33 s at 65,536 records, 0.32 s at 16,384** (estimate was 0.2 s). A lookup on the decoded tail is about 70 microseconds. The estimate holds only at the 16,384 threshold |
| 2. zstd byte determinism | Identical bytes on repeat, with and without a reloaded dictionary; `train_dict` is repeatable. Check 2 compares stored bytes and passes |
| 3. `cur` | 8 bytes per rid; built in 15 ms for 300,000 rids (about 0.25 s at 5 million, extrapolated). Opening 5 segments takes 21 ms. No sidecar needed yet |
| 6. Dictionary | A dictionary trained on `tuples` lifts `tuples` from 13.1x to 16.0x and does nothing for `world` (12.8x to 12.9x) or `links`; `world`'s own dictionary gives 16.3x. One dictionary does not serve all volumes |
| 7. Pair filter | False positives 0.82% at 10.0 bits per key, 0.24% at 12.8, 0.03% at 19.1; 0.49% on real unread pairs. Within the 1% target |
| 4, 5, 8 | Not decided here (where live volumes sit, D-1473, timing of hidden against absent) |

Other numbers: append 88 microseconds per record without fsync; sealed lookups over 5 segments of 60,000 records:
links on a record 149 microseconds (Du view 237), readings 145, pair-read 217 to 355, fetch of 100 ids 592.
**A 65,536-record seal takes about 20 s, of which 14 s is the level-19 cold export** and 4.4 s the round trip.

J-5951 (2026-12-11) re-measured the lookups at 1 and 5 million links and changed the reader (deviations 27 to 30):
links on a record 35 microseconds (Du view 83) whatever the segment count, pair-read 96 to 354, a Du read of 20
records with their neighbour ids 4.7 ms. The lookup figures above are the reader as first built. Report:
`docs/lab/J-5951_dux1n_benchmark.md`; script `docs/lab/J-5951_data/bench.py`.

## Not built

Background seal, compaction, a roaring codec, a vector similarity query, cross-volume transactions, the live
write door. `zstandard` and `pyroaring` are not installed and are not used; `compression.zstd` (standard library)
and the spec's row-list / packed-bits sets are.
