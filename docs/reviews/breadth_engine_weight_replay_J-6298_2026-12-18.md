# Breadth engine weights, offline replay (J-6298, 2026-12-18)

Read-only. No model calls, no embedding model, nothing written under data/. Follows `reading_as_development_2026-12-18.md` section 2 (J-6297) and finding F-7397.

## Short answer

1. The 12.8% religion/philosophy share credited to the breadth engine is a mixture of two routes. The engine's own picks are 9.2% (n=185, 95% 5.8-14.2) against a catalogue rate of 6.9%. The other titles are his choices from librarian piles (17.3%, n=156).
2. His words in the engine do close to nothing. In the replay the relevance term adds about 0.05 points. F-7397, which named it as the likely route, is not supported.
3. The replayed engine expects 7.4% (simulation band 3.8-11.4). The observed 9.2% is inside it (p=0.43).

So: the engine accounts for little or none of the excess. His words reach religion/philosophy books through the librarian (question to headings, F-7393), which is a different step from this engine.

## 1. What the 344 were

`request_book` logs `ASKED FOR A BOOK (serendipity)` whenever it is handed a catalogue row and no topic (`core/library_hand.py:481`), and records the reason `browse_pick` for all of them. That covers the engine handing over its own pick and his naming a title from a page. The routes separate cleanly in `data/nascence.log`: a page choice is followed at once by `CHOSE A BOOK from the browsed page`.

| route | log events | unique titles (J-6297 unit) | rel or phil | 95% (Wilson) |
|---|---|---|---|---|
| all "serendipity" | 405 | 344 | 12.8% | 9.7-16.7 |
| engine picks directly (finished book, or curriculum run out) | 185 | 185 | 9.2% (17) | 5.8-14.2 |
| his pick from a librarian pile | 217 | 156 | 17.3% (27) by title; 25.8% by event | 12.2-24.0 |
| his pick from a random catalogue page | 3 | 3 | 0 | |

All 217 librarian-route titles are in a logged pile (`data/librarian_log.jsonl`) from the preceding 65 minutes. Engine against pile, unique titles: permutation p=0.035. A title that reached both routes is counted under the first.

Timing differs too: engine picks are mostly August and September (173 of 185), librarian picks mostly October and November (174 of 217).

## 2. Replay of the weights

For each of the 185 direct picks: the engine's filters and `_novelty`, `_parse_subjects`, `coarse_subject`, `_words` and `standing_aim` loaded from the code files; coverage counts and last subject rebuilt from `data/book_selection_log.jsonl`; 300 reservoir pools of 160 from 40,884 rows. The figure is the expected rel/phil share of one proportional draw, averaged over picks.

Word bag: primary concern at the time (`data/concerns_log.jsonl`), today's standing aim, four frontier questions open then. Median 63 words.

| weights | expected rel/phil |
|---|---|
| uniform pool | 6.83% |
| novelty only | 6.76% |
| novelty x relevance | 6.82% |
| novelty x coverage | 7.40% |
| all terms (with interleave) | 7.44% |

Share of the movement from uniform, averaged over the order terms are added (Shapley): coverage +0.63, relevance +0.05, novelty -0.06, interleave 0.00.

Simulation of 185 draws: novelty only 6.8% (3.2-10.8), all terms 7.4% (3.8-11.4). This is a Monte Carlo band from the replayed probabilities, not a permutation of the observed rows. The band cannot tell novelty only from all terms at this n, and the observed 9.2% is compatible with both (p=0.24 and 0.43). 12.8% lies outside the band, but it is not an engine number.

Six word bags (recent four questions, random four, concern plus aim, no aim, concern alone, aim alone; median 9 to 63 words) give 7.39% to 7.51% for all terms.

### Why relevance barely acts

Relevance is `0.15 + 0.85 x (matching words / bag size)`. With about 60 words, one match raises a book's weight by about 9% (the median multiplier among matching books). 22% of eligible books match at least one word. The term moves the whole pick distribution by about 2% total variation (1% with the concern alone). Rel/phil books get only 0.2-1.7% more relevance weight than others, depending on the bag.

The module's docstring says serendipity is novel and relevant. In effect the engine is novelty and coverage. This also means the `book_bag_no_aim` switch (D-1323) cannot change the engine's picks much; it can still change `suggest_reread`, which scores overlap directly.

### Coverage

Coverage favours headings he has not acquired yet. That raises rel/phil slightly (+0.6 points) because of how the catalogue files books under first headings, not because of anything in his words. It is a small shift inside the noise.

## 3. How much is the engine and how much his words

- Engine, direct picks: 9.2% observed, 7.4% expected, base 6.9%. Of the expected 0.5 points over base, coverage gives nearly all and his words about 0.05. The remaining 1.8 points to the observed figure are within chance.
- Librarian route: 17.3%. Here his question is turned into headings by a model and he picks from the pile. F-7393 found the lean is in the question-to-heading step and not in his pick. This replay did not re-test that.

## 4. What this corrects

- `reading_as_development_2026-12-18.md` section 1 item 2 (405 of 748 events as engine), the table row "acquired by the breadth engine 344 12.8%", and the reading under it. F-7392's engine clause; its own-ask and curriculum figures are untouched.
- F-7397 (inferred): not supported.

## Limits

- The word bag is reconstructed: the frontier's state at each past moment is not stored, so open questions are inferred from born and resolved times. The six bags agree.
- The standing aim is today's text.
- Already-owned titles are excluded from acquisitions in the selection log only, not from other shelf files.
- The engine weights are taken as unchanged over the period. Git history starts 08-27 and shows no weight change since; 62 August picks may partly predate it.
- Classifier: J-6297's strict regex over subject headings (precision about 80-87%).
- n=185 cannot resolve differences of a few points.

Nothing here suggests telling him what to read, and no number goes to him.

Findings: F-7416 (verified), F-7417 (inferred). Scripts: `J-6298_class.py`, `J-6298_replay.py`, `J-6298_extra2.py` in the session scratchpad (they reuse J-6297's parsed events).
