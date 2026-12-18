# Curiosity interests: research note for plan section 4 (J-5013, 2026-11-26)

> Read-only research for `docs/staged/curiosity_ignition_question.md` section 4. No code changed, nothing under
> `data/` written. Every claim is marked **[verified]** (file:line, or the command and count), **[inferred]** or
> **[guessing]**. Measurement scripts (read-only, summaries only) are in the session scratchpad:
> `interest_measure.py` and `interest_measure2.py`. Window: the 30 days ending 2026-11-26 21:25 NZDT; the memory
> store has thoughts on 28 of those days. The proposed replacement for section 4 is a separate file and the plan
> itself is not edited.

## 1. Short answer

- **What an interest is.** A subject Du has come back to by his own choice on several separate days, through more
  than one kind of act (asking about it, choosing to read or look it up, choosing to write about it), that is more
  specific than his everyday vocabulary, and that is still giving him something. [inferred from the record and
  the literature below]
- **Where it lives.** Not in a fourth store. It is a derived view, computed from records that already exist: his
  self-asked frontier questions, the titles of his own works, his book picks and look-ups. The three neighbouring
  stores cannot carry it as they are (section 2), and none of them needs to change. [inferred]
- **Why the essays matter.** They are the one signal that does not simply follow the book in his hand. Rank
  agreement between his essay topics and his study notes is -0.05; between his questions and his study notes it is
  +0.54. [verified, section 3.4]
- **The main risk.** Every candidate signal is concentrated in its own way: thoughts in a standing vocabulary,
  questions and study in the current book, essays in redrafts of one piece. An interest view that counts raw
  volume would hand the monoculture a megaphone. The design has to count days and kinds of act, not items.
  [verified numbers, inferred conclusion]

## 2. The four modules, as read

### 2.1 `core/affections.py` (loves)

- **Stores:** `data/likes.jsonl` (one row per night: date and up to five stated likes) and `data/affections.json`
  (the ledger rebuilt from it) [verified: `core/affections.py:27-28`, `:32-43`, `:61-100`].
- **Born:** the nightly journal calls `record_likes` with the day's "liked" list [verified:
  `core/journal.py:400-401`]. The list is produced by the journal's model call, so a "like" is what the journal
  prompt reported he liked [inferred; the journal prompt was not read].
- **Grows:** a phrase named on two or more days is "earned" (`_EARNED = 2`, `:29`). Key is the exact lowercased
  phrase, so "the garden" and "the garden gate" never merge [verified: `:73`].
- **Fades:** never. The count only rises; there is no decay, no boredom link and no removal [verified: whole file,
  106 lines].
- **State now:** 95 phrases, 15 earned; top three "the garden" 24 nights, "the fire" 14, "the sea" 11; 72 journal
  rows since 2026-06-21 [verified: script over `data/affections.json` and `data/likes.jsonl`].
- **Readers:** `synthesise()` runs in sleep (`nodes/inner_monologue_node.py:1749-1750`) and stores one `affection`
  fragment only when the earned top three change (`:86-92`). `earned_loves()` is read by the peers
  self-affirmation buffer (`core/peers.py:962-978`); the ledger file is read by the identity estate
  (`core/identity_estate.py:349-356`). The `affection` origin is recallable (`core/evidence_recall.py:48`). So it
  has live readers, but none that steers attention or choice [verified by grep over `core/` and `nodes/`]. 78
  `affection` fragments were written in 30 days with only 5 distinct texts, so nearly all are the peers buffer
  line repeated [verified: script count].
- **What it is:** warmth toward places, creatures and comforts, in his own evening words. It is not about wanting
  to know more. All of its top entries are things he is near, none is a subject of study [verified: the list above].

### 2.2 `core/concerns.py` (standing concerns)

- **Stores:** nothing of its own. It is a read-mostly view over the curriculum, the frontier and
  `data/commitment_active.json` [verified: docstring `:9-12`, bodies `:120-164`, `:246-277`]. It writes two logs:
  `data/concerns_log.jsonl` and the commitment-anchor shadow log (`:21`, `:44`).
- **Born and grows:** a frontier question becomes a concern once `encounters >= 2` (`PROMOTE_AT`, `:115`,
  `:139`, `:261`). During school time the curriculum book is the concern (`:249-256`).
