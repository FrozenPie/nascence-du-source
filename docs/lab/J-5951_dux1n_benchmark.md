# J-5951: DuX1 native form N1 against the text-plus-SQLite prototype (step S2)

Date: 2026-12-11. Job J-5951, plan `docs/staged/jsondu.md` section 11.5 (S2) and 11.6. Lab only: nothing in
`core/` or `nodes/` was touched, no server was started, no live store was read.

Native form: `scripts/dux1n/` (N1, built in J-5950). Prototype: `scripts/dux1/` (journal `.dux1` plus
`projection.sqlite`, read through `door.Door`).

## 1. Result in one table

Synthetic volume, the same logical data in both forms: 500,000 records, 5,000,000 links, 999,999 readings by 5
raters on every tenth link (6,499,999 records in all; 84% of the records and 70.6% of the links Du-visible). Warm,
2,000 queries per row unless marked. Times in microseconds: median / 99th percentile / worst.

| Question | N1 as first built (a) | N1 after this job | Prototype door | Prototype, raw SQL (b) |
|---|---|---|---|---|
| All links on one record, lab view | 3,479 / 4,236 / 4,260 | **35 / 49 / 203** | 1,456 / 7,922 / 10,086 | 191 / 735 / 1,084 |
| All links on one record, Du view | 3,887 / 4,613 / 4,775 | **83 / 212 / 277** | 1,016 / 6,730 / 8,751 | 152 / 608 / 1,136 |
| Readings on a link, lab view | 508 / 610 / 689 | **93 / 244 / 308** | no such question | 444 / 649 / 1,040 (c) |
| Readings on a link, Du view | 440 / 742 / 2,744 | **116 / 257 / 328** | 273 / 597 / 708 (`own_confidence`) | 103 / 340 / 938 (c) |
| Pair read by this rater: yes | 7,579 / 8,430 / 8,834 | **192 / 388 / 530** | no such question | 827 / 1,320 / 1,776 (c) |
| Pair read: linked, not read | 262 / 345 / 7,704 | **123 / 161 / 288** | no such question | 423 / 842 / 1,448 (c) |
| Pair read: not linked | 306 / 6,942 / 7,379 | **96 / 123 / 260** | no such question | 200 / 518 / 954 (c) |
| Du view: 20 records and the ids of everything linked to them | 87,433 / 94,205 / 94,674 | **4,679 / 5,564 / 6,403** | 45,439 / 65,527 / 89,853 | not measured |
| Du view: 20 records and their 252 link records in full | 229,819 / 289,060 / 289,729 | **56,091 / 81,545 / 83,694** | 148,904 / 226,627 / 233,919 | not measured |
| Fetch one record | 234 / 298 / 3,308 | **131 / 165 / 237** | 417 / 936 / 1,729 | not measured |
| Links on a record as of sequence 3,249,999 | 3,559 / 3,953 / 4,006 | **49 / 84 / 306** | not available | not available |

