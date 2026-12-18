# GPT mathematical-structures review checked offline against Nascence data

## Session timing
- **Session started:** 2026-11-20 03:41:39 UTC
- **Last message before wrap:** 2026-11-20 11:47:16 UTC
- **Wrapped:** 2026-11-20 11:47:17 UTC

## Summary
GPT pasted a review proposing six mathematical lenses for Nascence (sheaves, Hodge, holographic gist recovery, causal order, tropical recall, model-swap invariance). Each was checked offline and read-only against stored data; four produced verified findings, one was already a parked design, and one (Hodge) was assessed structurally only. A response document for GPT was written, and GPT then corrected its own tension-scoring proposal after being shown how Du stores tensions.

## Decisions
No founder rulings were made this session. Nothing was recorded in `/decide`.

## Builds
Nothing was built or changed in Du's code. All work was read-only analysis against `data/backups/nascence_20261120_121801.db`, `data/embedding_matrix.npz` and `data/nascence.log`. The response document for GPT is `docs/reviews/gpt_math_review_response_2026-11-20.md` (new, written this session). Scripts `gist_recov.py`, `trop.py` and `trop2.py` live in the session scratchpad and are not durable; each finding's evidence line says how to rebuild it.

## Findings
- F-5278 (verified, recorded without `--session` so it is missing from the rollup): the edge types, location-gated `experienced()` and multiplicative HOP_DECAY recall are real. The memory edge graph (2026-11-16 snapshot: 27,461 edges, 20,336 nodes, 792 components, cycle rank 7,602) is close to bipartite with about 1,000 triangle counts (counted once per edge, so roughly 350 distinct triangles). That figure is my own derivation, not logged. Hodge curl therefore has little to act on.
- F-5279: gists keep little of their sources. Median 16% of source salient words, 5.5% of words unique to a source. The gist embedding ranks its true source 68th among 8,000 random fragments; 31% land in the top 10 and 54% in the top 100. 96.7% of those sources are cold, so the `distilled_from` link is their only road back. Word overlap is a lexical proxy and probably understates paraphrase.
- F-5280: orchestrator cycles are effectively serialised (20 overlapping pairs in 4,762 completed cycles, none in the last 14 days, 1.8% of wall time). Background writers land inside cycle windows at chance level. 41% of recent started cycles never complete because the thalamic gate silences them (HABITUATED), not crashes. 14 of 25,125 `distilled_from` links have a source newer than the gist; cause unresolved [OPEN].
- F-5281: the place-gating restriction holds in current data. All 5,769 violations come from the legacy ungated source `census_world:idle` (last written 2026-08-21); the 121k `experienced:*` rows have none. Global fields agree across places in 4,110 adjacent pairs. No contradiction found in stored fields; memory-text contradictions were not tested.
- F-5282 and F-5283: the associative-recall second hop (`N_HOPS=2`, `core/associative_recall.py:42`) contributes almost nothing to what surfaces. With one hop, the top-15 is identical in 150/150 fragment-as-query runs and 99.9% identical for 100 real human questions. Not applied: the diversity guard; cold and importance came from the backup. Cutting it is a founder decision (recall changes are restart-gated); not made.
- F-5284: model-swap invariance is already designed as the A-B-A hot-lane test (`docs/shelf/model_swap_aba_test.md`, atlas row P2, J-3996) and parked by D-0782. The only natural swap is confounded (F-4662).
- F-5285: GPT's proposed tension reference record does not match Du's data. A tension is a centroid cluster (id, label, member_event_ids, chronic_mass, resolution_attempts) with no proposition pair or evidence-ID sidecar, and its resolved status is LLM-judged (26 confirmed, 107 refuted, 119 unavailable of 252 attempts).
- GPT's final positions (its two replies): it dropped Hodge, agreed the tropical reformulation adds nothing, ranked gist recoverability first, and accepted the cluster-level scoring. It asked about claim-conflict detection and typed 2-cells, both unbuilt.

## Open
1. J-4530: gist erasure test, split by gist kind (episodic, self, semantic), and embedding-based retention. Ready; next action is to run it read-only on a backup snapshot.
2. J-4533: model-swap invariance replay v3 over the 503 prompts in `data/idle_prompt_samples.jsonl`. It has four required points: a fixed embedder, a pre-registered match rule, chronic mass as a trajectory, and a topic-kept/history-lost split. Ready; needs a lab server, a throwaway worktree, and a hash canary on the live stores. J-4531 and J-4532 were closed as superseded and never ran.
3. Cutting `N_HOPS` from 2 to 1: needs a founder decision. Suggested next action is `/decide open`; no decision was opened this session.
4. Semantic contradiction audit and typed 2-cells for Hodge: unbuilt design questions from GPT's replies, not queued. Next action: decide whether to log them as ideas.
5. The response doc for GPT does not yet reflect GPT's second reply or the tension correction (F-5285); next action: add a short addendum.

## Warnings
- The shared `C:\Nascence` tree has uncommitted work from other sessions (decisions, ideas, plan snapshots, jsondu files). Commit this session's files by explicit path only; do not use `git add -A`.
- `docs/findings.jsonl.lock` and `docs/prompt_registry.jsonl.lock` are untracked lock files from other tools.

## Pointers
- `docs/reviews/gpt_math_review_response_2026-11-20.md` — what was sent back to GPT.
- `docs/shelf/model_swap_aba_test.md` — the parked A-B-A design.
- `core/associative_recall.py:40-47` — recall constants; `core/memory_edges.py:989-1017` — edge weights.
- Findings F-5278 to F-5285; jobs J-4530, J-4533; thought T-0159.
