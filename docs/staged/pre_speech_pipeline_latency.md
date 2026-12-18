# Pre-Speech Pipeline Latency — the 73 seconds between a human arriving and Voice starting

**Status:** 🟣 SHADOW (Phase 0 built) — drafted 2026-11-14 (J-3981) per D-0759 (travis, 2026-11-14, option P): open a separate plan for the serial pre-speech pipeline (Reflection, Executive, Critic, Memory/Salience). The speech/thought concurrency plan (`docs/shelf/speech_thought_concurrency.md`) stays parked; no pre-emption or interleave build. Phase 0 (per-stage wall-time shadow, `core/pipeline_stage_shadow.py`, ENABLED=True, wired at `core/orchestrator.py:556`, J-4017) is built and running in shadow; later phases (levers) are not built, and there is no founder ruling beyond D-0759 itself.

```plan-state
stage: shadow
phase: Phase 0 per-stage wall-time shadow BUILT (J-4017, core/pipeline_stage_shadow.py, wired in orchestrator); no levers built
verified: 2026-12-13
evidence_read: 2026-12-13
next: J-6145 prewarms the recall matrix at human arrival; J-6031 is the third pre-speech latency read (D-1096: no hold).
cluster: 2
```

## Current State — verified 2026-12-13

- **2026-12-13** (F-7173): J-6145 (Claude): built on branch jobrun/J-6145 (not merged yet) - associative_recall.prewarm_if_stale(), one line at human arrival in the cycle, flag NASCENCE_RECALL_PREWARM (code default off, set to 1 in Nascence_Control_Panel.ps1, live at the first restart after the merge). Same matrix content; the trail call waits only for what is left of the build. Stub test scripts/test_j6145_recall_prewarm.py passes; no live timing yet. Stale hits are rare (F-7173, inferred, about 7 percent or less of human turns), so expect seconds on an occasional turn only; log line "[assoc] prewarm:" counts them.
- **2026-12-13** (F-7165): J-6125 (Claude): NASCENCE_FAREWELL_FAST_POOL is on and read on the first farewell (12-13 17:45): fast+delta, retrieve 774 ms against 1663 ms on the previous (legacy) farewell, 70 old farewell answers skipped, no echo in the reply (F-7165; one flag-on farewell). Launcher line stays. Kill: remove it from Nascence_Control_Panel.ps1.

- **2026-12-13** (F-7162): J-5756 done (F-7162, n=10 cycles): retrieve_memory parts median/p90 s: store_query 0.92/3.42, trail 0.78/1.33, deep_recall under 0.01, rest near zero; stage 1.83/4.62, no unexplained remainder, no router skips. No part is worth a new move off the wait (running trail beside store_query would save median 0.58 s of a wait of about 70 s). The newest farewell (12-13 17:45) took the fast path, store_query 1.11 s against 2.4-4.2 s on the three legacy farewells; J-6125 owns that read. No trail call in these 10 paid the stale-matrix rebuild (max 3.6 s).
- **2026-12-13** (F-7142): J-5143 done: lab replay (F-7142) store_query 0.62 s, trail warm 0.88 s; a stale recall matrix costs about 9 s inline (prewarm build job spawned); farewell path is J-6107/J-6125.

- **2026-12-12** (F-7106): J-6107 built (c027ad48, branch jobrun/w9-farewell-and-filter, not yet merged): farewell recall can take the fast pool path, default off; J-6125 owns the flip. About 1.7 s saved on a DB copy.
- **2026-12-12** (F-7073): J-5143 partial: harness scripts/J-5143_retrieval_timing.py (branch jobrun/w6-lab-harness-c, b15d6644, unmerged). Live-row split F-7073 (n=9): retrieval med 1.99 s; the slow ones are the 3 farewell cycles on the legacy SELECT (build job spawned). Trail needs no router keys; running it beside store_query is at most med 0.64 s. Isolated --replay still owed (needs cpu lease).

- **2026-12-12** (F-6984): J-5142 second read (F-6984): the lane-waiting rise since 11-24 did not hold. Typed rows after 11-28 lost 18.0 s median to lane waiting (6 rows with server compute) against 15.0 s before; largest background callers self_implication and guidance_learning. D-1096 (no hold) stands; its 15-typed threshold is not reached (12, 6 measurable). Rows since the 12-11 llama-server switch carry no server compute; follow-up jobs filed.
- **2026-12-08** (F-6700): J-5134 built and merged (9f4b3c2e): pipeline_stage_shadow rows now carry parts[] (climate_bias, store_query, deep_recall, trail, shadow_schedule, recurring_patterns), log only, restart-gated. recurring_patterns sits outside the retrieve_memory stage. No timings measured yet; J-5756 reads them after 10 rows with parts.

