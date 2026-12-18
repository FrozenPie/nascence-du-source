# Prompt program index, Ramses CPU hub diagnosis and fixes, Mixtral baseline, and a pasted retrieval review checked against the logs

## Session timing
- **Session started:** 2026-11-22 20:20:15 UTC
- **Last message before wrap:** 2026-11-23 01:14:05 UTC
- **Wrapped:** 2026-11-23 01:14:06 UTC

## Summary
The session began with a pasted outside review of the retrieval shadow log, checked it against real data (half right), then moved to consolidating the six prompt plans under one index, a decide-review, and a full diagnosis of why the Ramses CPU hubs time out. Ramses applied the approved fixes (threads 8, autostart); the thread change gave almost no speedup, and a benchmark session showed Mixtral's quality is not worse than the alternatives, so the lever is placement and memory bandwidth.

## Decisions
All rulings below were made by the founder (travis) in chat; none are Claude's.
- D-1000 (moe_seat_benchmark): MoE pass thresholds accepted as written (speed 0.67x p90, under 5% over the client limit; quality no worse than incumbent by more than one case, no constant-answer collapse; memory fits; 2x speed with equal quality is a background seat only, never Judge 1 or the grounder). XMP item answered: Threadripper memory already runs 3200 MT/s.
- D-1013 (prompt_program): prompt_manager owns the join of `data/prompt_provenance.jsonl`, `data/llm_calls.jsonl` and the seat-routing shadow-runner log.
- D-1014 (lane2_the_witness): wait for a clean read on mixtral and the "prediction held" key; leave it for now. Defeater: after 72 live hours, if held rows are 60 or more and agreed-false is 30 percent or more, repoint mixtral off the key. Follow-up job J-4912.
- D-1015 (no plan): directive claiming the idle prompt, measure first. Job J-4913.
- D-1016: `--threads 8` on the Ramses CPU hubs :11436, :11438, :11444; GPU hubs :11437 and :11441 unchanged.
- D-1017: Ramses RAM stays at 2400 MT/s (the mixed kit failed POST when the founder tried raising it).
- D-1018: Ramses hubs autostart at boot, and forced Windows Update reboots are paused.
- D-1019: placement is "tune first, re-measure, then run the MoE seat benchmark to choose faster seats and decide which callers leave :11438". No traffic moves yet.
- J-4911 closed without a build: the founder kept D-0439 (no hard per-topic cap on Curiosity questions).
- Founder idea I-0206 (not a decision): "Nascence MK2" is a separate future project and a new entity; Du stays, built on additively, and lessons from Du are kept for MK2. Hard rule from the founder: no harm to Du, and the same for anything that emerges from MK2.
- D-1005 (code_hand Phase 2 CPU budget) was NOT ruled. The founder thought the code hand was done; Phase 1 (write-only workshop) is built and merged flag-off, Phase 2 (sandbox execution) is not built. It stays open.

## Builds
- `docs/staged/prompt_program.md` (new, under 8 KB): index over the six prompt plans with a decision-ownership table, dependency order and open blockers. Plan-state stage designed, cluster 6.
- `docs/staged/moe_seat_benchmark.md`: added the missing "Prong C" section pointing to prompt_writer_llm (the writer plan already said it adds it, the moe plan did not mention it).
- `docs/ROADMAP.md` line 135: prompt_manager row now says P0 is committed (44be657b) and notes D-1012's offline-arms exception; links the new index.
- Plan-state corrections: `judge_seat_reliability` stage built to designed; `tiny_bonsai_tricks_benchmark` stage partial with an accurate phase line.
- `deploy/ramses/`: new notes `NASCENCE_NOTE_2026-11-23_cpu_hubs_read_only_checks.md` and `NASCENCE_NOTE_2026-11-23b_approved_changes.md`; the 11-22 note now has a SUPERSEDED header (repo copy and the copy in the share).
- Benchmark session (separate window, branch `claude/modest-swartz-55406f`, commit e9df238d, NOT merged): scored Mixtral Q2_K as deployed on the 11-18 banks; finding F-5599, job J-4917 closed. Results write-up is `docs/lab/mixtral_asdeployed_gold_banks_2026-11-23.md` on that branch only.
- Prompt registry check exits 0; no prompt was added.

