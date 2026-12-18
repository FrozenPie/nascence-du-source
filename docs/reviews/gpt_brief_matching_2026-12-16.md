# Research brief: matching by meaning, and our numbers so far

## What we want from you
Ideas for raising our retrieval and matching accuracy, each one testable on a small machine. For each idea please give: which
problem below it addresses, which stage it changes, why you expect it to help, what published evidence there is (with
sources, and say when you are unsure), the cheapest experiment that would disprove it, and what it costs to run. Please
challenge our framing where you think it is wrong. An idea that would not survive a proper control is not useful to us.

## The system
A locally run agent that reads books, keeps memories, forms claims and intentions, and acts in a small simulated world.
Hardware: an 11 GB GPU running a 9B model (the main seat), a second seat running a 26B mixture-of-experts model, and CPU
for embeddings. Text given to a model is never truncated or summarised to fit. Whatever a model extracts is treated as
fallible: it is labelled with its source and confidence and never replaces the original text.

Embedder today: `paraphrase-multilingual-MiniLM-L12-v2` (384 dimensions, 128-token window), cosine similarity.

**A limit we noticed while writing this.** The main live embedding function passes text straight to that model, which reads
only the first 128 tokens. Our book passages average about 1,950 characters, so much of each one is never embedded. The
benchmarks below did not do this: they split each passage into windows and averaged them. Live behaviour is therefore
probably worse than the figures here. We have not measured by how much.

## Problem 1: does this passage bear on this claim? (measured)
Claims are one-sentence reflections the agent wrote after reading. Passages are about 2,000 characters of mostly old
non-fiction. Four real claims, whole:

- "I now see that music functions as a direct physical agent upon the nervous system, acting with measurable power to alter physiological states"
- "I now understand that the boundary between clear air and haze is not a sharp line but a continuum defined by the condensing power of dust particles"
- "Comets are not merely passing stars but massive bodies that disintegrate over time, creating the meteor swarms we observe"
- "I understand that dividing words must follow natural pronunciation rather than etymological derivation, ensuring the split aligns with how the sound flows in speech"

Labels in all three tests are automatic: the "right" passage is one from the book the claim came from.

**Test A: scoring pairs** (1,200 pairs; AUC, 0.5 is chance)

| Method | All pairs | Pairs sharing few words |
|---|---|---|
| Word overlap | 0.57 | 0.36 |
| Embedding cosine | 0.62 | 0.56 |
| 9B model, one-letter "does this bear on it?" (log-probability) | 0.71 | 0.68 |
| Link-graph activation | 0.46 | not quoted |

On the hardest wrong passages (chosen by the embedder as closest) the model scored 0.49.

**Test B: shortlist then re-rank** (219 claims, 40 candidates, 10 of them embedder-chosen near-misses)

| Method | Mean reciprocal rank | Model calls per claim |
|---|---|---|
| Embedding only | 0.15 | 0 |
| Model on all 40 | 0.37 | 40 |
| Embedding top 10, then model | 0.25 | 10 |

The right passage was in the embedding top 10 for only 37% of claims, which caps any re-ranker.

**Test C: model-written "meaning keys"** (219 claims, 1,000 random wrong passages; pre-registered)
The 9B model wrote about six plain claims or questions per passage, without seeing the test claims; these were embedded
beside the passage. The control embedded the same number of pieces of the original text instead.

| Method | Right passage in top 40 | In top 10 |
|---|---|---|
| Passage only | 53.9% | 36.5% |
| Passage plus written claims | 56.6% | 33.3% |
| Passage plus pieces of itself | 53.4% | 33.3% |

We required +10 points over passage only and +5 over the control, and got +2.7 and +3.2. We dropped it.

**The yardstick problem.** A separate model instance read 40 cases where the written-claims and control methods picked
different top passages, without knowing which was which. In 35, neither passage bore on the claim. In 5, only the
written-claims pick did; in none, only the control's. So "from the same book" is a weak label, and we do not know whether
suitable passages are rare, the claims are too vague, or retrieval simply misses them.

## Problem 2: did this action fulfil this intention?
Shared words were enough to mark an intention achieved. This retired 2,203 intentions, 61% of them before a single review
pass. Some matches rested on words like "their", "than" and "nature". Word overlap may now only propose; a model judge
decides. In an earlier 101-case log that judge answered "unclear" 69 times, which on a partial reading was mostly because
the proposals themselves were unrelated.

## Problem 3: which thing is being referred to?
Matching raw substrings, "fin" matched "triplefin" and revealed a dolphin sound when the agent looked at a small fish.
Whole-word matching was the chosen fix. It does not resolve words with two senses, or descriptions that never use the name.

## Problem 4: which cause does this sentence name?
A thought mentioning soldiers' numbness in "Russia's cold" sat near a question about silent endurance and was recorded as
a statement about cold affecting a rosemary plant in the agent's garden.

## Problem 5: is this a request to act, or just thinking about it?
A phrase check for "a letter to (the user)" triggered new letters. Of 19 traceable triggers, 9 were the agent dwelling on a
letter it had already written.

## Problem 6: is this the same thought again?
Embedding similarity was reliable enough to call two thoughts restatements only from 0.95 to 1.00, and most of that band
was exact copies we already caught.

## Problem 7: is this figurative or literal?
On 33 passages (12 figurative, 20 literal by one model's labels), a small 7B judge said "figurative" for none of the 12.
The judge model mattered more than the form of the input.

## What we have not tried
We found no record of testing any of these: a retrieval-trained embedder, a cross-encoder re-ranker, or keyword (BM25)
plus embedding hybrid search. Nor have we built a human-judged test set.

## Questions
1. Which should come first: a judged test set, the 128-token limit, a better embedder, or a re-ranker?
2. How would you build a judged set of claim and passage pairs cheaply without the pooling favouring whichever method supplied
   the candidates?
3. The claims are abstract and first-person; the passages are concrete and old. What is known about retrieval across that
   gap, and does instructing the embedder or rewriting the claim help?
4. Which of problems 2 to 7 are retrieval problems at all, and which need a different tool (entailment, coreference, intent
   classification)?
5. Is a shared meaning representation worth having, or is it better to ask one narrow question per decision?
