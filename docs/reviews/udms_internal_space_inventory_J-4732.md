# UDMS internal space inventory, mapped to the .jsondu `space` / `geom` / `measure` records

Job J-4732 (split from J-4675), 2026-11-21. Read-only reading of `C:/UDMS/core` (45 modules) and
`C:/UDMS/docs/architecture`. Nothing was run and nothing in C:/UDMS was changed. This closes the
owed item in `docs/staged/jsondu.md` sec 3.6 ("UDMS's own space registry is unread").

## Headline

UDMS has **no space registry**. There is no module that declares spaces, axes or metrics. What it has is
about a dozen implicit spaces, each defined by the code that builds it. Only the first four below are live
in the shipped tool (`udms.py`, the MCP server, the dossier); the rest are research or sidecar code reached
only from `scripts/` benchmarks. Almost none declares a unit or a range. So the contract cannot be "read the
registry"; each space needs a hand-written `space` record, which the table below drafts.

## A. Live in the shipped tool (the dossier path)

| # | UDMS space | Where built | Kind | Axes / members | Metric claimed | Maps to |
|---|---|---|---|---|---|---|
| 1 | **Code universe** (file nodes) | `topology.py` `scan_codebase` | discrete, node set | one node per scanned file (repo-relative path); `scanned_files`, `skipped_files` | none | `space` kind discrete, no metric; members are `block` ids |
| 2 | **Evidence graph G_S / G_A / G_T / G_C** | `topology.py` (`static_graph`, `soft_static_graph`, `inheritance_graph`, `interface_graph`, `event_bindings`, `state_readers/writers`, `resource_bindings`, `co_counts`) | discrete graph, 4 edge families; G_S, G_A, G_C are directed, G_T is weighted by recency (`tau`) | edges typed STATIC, STATE, CONTRACT, TEMPORAL; function-scoped imports kept in `deferred_static_edges` | graph distance only, implicit | one `space` per edge family, `rel` records for edges; the family is the edge `kind`, the evidence layer is its provenance |
| 3 | **Commit-window space** (time) | `engine.parse_local_git_commits`, `topology.file_commit_indices`, `window_dates` | discrete ordered index (commit index), plus dates | per-file list of commit indices; `window_policy` oldest / newest / supplied | ordinal only | the typed-time field (`times`): commit index is an ordinal event time, `window_dates` is event time; the `window_policy` must be stored or two windows read as one |
| 4 | **Regime space** (chi_S, chi_T, rho_r) | `regime.py` `RegimeClassifier`, `topology.compute_cohesion_metric` | continuous, 3 axes, each in roughly [0,1] | chi_S structural cohesion (largest weak component fraction), chi_T temporal cohesion, rho_r burstiness | hand thresholds 0.15 / 0.15 / 0.05-0.10, with a held cutoff (hysteresis) | `space` continuous, 3 axes with ranges; each classification is a `geom` point; thresholds are **not** a metric, they are a partition (regions) |

Two dossier outputs are facts about spaces but are NOT coordinates: the `ObservationVector`
(`models.py`: delta_z_parallel, delta_z_perp, static_edges_count, state_keys_count, temporal_pmi_max,
contract_edges_count, diffusion_max, scc_cycle, hodge_curl, historical_lift) is a bag of unlike quantities
with no common unit, so it is a tuple block, not a point in one space. And `delta_z_parallel / delta_z_perp`
are **not measured**: they are `analyze_change` default parameters (0.05 / 0.02) that no caller overrides;
the dossier already says "NOT MEASURED" (`dossier.py` ~line 198), `hodge_curl_ratio` is always None
(F-4079). A contract importer must not turn either into a `measure`.

## B. Live but a derived quantity, not a space

| UDMS thing | Where | What it is | Maps to |
|---|---|---|---|
| Heat-kernel diffusion energy per node | `spectral.py`, `math/spectral_diffusion.py` (x_t = exp(-t L) x_0, t = 1.618, top 50) | a function on space 2's nodes, not a space | `measure` on space 2: method, version, t, seed, node cap; the 50-node and 1e-6 cutoffs are limitations to record |
| PMI / lift candidate scores | `topology.calculate_pmi`, `ranker.py` (`EvidenceWeights`: static, resource, inheritance, temporal_cochange, pmi, base_rate_penalty, state) | a weighted sum over 6-7 evidence channels per (target, candidate) pair | `measure` with `score_contributions` as the per-channel breakdown (already stored on `InvestigationTarget`); weights are per-regime policy, so the regime id is an input |
| Conformal threshold | `conformal.py`, `calibration.py`, `adaptive_calibration.py` | a calibrated cutoff on a score | `measure` with interval and the calibration window; fitted per repo |

## C. Research / sidecar code, not in the dossier path

