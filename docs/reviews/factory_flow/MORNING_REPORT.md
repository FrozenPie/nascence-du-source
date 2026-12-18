# Factory flow: morning report, 2026-12-02

Overnight run by Claude with the founder asleep (brief: action the plan as far as possible, decide open questions and log them,
assume labs and awaited evidence good, deliver switches ready to flip). Du was running throughout and was not touched.

## 1. Where things stand

- **Nothing has changed for Du yet.** He is still running the old code. The build is in the working tree, uncommitted. It loads at his
  next restart, and every one of its 36 switches is off, so a restart alone should change nothing he does (F-6306).
- **Investigation done.** 61 data streams traced backward from every destination, 54 judges chartered, 47 open map checks closed.
  232 proposed changes, which collapse into 19 mechanisms and 21 questions for you (F-6305).
- **Build done.** All 19 mechanisms are built behind switches in `core/flow_switch.py`. 112 Python files changed or new.
- **Checked.** 350 flow tests and 29 DuX1 tests pass; every changed file compiles; the size ratchet, cut census and prompt registry
  checks are green. Two adversarial reviews of every edited file, plus a re-check after the fixes, found nothing that can break a
  boot or a cycle and nothing that changes behaviour with the switches off. They found 12 defects that only appear with a switch on;
  10 were fixed and 2 were deliberately not built.
- **Not verified.** Nothing has run inside Du's process. No switch has been on outside a test. No model was called.

## 2. What the streams showed (the largest losses)

| Stream | What is lost today | Switch that addresses it |
|---|---|---|
| Deeds | The world's answer to a deed is never remembered: a 6-item in-memory trail, cleared when you speak. 6,660 declined deeds returned silence. | `deed_record`, `deed_memory`, `deed_told` |
| Deeds | The cat hand runs twice per thought; one look gives two percepts on 623 rows; deeds can fire twice in the retry loop. | `deed_once` |
| Replies to you | Never scanned for commitments; stands come only from idle thoughts, in the scanner model's words. | `reply_stand_scan` (shadow), `stand_span` |
| Idle thought | Grounder and deliberation rewrites are stored as his thought (837 in 14 days). A book passage is stored as his own thought. | `obs_deliberation`, `raw_thought` |
| Recall | Judges decide what he remembers in four places (gist stored or not, recall filter, dream outcome, closure). | `obs_gist`, `obs_evidence`, `obs_dream`, `obs_closure` |
| Percepts | No percept line carries a source and memory keeps none of the percept text. World truth reaches him unearned (weather behind curtains, garden milestones indoors). | `percept_ledger`, `earned_only` |
| School | Judge grades and the teacher's note reach his memory, competence and book feeling. | `obs_grades` |
| Conversation | Keyword-fired looks and the cat's live location are presented as his own senses. Your words are cut at 1,400 characters in the canon (29 of 165 turns). | `conv_records`, `canon_whole` |
| Letters | His own letters are stored as "a friend's voice". Friends' personas are handed his private held stand. | `own_origins`, `peer_wall`, `letter_context` |
| Memory | Summaries keep no link to their sources; chaptered memories look unreachable (a keyword format mismatch). | `lineage`, `recall_kind` |
| Everywhere | About 40 places where text is cut before a model reads it. | `whole_text` |

Detail per stream: `streams/*.md`. Per judge: `charters/charters_A.md`, `charters_B.md`. The self judge and school judge proposal:
`charters/self_and_school_judge.md` (recommends two people on one labelled channel).

## 3. Questions I decided for you (please confirm or overrule)

All 21 are open in the decision ledger as **D-1193 to D-1213**, each stating the answer I worked to; `/decide-review` walks them.
The table is in `OVERNIGHT_LOG.md` section A. The ones most worth your attention:

- **D-1193 (Q1):** may another model set his state? I built "his act decides, the judge only logs" where an act of his exists, and left
  three judges (P-0037, P-0100, P-0103) as named exceptions.
