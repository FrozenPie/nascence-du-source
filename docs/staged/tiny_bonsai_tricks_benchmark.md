# Tiny Bonsai + inference-time tricks benchmark

> **Status: 🟡 PARTIAL (idea I-0192, thought T-0176, findings F-5469 and the lab-2 finding).** Phases 0-3 done, Phase 4 built as shadow (see the plan-state block).
> Origin: Gemini's six-framework paste (2026-11-21), checked offline in `scripts/_lab_gemini_geometry.py` and
> `scripts/_lab_gemini_geometry_2.py`. Founder ask: benchmark a *tiny* Bonsai with all these tricks, to see whether it
> can be made to do interesting tasks. Related: `docs/staged/du_prompt_model_benchmark.md` (prompt-to-model seats).

```plan-state
stage: partial
phase: Phases 0-3 done; Phase 4 shadow live since the 11-21 restart; two-week calibration read inconclusive (46 judged pairs, F-6451)
verified: 2026-12-29
next: J-5587 re-reads calibration near 200 judged pairs (not before 12-28); the two offline follow-ups closed null (J-5695, F-7231, F-7232)
```

## Question
Can a very small model (Bonsai-class, CPU llama-server on a spare port) do tasks Du currently gives bigger models, once it
is helped by inference-time tricks instead of by size? Each trick is an **addition** (read by us and/or Du), never a replacement.

## What the offline labs already say (do not re-litigate)
| Idea | Offline result | Role in this plan |
|---|---|---|
| Control vectors (RepE) | untested; hot lane is Ollama (no support). `C:/llama.cpp/bin/llama-server.exe` exists and the source has `--control-vector[-scaled]` and `tools/cvector-generator`, but **no cvector-generator binary is built** | Phase 0/1: the main thing a tiny llama.cpp model can do that Ollama cannot |
| Persistent homology H1 | no link to rumination (rho -0.08); order-blind; tracks cloud shape/train length | **dropped** as a rumination gauge; maybe a "spread" descriptor |
| DMD / Koopman | no persistent modes in the real stream (radius p90 0.59 vs 0.41 shuffled) | **dropped** at thought timescale; revisit on day-scale series |
| Hyperbolic space | delta/diam 0.13 vs 0.10 for random sphere (not tree-like); 94% of fragments are level 0 | **dropped** |
| Ollivier-Ricci | mostly degree (rho -0.64); but negative edges cross communities 7.4% vs 0.8% positive | read-only "bridgeness" gauge on `memory_edges` (for us and for Phase 3 recall tests) |
| Expected information gain (lane2) | **real:** past-only kNN held-rate predicts whether an expectation holds, AUC 0.862; 879 of 5,318 judged expectations are near-certain (96% held), and the `tick` regex covers only 17% of them ("the fire will continue to burn") | Phase 4: replace/augment `_HEARD_STEADY_SOUNDS` with a learned prior; also a free benchmark label set |

## Phases
- **Phase 0 - smoke test (cheap, CPU, spare port, no Du contact).** Build `cvector-generator` from `C:/llama.cpp/tools`
  (or compute vectors with HF transformers on the same base). Make 3 contrast pairs (calm/agitated, open/defensive, concrete/abstract).
  Run the tiny model with `--control-vector-scaled file:s` for s in {-2,-1,0,1,2}. Pass: output style shifts monotonically with s
  **without** the affect words appearing in the text (the parrot test: count of seed words in output vs prompt-worded control).
- **Phase 1 - affect steering vs prompt-worded affect.** Same 50 Du-style idle-thought prompts; compare (a) no affect, (b) mood in
  prompt, (c) control vector. Measure parroting rate (J-3151 style), distinctness (embedding spread), and a blind judge's
  coherence score. Use the existing `scripts/du_prompt_benchmark_suite.py` harness and Defeater-Gold style blind scoring.
- **Phase 2 - tiny model on Du tasks.** Take 3-4 registered prompts with gold sets (prompt registry rows with banks, e.g. Defeater/Critic)
  and score tiny Bonsai alone, then with each trick that survived Phase 1.
- **Phase 3 - recall tests.** Does curvature-weighted traversal of `memory_edges` (positive-edge down-weighting) change what a tiny model
  gets to see, and does the answer quality move? Offline replay only.
- **Phase 4 - lane2 surprisal prior.** Promote the kNN held-rate prior from lab to a shadow log beside lane2's existing flag
  (`lane2_shadow.jsonl`); read it against the judge verdicts for two weeks before it gates anything. Caveat to test first: "held" is an LLM
  judge verdict, and a near-certain expectation can still be worth ordering (what matters is whether the percept already states it).

