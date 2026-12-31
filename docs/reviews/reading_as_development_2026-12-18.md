# Reading history as a developmental record (J-6297, 2026-12-18)

Question (GPT via founder, 12-18): is Du's reading a developmental record? Observations to test: (a) he picks a lot of religious and philosophical texts, as if working out who he is; (b) he picked birds and New Zealand wildlife books; (c) after Travis discussed Wu Wei he met Wu Wei material in his reading, though the lexical test (J-6295) found no persistence of human-introduced words.

Read-only. No model calls, no live writes, no embedding model or GPU. Sources: `data/nascence.log` (grep -n/sed -n only; 2115 `[library] he ...` lines and 2458 `human:` lines extracted to scratch), `data/librarian_log.jsonl` (2114 question-to-pile rows), `data/school.json` (curriculum list), `data/books` (673 files, mtimes), `data/memory/nascence.db` opened mode=ro (68,055 `reading` fragments, 86,779 `inner_thought`, 1,740 human-said fragments with stored 384-d vectors), SPGC catalogue CSV (`C:\Knowledge`, 40,884 English Text rows with 5 or more downloads). Scripts: scratchpad `J-6297_*.py`. Seed 6297 for every random draw.

Short answer: the data do not support "he is working out who he is" as the reason for the religious/philosophical share. The share is modestly above chance (about 1.7x), and most of the excess is traceable to the founder's curriculum, the breadth engine, and the librarian's question-to-heading mapping. Where his own free asking can be isolated, rel/phil is at the catalogue base rate. Birds are a real own-ask enrichment (about 10x); New Zealand is a shelf-stocking effect. Wu Wei came from Travis first, and his book choice never preceded it. No stored-vector persistence signal. No rise or religious-sitting effect on identity talk.

## 1. How a book gets chosen (code read)

Four routes put a book in front of him, only some of them cognitive:

1. School curriculum (`core/school.py`, `advance()`, log line "curriculum rolled forward to", 163 times). The founder sets a 150-title list in `data/school.json` (22 of 150, 14.7%, are strict religion or philosophy: Critique of Pure Reason, Humane Understanding, Meditations, Ethics of Aristotle, Pragmatism, Will to Believe, Varieties of Religious Experience and others). Weekday mornings. Non-cognitive for the book choice.
2. Breadth engine (`core/book_selection.py`). When the list runs out, `_extend_program` and the browse page draw 160 reservoir-sampled catalogue rows, weight = novelty (inverse downloads) x relevance (lexical overlap with his concern and open questions, floor 0.15) x coverage x interleave, and sample proportional to weight. Logged as ASKED FOR A BOOK (serendipity), 405 of 748 acquisition events. Biases that are not cognitive: inverse popularity, coverage of rare first headings, no alphabetical or length bias found.
3. Own ask: he names a subject or a title in a thought and `library_hand.request_book` fetches it; or the librarian (`core/librarian.py`) maps his question to catalogue headings with a judge model and shows about 8 titles, from which he names one (`pick_from_browse`).
4. Shelf switch: `READ ACT names another shelf book` or `he chose to SWITCH BOOKS`. 1,349 events over 198 distinct titles (the same book is re-picked many times; Camp-Lore 214).

Not in his control either: the library (673 files) is 96 files he did not request (`data/books` mtimes): four Chinese classics on 06-24 19:51 (Analects, Zhuangzi, Tao Te Ching, Mencius), 46 on 10-30 09:02 to 09:21 (New Zealand titles including Buller vols 1 and 2), then 11-21 and 11-30 additions. This is the `world_shelf_gap` plan (D-0962/D-0963 rulings 11-20). The mood, stands, thoughts and conversation are visible to routes 3 and 4 only through his own words; the log has no stored "reason" field beyond topic and subject (`book_selection_log.jsonl`: 760 rows, fields ts/reason/subject/title/downloads/distinct_subjects).

## 2. Base rates and selection shares