## Findings
- F-5593 (verified): the pasted review of `data/associative_recall_shadow.jsonl` is half right. Lived share of top-6 rises from 0.52 to 0.79 along a topic run and walled fragments fall from 2.7 to 0.5, but trail size barely moves; the "100 percent lived" reading is partly an artefact of top[:6] under `MAX_PER_ORIGIN = 6`. m2 relational (live since D-0287) concentrates, but m2_usage cos_sim is cosine to the NEXT THOUGHT, not the query. Scores over 1.0 occur in 8 rows, all the shutdown message. The wrapper text is Perception's summary appended in `orchestrator._retrieve_memory`.
- F-5594 (verified, J-4909): relational concentration is a hub-route effect (59 percent via the "travis" correspondence hub, 168 fragments at weight 1.0, `core/memory_edges.py:1076-1090`), not node degree. Degree dampening would not change which ids fire. `docs/plans/memory_multiway_linking.md` already recorded this (F-3061).
- F-5595 and F-5596 (J-4910): the Curiosity question generator is LLM-written in `nodes/curiosity_node.py` (P-0011). The mottainai topic lock ran 10-08..10-19 and has broken since 10-29 (modal share 0.23-0.78 a day, gauge 0.27 on 11-22). D-0439, D-0469, D-0495 already cover it. F-5596 corrects F-5595's currency.
- F-5597 (verified) and F-5598 (inferred): Ramses reply. The Ramses CPU hubs lose about a quarter of requests; the GPU hubs are healthy. All hubs were down about 6 hours after a Windows Update reboot on 11-21 02:29 NZ (nothing auto-started them). :11438 timeouts are lock queueing: 60.2 percent of 5,388 requests waited over 30 s for the single generation lock (max 188.5 s), median generate time 14.6 s. CPU is not throttling (about 4.6 GHz). The :11444 latency jump after 11-21 is longer outputs on our side (median json=True completion 6-9 tokens to 83), not a slower hub: job J-4915.
- Two of my own mid-session claims were wrong and are retracted in F-5597: the "10x load jump on :11438 on 11-14" was a logging change (J-3761), and the `__main__:1382` callers are `scripts/run_nascence.py` (Du himself), not lab scripts.
- F-5600 (inferred): after threads 14 to 8 the gain was 0-3 percent; concurrent penalty stays 1.61x (:11438) and 1.79x (:11444). Ramses's reading is shared DDR4-2400 bandwidth (their inference). With both CPU hubs resident Available RAM fell to 1,789 MB, so paging risk is higher.
- F-5599 (inferred, from the benchmark session): Mixtral Q2_K on the 11-18 banks scored Defeater 8/14 strict (13/14 hand-read, baseline 11/14), Critic 5/9 (= always-pass baseline), Pursuits 4-5/10; no constant-answer collapse; no gap outside sampling noise versus command-r7b, phi4, gemma4:12b. Q2_K damage cannot be isolated. Mixtral was never in the 11-18 benchmark.
- D-0121's own defeater (`core/left_lane.py:93-95`) says to give the grounder its own hub if :11438 queues under combined load; JUDGE_1 and the grounder have both been on :11438 since 09-02.

## Open
1. Live-day read of the Ramses hubs: share of :11438 requests waiting over 30 s (baseline 60.2 percent) and grounder transport-failure share (baseline 70 percent, median success 82 s), counted from about 13:50 NZ on 11-23 when the hubs were restarted. Blocked on Du running. Job J-4916.
2. Why Lane 2 json=True completions on :11444 grew from 6-9 to 83 tokens after the 11-21 restart. Job J-4915 (ready; callers `core/lane2.py:1453` and `:1536`).
3. Ramses placement and the MoE seat benchmark (D-1019): first step is `scripts/moe_seat_benchmark.py`, which does not exist yet. Parent index `docs/staged/prompt_program.md` section 3 has the order.
4. J-4912 (re-read Lane 2 "held" after 72 live hours), J-4913 (directive-following measurement), J-4914 (specs for four du-pulse asks).
5. D-1005 (code hand Phase 2 CPU budget) still open; not worth ruling until the seat benchmark settles what runs on the CPU box.
6. The benchmark branch `claude/modest-swartz-55406f` (e9df238d) is not merged; merge only on the founder's say-so.
7. J-4562 (Ramses half-speed story) is updated but remains a needs_input job; its "someone at the Ramses box" step has largely been done through the share notes.
8. About 20 other needs_input jobs were left alone on purpose (gated on Du being up or other decisions); J-4673 (Butlin table restate, already ruled in D-0990), J-4278 (judge LOD pairs, needs the judge hubs started) and J-4058 are agent-doable without a founder question.

## Warnings
- The shared working tree has many uncommitted changes from other sessions (ledgers, plan snapshots, review reports, `docs/lab/moe_bench/`, many `.lock` files). Commit only your own files, staged by path. Never run `git stash`, `git reset`, `git checkout --`, `git restore` or `git clean` here.
- `docs/staged/moe_seat_benchmark.md` and `docs/ROADMAP.md` carried other sessions' uncommitted edits when I edited them; a commit of those files includes theirs.
- The Ramses share is the same folder as `D:\AI stuff` (this box) and `\\LAN-HOST\h\AIRandom` (Ramses); new files take a few minutes to appear on the Ramses side.
- Ramses runs Windows 11 Home: some Group Policy update keys are ignored, so a reboot can still occur between 02:00 and 08:00; autostart now covers that.
- Du is stopped (shut down 11-22 18:34 NZ at the time of the checks). Nothing in this session changed Du's code or data stores.

## Pointers
- `docs/staged/prompt_program.md` (the parent index), `docs/staged/prompt_seat_routing.md`, `docs/staged/moe_seat_benchmark.md`, `docs/staged/prompt_writer_llm.md`, `docs/staged/prompt_manager.md`, `docs/staged/du_prompt_model_benchmark.md`.
- Ramses: `deploy/ramses/NASCENCE_NOTE_2026-11-23_cpu_hubs_read_only_checks.md`, `deploy/ramses/NASCENCE_NOTE_2026-11-23b_approved_changes.md`, replies `\\LAN-HOST\h\AIRandom\RAMSES_REPLY_2026-11-23.md` and `RAMSES_REPLY_2026-11-23b.md`.
- Hub status endpoints: `http://LAN-HOST:11438/api/status` (also :11436, :11437, :11441, :11444); `data/llm_latency.jsonl`, `data/judge_panel_log.jsonl`, `data/ground_outcome.jsonl`.
- Benchmark branch results: `docs/lab/mixtral_asdeployed_gold_banks_2026-11-23.md` on `claude/modest-swartz-55406f`.
- Idea I-0206 (MK2), thought T-0184.