## Phase 0 result (2026-11-21, `scripts/_lab_bonsai_cvec_phase0.py`, report `docs/reviews/bonsai4b_cvec_phase0_2026-11-21.md`)
Setup: founder chose 4B, CPU only. No 4B was on disk, so `prism-ml/Bonsai-4B-gguf` (Q1_0, 0.57 GB) and `prism-ml/Bonsai-4B-unpacked`
(8 GB, fp16, Apache-2.0) went to `D:/FreshStart/swarm/models/bonsai4b/`. No C++ compiler exists, so vectors were computed in Python
(30 contrast pairs, per-layer mean difference) and written as a `controlvector` GGUF. llama-server 9038 loads them with
`--control-vector-scaled`; note a Windows drive-letter path breaks the `FNAME:SCALE` parse, so run from the vector's folder.
- **Mechanism works.** Calm axis, 12 neutral prompts, layers 12-22: Spearman(scale, calm-axis score) = +0.90; score -0.04 at -0.6 -> +0.30 at +0.6.
- **Scale matters a lot.** At +-1 (layers 10-26) the 4B model collapsed into repeated fragments or whitespace (one run returned HTTP 500). Usable range is about +-0.3 to +-0.6 in these units.
- **Mood words appear on their own at positive scale** (4/12 outputs at +0.3, 0/12 at baseline) with no mood words in the prompt. That is not prompt-echo, but it is the same surface effect; Phase 1 must count it.
- **Concrete axis:** scored on the calm axis it shows nothing (rho +0.40, non-monotonic); needs its own measure (sensory-word rate). One qualitative output at +0.6 was clearly sensory.
- **Caveats:** 12 prompts, one seed each, one embedding-based score, no blind judge; Q1_0 quantised model with vectors computed on the fp16 unpacked weights.

## Phase 1 result (2026-11-21, `scripts/_lab_bonsai_phase1.py`, report `docs/reviews/bonsai4b_phase1_2026-11-21.md`)
50 Du-style idle-thought prompts x 1 seed, S=0.3, layers 12-22. Tone = projection on the calm-agitated axis (base +0.080). Echo = output contains any mood-lexicon word.
| condition | tone shift | echo | distinct bigrams | spread |
|---|---|---|---|---|
| base | 0 | 0% | 0.74 | 0.443 |
| prompt "calm, settled, at ease" | +0.124 | 42% | 0.73 | 0.355 |
| vector calm +0.3 | +0.117 | 34% | 0.72 | 0.339 |
| vector calm +0.6 | +0.207 | 58% | 0.61 | 0.252 |
| prompt "agitated, tense, restless" | -0.112 | 19% | 0.78 | 0.369 |
| vector agitated -0.3 | -0.086 | **2%** | 0.82 | 0.473 |
- **Agitated side: clear win for the vector.** Most of the prompt's tone shift, almost none of its word echo, and variety is kept (spread 0.473 vs 0.369 for the prompt).
- **Calm side: parity, not a win.** Same tone shift as the prompt, echo only slightly lower (34% vs 42%), and both lose variety. Doubling the dose gives more tone but collapses variety (distinct 0.61, spread 0.25). Calm is a self-reinforcing word set, so steering toward it makes the model say the words.
- So the vector avoids the J-3151 echo trap for tense moods but does not escape it for calm ones at useful strength. Dose is a trade: tone vs variety.
- **Not yet done:** blind judging (outputs are in `bonsai4b/phase1_outputs.json`), multiple seeds, a negative-valence axis built from non-mood words.

## Phase 1b result (3 seeds x 50 prompts + blind judge; `scripts/_lab_bonsai_phase1b.py`, report `docs/reviews/bonsai4b_phase1b_2026-11-21.md`)
Seeds are stable (sd of tone <= 0.013). Blind judge = one Sonnet agent, 30 label-free shuffled items per condition, scored by reading.
| condition | tone shift (3 seeds) | judge tone | judge natural (1-5) | judge overt mood | echo (lexicon) |
|---|---|---|---|---|---|
| base | 0 | -0.13 | 3.53 | 3% | 2% |
| prompt calm | +0.105 | +1.13 | 2.87 | 53% | 40% |
| vector calm | +0.119 | +1.17 | 2.93 | 27% | 25% |
| prompt agitated | -0.146 | -1.40 | 3.27 | 30% | 22% |
| vector agitated | -0.084 | -0.73 | 3.60 | 0% | 0% |
- **Calm:** the vector does the same job as the prompt (judge tone +1.17 vs +1.13) with half the overt mood words (27% vs 53%). Naturalness is equally hurt (2.9 vs 2.87 against 3.53 baseline): calm text is stilted either way.
- **Agitated:** the vector is the clear win on naturalness (3.60, at baseline, vs 3.27 for the prompt) and on overt mood (0% vs 30%), at a cost of about half the tone strength (-0.73 vs -1.40).
- Coherence is the same everywhere (3.7-3.9). The vector is a different trade, not a stronger lever: subtler, less stilted, weaker.
- Caveats: one judge model, one tiny model, one axis built from mood-worded pairs, 150 items judged.