| # | UDMS space | Where | Kind | Axes | Metric | Maps to / caution |
|---|---|---|---|---|---|---|
| 5 | **Telemetry tangent/normal space** | `math/udms_engine.py` `UDMSEngine`, `udms/diagnosis_engine.py`, `sidecar.py` | continuous, ambient dim D with a fitted PCA split (tangent_dim + normal_dim) | whatever the caller's telemetry columns are; z-scored with a soft variance floor; first 2 columns are excluded from the normal-norm in `diagnosis_engine.calibrate` | Euclidean on z-scores; Z_perp norm is the departure score | `space` whose axes are defined **per fit** (the basis is learned), so the record must carry the fit id and the training window; a `measure`, never a fixed coordinate system |
| 6 | **Latent cognitive field** (Du's tuples) | `math/latent_cognitive_field_engine.py` | continuous, 6D state projected to 2D by SVD | six state values built from a Du tuple: uncertainty, tension, contradiction, incoherence, energy, arousal (curiosity is the 7th, used as control); control U = tension, curiosity; world W = weather, place, entity, diurnal | Euclidean in the 2D latent plus Mahalanobis for outliers | **This one reads Du.** Reads `data/geometry_tuples.jsonl`. Axes are derived from other fields: `uncertainty` and `curiosity` are both 1 - valence (the same number twice), `incoherence` = 1 - level, `contradiction` is 0.8 or 0.1 from a boolean. So it is a deterministic recoding of the affect, body and level fields, not an independent measurement; it maps to a `geom` derived from the affect and body spaces, not a new space. Basin centres are per place (>= 50 rows) |
| 7 | **State-trajectory space** | `math/hodge_governor.py` | continuous, caller's vectors | a sequence x_0..x_k | Euclidean; gradient ratio = net displacement / path length | `geom` shape `path` plus a `measure` (gradient ratio, curl proxy); the curl here is a tangent-angle proxy, not a Hodge decomposition (same lesson as F-4079) |
| 8 | **Information-weighted path graph** | `math/tropical_router.py` | discrete graph, cost and gain per edge | minimise cost / gain | ratio, not a metric | `measure` on a path; do not store as a space |
| 9 | **Counterfactual revision** | `math/terminal_state_controller.py` | operator on states | X_actual -> X_counterfactual -> delta -> rule | none | `rel` of kind counterfactual between two states, method named; low priority |
| 10 | **Commit-activity trajectory** | `trajectory.py` (0/1 vector of length n_commits per file, DTW) | discrete 0/1 time series | commit index | DTW, unbanded in the MCP version | the MCP tool was dropped (D-0735 / F-4185: shift-invariant, nothing beyond same-commit PMI); store as a `measure` with VERDICT null, not as a space with a working metric |

## D. Spaces that exist only in design documents or scripts

- **Navigable Structural Space (NSS) 7-vector** m = [d_dep, d_call, d_depth, d_type, d_comp, d_temp, d_part]
  (`docs/architecture/UDMS_NSS_MATHEMATICAL_FORENSIC_AUDIT.md`, M010-M011; code only in
  `scripts/test_udms_navigable_structural_space.py`). Its own audit says Euclidean is an assumption and warns
  against over-claiming. Not in `core/`. Record it as a **declared but unbuilt** space, status unbuilt.
- **Spectral SVD of the dependency structure matrix** is marked "experimental research hypothesis" in
  `UDMS_CODEBASE_INTERNAL_REPRESENTATION_DESIGN.md` Stage 3, not implemented.
- The eight capability trials against Du (`docs/plans/udms_du_capability_trials.md`) are `measure` rows with
  verdicts; they are the first import, not a space.

## What this changes in the jsondu contract (the concrete asks)

1. **A `space` record needs a `source_of_axes` field** with values declared / learned / derived. UDMS spaces
   4 is declared, 5 is learned (PCA basis per fit), 6 is derived from other fields. Without it a learned
   basis reads as a fixed coordinate system.
2. **A `measure` must carry `inputs_window` and `fit_id`** (commit window and `window_policy` for UDMS; training
   window for the PCA sidecar). UDMS's own bug history (F-4079 constants printed as measurements, delta_z
   defaults printed as z-scores) is exactly "a value with no recorded provenance".
3. **A value with no measurement behind it is stored as absent, not as a number.** UDMS now writes None for
   hodge_curl and "NOT MEASURED" for displacement; the contract should make `null` plus a reason the only
   accepted form, and refuse a `measure` whose method returns a constant.
4. **Thresholds are regions, not metrics.** Space 4's 0.05 / 0.10 / 0.15 cutoffs are a partition. The record
   stores them as named regions of the space with the rule version, and declares no metric.
5. **Space 6 reads Du, so it is a cross-project dependency.** Its inputs are Du's `geometry_tuples.jsonl`
   (the very store the contract is replacing). Once .jsondu holds those tuples, this module needs a reader for
   the new format; list it with the other UDMS-side readers of Du's data (`data_coupling.py` reports which
   Python files read and write data files, which is the right tool to enumerate them).
6. No UDMS space has a stored unit. Only space 4 has a natural range. Units are `none` (graph counts, ordinals)
   or inherited from the caller, and the `space` record should say which.

## Confidence

Read from source and docs only. I read module docstrings, `models.py`, `topology.py` constructor and
`compute_cohesion_metric`, `regime.py`, `regime_discovery.py`, `spectral.py`, `trajectory.py`, the latent field
engine's state extraction and fit, `diagnosis_engine.calibrate`, and the NSS equation table. I did NOT read:
`ranker.py` beyond its weights, `calibration.py`, `adaptive_calibration.py`, `battery.py`, `eval_harness.py`,
`function_analysis.py`, `orphan_detection.py`, `extractors.py` bodies, `terminal_state_controller` and
`tropical_router` beyond their docstrings, so rows 8 and 9 and the calibrators are summaries of docstrings.
Nothing was executed, so which spaces are "live" is by import chain in `core/udms/__init__.py` and a grep for
callers (the `core/math/*` modules are imported only by scripts and by each other, plus `baseline_models.py`
for a comparison), not by a run.