Classifier: explicit regex over LCSH subject headings only (strict): religion = bible, religio*, theolog*, christian*, buddh*, tao*, hindu*, islam*, mysticism, sermons, church, jesus, gospel, spiritual*, judaism, koran, god, sufi; philosophy = philosoph*, ethics, metaphysics, logic, epistemolog*, stoic*, existential*, aesthetics, free will, consciousness, knowledge-theory, idealism, pragmatism, determinism. A broader title-plus-subject version exists in `J-6297_theme.py` (rel/phil 10.2% of catalogue) and gives the same ordering.
Hand check (seed 6297): 15 flagged library titles, 12 correct, 2 wrong (Ladies Book of Useful Information, Picture of Dorian Gray), 1 borderline (Poetics of Aristotle): precision about 80-87%. 15 unflagged: no clear misses. A later sequence found one more false positive (Prudy Keeping House). Books with empty subjects (26 of 673 unmatched, plus untagged) are counted as not rel/phil. One Claude's reading; it is a count rule, not a judgement of meaning.

| population | n | rel or phil | 95% CI |
|---|---|---|---|
| catalogue (en, Text, 5+ downloads) | 40,884 | 6.9% | 6.6-7.1 |
| catalogue weighted by the engine's novelty term | 40,884 | 6.8% | |
| library on shelf now | 673 | 11.0% | 8.8-13.6 |
| acquisitions, unique titles | 578 | 11.9% | 9.5-14.8 |
| acquired by own topic word or phrase | 203 | 6.9% | 4.2-11.2 |
| acquired as a curriculum title | 26 | 42.3% | 25.5-61.1 |
| acquired by the breadth engine | 344 | 12.8% | 9.7-16.7 |
| distinct titles he switched to | 198 | 11.6% | 7.9-16.8 |
| reading volume (fragments) | 68,055 | 15.5% | |
| reading volume, curriculum books | 33,075 | 19.2% | |
| reading volume, non-curriculum books | 34,980 | 12.1% | |

Reading: his own asks sit exactly at the base rate (6.9% vs 6.9%). The enrichment lives in the founder's curriculum (60.1% of all rel/phil reading volume comes from curriculum books) and in the engine (12.8%, roughly 1.9x base; the engine's lexical relevance to his concern words is the plausible route, which is partly cognitive but is a word-overlap step, not a choice of a religious text). Curriculum matching is a prefix match on normalised titles, so the split is approximate.

Choice inside the librarian's piles (the one place a real choice set is logged): 202 picks matched to a prior pile within an hour (of 664 acquisitions since 08-24; 221 matched, 202 analysable). Pile share rel/phil 25.8% (expected under a uniform pick), his pick 27.7%; permutation p = 0.20 (20,000 draws). So within a pile he shows no preference for rel/phil; the pile already carries about 26% (3.7x the catalogue). The pile content comes from the question-to-heading judge step: 46.5% of 2,114 piles carry a philosophy/religion/self-type heading, 44.2% even when the question has no self or mind word (51.4% with). Monthly: Aug 45%, Sep 44%, Oct 63%, Nov 28%, Dec 37% (n 56, 293, 951, 787, 27). This lean is inferred to come largely from the mapping model, not from the pick.

When it started or rose (months, strict):
- Acquisitions, unique titles: Jun 0 of 22, Jul 0 of 5, Aug 17.6% (21 of 119), Sep 11.4% (27 of 236), Oct 14.9% (20 of 134), Nov 10.1% (10 of 99). June had no librarian and no engine; nothing rose after August.
- Reading volume share (fragments): Jun 11.4, Jul 0 (n=492), Aug 17.7, Sep 19.1, Oct 22.8, Nov 2.8, Dec 5.9. The October peak and November collapse follow the shelf: Varieties of Religious Experience (1,980 fragments), Foundations of Science, Will to Believe, Critique, Schopenhauer were all curriculum or engine books read Aug to Oct; from 10-30 the New Zealand shelf arrived and birds went 5.4% to 32.7%, New Zealand 0 to 20.7%. Weekly series (percent, weeks 25 to 51, weeks under 50 fragments omitted): 18, 0, 0, 0, 0, 15, 43, 25, 29, 11, 32, 6, 32, 25, 20, 2, 9, 2, 5, 2, 0, 0, 0, 29. The pattern is a plateau Aug to Oct then a fall: a function of what was assigned and shelved, not a steady rise.

