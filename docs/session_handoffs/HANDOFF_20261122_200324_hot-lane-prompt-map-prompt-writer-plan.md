# Hot lane statefulness, a prompt map, a review check, one fix, and a staged prompt-writer test plan

## Session timing
- **Session started:** 2026-11-22 07:51:36 UTC
- **Last message before wrap:** 2026-11-22 20:03:23 UTC
- **Wrapped:** 2026-11-22 20:03:24 UTC

## Summary
Started from a question about whether Du's always-on 1080 Ti hot lane remembers earlier calls (it does not; only the weights stay loaded). It grew into a published map of how an idle thought's prompt is built (Artifact `Du's Thought Map`), a verification of a pasted outside review of the idle prompts (five findings, five jobs, one fix committed), a first measurement of which prompt parts show up in thoughts, and a staged plan for offline tests of a prompt-writing LLM, with the founder ruling D-1012 yes for test arms only.

## Decisions
- **D-1012** (plan `prompt_writer_llm`): opened by me, ruled yes by travis in chat 2026-11-22. The D-0774 hold on LLM-written prompts is lifted for OFFLINE TEST arms only (control, scripted ablation, selector only, writer x reader matrix, third-family judge, inside the MoE seat benchmark). Runtime use stays on hold; nothing ships from a result without its own per-prompt ruling (D-0876). Defeater recorded on the entry.

## Builds
- **J-4900 / F-5580:** the idle thought's "WHAT YOU ALREADY KNOW ABOUT THIS" block now ends at a sentence via the existing `core.letters.clip_at_sentence(_dm[1], 500)` instead of a raw `[:500]` slice (`nodes/inner_monologue_node.py` around line 3658, plus one import line). Test `scripts/_test_J-4900_innate_clip.py` passes 8 of 8; the function-size ratchet was accepted for +1 line. Committed in `e1a774e0`. Restart-gated: Du has not been restarted, so it is not live and not seen on a real Scholar answer. [INFERRED] the test used a constructed four-sentence answer, not real logs.
- **Artifact `Du's Thought Map`:** https://claude.ai/artifact/KnKZvibnKZwDeCJZwpaYaK (private). Built from today's real idle prompt (sample row ts 1795324886.8) with five diagrams. The local preview could not be inspected, so the SVG label layout was never seen rendered. Generator and template are in the session scratchpad only (`build_map.py`, `map_template.html`); they are not in the repo.
- **Plan `docs/staged/prompt_writer_llm.md`**, linked from `docs/ROADMAP.md`, memory note `project_nascence_prompt_writer_llm.md`. Plan-state lint is clean.

## Findings
All recorded as verified from `data/idle_prompt_samples.jsonl` (rows ts 1794657278.4 to 1795109785.4, 269 rows) plus code reads; the pasted review that prompted them was an outside review, and I checked each claim rather than trusting it.
- **F-5579:** mid-thread idle prompts use 5 distinct system-prompt hashes over 184 rows (median 6,216 chars); non-thread prompts use 81 over 85 rows (median 11,358, max 14,353, up to 15 parts). Job J-4899. [INFERRED] the varying part is the per-tick blocks in `_build_system_prompt`, from the 10-31 inventory, not re-confirmed.
- **F-5580:** 98 of 113 innate blocks were cut mid-word at 500 chars; some carry wrong facts (Red-capped Dotterel as *Tetrax tetrax*, *Gallinago* in Rallidae, bobolink as an insect, a grackle contradiction pair). That these are wrong is my general knowledge, not a repo source. The block frame already says hold as belief, not certainty, and the Scholar prompt (`core/scholar.py:264-270`) asks for 2 to 4 sentences with 220 tokens.
- **F-5581:** the study night pool (`core/world_content_study.py:480-486`) is keyed on night only while the scene line says "the lamp unlit" (`core/sensorium.py:3600`), so lamp-light lines appear with an unlit lamp (5 rows); cat "bound toward the garden" (4 rows); glass described with wood weathering; a ball of twine inspected 188 then 191 times. One reviewer claim, "sodden yet too dry for worms", was NOT found in the cited row. Job J-4901.
- **F-5582:** junk reaching prompts: duplicate thread points (14 of 240 lists), non-questions as open questions, Gutenberg boilerplate (9 prompts), the character 渡 (18 prompts), one raw dream-JSON leak, one classifier fragment. Where each enters was not traced. Job J-4902.
- **F-5583:** competing directives on non-thread ticks (OPEN THE BOOK next to a hard-feeling steer and a dropped-thread line, or next to a WRITING lesson). Job J-4903, needs the founder.
- **F-5585:** lexical uptake of idle prompt parts in the resulting thought (shuffle-controlled): innate +0.56, lingering question +0.49, standing concern +0.48, follow-line return +0.43, open world question +0.41, wandering trail +0.40, thread carry +0.33, dream +0.30, scene line +0.29, opener steer +0.15, mood line -0.04. Association only, no model judged it; school directive (n=10) and last-discussed (n=30) are too small.
- Du already keeps continuity in prompt text: part 0 "MID-THREAD" carries the thread origin, up to 7 points of 160 chars, and the last step; 135 of the last 200 idle prompts were mid-thread. The hot-lane server itself is stateless (`/api/chat`, `keep_alive: 2h` keeps weights only, one cached prefix). The opener-diversity steer ("find a different first word", `nodes/idle_thought/opener_diversity.py:60`) is in 199 of the last 200 prompts and was not in the 10-31 inventory.