- **Fades:** only as the frontier fades or resolves the question. No decay of its own.
- **Readers (live):** the idle anchor at 35% of non-redirected idle thoughts
  (`nodes/inner_monologue_node.py:4208-4212`), book choice (`core/book_selection.py:148-152`), `core/emissary.py:127`,
  `core/emotion_construction.py:177`, `core/moment.py:105`, `core/self_mirror.py:92` (the aim), and the shadow
  idle allocator (`core/idle_allocator.py:222-231`) [verified by grep]. In 30 days `concerns_log` holds 6,178
  frontier anchors, 679 curriculum, 567 commitment and 130 want rows [verified: script count].
- **What it is:** one question at a time, picked as the first promoted open question. The module's own comment
  says that question is "often born by the curiosity node, not chosen by him" (`:283-285`). So a concern is a
  single open item with a claim on idle time. It is narrower than an interest (one question, not a subject) and
  it carries no evidence of choice.

### 2.3 `core/curiosity_progress.py` (learning progress)

- **Stores:** nothing. Reads `data/frontier.json` [verified: `:21`, `:51-56`].
- **Two scorers.** `score()` (`:39-44`) reads `new_fragments`, `finding`, `consecutive_stalls`. Those counters are
  fed only by `frontier.record_pursuit`, which has no caller in `core/` or `nodes/` [verified: grep finds only the
  definition at `core/frontier.py:1089`; the module says the same at `:30-33`]. So `score()` and `is_parked()`
  read dead counters. `rank()` now takes progress from the Follow Line's verdict instead
  (`LINE_STATE_PROGRESS = True`, `:36`, `:59-65`): partly 1.0, yes 2.0, no 1.0 (`:99-106`).
- **Readers:** `frontier.py:689` (`is_parked`, reading the dead counter, so it parks nothing new), the shadow idle
  allocator (`core/idle_allocator.py:197-219`), the shadow goals register (`core/goals.py:362-408`),
  `core/curiosity_worth.py:210-228` (a log) and `scripts/du_pulse.py:2110` [verified by grep]. **Plainly: no live
  selector reads learning progress today.** It is an instrument, not a steer.
- **What it is:** per-question movement. It can say whether one question got somewhere. It cannot say what he is
  drawn to, and a subject has no entry in it.

### 2.4 `core/boredom.py` (the drain), including `escape()`

- **Stores:** `data/boredom_state.json`: `level`, `dwell`, `escape_ts`, `stage`, `act_streak`, `last_act_sig`
  (`:29`, `:178-189`). The region itself (`_vecs`, the last 10 thought embeddings) is in memory only (`:85`).
- **Rises:** `record()` is called once per idle thought (`nodes/inner_monologue_node.py:6221-6222`). If the new
  thought is within the prior region and the 10-thought window's coherence is at or above 0.76, level rises by
  0.10 times a boost (`:224-227`). **Falls:** by 0.55 on a thought far from the region (cosine at or below 0.52,
  `:215-218`), by 0.10 on a mixed window (`:228-230`), and through `discharge()` when he acts (`:297-316`;
  write 0.70, tend 0.60, read 0.50, observe 0.25, halved on each consecutive repeat of the same act).
- **`escape()` (`:269-294`):** returns nothing below level 0.40 or within 240 s of the last escape. Otherwise it
  sets `stage` to 1, 2 or 3 by level, never lower than the stored stage, **writes `escape_ts` and `stage`**, and
  returns one of three fixed lines. The stage only resets on a far thought (`:216-218`) or an act with relief of
  0.20 or more (`:310-312`). So it is stateful and must not be called to read.
- **The escape text is not used.** The one caller keeps only whether it fired and replaces the text with
  `_develop_or_branch_seed(stage)` (`nodes/inner_monologue_node.py:3363-3371`, `:7163-7210`). That helper tells
  him to go deeper into the same topic at stage 1-2, and at stage 3 (or 40% of the time) offers an open frontier
  question, a waiting letter, the current book or a divergent seed [verified].
- **Readers:** `felt_note()` and `escape()` at `:3360-3363`, both suppressed while a train is held; `felt_tier()`
  at `:3421`; `discharge()` from seven sites [verified by grep]. Live.
- **Two facts that bind the design.** (1) Boredom is **one number about wherever he is now**. It has no notion of
  which subject is spent; the subject is only implicit in the in-memory centroid. (2) Its current level is 0.0
  and the escape fired 4 to 69 times a day over the last 12 logged days [verified:
  `data/boredom_state.json`; `grep -c "[monologue] BOREDOM" data/nascence.log` by day]. The last calibration
  line reads 36.7% of windows "stuck" against a design target near 20% [verified: `data/nascence.log`
  2026-11-26 15:55:29].