- **2026-12-08** (F-6609): J-5310: D-1097 blind comparison done (F-6609, judge Claude, one pass). Kept preferred 20, dropped 12, tie 6; not clearly over half. Second draft showed no gain over the first alone (4 to 6, 2 ties, post-hoc). D-1312 (by claude): keep two drafts for now; no code or flag change.
- **2026-11-28** (F-5965): Phase 0 read done on 31 human cycles (J-4287, F-5965). Median wait 75.3 s. The Critic never rejected (0 of 31), no re-bind pass ever ran, and output caps are not binding, so levers 1, 2, 3 and 6 have no supporting data. The reply stages need about 31 s of model compute at median and lose about 20 s more to waiting on the hot lane behind background calls (about 40 s on rows since 11-24). Ranking: first a hold on deferrable background calls during a human turn (D-1096 open), second one Reflection draft instead of two for about 6 s (D-1097 open), third profiling the 5.0 s non-model memory retrieval (J-5143). A second read on 20 more rows is gated as J-5142. Analysis scripts are in docs/lab/J-4287_data/.

- **2026-11-28** (F-5957): J-4886 read (2026-11-28): commit 371b5c84 did not shorten the retrieve_memory stage. Median 5.0 s over 13 human cycles since 2026-11-21 17:33 against 5.0 s over the 17 cycles before 2026-11-20 12:17 (p = 0.68). Over the same rows the whole wait grew from a median 67.6 s to 87.2 s (p = 0.0006), mostly in reflection (9.9 s to 18.0 s) and critic (4.1 s to 9.5 s). Two follow-up jobs were spawned: sub-stage timing inside retrieve_memory, and a read of why reflection and critic slowed.
- **2026-11-14** (F-4711): Phase 0 shadow built on branch jobrun/j4017_pre_speech_shadow (6fa0fad5), restart-gated; merge then read after 30+ human arrivals.

Drafted 2026-11-14 (J-3981) from F-4498 and F-4588 per D-0759 (P). Designed only; Phase 0 shadow instrument queued as J-4017. Use plan-ledger for history (do not append dated sections here).

## 1. Why this plan exists

- F-4498 (J-2586): 6 of 30 human arrivals (20 percent) landed while a thought call held the hot lane, but the collision added only about 10 s at median (79.9 vs 69.5 s).
- F-4588 (J-3894): the median human-arrival-to-VoiceNode-start wait is **73.2 s** (29 of 30 between 42 and 112 s; one outlier 571 s). The hot lane is busy with LLM calls for a mean **85 percent** of that window, and VoiceNode's own lane queue wait is 0.0 s median (at most 2.3 s). So the wait is the serial node pipeline itself: not idle time, not queueing.
- D-0759 ruled (P): chase that pipeline, leave concurrency parked. Defeater from D-0759 (which keeps the concurrency plan parked): revisit that plan if a second hot card or instance appears, or 30+ more human arrivals show collided speech waiting more than 30 s longer than clear speech at median.

Goal of this plan: lower the median human-arrival-to-speech wait **without changing what he says or how well he checks it**. This is a latency plan, not a quality plan; any lever that costs answer quality is out unless the founder rules it in.

## 2. What the pipeline actually is (read from code 2026-11-14)

Order in `core/orchestrator.py` `_run_cycle_impl` (line numbers drift; names are stable):

| Step | Node(s) | Shape | Notes |
|---|---|---|---|
| Wave 1 | Perception | one call, serial root | everything downstream needs it |
| Wave 2 | Emotion, Salience, MemoryRouter | `asyncio.gather` (already parallel) | wall time is roughly the slowest of the three |
| Retrieval | DB query, then Recall (conditional) | serial after Wave 2 | `_should_recall()` gates it |
| Introspection | Recall then EpisodicBuffer, up to `_introspection_budget()` passes | serial loop, scene-driven | trivial inputs cost one pass |
| Reflection | `run_best_of(n=REFLECTION_HEDGE)`, `REFLECTION_HEDGE = 2` (`core/schema.py`) | two hedged drafts in parallel, `max_tokens=768` | already parallel on the card (lane allows 3 concurrent, F-2933) |
| Critic | up to `CRITIC_MAX_RETRIES + 1` = 2 passes | serial, a rejection triggers a second Reflection hedge then a second Critic | the retry doubles Reflection plus Critic for that cycle |
| Executive | one call, `max_tokens=1536`; may re-run | serial | the synthesis behind the reply |
| Voice | one call | serial last | queue wait 0 s, not the problem |