## Open
1. **D-1012 follow-through, Phase 0:** J-4904 builds `scripts/prompt_writer_lab.py` and a fidelity checker against stub models only. Next action: run it in a fresh session in a throwaway worktree. Phase 1 (real models) needs Du stopped and sits inside the MoE seat benchmark as Prong C; it is a separate later job.
2. **Two plan items unconfirmed by the founder:** that "the previous context should not influence it" means the writer is stateless (one call, no history), and which family can serve as the third-family judge (Mixtral `:11438` times out on 70 percent of grounder calls). [OPEN]
3. **J-4899** capture and diff non-thread system prompts; **J-4901** gate scene lines on world state; **J-4902** trace junk ingress; **J-4903** founder call on exclusive directives (needs_input). Each is queued and untouched.
4. **J-4900 is built but not live:** needs a Du restart (restart-gated); then a read of real innate blocks.
5. **I-0203** (hot-lane prefix-cache continuity) and **I-0204** (now plan `prompt_writer_llm`) are logged ideas; the cheap safe first step in I-0203 is to measure prefix reuse and move variable prompt parts to the tail.
6. The Thought Map's diagrams have never been looked at rendered; if a label is clipped, the generator is in the old session scratchpad and would need rebuilding.

## Warnings
- Commit `e1a774e0` staged the ledgers (`docs/decisions.jsonl`, `findings.jsonl`, `job_queue.jsonl`, `session_events.jsonl`), which also carry rows appended by other concurrent sessions. Other sessions have uncommitted work in the tree (bench scripts, `docs/lab/moe_bench/`, `docs/staged/code_hand.md`, `docs/staged/wrist_device.md`, `docs/staged/moe_seat_benchmark.md`, `docs/staged/drawing_hand.md`); none of it was touched here.
- The memory index `MEMORY.md` was near its size limit (about 22.6 KB of roughly 24 KB, harness asked for compaction under about 17 KB) and was edited by another process during this session; it was not compacted here. Do that early in the next session.
- `nodes/inner_monologue_node.py` and `docs/ROADMAP.md` show CRLF warnings on commit; harmless.
- Never run `git stash`, `reset` or `checkout --` in the shared tree (CLAUDE.md).
- This session reached about 306k tokens; per-turn cost was very high. Continue in a fresh session.

## Pointers
- Plan: `docs/staged/prompt_writer_llm.md`; benchmark it joins: `docs/staged/moe_seat_benchmark.md`; hold ruling: D-0774; prompt manager: `docs/staged/prompt_manager.md`.
- Prompt inventory and registry: `docs/reviews/du_prompt_inventory_2026-10-31.md`, `docs/prompt_registry.jsonl`, `docs/guidelines/prompt_registry.md`.
- Real data: `data/idle_prompt_samples.jsonl` (522 rows, 15 to 22 Nov), `data/monologue_log.jsonl`, `data/prompt_provenance.jsonl`.
- Fix: `nodes/inner_monologue_node.py` (innate block), `core/letters.py:133` (`clip_at_sentence`), `scripts/_test_J-4900_innate_clip.py`.
- Map: https://claude.ai/artifact/KnKZvibnKZwDeCJZwpaYaK
