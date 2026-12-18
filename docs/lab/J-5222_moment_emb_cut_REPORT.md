# J-5222: is the moment emb the vector of the 220-cut text? (lab, 2026-11-30)

Du down (log ends "Nascence shutting down."). Script `scripts/dux1/j5222_embcut.py`, run inside `lab_env.isolate()` (core imported first),
MiniLM CPU only, no model call. Live `nascence.db` and `moments.jsonl` sha256 identical before and after (`live_unchanged: true`). Data:
`docs/lab/J-5222_data/result.json` (counts and cosines; the 10 far pairs are listed by gap only). Nothing committed or converted.

## 1. The moment emb is the vector of the cut text [measured]
150 random own-key pairs from before the cut ended, plus 50 from after. For every pair, cosine of the stored moment emb to a fresh embedding of the
stored moment text is 1.0 (min 1.0) in 200 of 200. The fragment's stored embedding equals a fresh embedding of its own full content in 200 of 200.
Cut group: stored moment emb against stored fragment emb has median cosine 0.965 (min 0.797); 149 of 150 fragments are longer than 220.
Full group: the two stored vectors are identical (min 1.0). So the 0.97 cosine seen in J-5221 is the cut itself, not drift.

## 2. Where the cut was, and when it stopped [measured]
`core/moment.py` `record()`: `thought = " ".join((thought or "").split())[:220]` embedded the cut string (`_embed(thought)`, same function after the cut), then wrote
`thought` and `emb`. Removed by commit 451dd687 (J-4961, 2026-11-24 16:01 NZ, ts 1795489317; the clip of felt, concern and texture went in the same commit).
Rows before ts 1795497823: max length 220, zero longer. Rows from then: 2,048 longer than 220 of 2,804.
[inferred] Du restarted after the commit, hence the gap between the commit and the first long row.

## 3. The 10 pairs more than 120 s from the moment [measured, partly explained]
All 10 fragment texts equal the moment text or have it as a prefix; none has another fragment with identical content anywhere in the store
(0 of 10). Signed fragment-minus-moment gaps: -325, -238, -150, -138 (fragment before the moment), +270, +311, +392 (after), and three over 900 s:
+20,398 s, +82,895 s, +509,577 s. The dedup-hit reading would give a fragment stored EARLIER than the moment; it fits at most the 4 negative ones,
and exact-content duplicates are absent for those too. It does not fit the 3 large positive gaps (fragment 5.6 h, 23 h, 5.9 days after the moment).
[not checked] why those fragment timestamps are late (re-stamp on reconsolidation, a later write of the same row, a clock fault); 10 of 16,207 pairs.

## Consequence for DuX1
A moment emb from before 2026-11-24 is an embedding of the first 220 characters, so emb comparisons between moments and fragments need the cut text, or
a re-embed of the full fragment text. Joining by `own_moment_ts` stays safe (text agrees in 10 of 10 far pairs and 16,207 of 16,207 overall, J-5221).