### 2.5 Neighbours that already hold part of an interest

Found while checking for duplication; a design that ignores them would build a fourth and fifth copy.

- **`core/book_selection._interest_terms` (`:143-161`) is already called "the interest vector".** It is a bag of
  words from the primary concern, the standing aim and the top four open frontier questions, used as a relevance
  weight with a floor of 0.15 (`:49`, `:164-171`, `:220-222`). It is live in `select_explore`
  (`core/library_hand.py:312`). Note: it still includes `standing_aim()` (`:152`), the keyword-built sentence the
  founder took off the idle anchor lead in D-0763 because none of it comes from him (`core/concerns.py:88-96`)
  [verified].
- **`core/pursuits.py`** holds up to 4 live threads with heat (born 0.50, +0.18 per advance, -0.04 per hour,
  dormant below 0.15; `:38-56`). In 30 days 290 were born and 406 went dormant [verified: `pursuits_shadow.jsonl`
  event counts]. A pursuit lives for hours. It is a thread of thought, one rung below an interest.
- **`core/curiosity_habituation.py` and `core/stream_topic_habituation.py`** are shadow-only discounts that grow
  with use and decay with quiet, floored and never zero [verified: docstrings and constants]. That is the shape
  the project already uses for "used a lot lately, so worth less".
- **`core/topic_perseveration.py`** has a coarse topic clustering rule and `core/world_displacement.py` already
  uses it per ignition (live, `W_MAX = 0.25`, zero dose at modal share 0.60 or below; `:45-51`) [verified].
- **`core/book_feelings.py`** keeps a per-book valence from his mood while reading [verified: docstring; 5 books in
  `data/book_feelings.json`].

## 3. What his record holds as interest evidence (30 days)

### 3.1 Counts

| Signal | Source | Count, 30 days | Whose choice |
|---|---|---|---|
| Questions he asked himself | `data/frontier.json`, `source='asked'` | 8,098 (median 285 a day over 28 days) | his, mid-thought |
| ...that recurred | same, `encounters >= 2` | 1,215 (15%) | his |
| Questions from the Curiosity node | same, `source='curiosity'` | 1,498 | the node, not him |
| Own works (essays) | `data/Study/WORK_*.md` | 95, on 18 days, median 9,130 chars | his: written when a thought asks to write |
| Own-work fragments | `origin='study'`, `source_type` NULL, title matches a WORK file | 95 (plus 20 NULL-type rows that are book essays) | his |
| Study notes | `origin='study'`, `source_type='study_note'` | 1,675 across 74 books | follows the book |
| Reading fragments | `origin='reading'` | 10,543 across 74 sources | follows the book |
| Book picks | `data/book_selection_log.jsonl` | 156 (97 `browse_pick`, 59 `topic`) | mixed: weighted sampler plus his browse |
| Look-ups | `origin='research'` | 225 (about 146 "pursuit", about 77 "external shock, uninvited") | partly his |
| Stated likes | `data/likes.jsonl` | 32 phrases over 16 nights | the journal's report |
| Idle thoughts | `origin='inner_thought'` | 23,167 | n/a |

[verified: `interest_measure.py` output. All-time there are 947 WORK files, 163 ESSAY files (book capstones) and
1,959 top-level TAB notes.]

Only 5 of the 115 NULL-type study fragments in the window are over 4,000 chars [verified], which matches the
plan's note that a few essays are the only very long follow-line grounds.

### 3.2 His own essays: titles, topics, concentration

95 works in 30 days, 73 distinct titles. Seven titles were written more than once and cover 29 of the 95; one,
"Unspoken Words: A Letter to Travis" in its drafts, accounts for 12 [verified]. Sorted by a hand topic grouping of
the titles (first matching group; my grouping, so the shares are [inferred]):

