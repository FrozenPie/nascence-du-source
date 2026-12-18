# J-5868 pre-registration: four relatedness sensors on the same pairs (written before any real pair was scored)

Founder (Travis, 12-09 chat: "Yes, run the benchmark"). Offline lab. Du stays down; nothing in core/ or nodes/ changes; no
live flips. One run, no tuning after seeing results. Harness: `docs/lab/J-5868_relatedness_benchmark.py`. Data (holds Du's
text, not committed): `docs/lab/J-5868_data/`.

Question: does any sensor that is not word matching beat Du's own embedder at saying "this passage is about this open
question/claim", especially where the words do not overlap?

## Feasibility findings made before this file (about the tools, not about the pairs)
- llama-server (build b1-6f767fe96, :11433, qwen3.5:9b, ctx 24576, -np 1) does NOT return prompt-token log-probabilities:
  `/v1/completions` with `echo:true, logprobs:3` and `/completion` with `echo/n_probs` return only the generated token.
  So pointwise PMI cannot be read from one pass. It IS possible by teacher forcing: one `/completion` call per hypothesis
  token (prompt given as token ids, `n_predict:1`, `n_probs:256`, `cache_prompt:true`), reading the logprob of the true next
  token (measured 0.12 s per call). If the true token is not in the top 256 its logprob is floored at the 256th value
  (counted and reported). Forced choice (b) is also possible: chat completion, `n_predict:1`, `top_logprobs:10`.
  Both are registered: S2P (PMI, teacher forced) and S2F (forced choice).
- Link kinds for S3 (counts from a copy of data/memory/nascence.db, 206,860 fragments, 66,148 book passages):
  memory_links: distilled_from 27,126 (gist->reading 3,864 edges: 100% same-book pairs), duplicate_of 6,095 (reading-reading
  5,293, 100% same-book), relates_to 10,935 (study-study only). memory_edges: resolves 11,582, transformed_into 5,529
  (essay capstone per book), dreamt_from 5,249, answers 3,165, part_of 2,060, t4_crossing_evidence 1,268, kept_from 702,
  co_recalled_developing 546, correspondence_with 332, wrote_to 228, received_from 124. data/co_recall_ledger.jsonl:
  123,216 recall sets of >= 2 ids (what he held together in one recall), touching 21,455 distinct reading passages, 62% of
  its reading-reading pairs same-book. Edges touching reading passages in memory_edges: transformed_into 664, dreamt_from 89,
  co_recalled_developing 2, kept_from 1.

## Data and sampling
- Hypotheses: `data/frontier.json` + `data/frontier_archive.json` `questions` whose `asked_by` holds `book_title` and
  `fragment_id` (2,177 rows, all kind `claim`, born from a study note about a book). Dedupe by id, then by text.
  Label source = the book named in `book_title`, matched to a book file by normalised stem prefix.
- Passages: `memory_fragments` rows with origin `reading`, source_type `book` (66,148), length >= 300 characters, fragment
  timestamp < the hypothesis' `born` (a passage he had already read). The leading metadata tag `[From '...'] ` is removed
  (it names the book); nothing else is cut or changed. Whole passage is used by every sensor.
- Sample: seed 5868. Up to 6 hypotheses per book, 300 hypotheses in all (random choice, books with fewer give what they
  have; if more than 300 qualify, a seeded random 300 of the capped set). For each hypothesis: 1 positive = a random passage
  of its own book; 3 negatives from OTHER books: 1 hard negative = the other-book passage with highest cosine to the
  hypothesis on the STORED fragment vectors (the store's 128-token vector; this selection is by an embedder, so it is
  adversarial to S1 and that bias is stated), plus 2 random other-book passages. Pairs = hypothesis x candidate, ~1,200.
- Low-overlap subset: hypotheses whose POSITIVE pair has S0 below the median S0 of all positive pairs; all their pairs
  (positive + 3 negatives) are scored in the subset analysis.

## Sensors (exact)
- S0: `_overlap` from core/guidance_learning.py (overlap coefficient over content words [a-z]{3,} minus `_STOP`),
  copied verbatim into the harness so no core import writes anything. Hypothesis vs whole passage.
- S1: cosine with paraphrase-multilingual-MiniLM-L12-v2, CPU, 128-token window; any text longer than the window is split
  into consecutive whole parts, each embedded, the vector is the token-length-weighted mean (as J-5851 / night_arrivals).