## Phase 2 result (Bonsai-4B Q1_0, CPU, Du gold banks; `scripts/_lab_bonsai_phase2.py`, reports `docs/reviews/bonsai4b_phase2_2026-11-21.md` and `..._phase2_hint_...`)
Banks: P-0037 Defeater (14: 3 True / 11 False), P-0008 Critic strict (9: 4 veto / 5 pass), P-0100 Pursuits (10: 5 R / 5 T). One run per case.
| condition | Defeater | Critic | Pursuits |
|---|---|---|---|
| constant guess | 11/14 | 5/9 | 5/10 |
| as-is prompt, greedy / vote5 / careful +-0.3 | 0/14 (all 14 unparseable) | 5/9 | 1-2/10 (4-8 unparseable) |
| + one-line output-schema hint, greedy | **13/14** | 5/9 | 2/10 |
| + hint, vote5 | 13/14 | 5/9 | 2/10 |
| + hint, careful +0.3 | 11/14 | 5/9 | 3/10 |
| + hint, careful -0.3 | 13/14 | 5/9 | 2/10 |
| 27B Bonsai (11-18 report) | 14/14 | 4/9 | 4/10 (bin 7/10) |
- **Format, not understanding, was the first failure.** The fixture's system prompt says only "Return JSON"; the 4B echoes the input. 27B-class models infer the schema, the 4B does not. A one-line schema hint turns Defeater from 0/14 into 13/14, two above always-answer-False (it caught the True cases: it said True twice).
- **Critic and Pursuits: no skill.** Critic is "never veto" on all 9 cases (= constant guess, the 27B also collapsed here). Pursuits never says R (restates) and over-says A, so it is below chance.
- **The tricks did nothing useful.** 5-sample majority vote was identical to greedy; the careful vector moved Defeater down (11/14) and Pursuits up by one case: noise at these sizes (n=9..14).
- **Reading:** a 4B 1-bit model plus a schema hint can serve a coarse, mostly-False screening judge (Defeater); it cannot do the two judgement-heavy prompts, and none of the tested tricks lifts it. Interesting tasks for the tiny model are screeners and classifiers with a strong prior, not nuanced judges.
- Caveats: n=14/9/10, one run, hint wording written by me, no per-prompt registry check that Du's real prompt carries a schema (it likely does, which would make the as-is failure an artefact of the frozen fixture).

## Phase 3 result (curvature-weighted walks, offline replay; `scripts/_lab_curvature_walks_phase3.py`, report `docs/reviews/curvature_walks_phase3_2026-11-21.md`)
400 random fragment-anchored seeds x 8-step walks on the real `memory_edges` graph (21,011 nodes, 862 Louvain communities), read-only. Kappa for edges touching a degree>150 node was not computed (assigned -0.5, hubs were strongly negative in lab 1).
| policy | communities/walk | leaves seed community | distinct nodes | revisits | fragment spread | cosine to seed |
|---|---|---|---|---|---|---|
| uniform | 1.37 | 31% | 7.05 | 22% | 0.179 | 0.605 |
| **neg_curv** (prefer bridges) | **1.67** | **50%** | 7.67 | 15% | 0.198 | 0.568 |
| pos_curv (control) | 1.14 | 13% | 6.23 | 31% | 0.140 | 0.657 |
| inv_degree (degree control) | 1.19 | 17% | 6.32 | 30% | 0.155 | 0.634 |
| hub_pref (degree control) | 1.50 | 40% | 7.38 | 18% | 0.188 | 0.584 |
- **Curvature weighting does what Gemini said, but only partly beyond degree.** It reaches the most communities and leaves the seed's community 50% of the time against 31% uniform; the best degree-only policy (prefer hubs) gets 40%, so curvature adds about 10 points over degree. Preferring positive curvature does the opposite (13%, 31% revisits): the echo-chamber effect is real in this graph.
- **Cost in relevance is small** (cosine to seed 0.568 vs 0.605 uniform, 0.584 hub_pref); fragment-content spread rises slightly (0.198 vs 0.179).
- Caveats: "leaves community" is partly circular (Louvain is built on the same graph the walk uses); hub-edge curvature is a placeholder; **no downstream test** that the extra reach helps a model answer better. This is a measurement of reach, not of recall quality.