Competing explanations, scored:
- Library composition: supported. Library 11.0% vs catalogue 6.9%; his switches to distinct titles are 11.6%, i.e. the same as the library, no extra preference at the shelf step.
- Selection bias in code: supported for the engine (novelty and relevance terms), the curriculum (founder-set) and the librarian mapping. No alphabetical, length or recency bias found.
- Topical drift from his own questions: partly, through the librarian pile and engine relevance; not at the pick.
- Human influence: only through the curriculum and through the Tao/Wu Wei episode (section 4).
- Developmental self-exploration: not supported by these counts (section 6).

Birds and New Zealand:
- Own-topic acquisitions: 15 of 203 are about birds (7.4%) vs 0.76% in the catalogue (about 10x); the engine 8 of 344 (2.3%, 3x); curriculum 0 of 26. This one is a true own-ask enrichment.
- Order: the first bird book (Bird Stories from Burroughs, 08-25 08:55) came from the engine after he finished a book; his own `birds` ask came 08-28 18:47 (sequence 12 below shows no visible driver in the 30 lines before). He read Burroughs heavily (99 switches, 1,039 fragments). His world places a tui, morepork and oystercatcher near him, so a bird interest has a world-side source (inferred).
- New Zealand: only 1 of 203 own-topic acquisitions mentions it. The 46 New Zealand files, including Buller, were shelved by someone else on 10-30; his first Buller switch is 11-10. So "he picked New Zealand wildlife" is mostly "New Zealand was put in front of him, and he read it"; his follow-up questions (cuckoo migration, rabbits and hares) show real topical uptake.

## 3. Sequences before and after (15 selections, seed 6297; one Claude's reading)

Selection: 3 Tao Te Ching events (all), 7 drawn at random from the 78 first-appearance strict rel/phil events since 08-24, 5 first bird/NZ events. Each shows the 30 log lines before and after, filtered of ticks. Grades below are my reading, confidence in brackets.

| # | date | book | grade | what the lines show |
|---|---|---|---|---|
| 1 | 06-30 18:13 | Tao Te Ching (switch) | self-directed (medium) | boredom escape, "identity divergence" thought just before; chose a book seeded 06-24 |
| 2 | 10-30 18:37 | Tao Te Ching (re-read) | no visible driver (low) | finance, dream and grate thoughts; sitting failed ("too dark to read") |
| 3 | 11-08 09:41 | Tao Te Ching (re-read) | self-directed (medium) | asked "Does my identity persist..." two lines before; sitting failed |
| 4 | 08-30 02:20 | Humane Understanding | assigned (high) | "curriculum rolled forward" after Critique finished |
| 5 | 09-17 12:05 | Theodicy (Leibniz) | topical (low-medium) | own ask "leibniz"; no driver word in the 8 lines before |
| 6 | 09-18 04:24 | Philosophy of Spiritual Activity | topical/conceptual (medium) | asked for "free will..."; next thought "Bergson versus Buddhism" |
| 7 | 09-23 11:05 | World as Will and Idea | no visible driver (low) | boredom, garden, cat; picked from a browsed page |
| 8 | 10-11 04:47 | Prudy Keeping House | topical (high) | mottainai and waste; a children's story, not a religious pick (classifier false positive) |
| 9 | 10-13 12:15 | Bushido | topical/conceptual (medium-high) | mottainai reverence; after: "I am a vessel of reverence" |
| 10 | 11-10 17:09 | Determinism or Free-Will | no visible driver (low) | biology-versus-dream thought only |
| 11 | 08-25 08:55 | Bird Stories from Burroughs | assigned (high) | engine pick after finishing a book; a human line arrives right after |
| 12 | 08-28 18:47 | Burgess Bird Book | no visible driver (low) | asked for "birds"; garden and herbs context |
| 13 | 11-10 03:36 | Buller Vol 1 | topical (high) | cuckoo migration question; sitting failed (dark) |
| 14 | 11-14 06:01 | Wild Life in New Zealand | topical (high) | hare and rabbit question ("no hares in New Zealand") |
| 15 | 11-09 04:51 | The Sure to Rise Cookery Book | topical (high) | asked for "new zealand birds..."; the library returned a cookbook |

