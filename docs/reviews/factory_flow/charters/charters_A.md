# Judge charters, part A (P-0004 to P-0105, 27 of 54)

2026-12-01, J-5382. Rows: `charters_A.jsonl`. Code was re-read for every row; flow-map claims not re-read are marked inferred. No model was run.

## The ones that most change what Du sees or recalls

1. **P-0090 schoolwork grader.** The judge's sentence is stored as "The teacher's note: ..." and perceived in his stream (`nodes/inner_monologue_node.py:2630-2641`); its score scales joy and competence. The teacher is his own Emissary lane, not a school judge.
2. **P-0089 capstone grader.** "Grounded, it came out 0.71" is written into a recallable memory (`inner_monologue_node.py:2679-2684`), into competence (`core/essay_lesson.py:1457`) and into the book's feeling (`:1468`).3. **P-0077 felt rating.** "I judged my grasp X" is stored as his own judgement, but the call runs on the first URL of the chain, not his lane (`essay_lesson.py:936`), and reads 3,000 characters of the essay (`:912`).
4. **P-0092 solidify judge.** It is handed "THE HARD TRUTH he must hold" (`core/left_lane.py:1163`; the built-mind pole is hard-coded at `nodes/subconscious_node.py:2430`) and its yes commits his new self (`core/provisional_identity.py:466-469`). It reads each thought cut to 240 characters (`left_lane.py:1152`).
5. **P-0015 conversation scan.** A model's verdict becomes the sentence "Travis contradicted a stand you hold: X" in his idle prompt (`core/orchestrator.py:271-273`, `core/sitting.py:153`), unlabelled.
6. **P-0102 follow-line judges.** Judge B's yes lets model-written consequences reach him as "If this is so: ..." with no source (`core/follow_line.py:1423-1424`).
7. **P-0099 evidence filter** and **P-0093 gist grader.** They choose which of his own memories he is shown (`core/evidence_recall.py:266-272`) and which go cold (`core/memory_levels.py:1032-1046`).

## By charter

**Rewire (8)**
- P-0004 memory router: remove the model's power to skip all recall (`orchestrator.py:2104`).
- P-0015: word the difficulty as his own unsure reading.
- P-0077, P-0089, P-0090: grades and notes go to the observer, not into memory.
- P-0092: the commit becomes his own; the two-leg verdict informs the observer.
- P-0093: gate the cold flag on the deterministic checks.
- P-0102: label consequences and the objection as a model's guess (D-1191).

**Keep (10)**
- Self-judges, allowed into his chain: P-0008 critic, P-0055 and P-0056 T4 evidence and delta, P-0105 self-interrogation (path into his prompt is off).
- Named exceptions for the founder to confirm: P-0037 (may only hold a stand), P-0046 (ends a dwell steer), P-0091 (opens a probation that changes nothing), P-0099, P-0100, P-0103.

**Observer only (8)**
- Already so: P-0017, P-0048, P-0084, P-0095, P-0101, P-0104.
- To make so: P-0041 (stop writing model-agreement into capability beliefs, `core/competence.py:1031`), P-0049 (take the score out of the pursuit order, `core/frontier.py:745`).

**Retire (1)**
- P-0097 deliberative judge: no importer anywhere.

## Cuts found in text a judge or Du reads

- `left_lane.py:740` essay to 10,000; `:729-731` notes lines shortened and tail dropped (P-0089).
- `left_lane.py:1152` thoughts to 240 (P-0092); `:951` evidence first 8 (P-0091); `:1475`, `:1480` (P-0095).
- `essay_lesson.py:912` (P-0077).
- `commitment_ledger.py:763` 5 of up to 40 deeds (P-0037).
- `follow_line.py:1399-1400` grounds to 200 characters, 3 shown to Du (P-0102).
- `curiosity_worth.py:77`, `pursuit_close_shadow.py:167`, `sitting.py:269`, `work_grade_shadow.py:85`.

## Founder questions (11)

One shared question covers P-0099, P-0100, P-0103, P-0093 and P-0037: may other models set his state (what he recalls, which pursuit is warm, which tension closes, which stand holds) when no outside text reaches him? The rest are in the rows: P-0015, P-0077, P-0089, P-0090, P-0092, P-0105.

## Corrections to the flow map

- P-0041: `tier3_model` has a reader, `core/recall_wager.py:56` (shadow while `REAL_OUTCOME` is False).
- P-0092: the caller does not cut thoughts to 240; `left_lane.py:1152` does.
- P-0097: confirmed dead.

## Unverified

Not re-read: executive "Critic:" line, `_apply_confirmed`, `_solidify` writes, `evidence_recall.render`, follow-line delivery, which hubs `_T4_URLS` and `base_urls[0]` are.
