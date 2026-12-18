# No-cut prompts, spark-and-loops experiments (E14, E6, E7-E11, Phase R), and the :11441 station redesigns

## Session timing
- **Session started:** 2026-11-24 00:29:13 UTC
- **Last message before wrap:** 2026-11-24 03:52:53 UTC
- **Wrapped:** 2026-11-24 03:52:54 UTC

## Continue with
- Goal: finish the founder's no-cut ruling (text a model reads is never cut, dropped or selected to fit; an oversized prompt is a DESIGN QUESTION to bring to the founder) and the :11441 station redesigns, then take the next spark-and-loops step.
- First action: the `shadow_distill` build finished and was committed right after the wrap (see Builds). Review it if you want a second look: `git show --stat HEAD~0 -- core/memory_levels.py`; its test is `scripts/_test_J4962_distil_groups.py`. Then take Open item 2 (symbolic_reading ruling).
- Do NOT redo: the cut conversion (commit 451dd687), the Phase R briefs, E6/E14/E7-E11, T2 and consolidation builds (commit 7e097691). Do not reintroduce `whole_units` or any selection to fit.

## Summary
The session ran the offline experiments left on the spark-and-loops plan (E14, E6/E6b, E7-E11, Phase R's ten briefs), then the founder rejected prompt clipping outright, so about 92 files in `core/` and `nodes/` were converted to pass text whole, the hot lane window was raised to 24576, and a prompt-size study found the real risk is background stations on the :11441 lane. Founder decisions then redesigned four of them; three builds are committed and one (shadow_distill) was in flight.

## Decisions
- D-1035 ruled (travis, in chat): GPT's initiative ladder (levels 0-6) is a measurement scale for experiments only, never a target and never shown to Du.
- D-1036 ruled (travis): a system-authored "a lookup is possible" line counts as an affordance advert, barred under D-1034.
- Founder ruling in chat, twice (not in `/decide`): text a model reads is never cut, dropped or selected to fit; too-large prompts are discussed, not trimmed. Recorded in `CLAUDE.md` ("Text that reaches a model is never cut").
- Founder, hot lane: fine as long as nothing spills into RAM. Measured `qwen3.5:9b` at num_ctx 24576 = 6.3 GB, 100% GPU, card 8.2 of 11.3 GB.
- Founder choices for :11441 stations: shadow_distill semantic clusters go in groups of 2-3 whole fragments; T2 one whole passage per call; ConsolidationNode trigger by total size; symbolic_reading: look for what should read it (research done, no ruling yet).

## Builds
- Commit 3fda5672: uncut `_seed_text` in the idle thought, hot lane 8192 to 16384, `_cap_prompt` warning, E14, E7-E11, D-1035/D-1036.
- Commit ef3a67ab: Phase R, ten briefs plus `docs/reviews/phase_r_2026-11-24/SYNTHESIS.md` (F-5632).
- Commit 758b49c5: E6 and E6b, F-5633.
- Commit 451dd687: J-4961 (done), F-5634. About 92 files: `core/text_clip.py` (`clip_sentence` returns text whole, `clip_field` for text no model reads), `core/model_client.py` (`_cap_prompt` warns "PROMPT OVER BUDGET" and no longer cuts; hot lane :11433 = 24576), `core/follow_line.py` (return is whole, `RETURN_MAX_CHARS` no longer enforced), `scripts/cut_census.py` (counts helper calls; baseline 126), `CLAUDE.md` rule, 27 pre-ruling pin tests marked superseded (skip).
- Commit 7e097691: J-4962 builds. `nodes/subconscious_node.py` (`T2_ONE_PASSAGE_ON`, `_t2_pick_one_passage`), `nodes/consolidation_node.py` (`CONSOLIDATE_BY_SIZE_ON`, `plan_size_batch`, budget 7,930 chars, `JUDGE_SOURCES_WHOLE`), tests `scripts/_test_J4962_t2_one_passage.py` (16/16) and `scripts/_test_J4962_consolidation_by_size.py`, `_test_J3178` superseded, and the study files in `docs/reviews/prompt_budget_preempt_2026-11-24/` (REPORT.md, STATION_DOSSIERS.md, CSVs).
- Follow-up job J-4962 (no-cut follow-up: list-length limits, ~970 unread slices, newly large prompts, reruns on uncut prompts) is open. Findings F-5630 to F-5634.

## Findings
- F-5630 (verified): 96% of real idle prompts carried a cut; the earlier "cut everywhere" pass made cuts sentence-aware but did not remove them.
- E14 (docs/staged/spark_and_loops.md, folder `docs/reviews/e14_opportunity_2026-11-24/`): a D-1034-compliant loop-state line did not move acting (all-kinds 12-22% across arms, move+world 1-3%); competing states raised asking (+17.7 vs one state). The E1 lift came from the felt state, not from salience. Lines were built from already-clipped carry text.
- E6/E6b (F-5633 verified): adding draw, code and wrist as act kinds got them chosen 0 of 188 calls; the control kind "wait" 4.2%.
- E7-E11 (inferred, F-5631): topics persist but not questions specifically; pursuit attention sticky with no arbiter; 88% of acts carry no intent cue; E11 not answerable.
- Phase R (F-5632 inferred): auditor claims corrected (67% not in the abstract, 3,359 = responses from 1,679 people, insula/cingulate boredom unsupported, basal ganglia disinhibit the most salient channel, octopus claim is the authors' inference); no verified source for how spontaneous thought becomes an act.
- Prompt study: idle prompt median 6.8k, p99 12.9k, 63% of it is the system prompt (median 3,948, 155 variants); real risk is :11441 stations. [OPEN] :11441's real context: the code table says 4096 tokens, but `deploy/ramses/CARE_PACKAGE_2026-08-23.md:85,124` and `nascence_cpu_server.py:531` say 8192; the live launch line is not in the repo. Ask Ramses for the command line.
- symbolic_reading research (not recorded as a finding): it is write-only (registry verdict retire); 64% of symbols in 72 repaired rows appear literally in the passage [INFERRED weak new reach]; J-3325 judge lab (falcon3 gap 0.155 vs 0.15 defeater, 0.30 bar) has data but no recorded result; J-3327 gate needs 300 rows, has 72 (~4 weeks). Options: would-link logger (D-0675), a no-model rare-word index across all notes, or Du-initiated only. Agent recommends pausing the live call now (flag at `nodes/inner_monologue_node.py:2829`).

## Open
1. shadow_distill build: committed after the wrap. Not independently reviewed by me beyond ratchets and its own test; groups of up to 3 whole fragments (budget about 10.9k chars of material per call), frontier advances only past finished calls (retried up to 3 sleeps), `grade_gist_faithfulness` cuts removed. Caveats: other callers of that grader (drift, journal grounding, batch) now send sources uncut and were not size-checked against the 8192-token judge window; a dead judge now means up to 3 distil attempts per cluster.
2. symbolic_reading: founder to choose pause/keep and the reader option. Blocked on founder input; first action is to ask the four questions in the research hand-back (pause now? accept no-model option 2 if the gap stays near 0.15? count literal symbols as images? any use to keep if no reader shows value?).
3. :11441's real context size: ask Ramses; decide whether raising command-r7b to 8192 is worth the VRAM (affects shadow_distill, `_self_relate_check`, grounded_learning).
4. `grounded_learning.consolidate` (4.4k now, 26.5k whole; 54% rejection rate) and `_self_relate_check` (30% of ticks over, write-only shadow) still need founder choices; `follow_line._gen_json` and `dream._gen_episode` agents recommend no change.
5. J-4962 follow-up work, and rerunning E1, E2, E6, E14 on uncut prompts after Du restarts and produces new samples.
6. Du restart: nothing from this session is live until restart. After restart watch `data/nascence.log` for "PROMPT OVER BUDGET" and bring each caller to the founder.
7. `docs/staged/spark_and_loops.md` is about 68 KB against the 40 KB cap; remaining plan items: hands_friction Phase 1 (D-1029), D-1030, D-1033 open, then Phase D (Row 13 first).

## Warnings
- The shared tree has other sessions' edits: `docs/reviews/plan_shadow_read.md` and `public_repo` are not mine. Commit by explicit path; never stash, reset, checkout or restore.
- Du's hot lane window is now 24576 (`core/model_client.py` `_NUM_CTX_BY_BASE`); the Ramses hubs still default to 8192 and now receive uncut text, so very long user messages can trip the over-budget warning.
- 27 old tests were marked superseded (skip), which hides any other change they would have caught; the 464-test regression run is in `<scratchpad>/nocut_results.json` and was against the tree before the last edits.
- In Bash, a backslash-b typed into a Python regex inside a heredoc got eaten twice this session (became a backspace character); build such regexes with `chr(92)` or a script file.
- `docs/reviews/*/e14_run.jsonl` and similar are raw results; do not hand-edit.

## Pointers
- `docs/staged/spark_and_loops.md`, `docs/reviews/phase_r_2026-11-24/SYNTHESIS.md`
- `docs/reviews/prompt_budget_preempt_2026-11-24/REPORT.md`, `docs/reviews/prompt_budget_preempt_2026-11-24/STATION_DOSSIERS.md`
- `docs/reviews/e14_opportunity_2026-11-24/`, `docs/reviews/e6_option_representation_2026-11-24/`, `docs/reviews/e7_e11_historical_2026-11-24/`
- `CLAUDE.md` (cut rule), `core/text_clip.py`, `core/model_client.py`