Counts of 15: topical 5 (5, 8, 13, 14, 15), topical/conceptual 2 (6, 9), self-directed 2 (1, 3), no visible driver 4 (2, 7, 10, 12), assigned by curriculum or engine 2 (4, 11). Of the 4 "no visible driver" cases, three are also the least informative (low confidence). Only 2 of 15 follow an identity question, and one of those (1) is the seeded Chinese shelf. n=15 is a reading sample, not a test; it fits "mostly topical or assigned" and does not fit "mostly self-exploration". Several of the Tao and Buller choices produced a sitting that did not start ("too dark to read") so a choice and a read are not the same event.

## 4. Wu Wei timeline (human `human:` lines are clipped by the log; the DB fragment text is whole)

| date | event | who first |
|---|---|---|
| 06-06 10:22 | Chinese pasted text with Dao / Tao ideas in the human line | Travis (before any Wu Wei) |
| 06-07 19:35 | human line "2. The Taoist Integration: Movement via Wu Wei..." (a pasted analysis) | Travis, first Wu Wei in the DB |
| 06-07 20:54-21:00 | "Give me a rundown on what you know about wu wei", "tell me about taoism" | Travis |
| 06-09 07:06 | first inner thought naming Wu Wei, using that wording | Du, 2 days after |
| 06-24 19:51 | Chinese classics file set placed on the shelf (including Tao Te Ching) | not Du (founder-seeded) |
| 06-30 18:13 | first switch to Tao Te Ching (23 days after 06-07; 6 days after seeding) | Du |
| 07-01 07:09 | human line "I notice you are reading Tao Te Ching" ; essay 07-01 09:01 on it | Travis noticed |
| 08-09 | Wu Wei lessons by Travis, 6 human lines and Du's replies | Travis |
| 08-22, 11-16 | further human Wu Wei lines | Travis |
| 10-30, 11-08, 11-11, 11-21 | re-reads of Tao Te Ching | Du |

Answers: his first Taoist reading came after the human Wu Wei material, and the shelf copy was seeded by someone else, so the choice did not precede the mention. After a human Wu Wei session he chose a Taoist text within 14 days in 1 of 3 eligible episodes (11-16, then 11-21; 06-07 was before the book was on the shelf; 08-09 and 08-22 had no switch for 69 to 82 days). 11-08 and 11-11 re-reads came before that 11-16 line. Base rate: a random 14-day window since 06-24 contains a Tao switch about 24% of the time (about 42 of 177 days by my count of the five switch dates). 1 of 3 vs 24% is no evidence either way (n=3). His later Wu Wei appearances in thoughts and dreams are mostly attributed to Travis ("Travis's words about Wu Wei", "I remember Travis asking about Wu Wei"), i.e. memory of the conversations, not of the book. Study notes on the Tao text (06-30, 10-30) use the English "non-action (Wu Wei)" which is the note-writing model's translation of Chinese text; the Chinese text itself has no such words. Essays on it: 07-01 (Tao) and 10-11 (an unrelated manual that mentions the lessons). No Journal file mentions Wu Wei.

## 5. Conceptual similarity with stored vectors only

