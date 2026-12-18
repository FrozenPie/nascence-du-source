# DuX1 J-5221: moment key reconciliation, the 32% against the 100% (lab, 2026-11-30)

Du stopped (log ends "Nascence shutting down." 12:43; unchanged at start and end). Read-only on COPIES of `nascence.db`, `-wal`, `-shm`,
`moments.jsonl` (scratchpad `w/`, copy sha256 equal to live). No `core` import, no model call, stored vectors only, nothing converted into
`docs/lab/dux1_phase0/volumes`, nothing committed or folded. Scripts `scripts/dux1/j5221_*.py`; data `docs/lab/J-5221_data/`
(`reconcile_result.json`, `m1_identity_rerun.json`, `era_result.json`, `gaps_result.json`, guards).
Labels: **[measured]** counted by the scripts here; **[inferred]** my reading; **[not checked]**.

## Live data unchanged [measured]
`guard_before` (20:19) against `guard_after`: size, mtime_ns and sha256 identical for nascence.db (a488483c...), -wal (d93372ba...), -shm
(d694d858...), moments.jsonl (7433a799...), world_substrate.json, dream_log.jsonl, co_recall_ledger.jsonl. These are the same hashes as
Phase 0c and J-5203, so all four studies read the same bytes.

## The answer in four lines
1. **The 32% was never a measure of "same thought".** It is the share of the 16,207 own-key pairs whose moment text is NOT cut. Moment
   thoughts are cut at 220 characters in all but the newest 2,048 rows [measured]; 11,043 of the 16,207 key pairs (68.1%) are a cut
   moment against a longer fragment. All 11,043 are true prefixes of the fragment text; zero pairs are different thoughts [measured].
2. **The 100% (J-5209) is right for the join** and its test (equal, or moment text is a 20+ character prefix of the fragment) is the correct one
   for these pairs. J-5209's guess that the 32% counted bit-identical embeddings is nearly but not exactly right: 5,164 bit-identical,
   5,152 strict-equal text, 12 whitespace-only differences [measured].
3. **Phase 0c's own "22,826 of 22,826" is true by construction**, not a finding about the join (see section 3).
4. `own_moment_ts` is a safe thought-to-fragment key where it exists (16,207 moments, 19.6%). Phase 0c's "NOT a safe key, must join on text"
   rested on the strict-equality test and is withdrawn for those pairs. It does not reach the other 66,423 moments.

## 1. The reconciliation table (same pairs, one script, `j5221_reconcile.py`)
Pair sets, all counted over the one load: **OWN** = fragments with `own_moment_ts` resolved to the moment with that exact ts (16,207; every value
resolves to exactly one moment, 16,207 distinct moments, 16,207 distinct fragments). **MTS** = fragments with `fragment_context.moment_ts`
resolved the same way (28,947; 16,216 distinct moments). **PREFIX** = the J-5203 prefix rule rerun over all 82,630 moments (77,799 matched,
= 16,134 that are also in OWN + 61,665 beyond). Counts are pairs.

