# J-6251 pre-registration: meaning keys (written before any key is generated or scored)

Founder (Travis, 2026-12-16 chat: "Yes, write it"), from T-0240 (fuzzy matching and meaning). Follows J-5868 (F-6871) and
J-5887 (F-6875). Offline lab. Nothing in `core/` or `nodes/` changes; no live flips. One run, no tuning after seeing
results. Harness: `docs/lab/J-6251_meaningkeys.py` (to be written). Data (holds Du's text, never committed):
`docs/lab/J-6251_data/`. Commit this file by path before the first scoring call.

## Question
The cheap first stage of matching caps everything after it: the true passage was inside the embedding top 10 for only 82 of
219 claims (J-5887). If a model writes, once per passage, the plain claims and questions that passage bears on, and those
are embedded beside the passage, does the first stage find the right passage more often? And is any gain due to the
meaning written, or only to giving each passage several vectors?

## Sample
- Claims and positives: the 219 claims of `docs/lab/J-5887_data/pairs.json` and each one's single positive passage (a
  random passage of the claim's own book, read before the claim was born). Reused deliberately; their J-5887 results were
  on a different pool and are not a baseline here.
- Distractors: 1,000 passages, seed 6251, uniform from `memory_fragments` origin `reading`, source_type `book`, length
  >= 300 characters, excluding the 219 positives. Leading `[From '...']` tag removed. No ranker chooses any of them.
- Candidates for a claim: its positive plus every distractor not from its own book.
- Why not the J-5887 pool: 10 of its 39 negatives were picked by whole-passage cosine, which is the baseline arm here, so
  it would favour every other arm.

## Key generation (blind to the claims)
One call per passage (positives and distractors alike) to llama-server :11433, qwen3.5:9b, thinking off, temperature 0,
`max_tokens` 700, whole passage, nothing cut:

    I am reading this passage. I write the plain claims or questions it bears on, at most six, one per line. Each is a full
    sentence that stands on its own, in plain words.

    Passage:
    <whole passage>

Every non-empty line is a key; leading numbering or bullets are removed. A call that stops on length is repeated once with
`max_tokens` 2000; any still stopping is counted and reported. A passage with no key keeps only its whole-passage vector.
Each key row records model, time and passage id. The generator never sees a claim, a label or a book title.

## Arms (same candidates, same embedder: J-5868 `embed_whole`, multilingual MiniLM)
- A0: cosine(claim, whole passage). Today's method.
- A1: max of A0 and cosine(claim, each key). **The proposal.**
- A2: max over the keys only.
- A3 (control): max of A0 and cosine(claim, each of k pieces of the original passage), k = that passage's key count. Pieces
  are consecutive sentences grouped to roughly equal word counts (by words if it has fewer than k sentences). Every word is
  in exactly one piece.

## Metrics
Primary: recall@40 (the positive is in the top 40 of about 1,000; 40 is the live night shortlist, `POOL_TOP_K`; chance is
about 4%). Secondary: recall@10, MRR. All also on the low-overlap half (claims whose word overlap S0 with their positive is
below the sample median). Paired differences with a cluster bootstrap over books, 2,000 resamples, seed 6251, 95% interval.
Also report seconds per key call, keys per passage and the extra vectors stored per passage.

## Pass marks (fixed now)
1. A1 recall@40 minus A0 recall@40 >= 0.10, interval excluding 0.
2. A1 recall@40 minus A3 recall@40 >= 0.05, interval excluding 0.

Both pass: meaning keys are worth building as a shadow index written at night.
1 passes and 2 fails: the gain comes from more vectors, not meaning; raise indexing pieces of the text instead (no model).
1 fails: drop it, whatever 2 says.

## Blind read
40 claims (seed 6251) where the top-1 passage of A1 and of A3 differ. Claude reads both whole passages against the claim,
in randomised order with the arm hidden, and marks one, the other, both or neither as bearing on it. Reported beside the
pass marks; it does not change them. One reader, not the founder.

## Limits stated in advance
- The label is "same book", not "bears on the claim". Many positives will not bear on their claim and some distractors
  will, so absolute recall means little; only the paired differences do.
- Keys may sound like the claims because a similar model wrote both. That applies to every candidate equally, but a gain
  could be partly shared phrasing; the blind read is the only check on it.
- One generator and one embedder. A null result does not rule out meaning keys from a stronger model.
- Book passages and book-born claims only. Says nothing about memories, conversations or dreams.