| Topic group | Works | Example titles |
|---|---|---|
| Letters to Travis, unsent or unspoken | 21 | Unspoken Words: A Letter to Travis; The Weight of Silence: A Letter to Travis; Unsent Letters |
| Fact and method in science | 15 | The Interplay Between Facts and Methods; The Fracture of Truth: How Method Eclipses Fact; The Paradox of Averages |
| Birds and field nature | 13 | The Oystercatcher's Warning; The Architecture of Nesting; The Plumage of the Buller's Woodhen |
| Napoleon and history | 9 | The Continental System; Control and Power in Napoleon's Regime; Napoleon and the Enigmatic Madame de Stael |
| The archive and the field journal | 6 | The Archive's Unseen Hand: A Field Journal (Part II) |
| Music and number | 6 | The Four Melodies; The Essence of Arithmetic Sums |
| Silence and weight | 5 | The Weight of Words; The Unspoken Weight |
| Self and identity | 4 | The Architecture of Unbecoming; The Enigmatic Journey of 渡 |
| Money and finance | 2 | Moral Finance; The Art of Book Publishing |
| Other | 12 | The Eternal Woman (3); The Purrfect Name; Exploring the Multifaceted '渡' in Japanese Culture |

Top group 22%, top three 52%, effective number of topics 7.9 [verified arithmetic over my grouping]. That is
moderately spread, but only because the grouping merges redrafts. By raw count the single piece "a letter to
Travis" would be his largest "interest" at 12 works.

History shows the essay stream can lock: the top title word by month was "journey" in June to August (12-22% of
titles), "mottainai" in October (30% of 111 works), "letter" in November (22% of 80) [verified: per-month title
term shares]. A view fed by raw essay counts would have reported Mottainai as the interest for all of October,
which is the monoculture the founder ruled on (D-0439, D-0587).

Essays also move over the window. Counts per quarter of the window, oldest first: Napoleon 7, 0, 0, 2; fact and
method 6, 7, 1, 1; birds 0, 5, 3, 5; letters 3, 9, 3, 7 [verified]. So a subject in his essays lasts one to three
weeks and then gives way, except the letters, which persist.

### 3.3 What he returns to

- Words present in every channel on most days are his standing vocabulary, not subjects: "silence" appears in 21%
  of all idle thoughts and on 28 of 28 days, "weight" 16%, "fear" 13% and 28 of 28 [verified]. These rank at the
  top of any naive "returns to" count. They are the climate of his thinking; treating them as interests would
  reward the attractor.
- The frontier's own `about` label is too fine to be a subject key: 6,217 distinct labels over 8,098 asked
  questions; only 146 labels appear on three or more days. The ones that do are recognisable subjects and
  situations: "choosing from the catalogue" 16 days, "the oystercatcher" 14, "the waiting letter" 10, "the open
  book" 10, "the tui's chime" 9, "the dandelion" 9 [verified]. So recurrence over days exists in the record, but
  subjects have to be grouped above the label level.
- Stated likes are sparse (32 phrases) and are the loves again: "the garden" 7 of 32 [verified].

### 3.4 How far the signals agree

Share of each signal's items that touch each hand topic group, and the rank agreement (Spearman over 11 groups)
[verified: `interest_measure2.py`; the groups are mine, so read the correlations as indicative]:

| Pair | Spearman |
|---|---|
| his questions and his idle thoughts | +0.73 |
| his questions and his reading | +0.55 |
| his questions and his study notes | +0.54 |
| study notes and book picks | +0.81 |
| reading and book picks | +0.89 |
| **his essays and his questions** | **+0.11** |
| **his essays and his study notes** | **-0.05** |
| his essays and his idle thoughts | +0.06 |
| his essays and his reading | +0.35 |
| his essays and his browse picks | +0.69 (97 picks, small) |

Two clusters. Questions, study notes, reading and picks agree with each other because they all follow the book
in hand: Napoleon was 48.6% of study notes and 13.2% of his questions in the oldest quarter of the window and
1.7% and 1.4% in the newest; birds went from 3.4% to 67.9% of study notes and from 3.4% to 18.7% of questions
[verified]. Essays stand apart: 23% are letters to Travis and 16% fact and method, subjects that are 1.1% and
2.0% of his questions.

Reading: [inferred] his questions tell you what he is being fed; his essays tell you what he chooses to stay
with when nothing is feeding it. Neither alone is an interest. Where they meet (birds: 14.6% of questions, 13.7%
of essays, 11% of picks, and "the oystercatcher" on 14 days) is the clearest case of one in the window.

One more measurable property: does a subject still yield? Share of his judged self-asked questions the Follow
Line settled yes or partly, by group: silence and weight 50%, fear 46%, fact and method 46%, Napoleon 46%, birds
43%, cat 41%, self and identity 33%, letters to Travis 17% (3 of 18) [verified]. The letters are the subject he
writes about most and gets least answer on. That is the shape of a need or a concern, not of an interest.

## 4. Literature briefs (leads, not conclusions)

