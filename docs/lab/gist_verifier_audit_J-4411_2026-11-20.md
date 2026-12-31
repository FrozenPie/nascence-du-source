# J-4411 (M2): audit of the gist-faithfulness verifier on a 72-gist blind sample

Status: analysis done, nothing built, nothing in core/ changed. `EPISODIC_DEMOTION_PAUSED` untouched; recommendation is to keep it on. Plan: `docs/staged/memory_review_adoption.md` (M2). No model hub was called. No prompt site added or changed.

## 1. Sample
- Frame: every row of `data/memory_levels_shadow.jsonl` with a numeric LLM grade (3,170 rows, 2026-06-17 to 2026-11-20), minus the 62 gists already in the J-3083 set, so this is a fresh sample. The frame holds rejected gists as well as passed ones, and the verdict used is the production verdict as logged (pass = faithful >= 0.75 and no GENUINE invention claim).
- 72 gists, seed 4411: episodic 33 (24 pass, 9 reject), semantic 24 (18, 6), self 15 (12, 3). Episodic is oversampled because it is the paused kind. Each cell is split into age terciles (24 old, 24 mid, 24 new). Source mix: Q/A episode rows 33 gists, book fragments 23, study notes 22, inner thoughts 15, "Travis said to me" rows 3.
- Sources were read from `data/memory/nascence.db` opened `mode=ro`, by the logged `source_ids`; 4 source rows no longer exist. 52 of the 72 gists are stored; for those the full stored gist text is used. 10 rejected gists are cut at 400 characters (the log's cut).
- Files (all under `docs/lab/J-4411_data/`): `J-4411_build_sample.py`, `J-4411_items.json` (gist, full sources, logged verdict), `J-4411_blind_sheet_1..6.txt` (what the labeller saw), `J-4411_labels.py` / `J-4411_labels.json`, `J-4411_analyze.py`, `J-4411_sheet.tsv` (the data sheet: one row per gist with strata, logged grades, every check's flag, label and note), `J-4411_results.json`.

## 2. Labels (model labels)
These are model labels: one reader (Claude), one pass. The sheets were blind: no grade, feedback or flag was shown. Each gist was read against the first 300 characters of every source (the distiller's own input), and 12 items were then checked against the full sources with greps (marked `[checked]` in the notes). Tiers:
- **bad** (9): a checkable error against the sources. Misattribution 5 (#5, #14, #44, #52, #60), question premise stated as fact against the answer 3 (#0, #21, #41), content from outside the sources 1 (#22).
- **wf** (8): consistent with the sources, but states as a fact about the world something that only a generated question presupposed and Du's figurative answer went along with (#18, #24, #32, #36, #48, #64, #68, #70). This is the class F-3551 counted as an error in its sample #12 (Continental System). All 8 are episodic.
- **borderline** (7): small detail distortion or conflation.
- **good** (48). All 15 self gists are good.
By kind, bad: episodic 7 of 33, semantic 2 of 24, self 0 of 15. Bad by age: old 2, mid 3, new 4.

Two misattribution shapes appear. The memoir shape (narrator's "I" given to the person in the title; #44, #52) is the one F-3551 and J-4123 found. The more common one here is new: in a conversation row the gist gives Du's answer to Travis, or swaps who did what (#5 "Travis discusses ... a bridge and a wall", #14, #60 "Travis acknowledges the pause", where Travis called the pause and Du accepted).

## 3. What the current checks do against the labels
Counts are raw sample counts; intervals are Wilson 95%. "wrecall" weights each row by its cell's size in the frame.

| check (flag = "do not demote") | flags | TP | FP | precision | recall on 9 bad | miss rate |
|---|---|---|---|---|---|---|
| production gate (grade < 0.75 or GENUINE) | 18 | 4 | 14 | 0.22 (0.09-0.45) | 0.44 (0.19-0.73), wrecall 0.48 | 5 of 9 = 0.56 |
| LLM grade alone, < 0.75 | 14 | 3 | 11 | 0.21 | 0.33 | 6 of 9 |
| LLM grade, floor raised to 0.9 | 40 | 6 | 34 | 0.15 | 0.67 | 3 of 9 |
| GENUINE backstop alone | 14 | 4 | 10 | 0.29 | 0.44 | 5 of 9 |
| source_fidelity < 0.6 / 0.7 / 0.8 | 26 / 46 / 60 | 5 / 6 / 8 | 21 / 40 / 52 | 0.19 / 0.13 / 0.13 | 0.56 / 0.67 / 0.89 | |
| J-4038 narrow misattribution rule | 0 | 0 | 0 | none | 0 of 9 (0 of 5 misattributions) | 9 of 9 |
| J-4123 R2 possessive-frame rule | 1 (#44) | 1 | 0 | 1 of 1 | 0.11 (1 of 5 misattributions) | 8 of 9 |

Counting the wf class as an error too (17 positives): production gate 6 TP of 18 flags, recall 0.35 (0.17-0.59), miss 11 of 17.

False-pass rate among gists the gate PASSED (the number that matters for demotion; the sample is random within kind x pass):
- episodic: 3 bad of 24 = 12.5% (4.3-31.0%); with wf, 9 of 24 = 37.5% (21-57%).
- semantic: 2 of 18 = 11% (3-33%). self: 0 of 12 (0-24%).
- all kinds: 5 of 54 = 9.3% (4.0-19.9%). F-3551's 3 of 13 (23%) sits inside the episodic and pooled intervals; this sample neither sharpens it much nor contradicts it.

False rejects: 10 of the 18 rejected gists are good, and 10 of the 48 good gists were rejected. Seven of those ten carry a GENUINE flag, so the phrase-match backstop is the main source of faithful gists being blocked (F-3551 saw one such case).

Reading:
- The gate separates good from bad barely better than chance on this sample: 4 of 9 bad rejected against 10 of 48 good rejected.
- `source_fidelity` does not discriminate (it is word overlap; a gist that repeats the question's words scores well).
- Neither lab misattribution rule covers what is here. Narrow never fires. R2 fires once, correctly, on the memoir shape; it cannot see the conversation role swap (3 of 5 misattributions) or #52, where the name is in the body. So J-4133's router, whatever its result, covers a minority of misattribution. No work here duplicates J-4133.
- Raising the grade floor to 0.9 buys 3 more catches for 23 more blocked non-bad gists.

## 4. Candidate deterministic signals (post hoc, not built)
Written after labelling, on the same 72 rows, so these numbers are hypotheses and not validation.
- Speaker-as-subject: a Q/A-sourced gist with "Travis discusses / explores / acknowledges / reflects ...". 4 flags: #5, #14, #60 (bad) and #29 (borderline, same error in a milder form). Narrow, cheap, covers the role-swap shape only.
- Answer-side fidelity: `source_fidelity` computed against the answer text only (the question and the Facts/Reflection restatements removed). Below 0.6: 26 flags, 13 of the 17 bad-or-wf (precision 0.50, recall 0.76); against strict bad only, 6 of 9 with 20 other flags. Useful as a router for the premise class, not as a gate.
- Share of gist words found only in question text: weak (>= 0.2: 6 of 17 bad-or-wf, 7 others).

## 5. Proposed hardening (design only)
What a decoupled second check must catch, in order of how often each was missed here:
1. **Who said or did it.** In conversation rows: asked by Travis or a generated question, answered by Du. In memoir and letter sources: the narrator's "I" against the person named in the title.
2. **Premise as fact.** A gist claim whose only support is question text, most of all when the answer pushes back.
3. **Outside fill.** Named traits, readings or facts that occur in no source (#22).

Design, "claims against the raw children":
- a. Deterministic pre-step: split every source into tagged segments: QUESTION (speaker Travis or generated), ANSWER (Du), TRAVIS-SAID, BOOK (narrator), STUDY-NOTE (Du). The section labels in episode rows (`Q:`, `A:`, `Tensions:`, `Facts:`, `Reflection:`) make this a regex; `split_qa` in `J-4411_analyze.py` is a first cut.
- b. A judge from a different model family than the distiller lists each gist claim with a verbatim supporting quote and the tag of the segment it came from. This is J-3083 variant (b) plus the tags; variant (b) without the support quote caught 0 of 3 (J-4038), so the quote is required.
- c. Deterministic verification of the judge, the same idea as `verify_invention_claims` turned round: the quote must occur in a segment with that tag. Quote not found: unsupported. Quote only in QUESTION segments: premise. Gist subject is Travis and the quote is in an ANSWER segment (or the reverse): speaker swap. The model extracts; code decides.
- d. Routing to limit cost: all episodic gists (the smallest kind: 259 of the 3,170 graded rows) go through b and c; semantic and self gists only when the speaker-as-subject, R2 or answer-side-fidelity signal fires.
- e. Separate, upstream, needs a founder ruling because it changes a registered prompt: give the episodic distiller the tagged material and ask it to keep the frame ("Travis asked ...; I answered ..."). That would remove most of the wf class at the source, which no per-gist verifier can do cheaply.
- f. The GENUINE phrase match blocks faithful gists (7 of 10 false rejects). Step c would replace it for the kinds routed through b.

Model-graded arm, specified and NOT run (hubs serve Du): run step b on these 72 items and the 62 J-3083 items, temperature 0, production payload shape, sources at 800 characters each with tags; arm 1 gemma on :11439, arm 2 a second family (mixtral :11438 on Ramses, when free); apply step c in code; score against `J-4411_labels.json` and `labels_fullsource.json`. Pre-registered pass: catch >= 7 of 9 strict bad here, false reject <= 6 of 48 good, and >= 4 of the 5 misattributions. Expected cost from J-4124: 290-710 s per call on the CPU hub, so about 134 calls is 11-26 hours there; it needs Du down or Ramses.

## 6. Recommended bar for unpausing episodic demotion
Keep the pause. On this sample the gate passes 12.5% bad episodic gists (interval up to 31%), and demotion puts the raw rows behind a hard wall (F-5122). Proposed bar, all on a NEW blind sample, labelled before the verdicts are seen:
1. Among at least 60 episodic gists that pass the combined gate: at most 1 strict-bad (Wilson upper bound 8.9%) and no speaker or owner swap among them.
2. Recall on the pooled known-bad set (24 distinct gists: 9 here, 12 in J-3083/J-4038, 3 more in J-4123): at least 80% (20 of 24), with at least 4 of 5 for each of the two misattribution shapes.
3. False reject: at most 15% of gists labelled good (today 10 of 48 = 21%).
4. The wf class either at most 10% of passed episodic gists (today 6 of 24), or ruled acceptable by the founder, or removed by the distiller change in 5e.
5. A second reader on at least 20 of the 60 (the founder or a non-Claude model), agreement reported.
6. After unpausing: a 20-gist spot check each week for four weeks; two bad in any one check re-applies the pause.

## 7. Not verified
- Labels are one model reader, one pass. Good labels rest mostly on the 300-character view; an error that sits only in the tail of a long source would be missed, and abstract over-claims are harder to see than wrong names. The bad count is more likely low than high.
- The bad/wf boundary is a judgement; both readings are reported.
- n = 9 strict-bad: every recall figure has an interval about 50 points wide. The sample shows the gate is weak; it does not rank the alternatives.
- The post hoc signals in section 4 were fitted on these rows and are untested elsewhere.
- No model arm was run, so whether the claims-against-children design reaches the bar is unknown. gemma missed the memoir misattribution under every prompt tried so far (J-3083, J-4038, J-4124).
- 10 rejected gists were judged on their first 400 characters.

## Isolation
Live DB opened `mode=ro` only; `memory_levels_shadow.jsonl` opened for reading only; no core/ import, no model call, no write outside `docs/lab/` in this worktree.
