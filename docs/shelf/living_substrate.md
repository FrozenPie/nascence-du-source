# The Living Substrate — mechanical state for information structures (staged, 2026-11-21)

```plan-state
stage: deferred
phase: Phase 1 labs all run (A v1/v2/A3/C, J-4650..J-4653), synthetic only; spring parked-not-dropped, scar-vs-reset the only positive (F-5849)
verified: 2026-12-08
next: Shelved 2026-12-08 (founder). Reopen when the founder gives a go and a design for a real-graph scar-vs-reset replay (F-5849).
cluster: 6
```

**Status:** 🟡 STAGED — Phase 1 synthetic labs all run (2026-11-21 to 11-27, F-5849..F-5856), D-0960/D-0968/D-0969 ruled; no Phase 2 (corrected by PB-2, F-6206). Promoted from idea I-0187 (thought T-0166), the
founder + GPT brainstorm of 2026-11-21.
**The musings are kept whole in** [living_substrate_musings.md](../archive/living_substrate_musings.md) — 35 ideas across two
rounds. This plan deliberately narrows to ONE experiment; the rest stay parked there, not dropped.
**Siblings:** [geometry_tuple_index.md](../shelf/geometry_tuple_index.md), [cognitive_geometry.md](../plans/cognitive_geometry.md),
[dosed_coupling.md](../plans/dosed_coupling.md) (the law for anything that couples into Du),
[maths_of_mind_atlas.md](../staged/maths_of_mind_atlas.md) (hysteresis and lead-lag lenses already exist as read-only lenses;
this plan is a *generative* model, the atlas is a *measurement*), `capacity_to_commit.md` (re-open hysteresis guard).

## 1. The one idea

Today a relationship between two information structures is a weight. The proposal: give it a small **mechanical
state** (rest length, stiffness, plastic yield, fatigue, recovery) so that two relationships with the same current
strength but different histories behave differently. The question this plan asks is narrow and falsifiable:

> Does a history-dependent relationship model carry information about past use that a plain weight cannot, and is
> that information useful for later retrieval?

Everything else in the musings (fields, reaction-diffusion, percolation, annealing, morphogenesis, metabolism,
immune response, competing geometries, inheritance) is conditional on this answer being yes. If a spring with
memory cannot beat a decayed weight on anything, the larger material metaphor loses its foundation and we say so.

## 2. Hard rules (apply to every phase, and to every later experiment in the musings)

1. **Lab only.** No phase touches Du's live stores, live recall, prompts, or any path that reaches a model call.
   Synthetic data in phase 1; **read-only** copies in phase 2. Du is never shown the result (D-0434: no readout).
2. **Records immutable, provenance kept, every change reversible.** The model is a layer over records, never a
   write to them.
3. **A mechanical path is never a semantic fact.** A survived or strengthened spring means "structurally
   persistent under this model", nothing more.
4. **No authority.** Nothing here may decide what Du believes, attends to, or does. Any future coupling goes
   through dosed coupling (D-0149) and the decoupled-judge rule: something other than the substrate grades it.
5. **Pre-registered.** Numbers below are fixed before any run. A change to them after a run is a new experiment.
6. **Do not edit `_think` / `_run_cycle_impl`** (D-0878). This plan needs no change to them.

## 3. Experiment A — history dependence (design)

**Model (deliberately minimal).** A network of N nodes, edges e with state (r_e rest separation, k_e stiffness,
y_e yield strain, f_e fatigue count). Activation events pull linked nodes together by force F. If strain |x − r_e|
exceeds y_e, rest length shifts toward x by a plastic fraction p (plastic deformation). Each event increments
fatigue, which lowers y_e. With no input, rest length relaxes slowly toward its original value with rate ρ.

**Arms (same nodes, same edges, same random seed per replicate):**
- **W — plain weight baseline:** one scalar per edge, increment on use, exponential decay. The thing being beaten.
- **E — elastic spring:** springs with yield = infinity (p = 0). *This is the null.* It has no memory by
  construction, so history-independence of its final state is a **sanity check on the harness**, not a finding.
- **P — plastic spring:** full model above.
- **S — scar variant of P:** P plus a per-edge failure record that adds traversal cost (from musings R1.3).

**Protocol.**
1. Generate K = 200 replicate networks, N = 300 nodes, planted community structure with known ground truth.
2. For each replicate build H = 5 different activation histories that have the **same multiset of events but
   different order and spacing** (shuffles, bursts vs even spread, one early intense event vs many small).