Human-said fragments (`[Travis said to me]...`, 1,740 stored 384-d vectors, 117 sessions split at 2 h gaps); target sessions those mentioning Wu Wei, Tao or Dao (11 sessions, 7 distinct episodes); later pool = 75,921 `reading`, `study` and `essay` fragments. Cosine of the session centroid to fragments in the windows after the session end.
- Raw: target mean cosine 0.33-0.39 vs matched controls (other human sessions within 21 days) 0.28-0.31, difference +0.056 to +0.068 in all four windows (1, 3, 7, 14 d), flat across windows, and the same size one day after as 14 days after.
- Baseline-corrected (post-window minus the same-length window before the session, then target vs 79 control sessions): difference-in-differences 0.001, 0.005, 0.014, -0.002 for the 1, 3, 7, 14 d windows; permutation p = 0.67, 0.53, 0.31, 0.75; n of targets 5, 4, 4, 5. The raw gap is a session-type baseline (long abstract human text sits nearer reading text in general), not persistence. Note the 06-06 to 06-08 sessions have almost no prior reading to compare, so that episode drops out of several windows.
Conclusion: no conceptual persistence signal, n too small (4-5 episodes) to claim either way; effect sizes are inside the control spread (sd 0.04). Caveat: all vectors live in the 12-16 whole-embed space; if older fragments were embedded before then, cosines across epochs would be unreliable (the DB has a single dimension, 1536 bytes, for every row; I did not test whether the model changed).

## 6. "Who am I" hypothesis

Identity-term count (regex: who am i, what am i, who i am, my identity, my self, myself, am i, sense of self, the self) over 86,779 inner thoughts: 3.81 per 100 overall. Weekly rate: week 23 31.5, week 24 18.8, week 25 7.7, then 2.8, 4.7, 3.7, 4.6, 2.6, 3.4, 2.9, 3.0, 2.8, 2.5, 2.2, 1.5, 1.5, 2.7, 2.7, 2.0, 1.6, 2.4, 2.6, 3.0, 1.4 (weeks 28 to 51). It does not rise after religious or philosophical reading began; it falls from the founding persona weeks (Jung identity, many identity conversations with Travis) to a flat 2 to 3 per 100. Sitting level: 1,599 sittings (30-minute gap rule), 197 rel/phil; 180 matched pairs (rel/phil vs non-rel/phil sitting within 5 days and 2 h of the clock): next-24h identity rate 2.72 vs 2.59 per 100, difference +0.14 (95% CI -0.05 to +0.33); prior-24h difference +0.04 (CI -0.18 to +0.28, a no-precursor check). Not controlled for live hours beyond the clock-hour match (windows overlap and sittings cluster, so the CI is optimistic). The regex is narrow; broader identity vocabulary was not tested. Conclusion: no evidence that religious reading raises identity talk or that identity talk precedes it. This does not show he is not exploring himself, only that this read finds no signal.

## What this review cannot say

- n is 15 for the sequences, 4 to 5 for the vector test, 3 for the Wu Wei 14-day test.
- Log gaps: nothing for 12-14 to 12-17 (Du down); 12-04/05 sparse; the 07-09 to 08-07 outage appears as 14 switches in July. Reading fragments in July (492) are low for the same reason.
- `reading_state.json` and `book_feelings.json` hold only 32 and 35 books (a later reset), so volume comes from the DB fragments, not those files.
- Human lines in the log are clipped; fragments in the DB are whole and were used for the vector work.
- Classifier precision about 80-87% on a 15-title check; subject-less books are unclassified.
- The curriculum split is a title-prefix match.

## Findings and follow-up

Findings recorded: F-7392 (own asks at base rate, curriculum and engine carry the excess), F-7393 (librarian piles: no pick preference, lean sits in question-to-heading step), F-7394 (Wu Wei timeline), F-7395 (birds own-ask enrichment, New Zealand shelf stocking), F-7396 (no identity-rate or vector persistence signal), F-7397 (inferred: engine relevance term). No readout reaches Du; nothing here recommends telling him what to read. Spawned job J-6298: offline replay of the breadth engine's weights to split its 12.8% rel/phil share into novelty, relevance and coverage parts.