| # | match type | OWN 16,207 | MTS 28,947 | PREFIX 77,799 (in OWN 16,134 / beyond 61,665) |
|---|---|---|---|---|
| 1 | exact timestamp (key value equals the moment ts) | 16,207 | 28,947 (key resolves; see note) | 16,134 (the fragment's own key equals the moment ts); 61,665 carry no key |
| 2a | exact text, strict (`strip()` equal, Phase 0c's test) | 5,152 (31.79%) | 1 | 28,298 (5,112 / 23,186) |
| 2b | exact text after whitespace normalisation | 5,164 (31.86%) | 1 | 28,324 (5,123 / 23,201) |
| 3 | prefix text (moment text is a true prefix of the fragment) | 11,043 (68.14%), all raw length 220 | 8 (6 cut at 220, 2 not) | 49,475 (11,011 / 38,464) |
|   | neither equal nor prefix | 0 | 28,938 | 0 (by rule) |
| 4 | bit-identical embedding | 5,164 | 1 | 28,325 (5,123 / 23,202) |
|   | not bit-identical, cosine median | 11,043, 0.971 (min 0.640) | 28,946, 0.452 | 49,474, 0.970 (min 0.592) |
| 5 | same thought established by another source | see 5 below | see 5 below | see 5 below |
| 6 | ambiguous or duplicate | see 6 below | see 6 below | see 6 below |

Cross-tab (OWN) [measured]: strict-equal text with bit-identical vectors 5,152; whitespace-only difference with bit-identical vectors 12;
true prefix with different vectors 11,043. Equal text and identical vector coincide exactly; no pair has one without the other. Same for PREFIX
except 1 true-prefix pair that is bit-identical (not examined).
Note on row 1 for MTS: `moment_ts` resolves exactly and uniquely to a moment row (28,947 of 28,947), but to the wrong thought: only 9 of
28,947 fragments carry the text of the moment they point to (1 equal, 8 prefix), 28,938 do not [measured]. See 4.

**5. Same thought by another source.**
- *Writer-side stamp.* `own_moment_ts` is written by `stamp_own_moment` (`core/memory/store.py:378`) right after `core.moment.record` returns
  the bound ts (`nodes/inner_monologue_node.py:6539-6546`; `record` returns `round(time.time(), 1)` at `core/moment.py:126`). It is the only
  source of identity that does not come from text or time. It covers 16,207 fragments. The prefix rule agrees with it on 16,134 and
  contradicts it on **0**; no fragment matched by the prefix rule beyond the key carries a key to a different moment (0 of 61,665) [measured].
  For the 73 key moments the prefix rule leaves out (56 forward-ambiguous, 12 reverse-ambiguous, 4 time-conflict, 1 under 20 characters), the key
  fragment is among the text candidates in 68 of 68 ambiguous cases [measured].
- *Order.* For the 16,206 fragments that carry both keys, `moment_ts` points at the row immediately before the own moment in 16,203 and 2 to
  5 rows earlier in 3 [measured]. This turns F-6065's "the moment the fragment was stored during" from a reading into a measured pattern
  (median own-minus-previous 29.6 s).
- *`level` stamp.* `fragment_context.level` equals the moment's `level` in 15,070 of 16,207 OWN pairs (93.0%), 72,107 of 77,784 PREFIX
  (92.7%; 57,103 of 61,650 beyond the key, 92.6%), 12,086 of 28,947 MTS (41.8%), against 31 of 16,172 (0.2%) for random pairs of the same
  fragments (seeded control) [measured]. [inferred] It supports "same cycle or an adjacent one": the level is read from a shared slow
  signal, so it cannot separate two neighbouring thoughts. It is evidence of adjacency, not identity.
- *Time.* |fragment timestamp - moment ts|: OWN median 1.77 s, p95 6.97 s; PREFIX median 1.04 s, p95 6.08 s, max 118 s; MTS median 27.8 s,
  p95 2,967 s [measured]. In OWN, 10 pairs are over 120 s apart and 3 over 900 s (max 509,577 s), all inner thoughts, while
  `fragment_context.tuple_ts` is within 325 s of the moment for every pair [measured]. [inferred] These 3 to 10 are a dedup hit: the key marks this
  cycle but the fragment row is an older one with the same text (the residual case documented at `core/memory/store.py:343-346`).
- *Not available:* no writer-side source exists for the 61,665 pairs beyond the key. Other candidate sources (geometry_census snapshots keep
  `thought[:120]`; co_recall_ledger rows carry the current moment, not the thought's) were not examined [not checked].

**6. Ambiguous or duplicate** [measured]:
- OWN: moment text (20+ chars) shared by 2+ moments 58; fragment text shared by 2+ fragments 31; the first 20 characters shared by 2+ moments 8,481
  (common beginnings); raw length exactly 220 (cut or exactly 220) 11,158; the prefix rule would call 56 forward-ambiguous, 12 reverse-ambiguous,
  4 time-conflict, 1 below the floor. The key settles all 73.
- MTS: first 20 characters shared 14,963; fragment text shared 3,756; ambiguous by the text rule 244.
- PREFIX: matched pairs are unique on both sides by rule; 45,465 of the 77,799 moments still share their first 20 characters with another moment.
- Whole log (all 82,630): 727 moments carry a text shared by 2+ moments; 117 moments cut at 220 have 2+ fragments extending them; 4,831 stay
  standalone under the prefix rule (no_match 4,084, reverse-ambiguous 496, forward-ambiguous 241, time-conflict 7, below floor 3), 66,408 moments
  have no key of either kind.

## 2. Why the 32% (how it was computed) [measured; Phase 0c rerun]
`scripts/dux1/phase0c_m1_identity.py` exists. I ran it verbatim (`j5221_phase0c_rerun.py`, only the output path changed) on the same bytes:
`m1_identity_rerun.json` equals `docs/lab/J-4905_data/m1_identity.json` in every field (True), so the published numbers reproduce exactly.
- Join: `fragment_context.own_moment_ts` rounded to 3 places looked up in moments by `round(ts, 3)` (16,207 pairs).
- Test: `m[1].strip() == f[1].strip()`, plain string equality of the moment's `thought` and the fragment's `content`, no normalisation, no prefix test
  (`phase0c_m1_identity.py:41`). Result 5,152 of 16,207 = 31.79%. The vector test (`np.array_equal`) gave 5,164 = 31.86%.
- The report's sentence "own_moment_ts ... is the same thought for only 32% (the rest are other fragment kinds or the previous moment)"
  reads the failure of strict equality as a different thought. It is not: 11,043 pairs have a moment text that is the first 220 characters of
  the fragment, and 12 differ only in whitespace (`core/moment.py:76` collapses all whitespace in the moment copy; the fragment keeps its own).
  Zero pairs are different thoughts [measured].
- Why the text is cut [measured, cause inferred]: raw moment `thought` length is exactly 220 on 52,274 of 82,630 rows and never exceeds 220 in
  the first four quintiles of the file; only the last 2,048 rows hold longer text (up to 6,011, `era_result.json`). Among OWN pairs, a fragment
  longer than 220 characters has a cut moment in 11,043 and an uncut moment in 2,045 (the newest era); a fragment of 220 or fewer is equal in
  3,119 (3,004 shorter, 115 exactly 220). So 5,152+12 equal pairs = the short thoughts (3,119) plus the newest uncut era (2,045) [measured];
  the 220 cut itself is applied before `record` and was not traced in code here [not checked].
- Embedding: the moment `emb` and the fragment `embedding` are one computation when the text is equal and different vectors when it is cut
  (cosine median 0.971): [inferred] the moment `emb` is the vector of the cut text. No model was run to test it [not checked].

## 3. Why the 100%
- **J-5209's 100%** (`moment_key_result.json`, `own_moment_ts.rows_whose_fragment_text_is_the_matched_moment_thought` 16,207, 0 not): the test in
  `j5209_momentkey.py` is "equal after normalisation, or the moment text has 20+ characters and the fragment starts with it". The same test replayed
  here: 5,164 pass as equal and 11,043 pass as prefix only, 0 fail [measured]. The difference from Phase 0c is the test, not the pairs and not the key.
  The test is looser than the J-5203 rule only by omitting the "raw length exactly 220" condition, and that condition holds for all 11,043 anyway.
- **Phase 0c's 22,826 of 22,826** (`phase0c_m1_identity.py:70-73`): `tally(...)` for "heuristic_300s_text_aware" is called only when a fragment with equal text
  exists in the 300 s window (`if tm: tally(...)`). The denominator is therefore pairs that already have equal text, and 100% equal text and 100% bit-identical follow by
  construction. The informative number from the same run is the other row: the nearest inner thought within 300 s has equal text in 22,802 of 62,337 (36.6%),
  and 39,535 not, which are mostly cut moments against full fragments, not mismatches. The report's reading "63% could not be confirmed by text" mixes
  the same cut effect. What the 22,826 row does show is that equal text implies identical vectors, which also holds in every other set here.
- So the 32% and the 100% are two answers to two questions: "is the moment text byte-equal to the fragment text" (32%) and "is the moment text equal to or a prefix
  of the fragment text" (100%).
- Separate coincidence [measured text, relation not checked]: `core/moment.py:151` says the older ts+emb heuristic had "32% coverage"
  (J-2601, F-3326). That is a different measurement on a different join; the two 32% are not the same figure [inferred].

## 4. What `moment_ts` is [measured pattern, writer reading]
28,947 rows (16,216 distinct moments). For inner thoughts (16,137) it is the previous moment row (16,203 of 16,206 when the own key also exists), and
`store_fragment` runs before `record` (`core/memory/store.py:332-336`, D-0634). For the other 12,741 rows (reading, study, active_imagination, lived, gist,
subconscious_synthesis, dream) text is neither equal nor a prefix in 12,741 of 12,741 and the cosine median is 0.30: they hold whichever moment was
current when the fragment was written. So `moment_ts` is a "stored during" context stamp. It does not identify a thought and must not be joined as one.
It adds 15 moments beyond the OWN set (F-6065).

## 5. Which join rule is safe for the D-1022 / D-1137 fold
- **Safe (identity, exact):** fragment `own_moment_ts` equals moment `ts` (exact float; the log is on a 0.1 s grid with 82,630 distinct values).
  16,207 pairs, both sides unique, 0 text contradictions (every pair equal or true 220-prefix), 0 contradictions with the prefix rule, level matches 93.0%
  against 0.2% at random. It covers 19.6% of moments (the newest quintile only).
  Conditions: (a) keep the 10 pairs more than 120 s apart (3 more than 900 s) flagged, since the key is the cycle and the fragment may be an older row
  with the same text [inferred]; (b) for the 11,043 cut pairs the identity is safe but the vectors differ, so the moment `emb` cannot be dropped for them
  (it is dropped-safe only for the 5,164 bit-identical pairs); (c) the key identifies the pair by the writer's stamp, the text agreement is a check on it,
  not the proof.
- **Candidate only, stays "reconstructed, labelled" (never an exact link):** the J-5203 prefix pairs beyond the key, 61,665: 23,201 equal-text (embedding
  bit-identical in 23,202 incl. 1 prefix) and 38,464 prefix pairs. For these the identity is inferred from a unique 20+ character text match,
  time (median 0.89 s), vectors and the level stamp, not from any writer record. The equal-text subset supports payload redundancy (same text, same vector);
  event identity is still inferred.
- **Stays standalone:** the 4,831 moments the prefix rule does not match, and every moment in the 727 duplicate-text and 117 multi-extension groups unless a key
  exists (the key resolves 73 such moments among OWN).
- **Not a join key at all:** `moment_ts` (use only as a labelled "stored during" relation).
- The phrase in D-1022 that the fold "must join on text" stays true for 80.4% of moments (66,423 without an own key), but for the newest 16,207 the key,
  not text, is the identity, and text is its check.

## 6. Limits and not verified
- The key exists only in the newest quintile. For the older four fifths identity is inferred; the measured support (level 92.6%, time 0.89 s, equal text
  bit-identical) does not prove it. No human check of pairs.
- Why 4,084 moments have no matching fragment (21% of the oldest quintile) was not investigated.
- Whether the moment `emb` is the vector of the cut text: not tested (no model run).
- Where the 220 cut is applied in code: not traced; the era split (full text only in the last 2,048 rows) is measured, its cause is not.
- The 3 to 10 far-apart OWN pairs are read as dedup hits from the stamping code, not confirmed row by row.
- `level` and `valence` coincidence is a weak adjacency signal; valence equality is low (1,626 of 16,207 against 16 of 16,207 at random) and not used.
- Snapshot only; one copy of the data, Du stopped.
