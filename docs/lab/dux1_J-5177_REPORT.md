# DuX1 J-5177: text-based moments-to-fragment join and fold dry run (lab, 2026-11-30)

Du stopped, serial run 14:05-14:15 NZDT. Scripts: `scripts/dux1/j5177_{guard,backup,join_fold}.py`. Raw numbers: `docs/lab/J-5177_data/`
(`join_results.json`, `samples.json` full text, `backup_verify.json`, guards, the volume + array file). DB work was on a COPY of
`data/memory/nascence.db` (+wal, shm), deleted afterwards. No `core` import, so no lab_env. Nothing committed, retired or edited.

## Live data unchanged
guard_before (14:05:25) vs guard_after: size, mtime_ns and sha256 identical for nascence.db (1,557,856,256 B, a488483c...),
-wal (767,481,872 B, d93372ba...), -shm (1,507,328 B) and moments.jsonl (750,308,475 B, 7433a799...). No leak.

## Backup (step 2)
`data/backups/moments_20261130_j5177.jsonl.gz` (new file, older backups untouched), 315,094,607 B gzip.
Covers the whole live file: 750,308,475 bytes, cut at last newline (file already ended on one), 82,630 lines.
sha256 of the byte range: `7433a7996067d71b6aa7853f47a98eea9511cfa6e2bb9dc6d4d8a3c2597f086e`. Decompressed bytes and hash equal the
hash written and a fresh re-read of the live range: verified. (The file did not grow since the 11-30 Phase 0c copy: same size and hash.)

## Join rule (exact)
Normalise: Unicode NFC; CRLF/CR to LF; every whitespace run to one space; strip. Case, punctuation, digits unchanged; no hashing of
meaning (strings compared whole). Group moments and fragments (all origins) by normalised text.
1 moment and 1 fragment: matched `text_unique`. Otherwise matched `time_tiebreak` only if exactly one text-equal fragment is within
300 s of the moment AND that fragment is within 300 s of exactly one text-equal moment. Everything else with text candidates: `ambiguous`,
kept standalone (conservative, never merged). Result is strictly one-to-one (asserted).

## Counts (82,630 moments, 200,715 fragments)
| class | moments |
|---|---|
| matched text_unique | 28,331 |
| matched time_tiebreak | 133 |
| **matched total** | **28,464 (34.4%)** |
| ambiguous (several text-equal candidates) | 302 |
| no fragment with the same normalised text | 53,864 |
| empty thought | 0 |
Matched fragments: 27,913 inner_thought, 551 system_note. Matched time gap: median 1.0 s, p95 6.0 s, max 212 s, none over 300 s.
Matched pairs whose `emb` equals the fragment `embedding` bit for bit: 28,464 of 28,464.
Unmatched fragments: 54,299 of 82,212 inner_thought (12 of them share text with some ambiguous moments); 172,251 of all 200,715.

## Against the older heuristics
- `own_moment_ts` (16,207 fragments, all find a moment): same text in 5,164 (32%). Where the text join decided, it agreed in 5,157 and
  disagreed in 0; 11,050 of the pairs point at a moment the text join could not match (different thought or truncated text).
- 300 s nearest inner_thought: of 28,464 text-matched moments, nearest agrees in 27,851 (97.8%), differs in 611, none in window for 2.
  The nearest fragment exists for 78,552 moments, so it would pair 50,090 more moments that have no same-text fragment.
- Moments with no inner_thought within 300 s: 4,078 (briefed 4,086; the 8-moment difference is the 300 s edge rule here, not checked
  further). 2 of them still match by text, 17 ambiguous, 4,059 have no text candidate.

## Why 53,864 do not match (important)
The moment's `thought` is a CUT copy of the fragment text. Of the unmatched moments with a fragment within 300 s, 49,325 have a thought
that is an exact leading prefix of that nearest fragment's text (about 220 chars, ending mid-word, e.g. "...own brittle th" against
"...own brittle thoughts."), 1,281 are other differences, 4,076 have no fragment in 300 s. A prefix rule was NOT used (not asked for,
and it changes what "same thought" means): see questions. Ambiguous cases are dominated by one repeated thought ("I have finished this
book...", 236 moments, fragments elsewhere) plus short phrases; see `samples.json` (20 rows: 8 no-candidate, 10 ambiguous, 2 empty none).

## Dry-run fold (step 5)
`docs/lab/J-5177_data/moments_fold.dux1` 110,046,934 B + `arr_moment_emb__moments_emb384.f32` 126,919,680 B (82,630 x 384 float32).
28,464 matched moments sit inside an EXPERIENCE/1 block `frag:<id>` (fragment id, timestamp, origin, content plus the whole moment);
54,166 are standalone MOMENT/1 blocks. Each moment keeps its own fields (ts, key, source, thought, affect, protoself, concern, level,
emb). The embedding goes to the array file only if float32 reproduces every double exactly (true for all 82,630; none inline).
Per line the volume stores field order, line ending (the file uses CRLF) and whether the line was written with ensure_ascii True
or False (18,231 lines are ensure_ascii False). 0 raw fallbacks.
**Verification**: every moment line rebuilt from volume + array file and compared with the live file's bytes and sha256:
82,630 of 82,630 identical, 0 mismatches, 0 bad checksum lines, 0 missing.

## Verdict: PASS for "the fold can be done without loss" (for moments as stored)
Rests on 82,630/82,630 byte-exact reproduction and 0 live-file change. It does not say the join is complete.

## What this does not show
- Only 34% of moments are folded into a fragment; 66% stay standalone because their text is a cut copy. The fold is lossless but
  does not yet deduplicate that majority (its `emb` and fields are stored twice: once there, once in the fragment's own row).
- Matched blocks carry only id, timestamp, origin, content of the fragment, not its other 25 columns or vectors; fragment_context and
  edges were not read into the volume. Not a full fragment conversion.
- Equal text means same thought only by assumption; 133 pairs used time. No manual check of matches. No recall test.
- Snapshot: Du stopped, copy of the DB, file pinned at 750,308,475 bytes; no concurrent writes, no incremental runs.
- Volume size 110 MB vs 750 MB source is mostly because the vectors moved to float32 (127 MB) and the json lost `emb` text; a gzip
  comparison and read latency were not measured.
- Similarity buckets for unmatched rows are an upper bound (quick_ratio); the prefix count is exact for rows with a fragment in 300 s.

## Questions for the founder
1. Prefix rule: join a moment whose thought is an exact leading prefix of one nearby fragment's text (about 49k more moments)? Needs a
   uniqueness rule and a length floor; ambiguity treatment should stay "keep standalone".
2. Duplicate texts (302 ambiguous, one text repeated 236 times): keep standalone (done here), or fold by nearest time only?
3. Should folding also take the fragment's other columns and vectors, i.e. a full fragment conversion?