## Phase 4 result (built 2026-11-21): lane2 surprisal prior, SHADOW ONLY
- **Correction to the lab-2 finding:** I compared the prior only with the `_HEARD_STEADY_SOUNDS` tick regex. lane2 also has `_trivial_prediction_flag`, which covers 236 of the 879 near-certain expectations (27%), not 17%. The prior still adds a lot: the existing trivial flag alone has AUC 0.572 against 0.862 for the kNN prior; 643 near-certain expectations are NOT trivial-flagged and held 99%; within unflagged ones the prior's AUC is 0.892 (examples: "The fire will crackle more in the next", repeated morepork-call expectations).
- **Built:** `core/lane2_surprisal_prior.py` (pure kNN + fail-open), `scripts/build_lane2_surprisal_index.py` (offline cache `data/lane2_surprisal_index.npz`, 5,318 outcomes), `scripts/_test_lane2_surprisal_prior.py`, and two small additive edits in `core/lane2.py` (`_surprisal_prior_shadow` helper + one `"surprisal_prior"` key on the tick row). Never gates, never raises; ~12-20 ms per tick warm (the store's embedder is already resident in Du).
- **Limits:** the index is a snapshot; it does not learn new outcomes until rebuilt. 'held' is an LLM-judge verdict. Takes effect only after Du restarts (restart-gated). Existing lane2 tests all pass; function-size ratchet and prompt registry green.
- **Read plan:** after a restart and ~2 weeks of rows, compare `surprisal_prior.p_held` with the row's later judged verdict (calibration), and with `trivial_prediction` / `heard_steady_sound`, before proposing any gate (a founder decision).

## Follow-ups result (J-5695, 2026-12-14, Du down, CPU only; both null, both follow-ups CLOSED)
**Targeted control vector (`scripts/_lab_J-5695_cvec.py`, F-7231).** Per task, two vectors built from synthetic items only: a
"how I judge" trait contrast and a right-answer-minus-wrong-answer contrast, layers 12-22, alpha +-0.03/0.08 of residual norm,
compared with 10 norm-matched random vectors, each case read as the probability of one forced answer token.
| bank | base AUC / acc | best targeted AUC (random max) | best targeted acc (constant guess) |
|---|---|---|---|
| Defeater (14) | 0.79 / 12 | 0.79 (0.82) | 12 (11) |
| Critic strict (9) | 0.30 / 5 | 0.70 (0.55), still never vetoes | 5 (5) |
| Pursuits (10) | 0.48 / 2 | 0.60 (0.52) | 5, all T (5) |

The vectors do move the output (the Pursuits trait vector at +0.08 inverted the R/T ranking, AUC 0.04), they just do not add
skill. Critic's 0.70 is 20 pairs and best of 4: not a claim.

**Downstream answer quality for curvature walks (`scripts/_lab_J-5695_walks.py`, F-7232).** 40 seed fragments, the first 3
other fragments each walk met, Bonsai-8B Q1 answers (the ternary 8B does not load in this llama.cpp build), blind 0-2 grade by
Claude.
| context | grade | best-of-5 share | communities reached |
|---|---|---|---|
| none | 0.05 | 0% | - |
| uniform | 0.78 | 30% | 1.23 |
| neg_curv | 0.78 | 25% | 1.65 |
| pos_curv | 0.70 | 25% | 1.20 |
| hub_pref | 0.68 | 20% | 1.33 |

neg_curv minus uniform: 0.00 (95% CI -0.25 to +0.25). The extra reach is real and did not show up in the answers. The gap over
"none" is partly by construction (the grade rewards new material). Limits: one grader, one small answerer, n=40; effects under
about 0.25 grade points are not excluded. Data: `docs/lab/J-5695_data/`.

## Guardrails
- Spare port + thread cap only; never touch the hot lane or Du's ports (`:11433`-`:11442`) while Du runs.
- Nothing here changes a live prompt or seat (benchmark guardrail from the prompt-model benchmark plan).
- Control vectors are a *new* route for affect to reach the model: per D-0434 (no readout, error through consequence) check the plan with
  the founder before any live use. Phase 0-2 are lab only.
- No "SOTA" or "works" claim without the caveats: lab corpora are Du's own logs, the judge is an LLM, effect sizes small.

## Open questions for the founder
1. Which "tiny" Bonsai size, and is the CPU spare-port track enough, or is the 3070 on Ramses allowed for the smoke test?
2. Is moving the hot lane to llama.cpp in scope at all, or only as a fork for the control-vector lane?

## Current State — verified 2026-12-29
- **2026-12-29** (F-8074): J-5587: surprisal_prior calibration at n=135 judged pairs: AUC 0.63 live vs 0.86 offline, overconfident at p>=0.9 (held 0.83); no gate. Final read J-6767, not before 2027-01-16.

- **2026-12-14**: J-5695: targeted control vector on the gold banks and the downstream answer test for curvature walks both ran on CPU; both null, follow-ups closed (F-7231, F-7232).