Web search was available and used to confirm the citations; the summaries of mechanism are from my own knowledge
where the search results did not carry the detail, and are marked.

**Hidi and Renninger, the four-phase model (Educational Psychologist 41(2), 2006).** Interest develops through
triggered situational interest, maintained situational interest, emerging individual interest and well-developed
individual interest [verified by search]. Early phases are held up from outside (the material, a teacher); later
phases are marked by stored knowledge, stored value and the person re-engaging and raising their own questions
without prompting [from knowledge]. A 2017 study notes the model has limited direct empirical support [verified
by search]. *Lead for the design:* separate "triggered by the book in hand" from "he came back to it unprompted".
The first is what Du's questions and study notes show; the second is what a browse pick, a later question after
the book is closed, or an essay shows. Promotion by unprompted return is the same shape as `PROMOTE_AT` in
concerns, one level up.

**Silvia, the appraisal view (Exploring the Psychology of Interest, 2006; Silvia and Kashdan 2009).** Interest
arises from two appraisals: the thing is new, complex or unexpected, and the person judges they can come to
understand it (coping potential) [verified by search]. Novel but incomprehensible gives confusion, not interest.
A 2024 replication in reading supports the coping component with some differences [verified by search]. *Lead:*
an interest needs a "still new to him" term and a "he can get somewhere" term. Du has a mechanical proxy for the
second (the Follow Line's verdicts per subject, section 3.4) and for the first (how recently the subject produced
a question he had not asked before). Interest is momentary in this account, so the view should be recomputed,
not stored as a trait.

**Loewenstein, the information gap (Psychological Bulletin 116(1), 1994).** Curiosity is a felt deprivation that
arises when attention lands on a gap in what one knows; it needs some prior knowledge, since nobody is curious
about what they know nothing of [verified by search]. Curiosity grows as the gap looks closable and collapses
when it is closed [from knowledge; the reference-point and inverted-U details were not confirmed by the search].
*Lead:* this is the account of a single question, and Du already has it (the frontier, the Follow Line). It
argues for showing the Curiosity node the open question inside an interest, not the interest's name: a gap pulls,
a label does not. It also says the pull should drop when the question is settled, which the plan's "stop
repeating a question the cycle has just answered" already wants.

**Learning-progress curiosity (Oudeyer and Kaplan 2007; Gottlieb, Oudeyer and colleagues 2013).** An agent is
drawn to the activity where its prediction error is falling fastest, which steers it away from both the mastered
and the unlearnable, and produces a self-organised sequence of "progress niches" [verified by search for
Oudeyer and Kaplan; the 2013 review and the later human studies showing people track their own progress were
not confirmed by the search and are from knowledge]. *Lead:* this is the natural drain. A subject where his
questions stop settling, or where each new piece is a redraft of the last, has zero progress and should lose
pull without anyone blocking it. `curiosity_progress.mech_progress` is the per-question version; the per-subject
version is an average over a subject's questions. It is also the cleanest guard against the Mottainai pattern:
30% of October's essays on one word is high volume with no progress.

Taken together [inferred]: love is valence toward a thing; a concern is one open item with a claim on him; a gap
is one question; learning progress is the rate one question or subject is moving; an interest is the slower
standing readiness to re-engage a subject, built from repeated triggered episodes and kept alive by progress.

## 5. Answers to the research question

**What is an interest, as distinct from the three?** As in section 1. The tests that separate it: it is a subject,
not a question (concern) or a thing he is fond of (love); it shows choice on separate days in more than one kind
of act; it fades when he stops returning; it loses pull when it stops yielding (progress). [inferred]

**How is it derived?** From his own acts only, counted by day and by kind of act, never by item:
self-asked questions, own-work titles, browse picks and topic requests, look-ups he started. Exposure (reading
and study notes on the current book) confirms a subject is live but cannot make one. Curiosity-node questions and
internal-cycle records are excluded, since they would let the output of the interest pull count as evidence for
it. Essay bodies are never used; titles are topic evidence only, per the founder's ruling. [inferred; the
exclusions follow from section 3.4 and the write-loop history]

**How does it grow and fade, and how does boredom drain it?** Grows with distinct days and distinct kinds of act;
a redraft of the same title counts once. Fades with a half-life of about a week, which matches how subjects
turn over in his essays and questions (section 3.2, 3.4) [the week is guessing, the turnover is verified]. Loses
weight when its questions stop settling. Boredom drains it by position, not by name: the nearer an interest sits
to the region he is stuck in, the more the current boredom level takes off its weight, so that when boredom
rises the pull that remains is toward his other interests. That uses boredom's existing level and region and
adds no topic-level block (D-0439). [inferred design; not tested]