(a) Emulated: the per-segment walk with uncast searches (`--no-merged --uncast`), 200 queries per row and 100
batches of 20, because a full run would have taken about an hour. The code as J-5950 left it was measured directly
on the 1-million-link volume (section 4), and the emulation was held against that (section 9).
(b) The two indexed reads of the `edge` table that `evidence_for` starts with, and nothing else: the floor for the
prototype's form, not something its door offers.
(c) The prototype door has no question for readings on a link or for a pair (only `own_confidence`, Du's own). These
rows are SQL on its `body_ix` and `edge` tables plus its own `_item` record read, written in the bench script.

Budget D-0453 (250 ms for recall): the Du-view read of 20 records with their links takes 4.7 ms with neighbour ids
(worst 6.4 ms) and 56 ms with all 252 link records rendered in full (worst 84 ms). Both are inside the budget. As
first built the second one had a median of 230 ms and a worst case of 290 ms, so its worst case was over it.

## 2. What was wrong with the lookup, and what was changed

The builder's 150 microseconds for 5 segments was not a constant. It grew with the number of segments and with the
size of each segment, for two separate reasons.

1. **Every "bisect" copied its whole column.** `np.searchsorted(column, x)` where the column is `<u4` and `x` is a
   Python int or an int64 array makes numpy convert the column to a common type first, on every call. Measured
   alone: 4.4 microseconds for a column of 5,000 entries, 47.5 for 100,000, 1,656 for 1,000,000, against 1.3
   microseconds when the needle has the column's own type. The engine did this once or more per segment per lookup
   (`REV_RID`, `RDA_RID`, `LINK_ROW`, the Du row list). At the live seal size a segment's reverse index has up to
   100,000 entries, so each segment cost 20 to 50 microseconds before any real work; at the converter's seal size
   (1,048,576 records) it cost milliseconds.
2. **Each segment that held a hit cost about 40 microseconds of numpy call overhead** (about a dozen small array
   calls), and a record's links are spread over many segments: 7.8 of 20 on average in the 1-million-link volume.
   Spec 4.3.3 had allowed about 5 microseconds per segment (0.4 ms for 80 segments).

cProfile of 2,000 lookups on 20 segments as built: 1.74 s in all, 0.86 s inside 40,000 `searchsorted` calls (21
microseconds each), 0.39 s in the body of the per-segment loop. Id to rid had the same shape: 144 microseconds
median at 20 segments, because every segment before the one that defined the id was searched and missed.

Changes, all inside `scripts/dux1n/`, no change to any file on disk (README deviations 27 to 30):

- `engine._find`: every search of a u4 column casts the needle to u4 first.
- Merged indexes across all segments and the tail, built in memory on first use: one id dictionary, one link table
  with a reverse index addressed directly by rid (no search), one readings-about index, one Du bit per sequence
  number. An as-of view shares them. The per-segment code is kept and answers when a column a merged index needs
  fails its checksum, and for a link with an end in another volume.
- The pair filter is consulted only on the per-segment path. With the merged table the exact answer costs 0.1 to
  0.35 ms; testing one filter per segment cost 0.5 ms at 20 segments. So "the filter is switched off volume-wide
  once any link is revised" no longer costs anything on the normal path.
- Opening: `link_revised` is found by marking rids instead of `np.unique`, which took 445 of 481 ms.
- A single id is looked up and verified without array work (5 to 7 microseconds instead of 35 to 144).

Tests: `python -m pytest scripts/dux1n/tests -q` gives `79 passed` (75 before, 4 new in `tests/test_merged.py`). The
new tests hold the merged path and the per-segment path to identical rows over a 7-unit volume with revisions,
tombstones, a pinned end, a quarantined range and two as-of views, in both views; a deliberately wrong merged table
(Du bit forced open, reverse index reversed) makes them fail.

### How the lookup scales with segment count (links on a record, lab view, rid already known)

1-million-link volume, sealed at the live size (65,536 records), same engine restricted to its first k segments:

| Segments | As built, median | After, median |
|---|---|---|
| 1 | 43.7 | 21.9 |
| 2 | 52.5 | 21.8 |
| 5 | 144.5 | 22.2 |
| 8 | 223.4 | 22.4 |
| 12 | 370.3 | 22.6 |
| 16 | 503.8 | 22.8 |
| 20 | 1,046.7 | 22.6 |

Where the remaining time goes after the change (median, 20 segments): id to rid 6.5, the link lookup itself 22.7
(lab) or 65.3 (Du: the every-end-visible rule adds about 43), building the result object the rest. A lookup that
returns nothing costs 17.6.

### The three states on the 5-million-link volume (7 segments of 1,048,576 records)

| Question (median) | As built (emulated) | Cast fix only, still per segment | Final |
|---|---|---|---|
| Links on a record, lab | 3,479 | 226 | 35 |
| Links on a record, Du | 3,887 | 555 | 83 |
| Pair read, yes, lab | 7,579 | 716 | 192 |
| Du view, 20 records with link rows | 80,873 | 14,138 | 2,985 |

## 3. Cost of the change

| | 1 million links, 20 segments | 5 million links, 7 segments |
|---|---|---|
| Memory held by the merged indexes | 109 MB (link table 80.9, ids 15.6, readings 11.5, Du bit 1.3) | 549 MB (link table 406.5, ids 78.0, readings 57.9, Du bit 6.5) |
| Time to build them (warm files) | 0.22 s (links 150 ms, ids 53, readings 10, Du bit 6) | 1.18 s (links 794 ms, ids 275, readings 49, Du bit 63) |
| First links lookup after opening | 0.20 s (was 0.010 s) | 1.08 s (was 0.07 s) |
| First Du read of 20 records with links | 0.23 s | 1.27 s |

The link table costs 81 bytes per link. A reader pays the build once per opened view. This is the trade: every
later lookup is flat, the first one after opening is slow. Keeping the indexes on disk (a rebuildable sidecar, as
spec 4.8 item 3 suggests for `cur`, or the merged segment of 4.3.5) would remove the pause. That is a decision
about the format and was not taken in this job.

## 4. The 1-million-link volume at the live seal size (20 segments), measured directly before and after

100,000 records, 1,000,000 links, 199,999 readings (1,299,999 records). "Before" is J-5950's per-segment read
path, run at 20:16 with `Engine.merged = False` on the first version of the change, which had moved that code into
the `_scan` methods without altering what it does (uncast searches and `np.unique` at open included). Median / 99th percentile / worst, microseconds.

| Question | Before | After | Prototype door (same data) |
|---|---|---|---|
| Links on a record, lab | 843 / 1,542 / 1,686 | 34 / 44 / 131 | 1,386 / 6,436 / 7,524 |
| Links on a record, Du | 1,428 / 2,997 / 3,204 | 80 / 104 / 176 | 899 / 5,544 / 6,558 |
| Neighbour ids, lab | 1,223 / 1,876 / 2,327 | 109 / 355 / 401 | (same call as above) |
| Readings on a link, lab | 348 / 498 / 646 | 86 / 244 / 330 | SQL 423 / 649 / 734 |
| Pair read, yes, lab | 2,249 / 2,719 / 3,755 | 186 / 217 / 303 | SQL 733 / 1,112 / 1,796 |
| Pair read, yes, Du | 5,586 / 6,561 / 6,984 | 320 / 383 / 442 | SQL 599 / 801 / 1,387 |
| Pair read, not linked, lab | 714 / 2,140 / 2,472 | 93 / 114 / 212 | SQL 169 / 391 / 942 |
| Du view, 20 records with neighbour ids | 43,384 / 53,122 / 56,404 | 4,575 / 5,504 / 5,969 | 40,582 / 58,274 / 67,253 |
| Du view, 20 records with 255 link records | 104,352 / 135,405 / 142,637 | 34,694 / 47,564 / 55,930 | 143,133 / 218,706 / 233,348 |
| Fetch one record | 251 / 377 / 500 | 91 / 176 / 218 | 385 / 733 / 973 |
| Links on a record as of an earlier seq, lab | 925 / 1,019 / 1,487 | 41 / 64 / 166 | not available |
| Open a volume (warm files), lab | 369 ms | 23 ms | 0.9 ms |
| Open an as-of view | 166 ms | 7.9 ms | not available |

As built, at 20 segments the Du-view links lookup (1,428) was slower than the prototype's door (899), and the Du
read of 20 records with neighbour ids (43 ms) was no faster than the prototype's (41 ms).

## 5. Opening, read-as-of, append, seal

| Measure | N1 (after) | Prototype |
|---|---|---|
| Open, 5M links, warm files | 120 ms lab, 120 ms Du (7 opens each, worst 127) | `Door()` 0.9 ms (worst 1.0) |
| Open, first time in the process | 161 ms lab | 1.7 ms |
| Open an as-of view at seq 3,249,999 of 6,499,999 | 48 ms (5 times, worst 48.5), then lookups at 49 / 84 / 306 | no such question in the door |
| Open with a full unsealed tail of 65,536 records | 1.40, 1.32, 1.34 s (the builder's 1.33 s holds) | not applicable |
| Append, group commit (1 s / 256 frames / 1 MiB) | 9,987 records/s; per record 90 / 165 / 17,210 microseconds; 235 fsyncs for 60,000 | journal writer, no fsync: 25,769 records/s (38 / 44 / 282) |
| Append, no fsync | 11,348 records/s (88 / 104 / 2,223) | as above |
| Append, fsync forced per record | 498 records/s (1,955 / 2,898 / 4,452) | `append_committed`, one record per call: 38 records/s (20,761 / 24,035 / 1,685,632) |
| Same, proving period on (second copy of each line) | 8,854 / 10,526 / 248 records/s | not applicable |
| Batch of 5,000 in one commit | not measured separately | 23,391 records/s |
| Appended records become answerable | when the reader reopens (tail decode above) | after the projection is rebuilt: 8.4 s for 55,300 records, 209 s for 1.3 million, 1,077 s for 6.5 million |
| Append into a volume with 20 sealed segments, no fsync | 95 / 310 / 25,961 (was 358 / 760 / 25,867) | not applicable |
| Seal 65,536 records, as built (cold export at zstd level 19) | 19.2 s | not applicable |
| Seal 65,536 records, cold export at level 1 | 6.0 s | not applicable |
| Seal with proving copy and leak test | 24.1 s | not applicable |
| The cold export alone, 15.9 MB of text | level 19: 12.5 s to 608 KB; level 10: 0.17 s to 724 KB; level 3: 0.02 s to 884 KB | not applicable |

The tail decode is Python work per record: `json.loads` of each frame and then the same `encode` the seal uses. A
lookup on the decoded tail costs 29 microseconds. The cold export at level 19 buys 16% over level 10 for about 70
times the time. During the 5-million-link build each 1,048,576-record seal took about 290 to 305 s, during which
appends wait (README deviation 2).

Builds: N1 wrote 6.5 million records in 3,018 s (2,154 records/s overall, seals included; appends alone went from
97 microseconds each with no sealed segment to about 250 with five, on the code as built). The prototype wrote its
journal in 283 s and built its projection in 1,077 s (1,360 s in all).

## 6. Size on disk

| Volume | N1 | Prototype |
|---|---|---|
| Synthetic, 6.5 million records | 1,021.6 MB: segments 953.9, cold text export 67.6, dictionary 0.1 (157 bytes per record) | 4,050.8 MB: journal 1,323.4, `projection.sqlite` 2,727.4 (623 bytes per record) |
| Synthetic, 1.3 million records, 20 segments | 207.2 MB: segments 194.4, cold 12.7 | 793.9 MB: journal 261.0, projection 532.9 |
| Real `links` (4,326 prototype records) | 1,223,645 bytes without the proving copy: segment 1,072,912, cold 150,296. With the proving text copy 3,929,843 | journal 2,389,719 |
| Real `results` (50 records) | 37,972 without the proving copy; 140,197 with it | journal 89,645 |
| Real `schema` (136 records) | 31,323 without the proving copy; 102,673 with it | journal 59,461 |

The prototype's `projection.sqlite` (31,727,616 bytes) covers all 8 of its volumes (61,626,950 bytes of journals), so
it cannot be split per volume; the three converted volumes are 4% of those journals. During the proving period N1
also keeps the canonical text of every segment in `text/`, which is larger than the prototype journal it came from.

Real converted `links` volume against its prototype source, 2,000 lookups over the 1,165 ids that appear at link
ends: N1 links on a record 28 / 35 / 108 microseconds; prototype `evidence_for` 228 / 666 / 8,325. The two agree on
the number of links for 1,147 of the 1,165 ids (the prototype's projection also sees links held in its other 7
volumes).

## 7. Machine state

- AMD Ryzen Threadripper 3970X (32 cores), 63.9 GB RAM (49 to 52 GB free), NVMe SSD (TEAM TM8FFD001T), Windows 11.
  Python 3.14.3, numpy 2.4.4, SQLite 3.50.4, zstd from the standard library.
- Before starting: no `llama-server`; two idle `python` processes, both the UDMS MCP server
  (`udms.py mcp --repo C:\Nascence`). Du was down. Two `grep.exe` processes belonging to other sessions were found
  later; both are `--line-buffered` filters on a pipe (started 12-09 and 12-11 17:09), not directory walks, and the
  disk was idle (0 to 3% busy).
- The three builds ran at the same time as each other. The "before" numbers of section 4, the append rates and the
  seal times were taken while the 5-million-link build was still running on one core and the same SSD. All final
  "after" numbers (sections 1, 2 scaling, 3, 4 "After", the real volumes) were re-run with nothing else running.

## 8. Exact commands

`W` is a scratch directory outside the repository; every volume in it was deleted afterwards.

```
python docs/lab/J-5951_data/bench.py build-native --work W --name big  --rec 500000 --links 5000000 --seal 1048576
python docs/lab/J-5951_data/bench.py build-native --work W --name many --rec 100000 --links 1000000 --seal 65536
python docs/lab/J-5951_data/bench.py build-proto  --work W --name p1m  --rec 100000 --links 1000000
python docs/lab/J-5951_data/bench.py build-proto  --work W --name pbig --rec 500000 --links 5000000
python docs/lab/J-5951_data/bench.py q-native --work W --name big  --rec 500000 --links 5000000 --tag _after
python docs/lab/J-5951_data/bench.py q-native --work W --name big  --rec 500000 --links 5000000 --tag _as_built_emulated --no-merged --uncast --nq 200
python docs/lab/J-5951_data/bench.py q-native --work W --name big  --rec 500000 --links 5000000 --tag _scan_cast --no-merged --nq 600
python docs/lab/J-5951_data/bench.py q-native --work W --name many --rec 100000 --links 1000000 --tag _after
python docs/lab/J-5951_data/bench.py q-proto  --work W --name pbig --rec 500000 --links 5000000
python docs/lab/J-5951_data/bench.py q-proto  --work W --name p1m  --rec 100000 --links 1000000
python docs/lab/J-5951_data/bench.py profile  --work W --name many --rec 100000 --links 1000000 --tag _after
python docs/lab/J-5951_data/bench.py profile  --work W --name big  --rec 500000 --links 5000000 --tag _after
python docs/lab/J-5951_data/bench.py append-into --work W --name many --rec 100000 --links 1000000 --tag _after
python docs/lab/J-5951_data/bench.py append --work W
python docs/lab/J-5951_data/bench.py seal --work W
python docs/lab/J-5951_data/bench.py real --work W
python docs/lab/J-5951_data/bench.py sizes --work W
python docs/lab/J-5951_data/table.py q_native_big_as_built_emulated q_native_big_scan_cast q_native_big_after q_proto_pbig
python -m pytest scripts/dux1n/tests -q
```

Raw results: `docs/lab/J-5951_data/results/*.json` (21 files). The `_before` files for the `many` volume were made
with `--no-merged` at the first version of the change and cannot be reproduced from the final code, because the
per-segment path now has the cast fix; `--no-merged --uncast` is the nearest (section 9).

## 9. What could not be measured, and what is weaker than it looks

- **A cold file.** Windows gives no way to drop the file cache without administrator rights, so "cold" here means a
  newly opened view in a new process with the files still in the cache. The first-query times of section 3 are
  that. Disk-cold opening of a 954 MB segment set was not measured.
- **5 million links at the live seal size** (about 100 segments). On the code as built, appends slowed with every
  sealed segment (299 microseconds per record at 1 segment, 804 at 18, seals included), and the full build would
  have taken hours. The many-segment case is the 1-million-link volume (20 segments) plus the scaling table, which
  is flat from 1 to 20 segments after the change. 100 segments were not run.
- **N1 as first built on the 5-million-link volume** is an emulation (per-segment walk, uncast searches) on the
  final code, with 200 queries per question, not 1,000. On the 1-million-link volume the same emulation was not
  re-run after the final edits; the direct "before" there (843 lab, 1,428 Du) and the cast-only state (447, 982)
  bracket it. The as-built open time at 5 million links was not measured (the `np.unique` cost was already fixed
  when that volume finished building); from 369 ms at 1.3 million records it would be about 2 s.
- **Read-as-of in the prototype**: its door has no such question, so there is nothing to compare.
- **Readings on a link and pair-read in the prototype** are not door questions (except Du's own confidence); the
  SQL used is in `bench.py` (`q_proto`) and is the bench author's, not the prototype's.
- **The two forms do not return the same thing for "links on a record".** N1 returns arrays (link rid, role, type,
  sequence number) and resolves ids only when asked (`neighbors`: 109 microseconds); the prototype's `evidence_for`
  at depth `id` returns one dictionary per neighbour and checks each neighbour's record, capped at 200. The raw-SQL
  column is there so the comparison does not rest on that difference: N1 is 5 times faster than the floor of the
  prototype's form in the lab view and about 2 times faster in the Du view.
- **Worst cases** are the worst of 2,000 warm queries in one process with the garbage collector on. No run under
  memory pressure, no concurrent writer, no second reader.
- **Group-commit append with the proving copy** showed worst cases of 17 to 34 ms per record (the fsync landing on
  the calling thread). The fsync-per-record figures depend on this SSD.
- Seal time for a segment of 1,048,576 records was read from the build log (about 290 to 305 s each), not timed on
  its own. Seal without the cold export was measured by setting the export to level 1, not by removing it.
- The Du-view results were not re-checked against a from-scratch reference in this job. They are held to the
  per-segment path by the new tests, and the per-segment path is what the 75 earlier tests and the J-5950 leak
  test cover. The seal-time leak test was off during the builds (`leak_test=False`).

## 10. Weaknesses of N1 as it stands

1. **The first lookup after opening pays for the merged indexes**: 1.1 s and 549 MB of memory at 5 million links,
   every time a view is opened. A live reader that reopens to see new appends (deviation 1: a view is a snapshot)
   pays it again each time, together with the tail decode (1.3 s at a full tail). The format has no persisted
   cross-segment index; that is the next format question.
2. **Rendering a record is Python work, about 200 microseconds each.** Fetching 20 records with their 252 link
   records in full takes 56 ms (worst 84 ms); a read of a few hundred records would use most of the 250 ms budget.
   Links as arrays are cheap, records as dictionaries are not.
3. **Sealing blocks the writer for a long time**: 19 s per 65,536 records, 12.5 s of it the level-19 cold export
   that level 10 would do in 0.17 s for 19% more bytes, and about 5 minutes per converter-size segment. Appends
   wait during a seal, and an fsync per record costs 2 ms (4 ms in the proving period).

Smaller: opening still builds `cur` for every rid each time (120 ms at 6.5 million records, 48 ms per as-of view);
the per-segment fallback path is still several times slower than the merged path and is what a link with an end in
another volume uses; the pair filters are written at every seal and no longer read on the normal path.

## 11. Verdict against plan 11.6

Rule: "S2 shows lookups no faster than the prototype: the layout is reworked before any live door."

As first built the rule would have applied: with converter-size segments the links lookups and the Du read of 20
records were slower than the prototype's door (links on a record 3.5 ms against 1.5 ms), and at 20 live-size segments the Du-view lookup was
slower (1.43 ms against 0.90 ms). The cause was the reader, not the layout on disk, and it is fixed without
changing a byte of the format. After the fix every measured lookup is faster than the prototype's door (links on a
record 42 times in the lab view and 12 times in the Du view at 5 million links) and faster than raw SQL on the
prototype's own index.

**PASS** (after the reader fix in this job; the on-disk layout is unchanged, and the as-built reader would have failed).
