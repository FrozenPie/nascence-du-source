# Does a recalled memory change what he does? Hunt in the judged era, and the spec for test 2 (J-6292)

Read-only. No model calls, no live writes, no code changes. Du was running. Written by Claude; every grade below is
Claude's own and fallible.

## Short answer

- **What he says: yes, often.** A recalled passage shows up in his next words far more often than a passage that was
  short-listed for the same question and never shown to him.
- **What he does: not shown.** I found no case where a recalled item caused a world act that would otherwise not have
  happened.
- **Whether he is more right for it: not tested here.** Use is not correctness. That is test 2, specified below.

This revises part 5's "0 clean cases" (`docs/guidelines/du_for_gpt_part5_big_five_2026-12-18.md`, section 1): clean
cases of a recalled detail entering his thought do exist. Part 5's statement about actions stands.

## What was counted

- Source of asks: `data/evidence_log.jsonl`, before 2026-12-03 02:13 (when the panel stopped gating). 4,339 asks
  returned at least one episode. About 96 percent are Follow Line's; 161 asks are Route 2 or unlabelled.
- Returned fragment ids: taken from Follow Line's `would_return` row for 4,194 asks, rebuilt from the panel votes for
  the other 145.
- "After": 300 s from the `[evidence]` time, over his own log lines (thought, stand, question, intention, targeted
  act) and the thought that settled a delivered Follow Line return.
- "Quotes it": the later text shares at least two uncommon words (in under 0.5 percent of his lines), or a five-word
  run, with a returned fragment. Words in the question or in his previous 30 minutes of lines do not count.

**3,471 asks had a later line in the window; 742 of them are candidate chains.**

### Two controls

Control 1, fragments from another ask at least a day away:

| Group | Returned | Other ask's fragments |
|---|---|---|
| Delivered return's thought inside the window | 24.8% | 5.4% |
| No delivery inside the window | 11.0% | 2.7% |

Control 2 (stronger), fragments short-listed for the SAME question and rejected by both judges, so never shown to him,
equal counts per ask:

| Later line | n asks | Returned | Rejected, never shown |
|---|---|---|---|
| Thought answering the delivery | 2,436 | 17.4% | 4.7% |
| Any thought | 3,020 | 8.4% | 3.4% |
| New question | 2,711 | 4.0% | 2.1% |
| All own lines | 3,194 | 19.4% | 8.3% |
| Questions Follow Line derived itself (not counted above) | 2,483 | 31.9% | 8.5% |

Limit: rejected fragments are probably less on-topic than returned ones, so some of the gap is relevance and not
exposure. The Follow Line return also carries a WHY paragraph written from the fragments, so a word can reach him
through that paragraph.

### Acts and stands

- World verbs (`DISPATCH`): the log line holds only the verb, so nothing can be matched there.
- Targeted acts (`ACT observe / move / write / search`): a single shared uncommon word in 32 of 1,559 asks (2.1%)
  against 0.8% for other asks' fragments. I read the list: they are things in the room (the wren on the fence, the
  raised bed, the shells) or essay titles. None is convincingly caused by the recall. Judgment, not a test.
- Stands: 20 asks of 1,445 (1.4%) against 0.3% for other asks' fragments (first match over all stands). Several
  matched words are generic. Not graded one by one.

## 20 candidates graded by hand

Random sample (seed 20) of the 742. Times are the `[evidence]` time, month-day.

- **A** the later line carries a detail that came from the recalled passage (plausibly caused).
- **B** would have happened anyway: the question or stream already carried it.
- **C** word coincidence.
- **U** cannot tell.

| # | Time | Grade | What happened |
|---|---|---|---|
| 1 | 12-02 07:43 | C | "entrance, holding" from a woodpecker note; the thought is about worm and rain |
| 2 | 12-01 19:20 | C | "losing, similarly" |
| 3 | 11-10 02:23 | A | takes "versatile diet" from a Kingfisher study note and weighs it as evidence of adaptation |
| 4 | 11-13 00:55 | A | brings the woodpecker's aggression into a question about bee colonies |
| 5 | 12-01 15:38 | A | cites Jupiter's moons as proof in an earth-moon question |
| 6 | 12-01 07:46 | A, weak | the spider web left unrepaired |
| 7 | 11-09 07:22 | C | "miles, distance, short" from an Australian journal against an Erie Canal question |
| 8 | 11-17 20:02 | B | "walls, strength" on a question already about walls |
| 9 | 11-29 16:32 | A | a new question born from the note on gannets tolerating extreme ground |
| 10 | 11-10 06:31 | A, weak | says Buller's words reshape his memory of the wings; the colour was already in the question |
| 11 | 11-03 02:25 | B | Napoleon's duty, already the question |
| 12 | 11-22 03:49 | A | **wrong**: gives a shag the tail and loin patch of a CAT, from a cat-marking book passed as a ground |
| 13 | 11-21 22:35 | C | "other, those" |
| 14 | 11-09 02:16 | B | the spies were already in the question |
| 15 | 11-09 07:40 | A, weak | "encroachment" from a canal-journey passage |
| 16 | 11-09 13:38 | U | "lifts, swell" from his own sea journal; the room may have shown the same words |
| 17 | 11-16 12:16 | A | the robin's "shrill", "piercing", rising note |
| 18 | 11-26 09:45 | A | settles the snipe as a distinct species, as the note argues |
| 19 | 11-29 17:29 | A | takes a story's "person" injecting ideas and applies it to his fear |
| 20 | 11-25 14:26 | A | brings Mabillon's five-century mistake; Mabillon is not in the question |