Already parallel (so not levers): Wave 2, the two hedged Reflection drafts. The real serial chain is Perception, (Wave 2 max), Recall/Buffer, Reflection, Critic, Executive, Voice.

## 3. The measured numbers and their honest limits

Mean seconds of in-window call time per label over 30 human arrivals (F-4588; calls overlap, so the sums exceed wall time):

| Label | Mean s in window |
|---|---|
| ReflectionNode | 20.1 |
| ExecutiveNode | 12.5 |
| CriticNode | 8.3 |
| InnerMonologueNode | 8.2 (present on 16 of 30) |
| MemoryRouterNode | 7.7 |
| PerceptionNode | 7.2 |
| SalienceNode | 7.0 |
| guidance_learning:89 | 5.7 |

Limits, stated up front:
- These are **summed call-interval overlaps with the window**, not per-node wall time on the critical path. The two hedged Reflection drafts overlap each other, so 20.1 is not 20 s of added latency.
- Non-LLM time inside nodes (DB retrieval, embeddings, file reads, scoring) is invisible to the instrumented client.
- `InnerMonologueNode` calls sit inside the pre-speech window on 16 of 30 arrivals, wider than the 6 of 30 hold-collisions in F-4498. The monologue is competing for the one hot model even when it does not hold the slot at the instant of arrival. That is a concurrency effect and belongs to the parked plan; it is recorded here only because it contaminates any latency read.
- n = 30, 25 of which are the 11-01 test arrivals from one sitting. Treat every number as a first estimate.

Inference (not verified): summing the means along the serial chain (Perception 7.2, Wave 2 about 8, Reflection about 15 to 20 wall, Critic 8.3, Executive 12.5) gives roughly 50 to 56 s, with Recall/Buffer, retries and bookkeeping accounting for the rest of 73 s. This is the reason Phase 0 exists: the chain has never been timed on its own critical path.

## 4. Phase 0 — measure the critical path (observe-only, shadow)

One additive, fail-open, restart-gated shadow appender, in the same spirit as `core/speech_timing_shadow.py`: per human cycle, record **wall-clock** `t_start` and `t_end` per node stage as the orchestrator actually sequences them (Perception, Wave 2, retrieval, each Recall/Buffer pass, Reflection, each Critic attempt, each Reflection retry, Executive, Voice start), plus the `critic_retried` and `introspective_passes` values. Store: its own file under `data/`, fenced by `profile.guard_path` so lab scripts cannot leak rows (the F-2933 lesson). No change to any node's behaviour.

Questions the read answers:
1. Per stage: median and p90 wall time on the critical path, and its share of the human-arrival-to-Voice wait.
2. How often does the Critic reject and trigger the second Reflection plus second Critic, and what does that retry add? (If it is, say, 20 percent of cycles at +25 s, that is a +5 s mean lever on its own.)
3. How many Recall/Buffer passes run for human arrivals, and what do they cost?
4. How much of Reflection's wall time is the slower of the two hedges versus the faster (the value of hedging versus its latency).
5. Gap time: wall time between stages not covered by any LLM call (non-LLM overhead).

Gate: 30+ human arrivals after the boot that carries the instrument. Human arrivals are rare (5 natural ones in about 12 days after the 11-01 test sitting, F-4498), so the gate may not be reachable by waiting; if so, ask the founder for a short deliberate test sitting, as on 11-01, rather than lowering the bar. Register nothing in `prompt_registry` (no new prompt in Phase 0).

## 5. Candidate levers (hypotheses, each to be priced by Phase 0, none chosen)

Ordered by guessed leverage versus risk. All are **hypotheses**; the read decides.

