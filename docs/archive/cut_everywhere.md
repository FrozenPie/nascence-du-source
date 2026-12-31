# Cut everywhere: no prompt text is cut mid-thought

Status: SUPERSEDED 2026-11-24 by the no-cut rule (J-4961); kept as history. Founder ruling 2026-11-23 (chat, after reading the J-4875 curiosity pack): "fix the cuts in the curiosity node, and fix cuts everywhere they happen."
Cluster: prompt hygiene. Source: F-5606 (Travis saw half-sentence "Recent themes"); J-2846 / F-3506 (the earlier word-boundary fix for curiosity only).

```plan-state
stage: superseded
phase: Design (clip_sentence) retired by the 2026-11-24 no-cut rule (J-4961); census ratchet green (124 of baseline 126 on 12-08)
verified: 2026-12-08
next: Archived 2026-12-08 (founder). J-5573, J-5750, J-5753, J-5754 stay open.
```


## Current State — verified 2026-12-08

- **2026-12-08** (F-6696): J-5153 done: tier C read; four helper text cuts whole behind tier_c_whole (off; Travis flips, J-5753); first-N list limits found there go to Travis (J-5754).
- **2026-12-08** (F-6695): J-5573 (F-6695): of 5 embedding slices only dream_met's tail feeds a live gate, and it matches the injected text by design; the model comparison waits for Du down (scripts/lab_J-5573_chunk_pool.py).

- **2026-12-08** (F-6689): J-5600 done: D-1282/1283/1286/1287 merged behind switch list_whole (off; Travis flips, J-5750). T5 clusters over the background lane are read in parts (F-6689).
Curiosity node done (themes 200 chars, study snippets 320, both cut at a sentence end with an ellipsis; `core/text_clip.py`, test
`scripts/_test_text_clip_curiosity.py`, P-0011 marked stale). The census (`scripts/cut_census.py`, report
`docs/reviews/cut_census_2026-11-23.md`) finds 1,461 constant-bounded `x[:N]` slices in core/ and nodes/, 346 of them inside an
f-string or string concatenation (likely prompt text) across 112 files. A ratchet (`cut_census.py --check`, baseline
`docs/cut_census_baseline.json`) stops the count growing. Nothing outside curiosity is fixed yet.

## Design
1. One helper: `core.text_clip.clip_sentence(text, limit)`: whole text if it fits, else the last sentence end, else the last word, with an ellipsis; never longer than `limit`.
2. Per site: replace the slice with the helper. Keep the limit unless the thing being cut is a single sentence that the limit already cuts in most cases (check with real data); then raise it and say so in the job note. A slice that feeds a log row, an id, a hash or a dedupe key is NOT a prompt cut: leave it and say so.
3. Each fixed prompt gets `prompt_registry.py set P-NNNN --investigation stale --note ...`; `_think` and `_run_cycle_impl` sites follow the frozen-function rule (swap the slice inside the existing block, then `function_size_ratchet.py accept --why`).
4. Waves of at most 10 jobs (job-run), one bucket of files each; no two jobs touch the same file. After a bucket: `cut_census.py --check` then `--accept` (the baseline only goes down).
5. Side jobs: fold the other clip helpers into `core/text_clip.py` (letters, pursuits._trunc_words, moment._clip_words, follow_line._clip_boundary, curiosity._trim_words); stop storing cut titles (core/reading.trim_cut_title shows study titles already cut at about 50 chars before the prompt sees them).

## Not decided
Whether a standing rule goes into CLAUDE.md ("never hard-slice text for a prompt; call text_clip") is the founder's call.
