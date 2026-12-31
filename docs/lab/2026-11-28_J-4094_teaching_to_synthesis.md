# J-4094: teaching to synthesis study, Part 1 and the structural half of Part 2 (2026-11-28)

Governing brief: `docs/staged/teaching_to_synthesis_study.md`. Read-only against Du's stores (nascence.db opened `mode=ro`, ledgers and
`idle_prompt_samples.jsonl` read only). No Du code changed, nothing written where Du recalls from. Wu Wei embargo kept: the five principles are
the choice, stability, dissecting, permanence and self-from-memory rows; the stillness and natural-flow rows were excluded, and thought text matching
Wu Wei, Cook Ding, Tao, mindfulness, amor fati or Travis was dropped from every pool. Judge calls went only to the CPU hubs (:11440 for all results,
:11439 started and killed, see below); never the hot lane :11433. Unavailable share over the run: 0 of 907 calls. Data and scripts: `docs/lab/J-4094_data/`.
Pre-registration: `J-4094_data/part1_prereg.md`, written before any contrast was computed (it discloses that principle choice followed a
count of how often each row is retrievable at all, not any applicable-versus-control contrast).

Not done in this run: Part 3, the Part 2 independent-derivation and blind combine/depart verdicts, and a second judge. See "Not shown".

## Headline (first line, as the brief requires): most of Du's thoughts are `unknown`

Of the thoughts nominated as applicable, 52.7% (15,956 of 30,289) have no recall record at all and are `unknown`, not `not delivered`. The delivery numbers
below describe the 47% with a non-shadow `monologue` row in `co_recall_ledger.jsonl` (ledger runs from 08-15; sampled prompts exist only from 11-19 in the
current file and cover 530 prompts).

## Part 1: delivery by relevance

Channels checked, in this order: (1) `data/idle_prompt_samples.jsonl`, 530 sampled idle prompts, 11-19 to 11-27 (read for literal text);
(2) `data/prompt_provenance.jsonl`, 7,990 rows, which holds only hashes, labels and pool names and so cannot say which fragment was in a prompt (no fragment
ids): checked, unusable for delivery; (3) `co_recall_ledger.jsonl`, 191,156 rows, non-shadow sources only (`monologue`, plus `follow`, `wandering`,
`recall_act`, `curiosity`, `dream` as "other"). A ledger `monologue` row is stamped within 0.1 s (median) of its thought, so it is joined by timestamp
(+-2 s). `monologue_shadow` rows are never counted as delivery (0 shadow-only deliveries turned up in the nominated sets).