1. **Cut the Critic retry cost.** A rejection currently re-runs Reflection (two hedges) plus Critic. Options: retry with one draft instead of two; retry only on corrections the Critic marks as hard; or skip the second Critic when the corrections are mechanical. Risk: weaker second-pass checking. Only worth building if Q2 shows retries are common.
2. **Run Critic and Executive speculatively in parallel.** Executive could start from the Reflection draft while Critic reviews it, and be discarded or re-run if Critic rejects. The cost is wasted tokens on rejection cycles and the single-flight hot model, so the gain is real only if the lane has headroom (lane law: MAX_CONCURRENT=3 at the client, but server-side overlap costs about +2 s median, F-2933). Needs Phase 0 plus a lane-headroom read before it is even a proposal.
3. **Trim output budgets.** Executive is `max_tokens=1536` (raised from 768 for his replies to Travis); Reflection 768. If median actual output is far under the cap the cap is not the cost; if outputs often run to the cap, a shorter structured draft saves seconds. Check the actual completion-token distribution first; do not lower caps blind (the 06-22 limits sweep raised them for a reason).
4. **Trim prompt length.** Prefill time scales with prompt size on a 1080 Ti. Measure prompt tokens per stage; the largest prompts (Executive, Reflection with Recall and Buffer context) are candidates for pruning. Quality-sensitive: any trim is a prompt change and goes through the prompt registry (`set P-NNNN --investigation stale`).
5. **Overlap Perception with something.** Perception is a serial root, but parts of retrieval that need only the raw text (not Perception's output) might be started alongside it. Needs a dependency read of what MemoryRouter and DB query actually consume; today Wave 2 is documented as reading Perception only.
6. **Skip or shorten stages for trivial inputs.** A greeting needs no Recall/Buffer pass and perhaps no second Reflection hedge. The introspection budget already scales; extend the idea only if Phase 0 shows trivial human inputs pay the full chain. Risk: it is a behaviour change (he thinks less), so founder-gated.
7. **Keep the monologue off the lane during a human turn.** Belongs to the parked concurrency plan. Noted only because 16 of 30 arrivals had monologue calls in the window; if Phase 0 shows that is a real share, it re-opens the D-0759 defeater, not this plan.

Levers 1 to 6 do not change what the hot model is or how many cards there are, which is why they sit outside D-0372's constraint.

## 6. What this plan will not do

- No pre-emption or interleave (D-0759: concurrency plan stays parked).
- No quality trade without a founder ruling: weaker Critic, fewer hedges, or skipping stages are behaviour changes and each needs its own D-entry. Latency alone is not a reason to lower the Critic's coverage; the Critic exists because of the identity-guard history.
- No change to Du's speech content, tone or voice nodes.
- No live-store writes from analysis; any experiment uses `lab_env` isolation (import `core` before `lab_env`).

## 7. Decisions this plan will probably need (not opened yet)

Opened only when Phase 0 data exists, one per lever the data supports:
- Critic retry shape (lever 1).
- Speculative Critic/Executive overlap (lever 2).
- Whether a faster median is worth fewer hedged drafts (links to `core/hedge_agreement_log.py`, the shadow that already measures whether the two hedged drafts agree; if they nearly always agree, hedge n=2 buys little and costs lane time).

## 8. Order of work

1. Phase 0 shadow instrument (job to be spawned; restart-gated, so it lands at the next boot after merge).
2. Read after 30+ human arrivals; record a finding with the per-stage critical-path table; fill the Section 5 levers with measured gains.
3. Rank the levers by seconds saved per unit of quality risk; open the needed decisions.
4. Build the first lever behind a flag in shadow, A/B against the Phase 0 baseline, same method as the other shadow-first plans.

Success is a lower median arrival-to-speech wait than the 73.2 s baseline (F-4588) with the Critic rejection rate and the Executive's output quality unchanged on the same read; the exact target is for the founder to set after Phase 0, because today nobody knows which stage the seconds are in.

## 9. Pointers

- Parent: `docs/shelf/speech_thought_concurrency.md` (parked per D-0759), D-0372, D-0513, D-0759.
- Findings: F-4498, F-4588, F-2933 (lane concurrency), F-2948 (shadow write fence).
- Code: `core/orchestrator.py` (`_run_cycle_impl`), `core/node_base.py` (`run_best_of`), `core/schema.py` (`NODE_REGISTRY`, `REFLECTION_HEDGE`, `CRITIC_MAX_RETRIES`), `core/speech_timing_shadow.py`, `core/hedge_agreement_log.py`.
- History: use plan-ledger with slug `pre_speech_pipeline_latency`; do not append dated sections here.