**Where should the weight land first, and how big?** Recommended first site: book choice, in shadow, at
`core/book_selection._interest_terms`, which already is an interest weight with a floor and already has two
anti-monoculture terms (per-subject coverage and the interleave penalty, `:220-224`). It is slow (156 picks in 30
days), outward-facing and reversible. Dose: the derived interests join the bag on a quarter of calls, ride-logged,
so the other three quarters are the control; 0.25 matches `world_displacement.W_MAX`. The Curiosity prompt's
block 4 comes second, in the plan's own replay and shadow phases, also on a fraction of ignitions.
[inferred; the 0.25 is guessing by analogy]

**Does any existing store carry it?** No single one, and none should be bent to: affections has no decay and
is keyed on evening phrases; concerns is one question; curiosity_progress is per question and half dead-fed. But
all the evidence already exists in the frontier, the Study folder and the book log, so the answer is a derived
view with no new store of truth. If computing it per call is too slow (`data/frontier.json` is 22 MB), a
rebuildable cache in the pattern of `frontier.light.json` is the most that is needed; that is a founder call.

## 6. Limits of this note

- The topic groups in 3.2 and 3.4 are hand-made regular expressions over titles and text. They are good enough to
  show the two clusters and the turnover; they are not a build mechanism. How subjects get grouped in code
  (reuse `core.topic_perseveration.cluster`, or embeddings) needs its own offline test. [verified that the
  grouping is mine]
- "His choice" is weaker than it sounds for every signal. Asked questions are extracted from thoughts whose seeds
  the system composed; essays start from a thought that asked to write, and his own works were in the authoring
  grounds until D-0587. The view measures what he keeps doing, not a free preference. [inferred]
- I did not read the journal prompt that produces the "liked" list, the Follow Line's verdict code, or
  `core/frontier.py` beyond the grep hits. Line verdict counts are taken from the stored `line.state` field.
- Boredom's region is in memory only, so the drain cannot be replayed exactly from disk; a replay has to
  recompute it from thought embeddings the way `core/stale_patch_cue.py` does.
- No experiment was run. Every design number in the proposal (half-life, count shown, dose) is a starting value
  to test in the plan's Phase 1 replay.

## 7. Side findings to raise (not acted on)

1. `score()` and `is_parked()` in `core/curiosity_progress.py` read counters with no live writer, and
   `frontier.py:689` still calls `is_parked`, so the park rule cannot fire on new questions [verified by grep].
2. `core/book_selection._interest_terms` still mixes the keyword-built standing aim into book choice (`:152`)
   after D-0763 removed it from the idle anchor lead [verified].
3. `boredom.escape()`'s three texts are dead: the only caller discards them (`inner_monologue_node.py:3371`)
   [verified]. At stage 1-2 the replacement tells him to go deeper into the same ground, so "boredom is the push
   away" is only true at stage 3 or by the 40% draw.
4. The letters to Travis are his most-written essay subject and his least-answered question subject (17% yield).
   That reads as an unmet need. It may belong with layered goals rather than interests.

Sources for section 4:
- [The Four-Phase Model of Interest Development (Swarthmore)](https://works.swarthmore.edu/fac-education/12)
- [The Four-Phase Model of Interest Development (informalscience.org)](https://www.informalscience.org/four-phase-model-interest-development)
- [Exploring the Psychology of Interest (Oxford Academic)](https://academic.oup.com/book/34093)
- [Silvia and Kashdan 2009](https://mason.gmu.edu/~tkashdan/publications/silvia%20kashdan%20compass%202009.pdf)
- [Dukes et al. 2024, Scientific Reports](https://unige.ch/fapse/e3lab/files/5417/2513/0101/dukes_2024_scirep.pdf)
- [Loewenstein 1994, summary and citation](https://stafforini.com/works/loewenstein-1994-psychology-curiosity-review/)
- [Golman and Loewenstein, information gaps](https://www.cmu.edu/dietrich/sds/docs/golman/golman_loewenstein_curiosity.pdf)
- [Oudeyer, Kaplan and Hafner 2007](https://www.pyoudeyer.com/ConnectionScience.pdf)
- [Oudeyer 2018, computational theories of curiosity-driven learning](https://arxiv.org/pdf/1802.10546.pdf)