3. Run every arm through every history, then apply the **same final input** to all.
4. Record final edge states, then run a fixed retrieval task: held-out node queries scored against the planted
   truth (recall@k, k = 5, 10).

**Pre-registered success tests (all three required for "yes"):**
- **T0 (harness sanity):** arm E's final state is identical across the H histories (max difference < 1e-9). If not,
  the harness is wrong; stop and fix before reading anything else.
- **T1 (history leaves a trace):** arm P's final-state distance across histories of the same replicate is larger
  than its distance across **reseeded** identical histories, by a paired test at p < 0.01 over K replicates.
  Effect must exceed the noise floor, not just be nonzero.
- **T2 (the trace is useful):** on the retrieval task, P (or S) beats W by at least **3 percentage points
  recall@10**, paired over K replicates, in the **majority of histories**, not only the best one. A win on one
  history family only is reported as "history-conditional", not "yes".

**Honest limit, stated now:** T1 is close to guaranteed by construction (a model with plastic state will differ by
history). That is why T0 exists and why T2 carries the weight. A synthetic T2 win proves the mechanism can help on a
task where history is planted to matter; it says **nothing yet about Du's data**. The synthetic task must include a
control family where history is irrelevant to ground truth; P must **not** beat W there. If P wins there too, it is
fitting noise.

**Failure is a result.** If T2 fails, record the finding, park the material metaphor, keep the musings, and do not
rescue it by tuning parameters after the fact. One pre-declared tuning sweep (p, ρ, y in 3 values each, 27 cells)
is allowed *before* the confirmatory run on fresh seeds.

## 4. Phase 2 — only if Phase 1 passes T0, T1, T2

Read-only replay of Du's real recall/association logs (from `data/`, via copied files, never live handles; import
`core` before any `lab_env`, per the live-store-leak rule) through arm P vs arm W. Question: does the history-
dependent trace predict **later recall use** better than a decayed weight, beyond topic persistence? The atlas
already measured that "use predicts use at 6.4x beyond a matched topic proxy" (maths_of_mind_atlas §6.4), so the
bar is: P must beat W *and* that matched-topic proxy. Pre-register the same way before running. Not designed in
detail here; stage it when Phase 1 reports.

## 5. What is parked (not dropped)

Ordered roughly by how cheaply each could be tested after A. Full text in the musings file.
- **Scars (R1.3)** — already arm S; the cheapest second test.
- **Mycelial bridges (R1.4) / percolation (R2.5)** — offline graph experiment, no history model needed.
- **Resilience (R2.19-C)** — needs a grown redundant network first.
- **Reaction-diffusion territories (R2.3) / phase separation (R2.4)** — needs the field layer; risk of
  attractive-but-meaningless clusters (test against a shuffled-edge null).
- **Annealing / strain-triggered reorganisation (R2.6, R2.11)** — compare triggers; do not assume cycles help.
- **Competing geometries (R2.12), inheritance (R2.17)** — only after two geometries exist and a trusted,
  independent retrieval test does; the evaluation rules must be fixed before the geometries are built.
- **Metabolism/recycling, immune, active matter, morphogenesis, own-mathematics** — speculative; revisit after D.

## 6. Open questions for the founder (not decided; none blocks writing the lab)

1. Is a synthetic-first lab acceptable as the entire Phase 1, given T2 on planted data proves mechanism not value?
2. Should this live in the existing geometry/tuple work (as a new edge-state layer) or stay a free-standing lab
   until Phase 2? Default here: free-standing lab, no coupling to the tuple index.
3. Appetite for the musings to keep growing in the same file vs a new round-three file per sitting.

## Current State — 2026-11-21
- **2026-11-27** (F-5856): J-4653 lab: one decayed weight is already as compact as one spring scalar here (compactness not shown, task needs one variable); spring change detector beats rate-normalised weight differences (delay ratio 0.59-0.81, p<0.01) but not plain CUSUM, confounded by timescale. Synthetic only.

- **2026-11-27** (F-5855): J-4652 geometry lab: no combination beat best single arm (best +0.09pp, bar 1.0pp) and strain-triggered reorg did not beat fixed-time or a matched-count random trigger (-2.6pp vs fixed); the periodic global spectral re-solve is the large effect, the trigger and the spring are not. Synthetic only, no tuning after the run.
- **2026-11-27** (F-5854): J-4651: reaction-diffusion (R2.3) and competitive-diffusion phase separation (R2.4) territories did not recover hidden communities on a synthetic weighted SBM (ARI RD 0.0004, PS 0.0 vs spectral 0.669, 200 reps); both at chance on shuffled-edge null. Parked at these settings; no tuning.

