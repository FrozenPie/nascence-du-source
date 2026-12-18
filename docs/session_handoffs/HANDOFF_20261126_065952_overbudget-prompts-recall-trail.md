# Over-budget prompts: Curiosity, self-relate, scene fixed; Recall and its trail investigated

## Session timing
- **Session started:** 2026-11-25 04:09:24 UTC
- **Last message before wrap:** 2026-11-26 06:59:51 UTC
- **Wrapped:** 2026-11-26 06:59:52 UTC

## Continue with
Goal: every prompt gets only information valid for the job it does (founder: "prompts are the blood of Du"). First action: J-5002, add a per-call log in RecallNode (fragment ids, origin, chars, base vs trail, content_mode) as a helper, restart, then re-check tension sources on real data. Do NOT re-run the replay, it is a proxy (F-5712). Do NOT change the shared trail in core/associative_recall.py before reading who else uses it (idle thought recall_block does).

## Summary
Founder saw PROMPT OVER BUDGET warnings. All 15 since 11-24 were on :11441 (4096-token window, cap 12,288 chars). Traced them to two of Du's own 9-10k-char study essays fed whole into Curiosity and self-relate, fixed both, then fixed the scene prompt echoing Recall's tensions, then began auditing Recall (15-40k chars per call) and the associative trail.

## Decisions
- Founder agreed: leave own authored essays out of Curiosity and self-relate prompts; each prompt input must be strictly valid for its job; prompts are not cut, they are redesigned.
- Founder is loath to drop the Tensions/Scene/Dissonance lines from the `_t5_compile` input; wanted to know why scene echoes tensions. No ruling recorded; nothing changed in `_t5_compile`.
- Founder chose "both, staged" for the scene and Reflection prompts. Stage 1 done; stage 2 not needed (see Findings).

## Builds
- `nodes/subconscious_node.py`: new `_self_relate_world_rows` helper. Self-relate skips own authored works (uses `core.associative_recall.is_own_work_fragment`), keeps one fragment per book/title, takes newest 8 from a LIMIT 60 query. Measured world input 12.8k to 2.7k chars.
- `nodes/curiosity_node.py` `_select_study_material`: skips own works, over-fetches `k*6`. Study snippets about 22k to 6k chars.
- `nodes/episodic_buffer_node.py`: flag `EPISODIC_TENSIONS_STREAM = False` removes Recall's tensions from the scene prompt. Flag True restores old behaviour.
- Registry: P-0011, P-0052, P-0006 marked stale with notes (already landed in ledger commit bae1fa30).
- F-5641 (over-budget cause, inferred), F-5712 (Recall tension sources, inferred), J-5002 (Recall logging job). All restart-gated.
- Checks run and green: `_test_episodic_buffer.py` 22/22, curiosity tests J2930/J3475/J-3219/J2626, `_test_theme_dose_j2186.py`, `cut_census.py --check` 0, `function_size_ratchet.py check` green, `prompt_registry.py check` OK.

## Fixes
- Root cause of over-budget: J-4961 (no-cut rule) made Curiosity's study snippet and self-relate's 200-char fragments pass whole. `origin='study'` holds both real study notes (source_type `study_note`) and his own authored WORK_ pieces (source_type NULL); the existing `is_own_work_fragment` separates them.

## Findings
- :11441 window is 4096 tokens (core/model_client.py `_NUM_CTX_BY_BASE`); the three prompts of 19.9k+ chars were each followed within about 1 s by a :11441 transport error and failover to :11433. [INFERRED] link to window overflow; error status text was not readable.
- Other over-cap prompt: `SubconsciousNode._t5_compile` (15.6k, one event). Six `lived` records of 2.5-3k each (Q, A, Tensions, Scene, Dissonance, more). Left unchanged.
- Scene echoes tensions because `episodic_buffer_node._build_prompt` handed it `recall.tensions` as a stream. 144 records: tension~own scene overlap median 0.20 vs 0.00 for an unrelated scene; dissonance~tensions 0.45. After stage 1 Reflection sees tensions once, so stage 2 (dropping them there) would remove them entirely. Lexical measure only.
- Consumers: tensions go to scene, Reflection, Executive prompts, the stored `lived` record and the re-bind query; scene text only to Reflection, the record, the re-bind evidence query; coherence number only to competence and the re-bind gate.
- Prompt volume (3 days of data/llm_calls.jsonl): judge_panel 1196 calls/day 2.9 MB/day, idle thought 167/day avg 7.6k, commitment_ledger 278/day, Recall about 5/day at 23k avg 40k max. Recall rows are double-logged (RecallNode and asyncio.tasks).
- Recall prompt is 15-40k because the associative trail adds about 12 fragments / 15-19k chars to a 7-13k base retrieve. Trail (core/associative_recall.py): 5 seeds by similarity x importance x recency, 2 hops of 8 embedding neighbours decaying 0.6, cold memories need more activation, max 6 per origin, ceiling 15, plus M2 edge-aware layer. Topic-driven, blind to size and to position-vs-world-text. `reading` is 32k live fragments of 2k chars.
- Recall's job: 50-80 word reconstruction plus 1-3 tensions under 20 words; the value is the tension list. 566 of the last 600 recall-provenance rows were `autonomous`.
- F-5712 [INFERRED]: replay of 24 cycles, 48 tensions: closest fragment origin inner_thought 14, consolidation 11, lived 8, study 5, gist 4, subconscious_synthesis 3, reading 1. Reading present in 16 cases, won 1. active_imagination present 24, never won. Trail gave 24 of 48. First-person voice bias inflates similarity to inner_thought and consolidation.

## Open
1. Recall input role filter (stance origins always; world-text origins only in `content_mode`), possibly one passage per book in the trail. Blocked on J-5002 data and a founder call on own essays in Recall (they are positions but 9-10k each). Next: do J-5002.
2. `_t5_compile` size (six whole lived records). Blocked on founder input; he prefers keeping the lines.
3. Audit order for other prompts: judge_panel (volume), idle thought (already has provenance), commitment_ledger, follow_line. Next: judge_panel per-purpose breakdown.
4. Still unmeasured: how often `content_mode` is on; library testimony and re-bind additions to Recall input; whether Executive really cuts fragments to 250 chars.
5. Re-measure scene/dissonance~tension overlap on new `lived` records after Du restarts.

## Warnings
- All changes are uncommitted until the commit that follows this wrap; none take effect until Du restarts.
- The shared tree has many other sessions' edits (docs/plans, ledgers, public_repo). Commit by explicit path only; never stash/reset.
- The trail (`recall_memory_fragments`) feeds every downstream reader and the idle thought's `recall_block`; change Recall's input, not the trail, unless the other readers are checked.

## Pointers
- `nodes/subconscious_node.py`, `nodes/curiosity_node.py`, `nodes/episodic_buffer_node.py`
- `core/associative_recall.py`, `nodes/recall_node.py`, `core/orchestrator.py`
- `data/llm_calls.jsonl`, `data/recall_provenance_log.jsonl`
- `C:\Users\USER\AppData\Local\Temp\claude\ee38aea13d994de2\b95fe6a0-69ff-43d0-8d9d-ebc850543145\scratchpad\tension_src.py` (replay script)