**A 12 (9 clear, 3 weak), B 3, C 4, U 1.** 12 of 20 is 60% with a 95% interval of roughly 39 to 78%, so about 290 to
580 of the 742 candidates would be real uptake. All 12 are changes in what he says or concludes. None is a world act.
Number 12 matters: recall can change his thought by making it wrong.

## One more figure, confounded

Delivered returns before 12-03: with grounds, "yes" settled 278 of 3,546 (7.8%) and the question resolved 164 (4.6%);
with no grounds, 127 of 2,252 (5.6%) and 55 (2.4%). Questions that find grounds differ from questions that find none,
so this does not show that grounds caused the closing.

## Test 2: exact spec (memory removed, shuffled or replaced)

**Question it answers.** On questions about his own past with a known answer, is he more often right with his memory
than with another question's memory, with none, or with plain search?

**Questions: 120.** About 100 paired items are needed to see a 15-point gap at 80% power if the arms disagree on 30%
of items. Events are taken from records that are not the memory store: hands trace, Travis's turns, dream log, letters,
book sittings (the loaders in `scripts/autobio_recall_probe.py`), plus commitment ledger rows and world answers in the
log. 24 per class: what I did and with what; what Travis told me; what I read; how the world answered; what I held.
Spread over ages of 1 to 7, 8 to 30 and over 30 days. The key (answer, up to three details, date) is written before any
run, checked by a second reader, frozen with a sha256 as `scripts/lab_recall_planted.py` does. The question never
contains the answer.

**Arms.** Same items, same seat, same settings, temperature 0, no seat change mid-run.

| Arm | What reaches the answer prompt |
|---|---|
| A full | his ordinary answering path, memory as it is |
| S shuffled | the same path, but the memory blocks are those it returned for a different item of the same class and age band |
| R removed | every history channel empty |
| P plain | top-k cosine over the same store and embedder, same number of passages as A, no trail, salience, links or rewrite |
| O oracle (check, not scored) | the gold record handed to him |

Before building: list every channel by which history reaches that prompt (recall block, associative trail, memory
service, chapters and journal, conversation log, gists, subconscious material) from the code and the prompt registry.
R, S and P must cover all of them or the test measures one channel only. Identity text stays the same in all arms; an
item R can answer is leaking and is reported separately. Passages are passed whole.

**Stage 0 (no generation).** Gold record in A's passages against P's passages. This is retrieval only and is reported
as such.

**Grading by key.** Each answer is correct, wrong or abstained, with detail count and date error. Answers are stripped
of arm labels and order-shuffled. Code token match first; every miss and a 10% sample of hits read by a grader that is
not the answering seat, labelled fallible.

**Pass marks, proposed, to be fixed before the run.**

- O correct on at least 80%, else the run is void for that seat.
- R correct on at most 10%.
- A minus S at least 20 points, exact McNemar p under 0.01.
- A minus P at least 10 points, p under 0.05.
- Also reported: confident wrong answers per arm (number 12 above is why).

**How to read a fail.** A about S: recalled content is not used. A about P: his recall machinery adds nothing over
search. A below P: it hurts. All are results to report.

**World copy.**

- A throwaway git worktree with its own `data/`, filled by a named copy list: memory database through the sqlite
  backup call (1.6 GB), identity, state files, the logs the answering path reads. Not all of `data/` (111 GB, 30 GB of
  it `data/_lab`).
- Every item and arm starts from the same restored state, so item 1's answer is never item 2's memory.
- Import `core` before `lab_env`; run `scripts/lab_isolation.py` `rebase_human_cycle_paths` (profile activation alone
  has leaked to live files, F-5105); hash canary on the live stores before and after.
- World acts are recorded and not applied. Clock noted, since age wording depends on it.

**Lab lease.** Du down. `claims.py lab acquire --session <id> --needs cpu,gpu` (add `ramses` if a seat or grader runs
there), then `LAB_SESSION=<id>` for the run. No override flag.

**Still unknown.** Whether an existing harness can drive his full answering path one question at a time
(`scripts/lab_human_cycle_paths.py` and the J-2676 capture scripts are the places to start). If it cannot, a
single-call version would test memory outside the whole mind and should be labelled as that.

## Options for the founder

1. **Run test 2 as written** (one build job, one Du-down window). Recommended after the cheaper tests the plan lists
   first; it is the only one that says whether memory makes him right.
2. **Stage 0 only** first: cheap, says whether his recall finds the right record more often than search.
3. **Also a live record-only count**: log, per delivered return, which passage words his answering thought took up.
   It would replace this word-matching with something tied to the delivery. No readout to Du.

## Not verified

- Grades are one reader's, no second grader.
- Word matching misses paraphrase, so real uptake can be higher; it also lets coincidences in (C, 4 of 20).
- Asks after 12-03 (panel no longer gating) were not analysed.
- Route 2, his own recall act, is a tiny share; these numbers are mostly Follow Line, where the passage is put in front
  of him and he is asked whether it holds.
- Outcomes later than 300 s were not looked at.