- **2026-11-27** (F-5849): J-4650 scar-vs-reset synthetic lab: SCAR 0.602 vs RESET 0.493 vs BASE 0.340 success3 over 200 reps, control no win, shuffled null 0.342 (synthetic only, planted regrowth mechanism).
- **2026-11-21**: 2026-11-21 founder answers: (1) queue labs for scars J-4650, reaction-diffusion territories J-4651, competing geometries + strain-triggered reorg J-4652, spring compact-storage/change-detection J-4653; (2) stay a FREE-STANDING lab, no coupling to geometry_tuple_index; (3) synthetic-first is enough, STOP spring-for-ranking work and no real-edge replay of it; (4) musings stay in ONE growing file with dated sections. J-4646 (lens-2 circularity) already queued.

- **2026-11-21**: 2026-11-21: lens 2 read (read-only): +0.0174 cos-to-next-thought, p~1e-5, day and night both positive; small, possibly circular (fixed day/night text vs thoughts written in that context); lens2>lens1 not paired. Real, but not evidence the spring/bridge ideas help.
- **2026-11-21**: 2026-11-21: read lens-1 shadow vs F-5449 (read-only). Real diffusion lens is close to greedy (66% identical, delta +0.006 to next-thought cos, p~0.05); added fragments include walled ones in 27% of rows. Synthetic bridge gain does not show up as a large live effect. Lens 2 (+0.017) is the larger signal and unexamined here.

- **2026-11-21**: 2026-11-21: Phase-2 real-data check for the bridge result is largely ALREADY built: core/associative_recall.py has recall_trail_spectral_diffusion (lens 1, line ~509, local spectral diffusion = multi-hop weak-link aggregation) logging to data/associative_recall_lens1_shadow.jsonl (855 KB, live 11-21 08:15), plus edge-aware, fact-anchoring (lens2) and counterfactual-consensus (lens3). So do NOT build a new replay; read lens1 vs greedy shadow rows against the synthetic bridge result (F-5449) instead. No real store was read or written this session.
- **2026-11-21**: 2026-11-21 (bridge lab, scripts/lab_substrate_bridges_v5.py): weak-link aggregation (SUM) beats strongest-route (MAX) 3/5 conditions, KATZ multi-hop better still, null clean. Known link-prediction result reproduced; the cheap, real part of the mycelium/percolation musings. Next candidate: replay on Du's real association edges, read-only (needs a founder go; not designed).

- **2026-11-21**: 2026-11-21 (Exp C outage, scripts/lab_substrate_outage_v4.py): spring adds tiny real gain (0.2-0.4pp) over multi-timescale weights after outage, same size as no-outage control; 0/5 at 1pp. Pattern across A/A3/C: spring = compact nonlinear event-history filter worth ~0.2-0.8pp on top of weights for ranking; no job found where it is decisive. Open: non-ranking uses (change detection, compactness/storage cost) and the other parked mechanisms (mycelial bridges, scars as traversal cost on a real graph).
- **2026-11-21**: 2026-11-21 (A3 additive, scripts/lab_substrate_additive_v3.py): founder reframe = spring ADDS to weights, not replaces. Result: real but tiny gain in bursty histories (up to +0.8pp, beats shuffled-feature null, zero in control), misses the 1pp pre-registered bar 0/5. Spring is additive-but-marginal for RANKING; untested for non-ranking jobs (resilience/recovery = Exp C, change detection). Musings still parked-not-dropped.

- **2026-11-21**: 2026-11-21 (v2 lab, scripts/lab_substrate_hysteresis_v2.py): unplanted drifting-latent task, non-ceiling control. T2 0/5 histories: plastic spring ~= tuned decayed weight (best +0.9pp). F-5361's pass was the planted signal. Per plan section 3, failure is a result: material-memory metaphor parked, musings kept. Phase 2 (real logs) NOT justified by this evidence.
- **2026-11-21**: 2026-11-21 (F-5361): Experiment A lab built (scripts/lab_substrate_hysteresis.py) and run. Formal T0/T1/T2 pass but weak: planted signal matches the spring mechanism, Wsat closes most of the history-4 gap, control family at ceiling (vacuous). Harness revised once (decoy fraction) after smoke. Next: unplanted/harder task and a non-ceiling control before any Phase 2.

- Musings preserved whole in `living_substrate_musings.md`; I-0187 holds the ledger entry.
- Experiment A designed and pre-registered above; no code written, nothing run, no decision opened.