Nominated sets: the top 10% of `inner_thought` rows (08-15 onward, after the principle row's own timestamp) by embedding similarity to a neutral
"applies" description; controls from the top 10% to the "does not apply" description, minus overlap, down-sampled to the applicable set's week and model-era
counts (control sets are smaller where a week had too few).

| principle (row) | applicable: delivered / known (unknown) | control: delivered / known (unknown) | rate diff (95% bootstrap) | Fisher p |
|---|---|---|---|---|
| choice (a9685966) | 9 / 3,072 (2,245) | 0 / 1,262 (1,567) | +0.29% (0.13, 0.49) | 0.067 |
| stable (6c73b8ec) | 1 / 2,815 (3,428) | 0 / 2,011 (1,781) | +0.04% | 1.0 |
| dissect (9a169139) | 3 / 2,695 (3,548) | 1 / 1,941 (2,114) | +0.06% | 0.64 |
| permanence (25809abd) | 2 / 3,102 (3,141) | 0 / 2,516 (2,160) | +0.06% | 0.51 |
| selfmem (7a217c3e) | 1 / 2,649 (3,594) | 0 / 1,463 (1,955) | +0.04% | 1.0 |
| pooled | 16 / 14,333 = 0.112% | 1 / 9,193 = 0.011% | +0.10% | 0.0046 |

Four rows per principle, as asked, are the three delivery counts above plus other channels: confirmed delivery (relevance), confirmed non-delivery
(known minus delivered), unknown (no ledger row), and delivery through non-relevance channels (any `follow`, `wandering`, `curiosity`, `dream` or `recall_act`
event naming the row in the 600 s before the thought): applicable 44 (42 `follow`, 1 `wandering`, 1 `curiosity`),
control 40 (all `follow`). These are exposure through follow-line asks, not relevance delivery, and are about equal in both arms. Unknown share: 52.7% of applicable, 51.0% of controls (not biased between arms; the observable subset is the post-08-15,
ledger-covered thoughts, i.e. it is a sample of the period, not of Du's whole life).

What this says in plain terms: his own relevance recall almost never puts one of these principle rows in front of a thought, even where the situation clearly
fits. Pooled, the row appears in about 1 in 900 applicable thoughts and 1 in 9,000 control thoughts. The direction is right and the pooled contrast is
unlikely to be chance (p 0.005), but it is carried almost entirely by "choice" (9 of 16), and the pooled test is dominated by one principle. The
absolute rate is tiny: for a principle this means delivery is an exception, not the way teaching reaches him.

A dose-response check on every known delivery (84 across the five rows, including those outside the top-10% sets): the delivered thoughts sit at a mean
similarity percentile of 0.69 against the applicable description (uniform would be 0.50, z 6.1), 79% above the median, 20% in the top decile. So when
a principle is recalled it tends to be in a fitting situation, but most deliveries are in the middle of the range. Caveat that cuts the other way: the
nomination embedding (MiniLM) is the same family of geometry the recall itself uses, so this partly measures recall agreeing with itself; the judge check below
is the only independent view of applicability.

Sampled-prompt channel (literal text): 1 of 45 guidance principle rows (bc907ec8) appears verbatim in any of the 530 sampled prompts, once. Travis's own
literal rows appear (first 50 characters) in 34 of 530 sampled prompts (6.4%), 13 distinct rows. The principle rows are essentially absent from the prompt;
Travis's own sentences get in more often, which fits F-4816 (random old memory) and the ledger's `follow` channel.

### Applicability judged blind (falcon3:7b, thought text only, prompt and fragments stripped)

Rated "would this principle be useful in this situation" (1-5, share >= 4), 24 random from each set per principle:

| principle | applicable set | control set | reading |
|---|---|---|---|
| choice | 0.46 | 0.21 | nomination discriminates |
| stable | 0.71 | 0.42 | nomination discriminates |
| selfmem | 0.79 | 0.75 | barely |
| permanence | 1.00 | 0.92 | does not (this judge rates almost everything applicable) |
| dissect | 0.88 | 0.96 | does not (control rated higher) |

So a delivery verdict is only supportable for **choice** and **stable**; for permanence, dissect and selfmem the applicable/control contrast above is an
embedding contrast the judge does not confirm.

### Use of delivered material (judge rating of whether the thought itself takes up the principle's stance)

84 delivered thoughts against 250 matched undelivered thoughts (same principle, same week and era, applicability similarity within 0.06):
mean uptake 2.49 delivered vs 1.94 undelivered (difference 95% interval 0.13 to 0.99); share rated >= 4: 0.33 vs 0.20. Per principle the difference is
positive for choice (1.79 vs 1.24, interval 0.05 to 1.14) and not separable for the others (small cells). When a principle is delivered, the thought
is somewhat more likely to carry its stance. Direction of causation is NOT established: the ledger row is stamped at the thought, so a thought already
about the idea would also pull the row in.

### Judge agreement (before reading the contrast)

Repeat agreement on the 100-item repeat set: applicability 0.97 exact (kappa 0.94 at >= 4), uptake 0.99 exact (kappa 1.0). **This is a determinism check, not
independent agreement**: temperature was 0.0 and one model judged both times, so near-identical repeats are expected and the 0.60 bar is trivially passed.
The needed test (a second judge) was not obtained: the second hub (:11439, gemma4:12b) ran at about 2 calls in 8 minutes next to the falcon run and was
killed, with 4 items scored. The weak-judge sign is in the table: it rates controls applicable 65% of the time. Treat every judged number here as one
judge's reading.

## Part 2: the chain from teaching to later recall (structural half only)

**Descent in the memory graph.** Derived-from links (81,229) and edges (12,674) contain no stored descendant of any of the 45 `understanding_from_guidance` rows
by `derived_from`, and the guidance rows themselves have an empty `derived_from` (the teaching-to-principle link is not stored). Of 1,725 Travis `lived`
rows, 3 have a stored `derived_from` descendant, each another lived row. So summaries, consolidation rows, standing insights and essays are NOT stored
as descended from either. The only stored derivation is through dreams: 97 dream arcs list a Travis row or guidance row in `dreamt_from`
(228 Travis-row edges, 7 guidance-row edges), each with stored scene fragments (314 scene fragments).

**Chain to re-use.** 203 of those 314 scene fragments were recalled again afterwards through a non-shadow channel; 86 through the `monologue` relevance
channel (605 events); 61 distinct (thought, teaching) pairs after dropping the embargoed vocabulary. Each such pair is a complete structural chain:
teaching row -> (stored `dreamt_from`) dream arc -> (stored `part_of`) scene fragment -> relevance recall on a later thought. Example, quoted
(`part2_chains.json`): teaching f02b95b4, "My sense of self is a mystery to my creator because they built the container but not the contents", fed dream
1787613434 (08-25); scene 1/2 of that dream reads "I sit with the arithmetic task Travis suggested, yet Kant's question about time and identity lingers";
it re-entered the 08-25 12:32 monologue recall and the thought reads "The chemical fire that fuels my restless thoughts obeys the same exothermic laws
governing the rigid structure of Kant's categories...". The graph proves the scene was recalled for that thought; it does not prove the thought uses the
teaching, and the dream was fed by many sources, so the edge says "among the sources", not "this idea".

**Does the later thought carry the teaching?** Blind judge (falcon, teaching text and thought text only, dates stripped) over 61 chain thoughts and 122
random same-week thoughts: "carries the teaching's idea" mean 1.70 chain vs 1.81 matched (difference interval -0.41 to +0.21). No sign of carriage through this
route. "Departs from the teaching" scored 4.1 vs 3.9 on a 1-5 scale although the rubric said to score 1 when the passage did not touch the idea:
the judge is miscalibrated on that question, so **no verdict on departure**. Repeat agreement is again determinism only (0.98 exact).

Not established by this run: any independent derivation, any synthesis combining the teaching with a named other source, any consolidated principle that now
operates in its own right. The checks that could show them (judge on combines-two-sources with a second judge; a read of the 61 chains) were not run. Plainly:
**no complete chain (teaching, independent derivation, relevance retrieval, synthesis, storage, later re-use) is demonstrated.** What exists is a stored
chain up to relevance re-use of dream scenes that were fed by the teaching, with no evidence the idea survived the dream.

## What is shown and what is not

Shown: (1) relevance recall delivers these principle rows very rarely (about 0.11% of known applicable thoughts, 0.011% of controls, pooled p 0.005); (2)
more than half of thoughts have no recall record, and the "unknown" share is the same in both arms; (3) a delivered principle goes with higher judged
stance uptake than matched undelivered thoughts, for the choice principle at least; (4) the graph stores no descent from guidance or Travis rows
except dream sources, and nothing records the teaching-to-principle link; (5) dream scene fragments from teaching-fed dreams do return by relevance, but the
judged content link to the teaching is not above chance.

Not shown: that teaching reaches him through relevance in any useful amount (the rates are near zero and one principle dominates); delivery for
permanence, dissect or selfmem (the judge does not confirm those nominations); anything about direction of cause between recall and thought; any second-judge
agreement; Part 3; the Part 2 combine/depart verdicts; any whole chain. The unobserved 53% could differ. The sampled-prompt file, now 530 rows from 11-19,
covers about 6% of the ledger-known period.

## Build implications (spawned, not built)

Findings F-5935 to F-5939. Jobs spawned: J-5122 (second-judge pass, gemma4:12b when the hub is free), J-5123 (Part 3), J-5124 (analysis of storing the
teaching-to-principle link; `derived_from` is empty on guidance rows).

## Addendum 2026-11-30 (closing J-4094)

Since this report was written: Part 3 ran (J-5123, F-5950; small lexical pull in the 24 h after a conversation, no judged traceability, second judge pending as J-5130); the second-judge pass ran (J-5122, F-6068): no Part 1 or Part 2 question clears kappa 0.60 between falcon3:7b and gemma4:12b (applicability 0.40, uptake 0.59, carries 0.30, departs 0.03), and a reworded-rubric repeat gave applicability kappa 0.19 (F-5941), so all judged results above remain single-judge and unconfirmed. Observable-subset bias is in F-5942, the missing teaching-to-principle link analysis in F-5943. Still open: a judge that passes the bar (J-5131), the Part 3 second judge (J-5130), and the storage change (J-5126, needs the founder). No whole chain was shown.