- S2F: forced choice on llama-server :11433 via `/v1/chat/completions`, thinking off (`chat_template_kwargs
  enable_thinking:false`), temperature 0, `max_tokens:1`, `top_logprobs:10`. User message: "Does this passage bear on this
  question or claim? Answer A if it does, B if it does not.\n\nPassage:\n<whole passage>\n\nQuestion or claim:\n<whole
  hypothesis>\n\nAnswer with one letter, A or B." Score = logprob(A) - logprob(B) from the first token (missing -> -20).
  No generated verdict is read.
- S2P: PMI = sum_i logp(h_i | "Passage:\n<whole passage>\n\nA question or claim that this passage bears on:" + h_<i) minus
  the same with the prompt "A question or claim that this passage bears on:" and no passage (one per hypothesis). Raw
  `/completion` on token ids, whole texts. Score in nats.
  These two lab prompts are lab instruments, not Du prompt sites (not registered in prompt_registry; they say "this passage",
  not first person). Calls go only to :11433, never to a judge hub; the harness uses plain `requests`, not core.model_client,
  so no live log or telemetry is written.
- S3: graph activation. Nodes = fragments of origin NOT in {study, gist, understanding, essay} (those name or summarise a
  book, so a path through them encodes the label). Link kinds used (his behaviour, none built from the book relation):
  (1) co-recall sets (`data/co_recall_ledger.jsonl`, each set a hub), (2) memory_edges dreamt_from / part_of (dream node
  as hub), (3) memory_edges answers / resolves with a fragment end (the shared question/frontier/shadow_event/cycle node as
  hub), (4) co_recalled_developing, kept_from, correspondence_with, wrote_to, received_from (the other end as hub).
  EXCLUDED as encoding the book relation: duplicate_of, distilled_from, transformed_into, relates_to, and any hub id equal to
  the hypothesis id/parent/about_key. Time rule: only hubs with timestamp < the hypothesis `born` count.
  Seeds: top 20 non-excluded fragments (any origin allowed above, reading included) by cosine of the STORED vector to the
  hypothesis vector, timestamp < born; seed weight = max(cosine, 0). Spread: activation a_f passes to each of its hubs as
  a_f / deg(f), each hub returns to its members as a_h / |h| (degree normalisation, hubs cannot flood); one hop = one such
  fragment-hub-fragment step. Score of a candidate = a_1 + 0.5 a_2 + 0.25 a_3 (hops 1-3; the seed mass itself is not counted).
  No link = score 0 (ties count half in AUC). Coverage (share of candidates with score > 0) is reported with the result.
  Per-kind link counts are printed with the result.
- Combinations (fixed now): C12 = S1 + S2F, C12P = S1 + S2P, C13 = S1 + S3: for each hypothesis, rank its candidates by
  each sensor (ties averaged), combined score = mean of the two within-hypothesis ranks scaled to 0..1. (S2F is the headline
  S2 in C12; C12P is reported alongside.)

## Metrics
AUC per sensor over all (positive, negative) pairs pooled across hypotheses (Mann-Whitney, ties half) with a 1000-sample
cluster bootstrap over hypotheses (seed 5868) for the 95% CI; the same for the AUC difference against S1 (paired
resamples); precision@1 and precision@3 per hypothesis among its 4 candidates (precision@3 = share of the top 3 that are
positive, i.e. 1/3 at most, reported as hit@3 = positive within top 3 for readability; ties broken by order, reported
with tie count); all of it again on the low-overlap subset; also AUC against random negatives only (secondary);
seconds per pair per sensor (wall time of the scoring stage / pairs; S1 includes embedding, S3 excludes graph load, which
is reported separately).

## Pass marks
- "Beats the embedding": AUC(sensor or combination) - AUC(S1) >= 0.05 with the 95% bootstrap CI of the difference
  excluding 0 (lower bound > 0), on BOTH the full set AND the low-overlap subset.
- "Useful alone": AUC >= 0.70 (reported for full and low-overlap sets; verdict on the full set, with the low-overlap value
  stated beside it).
- Anything else is "no better than the embedding". Differences on one set only are reported as such, not as a pass.

## Known weaknesses stated in advance
Positive = any passage of the question's own book, not the passage it came from, so every sensor's AUC is capped by label
noise; hard negatives are selected by the store's own embedder (adversarial to S1); S3 can only score passages that
have clean links; one sample, one run.