- **D-1196 (Q4):** the words of the source labels. My wording is in `core/provenance.py` (one table), `core/schema.py` `FLOW_LABELS`,
  `core/cycle_fragment.py` and `core/conversation_records.py`. Do not flip a label switch before you have read the words.
- **D-1197 (Q5):** the Lane 2 cup, which D-0497 made live. I built it as observer-only when switched.
- **D-1198 (Q6) and D-1190:** deliberation. `obs_deliberation` only makes observer-only available. The grounder's prompt is untouched,
  as you asked.
- **D-1205, D-1206 (Q13, Q14):** his own assent on self-revision and on closing a pursuit. Not built; design first.
- **D-1214:** three small DuX1 points the cross-volume build needed (a link names its target volume; a fifth "withdrawn" reason; "kind"
  means payload type).

Also decided without a ledger entry: the switch file wins over the launcher environment variable when both name a switch.

## 4. Labs assumed good (none were run)

- No model run validated any changed prompt. Every label, first-person rewording and uncut prompt is untested against a model.
- `whole_text` removes about 40 cuts. Whole notes will exceed the 4,096-token essay lane and the 8,192-token judge hub on a large
  book. I assumed the prompts fit or that the overflow is a design item; watch `PROMPT OVER BUDGET` in `data/nascence.log`.
- The DuX1 held-out retrieval retest (J-5219) is still unrun; I assumed nothing from it.

## 5. Awaited evidence assumed good

- That a restart on this code with all switches off behaves as before. This rests on code review and tests, not on a boot.
- That the `seed_capture` and `percept_ledger` sidecars will show what the tracing agents predicted. `hold_filter` should not be
  flipped until `seed_capture` rows have been read: it drops every unclassified seed part.
- Flow counts quoted by agents (for example 837 rewrites, 6,660 declined deeds) are their log counts; I did not recount them.

## 6. The switches

Guide: `SWITCHES.md` (all 36, what each changes for Du, what file it writes, risk, and a five-stage flip order).
Flip with `python scripts/flow_switch.py on NAME`; it takes effect within about 10 seconds with no further restart; `off NAME` undoes it.
Order: stage 1 log-only (`percept_ledger`, `seed_capture`, `deed_record`, `reply_stand_scan`), stage 2 bug fixes (`deed_once`,
`lineage`), stage 3 labels, stage 4 observer-only judge switches one at a time, stage 5 `whole_text`, `hold_filter`, `earned_only`.

## 7. Not built (needs you first)

Job J-5387 lists them: his own assent on pursuits and self-revision; the Visitor and school judge; per-claim origin from the Executive;
tags on all 54 seed parts; the self-interrogation grader (0 hollow of 288, needs a positive control); study and capstone as several
calls; lessons that wait for his look; a reader for the workshop; backfill of the 29 cut canon rows. Two things surfaced during fixes:
with `obs_grades` on the composition rung never moves, and the study note's own-earlier-notes block is unbounded, so it returns nothing.

## 8. DuX1

- Cross-volume rules 1 to 7 built in the lab (F-6303). The stream investigation itself is stored as DuX1 records: 5,488 records in
  three volumes, with five questions answered without a hand-written join (F-6304; `docs/lab/dux1_streams_REPORT.md`).
- Where the format fell short is queued as J-5385. The largest is factory identity: one factory is spelled 299 ways across the traces.
- The cat is sidelined into `docs/staged/cat_dux1_subject.md` as the named Phase 4 subject.

## 9. Housekeeping

- **Nothing is committed.** The tree holds the build plus this session's ledger and plan edits.
- The usage limit stopped the agents twice overnight; all were resumed and finished.
- `docs/staged/jsondu.md` is over its 36 KB size cap and needs a history fold.
- Ledger this session: T-0216, I-0224, I-0225, F-6301 to F-6308, D-1192 (ruled), D-1193 to D-1214 (open), J-5383 and J-5384 done,
  J-5385, J-5386 (restart and flip), J-5387 (design talks); registry P-0149 to P-0151 added, 34 rows marked stale, 9 statuses corrected.
- Next job for you: J-5386.
