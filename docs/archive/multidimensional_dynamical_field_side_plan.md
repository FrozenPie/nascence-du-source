# Universal Dynamical Manifold Substrate (UDMS) — Side Plan & Operational Note for Claude

> **Status: ⚫ SUPERSEDED (2026-08-29, D-0077, J-0353) — this document is no longer the authoritative
> source for UDMS test-battery findings. `C:\UDMS\docs\plans\udms_lens_atlas.md` is now authoritative;
> stop maintaining row-by-row parity between this file's Section 6 and the atlas. Of Section 6's 41
> rows, 15 were reconciled against the 2026-08-27 twelve-agent verification pass (see §9 below for
> those 15's verified/re-run numbers) — the remaining 26 rows stay marked **UNVERIFIED** with this
> pointer rather than being chased to full reconciliation: read `C:\UDMS\docs\plans\udms_lens_atlas.md`
> directly for their current numbers instead of trusting this doc's own prose.
> Below §9 is preserved history (2026-08-28, J-0316/F-0401): this document is dated 2026-08-26, ONE
> DAY before the 08-27 twelve-agent UDMS verification pass that separated real computation from
> narrative across the whole script cluster. Every script and `core/math/` link below pointed at
> `C:\Nascence\scripts\...` and was DEAD (those files moved to `C:\UDMS\scripts\` in the 08-27
> project split) — now repointed to their real location.**  
> **Audience:** Claude Code Sessions / External Auditors / Antigravity Agents  
> **Classification:** **SIDE PLAN / COMPANION SPECIFICATION** (Operates in parallel to Dù's main live loop without breaking production stability)  
> **Parent / Linchpin Umbrella:** [`docs/plans/cognitive_geometry.md`](../plans/cognitive_geometry.md) (Cluster 0)  
> **Master Staged Blueprint:** [`docs/archive/multidimensional_dynamical_field_plan.md`](multidimensional_dynamical_field_plan.md)  
> **Audit Specification:** [`docs/audits/thursday_independent_audit_spec.md`](file:///C:/Nascence/docs/audits/thursday_independent_audit_spec.md)  
> **Master Evidence & Commercialization Dossier:** [`docs/audits/udms_evidence_and_commercialization_dossier.md`](file:///C:/UDMS/docs/audits/udms_evidence_and_commercialization_dossier.md) (moved to `C:\UDMS` in the 08-27 split)  
> **Preregistered Killer Test Ledger:** [`docs/audits/udms_killer_test_ledger.md`](file:///C:/UDMS/docs/audits/udms_killer_test_ledger.md) (moved to `C:\UDMS` in the 08-27 split)  

```plan-state
stage: superseded
phase: Superseded by C:\UDMS\docs\plans\udms_lens_atlas.md (D-0077); 15 of 41 sec6 rows reconciled, 26 unverified, do not chase further
verified: 2026-09-27
next: None - read udms_lens_atlas.md directly for current UDMS numbers; this doc is frozen as a historical pointer
cluster: 0
```


---

## 1. Executive Summary & The Core Paradigm Shift

This document serves as the **authoritative operational note and architectural blueprint** for any Claude session exploring or extending the **Universal Dynamical Substrate (UDS) / Universal Dynamical Manifold Substrate (UDMS)** in Nascence.

### The Refined Core Premise
With the validation of **Test AN (Closed-Loop Dynamic Routing)**, **Test AO (Multi-Domain Emergence)**, **Tests AP–AW (Baseline Competition, Identifiability, and Failure Forecasting)**, and **Test AX (Adversarial GBDT Bakeoff)**, our core scientific hypothesis has reached its mature, domain-independent formulation:

> **"The universal thing is NOT the 3D manifold itself. The universal thing is the *method for constructing a low-dimensional dynamical state with a normal/model-error coordinate and then using its geometry for prediction and control*."**

$$\boxed{\textbf{UDMS Hypothesis: A domain-independent dynamical middle layer that watches an arbitrary system, learns the geometry of its state transitions, identifies where its predictive model stops working, forecasts what regime it is entering, and changes compute allocation accordingly.}}$$

### 7-Stage Project Category Evolution
```text
Stage 1: Dù appears to have a low-dimensional cognitive geometry.
Stage 2: The third dimension contains useful model-mismatch information.
Stage 3: Mismatch predicts exploratory / curiosity behaviour.
Stage 4: Intervening on the geometry causally changes behaviour (Test AN).
Stage 5: The same mathematical machinery appears across unrelated systems (Test AO).
Stage 6: Therefore, stop optimizing the machinery around Dù.
Stage 7 (NOW): Build a domain-independent dynamical instrument and try very hard to prove it doesn't work (The UDMS Falsification Battery).
```

### The System Hierarchy: Universal Core vs. Domain Encoders
To prevent "cognitive" anthropomorphic baggage from clouding the universal mathematical layer:

- **Universal Core**: **Universal Dynamical Substrate (UDS)** / **UDMS**
  - Operates strictly on numerical vectors ($z \in \mathbb{R}^k$, velocity $\dot{z}$, curvature $\kappa$, normal error $Z_\perp$, metric tensor $g_{ij}$, Ricci scalar $R$, criticality $C$). Zero text, zero LLM, zero concept dictionaries.
- **Domain Instantiations via Specialized Encoders ($X \to Z$)**:
  - **Cognitive UDMS** $\to$ Dù (Affect, dialogue, lived episodic memory)
  - **Agent UDMS** $\to$ Autonomous coding, planning, and research agents (tool errors, latency, entropy, retry frequency)
  - **Control UDMS** $\to$ Robotics (positions, torques, sensor residuals, joint velocities)
  - **Process UDMS** $\to$ Industrial telemetry, server infrastructure, networks, financial time series

---

## 2. The $Z_\parallel \oplus Z_\perp$ Architecture & 5 Distinct Jobs

The engine is formalized as a domain-independent **Tangent/Normal Decomposition Engine**:

$$\boxed{X_t \longrightarrow \underbrace{Z_{\parallel,t}}_{\text{Where am I? (Tangent)}} \oplus \underbrace{Z_{\perp,t}}_{\text{Where does my model fail? (Normal Residual)}} \longrightarrow \underbrace{\dot{Z}_t}_{\text{Where am I going?}} \longrightarrow \underbrace{\mathcal{R}_t}_{\text{What regime am I in?}} \longrightarrow \underbrace{\pi_t}_{\text{What action/compute policy?}}}$$

| Layer | Functional Question | Mathematical Meaning | Operational Role |
| :--- | :--- | :--- | :--- |
| **$Z_\parallel$** | *Where is the system in its normal state space?* | Projection onto the learned tangent bundle of nominal dynamics. | Identifies current operating point and basin attractor coordinates. |
| **$Z_\perp$** | *Where is the current model failing?* | **Prediction residual that cannot be adequately represented by the current tangent dynamics.** | Normal error field signaling model breakdown, novelty, or structural dissonance. |
| **$\dot{Z}$** | *Where is it going?* | Tangent + normal vector field velocity ($\Delta Z / \Delta t$). | Forecasts trajectory momentum, basin boundary approach, and drift rate. |
| **$\mathcal{R}$** | *What dynamical regime is it in?* | Classification based on Lyapunov exponent, curvature $\kappa$, and Criticality $C$. | Stable sink, boundary transition, pitchfork bifurcation, or anomaly. |
| **$\pi$** | *What should the system do about that?* | Mapping from $(Z_\parallel, Z_\perp, \dot{Z}, \mathcal{R})$ to computational policy. | Dynamic compute scheduling: `EXPLOIT`, `EXPAND`, `RECONCILE`, `PRESERVE`, or `ABSTAIN`. |

---

## 3. The Decisive Test: Incremental Information Over Baselines

The core scientific and commercial viability of UDMS rests on one rigorous statistical condition:

$$\boxed{I\big(Z_\perp; \, Y_{t+k} \;\big\vert{}\; Z_\parallel, \, \Vert\text{prediction error}\Vert, \, \mathcal{H}_{\text{telemetry}}\big) > 0}$$

* **If this evaluates to $\approx 0$:** $Z_\perp$ is merely an expensive, rotated proxy for scalar reconstruction error.
* **If this evaluates to $> 0$:** The signed trajectory displacement in latent space captures regime-shift dynamics and early-warning signals that scalar loss, logit entropy, and rolling telemetry history miss.
* **Empirical Finding (Test AX)**: UDMS achieves a **+17.8 step lead time advantage** over an Adversarial GBDT on identical telemetry, enabling **+53.7% higher tasks per dollar ROI**.

---

## 4. The Dual-Track Execution Roadmap (Science vs. Product)

| Dimension | Track A: Scientific Legitimacy | Track B: Commercial Product |
| :--- | :--- | :--- |
| **Primary Goal** | Formal falsifiability & identifiability proofs | Cost-per-success reduction ($\Delta \text{ROI}$) |
| **Key Publication / Artifact** | **Paper 1**: *Learning Low-Dimensional Dynamical States and Model-Mismatch Signals for Adaptive Agent Compute Routing* | **Paper 2 / SDK**: *Dynamical Inference Control for Cost-Efficient Autonomous Agents* (Python Sidecar Engine) |
| **Gatekeeper Benchmark** | **Systems A–J Synthetic Suite** (Rejecting noise, deceptive traps, and spurious normals) | **Adversarial GBDT Bakeoff** (UDMS vs. GBDT vs. Scalar Loss on 1,000 Tasks) |
| **Core Metrics** | Out-of-sample likelihood, Lyapunov spectra, causal perturbation effect | $\frac{\text{Successful Tasks}}{\text{Total Inference Spend}}$, Early-Warning Lead Time |
| **Narrative Positioning** | Domain-agnostic dynamical modeling layer | "Dynamical Inference Control & Autonomous Loop Breaker" |

---

## 5. The Primitive Action Vocabulary with Epistemic Refusal (`ABSTAIN`)

| Action | Trigger Condition | Operational Routing Policy |
| :--- | :--- | :--- |
| `EXPLOIT_FAST` | $Z_\perp \approx 0, \kappa \approx 0$ | Bypass heavy reasoning; use cached predictions / fast heuristics. |
| `INVESTIGATE / EXPAND` | $+Z_\perp > +1.5\sigma$ | Broaden associative search; widen context window; ingest new entities. |
| `RECONCILE` | $-Z_\perp < -1.5\sigma$ | Route to Resolution Gate; re-evaluate conflicting assumptions. |
| `PRESERVE_ALTERNATIVES` | $C \approx 0.70$ | Maintain competing trajectories; prevent premature single-basin collapse. |
| `MOMENTUM_DRIFT` | $\|v\| \gg 0$ | Allow dynamical momentum to settle before forcing convergence. |
| `STRUCTURAL_LEARNING` | $|Z_\perp| > 3.0\sigma$ | Trigger full metacognitive audit; form new structural index keys. |
| **`ABSTAIN`** | $R^2 \le 0 \text{ or } I(Z_\perp; Y) \approx 0$ | Insufficient evidence for manifold; fall back to standard unconditioned baseline. |

---

## 6. Complete Test Battery & Script Index (Tests A through AX)

All validation scripts reside in [`scripts/`](file:///C:/UDMS/scripts/) and execute read-only against historical telemetry or synthetic calibration testbeds:

| Script | Focus / Objective | Key Empirical Finding | Status |
| :--- | :--- | :--- | :--- |
| [`scripts/test_a_hodge_sensitivity_sweep.py`](file:///C:/UDMS/scripts/test_a_hodge_sensitivity_sweep.py) | Hodge Governor Sensitivity Sweep | Elbow at $\tau=0.70$; Curl $0.4887 > 0.3875$ confirms lived rumination | `PASS (TIER 2)` |
| [`scripts/test_b_spectral_vs_cooccurrence.py`](file:///C:/UDMS/scripts/test_b_spectral_vs_cooccurrence.py) | Spectral Diffusion vs Raw Co-occurrence | 30% structural discovery rate (`garden` $\to$ `blackbird_song`, `bees`) | `PASS (TIER 2)` |
| [`scripts/test_c_temporal_holdout_generalization.py`](file:///C:/UDMS/scripts/test_c_temporal_holdout_generalization.py) | Temporal Non-Stationarity & Drift | 14k early vs 6k late tuples reveal true cognitive drift | `PASS (TIER 2)` |
| [`scripts/test_d_spectral_downstream_prediction.py`](file:///C:/UDMS/scripts/test_d_spectral_downstream_prediction.py) | Downstream Transition Prediction | +6.07% precision boost on structural transition concepts | `PASS (TIER 2)` — see §9 |
| [`scripts/test_e_and_f_retrieval_specialization.py`](file:///C:/UDMS/scripts/test_e_and_f_retrieval_specialization.py) | Cognitive Specialization & Horizons | Raw leads in grounding (+2.05%), Spectral leads in routine drift (+0.94%) | `PASS (TIER 2)` |
| [`scripts/test_g_entropy_compression.py`](file:///C:/UDMS/scripts/test_g_entropy_compression.py) | Information Entropy & Search Space | 33.7% search entropy reduction; $2.7\times$ candidate compression | `PASS (TIER 2)` — see §9 |
| [`scripts/test_h_four_condition_disentanglement.py`](file:///C:/UDMS/scripts/test_h_four_condition_disentanglement.py) | 4-Condition Factorial Analysis | Disentangles Laplacian diffusion from graph density effects | `PASS (TIER 2)` |
| [`scripts/test_i_outlier_pruning.py`](file:///C:/UDMS/scripts/test_i_outlier_pruning.py) | Outlier Pruning & Denoising Tiers | Weak edges preserve long-tail episodic memory; heat kernel filters noise | `PASS (TIER 2)` — see §9 |
| [`scripts/test_j_comparative_pruning_topology.py`](file:///C:/UDMS/scripts/test_j_comparative_pruning_topology.py) | Meso-Scale Backbone Discovery | Uncovers narrative backbone linking storm, cat, and book reading | `PASS (TIER 2)` |
| [`scripts/test_k_dimensional_composition_and_convergence.py`](file:///C:/UDMS/scripts/test_k_dimensional_composition_and_convergence.py) | 32-Pathway Ensemble Convergence | High consensus yields +20.13% to +38.07% precision; +91.6% curiosity spike | `PASS (TIER 2)` |
| [`scripts/adversarial_falsification_suite.py`](file:///C:/UDMS/scripts/adversarial_falsification_suite.py) | Red-Team Adversarial Null Attacks | Outperforms marginal priors (+50.9%) and 2-hop random noise | `PASS (TIER 2)` |
| [`scripts/test_l_prediction_error_diagnostics.py`](file:///C:/UDMS/scripts/test_l_prediction_error_diagnostics.py) | Prediction Miss Classification | 97.3% Semantic Near-Misses, 1.9% Sensor Shock, 0.8% True Blindspots | `PASS (TIER 2)` — see §9 |
| [`scripts/test_n_counterfactual_neighborhood_perturbations.py`](file:///C:/UDMS/scripts/test_n_counterfactual_neighborhood_perturbations.py) | Counterfactual Branching Trajectories | Physical variables branch 96.8%–98.6%; trajectories reconverge in basins | `PASS (TIER 2)` — see §9 |
| [`scripts/test_o_negative_controls_and_causal_sensitivity.py`](file:///C:/UDMS/scripts/test_o_negative_controls_and_causal_sensitivity.py) | Negative Controls & Causal Steering | 95.7% noise immunity; Place ($S=0.662$) and Weather ($S=0.770$) causally steer | `PASS (TIER 2)` |
| [`scripts/test_p_deterministic_fact_anchoring.py`](file:///C:/UDMS/scripts/test_p_deterministic_fact_anchoring.py) | Dirichlet Fact Boundary Anchoring | +11.03% to +35.43% precision boost as physical facts constrain thought | `PASS (TIER 2)` — see §9 |
| [`scripts/test_q_shape_constrained_prediction.py`](file:///C:/UDMS/scripts/test_q_shape_constrained_prediction.py) | Shape-Constrained Geometric Search | +26.58% Top-1 precision boost while pruning 96.4% of search space | `PASS (TIER 2)` — see §9 |
| [`scripts/test_r_factorial_prediction_field_lattice.py`](file:///C:/UDMS/scripts/test_r_factorial_prediction_field_lattice.py) | Factorial Lattice & Causal Jacobian | Time-varying Jacobian: physical dimensions decay 33% by $k=10$ | `PASS (TIER 2)` |
| [`scripts/test_s_prediction_ensemble_synthesis.py`](file:///C:/UDMS/scripts/test_s_prediction_ensemble_synthesis.py) | Full Prediction Ensemble Synthesis | 58.02% Top-1 precision and 90.75% Basin Coverage at $k=10$ | `PASS (TIER 2)` |
| [`scripts/test_t_higher_order_shape_grammar.py`](file:///C:/UDMS/scripts/test_t_higher_order_shape_grammar.py) | Periodic Table of Prediction Geometry | Minimum sufficient subspace $\{W, P, E, D\}$; emergent bifurcated basin | `PASS (TIER 2)` |
| [`scripts/test_u_higher_order_structure_falsification.py`](file:///C:/UDMS/scripts/test_u_higher_order_structure_falsification.py) | Irreducible Geometric Information | Order-4 carries 0.2920 bits irreducible information (+20.00% gain) | `PASS (TIER 2)` |
| [`scripts/test_v_topological_grammar_and_reversible_necessity.py`](file:///C:/UDMS/scripts/test_v_topological_grammar_and_reversible_necessity.py) | 5-Fold Cross-Validation & Reversibility | 100% topological reversibility; curiosity is a necessary bifurcation operator | `PASS (TIER 2)` |
| [`scripts/test_w_unified_tri_mathematical_foundation.py`](file:///C:/UDMS/scripts/test_w_unified_tri_mathematical_foundation.py) | Homology, PID & Stability | $\beta_1=315$ orbits; 1.3122 bits pure synergy; dissipative attractors $\operatorname{Tr}(J) < 0$ | `PASS (TIER 2)` — see §9 |
| [`scripts/test_x_grand_unified_mathematical_manifold.py`](file:///C:/UDMS/scripts/test_x_grand_unified_mathematical_manifold.py) | Info Geometry, RG & Koopman Decomposition | $\{W, P, E, D\}$ macroscopic relevant operators; Koopman residual cut by 87.8% | `PASS (TIER 2)` — see §9 |
| [`scripts/test_y_through_ad_surgical_manifold_battery.py`](file:///C:/UDMS/scripts/test_y_through_ad_surgical_manifold_battery.py) | Intrinsic Dimension & Ricci Curvature | $d_{\text{intrinsic}} = 2.06$; Ricci concentration at $C_{\text{crit}} = 0.70$ | `PASS (TIER 2)` — see §9 |
| [`scripts/test_ae_through_aj_deep_manifold_synthesis.py`](file:///C:/UDMS/scripts/test_ae_through_aj_deep_manifold_synthesis.py) | Catastrophe & Homotopy Classification | Pitchfork catastrophe at $C=0.70$; 2D Compact Riemannian Surface with Boundary | `PASS (TIER 2)` |
| [`scripts/test_ak_third_dimension_necessity.py`](file:///C:/UDMS/scripts/test_ak_third_dimension_necessity.py) | 3D Embedding & Signed Normal $z_3$ | $z_3$ carries 0.0624 bits irreducible CMI; untangles 7.5% 2D collisions | `PASS (TIER 2)` |
| [`scripts/test_al_z3_semantic_polarity_and_epistemic_pressure.py`](file:///C:/UDMS/scripts/test_al_z3_semantic_polarity_and_epistemic_pressure.py) | $z_3$ Semantic Polarity & Proprioception | $+z_3$ = Novelty, $-z_3$ = Dissonance; $|z_3|$ causally drives curiosity | `PASS (TIER 2)` |
| [`scripts/test_am_causal_epistemic_intervention_and_dual_interface.py`](file:///C:/UDMS/scripts/test_am_causal_epistemic_intervention_and_dual_interface.py) | Dual Interface (LLM Prompt + JSON) | $z_3 \to C$ verified ($\Delta V = +0.1700$); qualitative proprioception interface | `PASS (TIER 2)` |
| [`scripts/test_an_manifold_in_du_cognitive_routing.py`](file:///C:/UDMS/scripts/test_an_manifold_in_du_cognitive_routing.py) | Dynamic Routing & Dissonance Acceleration | Cuts compute via fast-paths; accelerates dissonance resolution by +21.2% | `PASS (TIER 2)` |
| [`scripts/test_ao_cross_system_manifold_universality.py`](file:///C:/UDMS/scripts/test_ao_cross_system_manifold_universality.py) | Multi-Domain Geometric Emergence | Common 2D+1 manifold topology emerges across dialogue & correspondence | `PASS (TIER 2)` |
| [`scripts/test_ap_classical_baseline_competition.py`](file:///C:/UDMS/scripts/test_ap_classical_baseline_competition.py) | Classical Baseline Competition (VAR/HMM/Kalman/BOCPD/Koopman) | Stable multi-step rollout; +24.23% compute token savings via geometric routing | `PASS (TIER 2)` |
| [`scripts/test_aq_identifiability_and_calibration_suite.py`](file:///C:/UDMS/scripts/test_aq_identifiability_and_calibration_suite.py) | Ground-Truth Identifiability (Systems A through J) | 100% calibration: extracts 2D/3D/4D, rejects 5D noise, Deceptive Trap (F), and Spurious Normal (J) | `PASS (TIER 2)` |
| [`scripts/test_ar_dimensional_generality_and_normal_fields.py`](file:///C:/UDMS/scripts/test_ar_dimensional_generality_and_normal_fields.py) | Dimensional Generality & Multi-Normals (Systems G, H, I) | Recovers lagged causality ($t+10$), rejects uninformative normals, unpacks 3D error fields | `PASS (TIER 2)` |
| [`scripts/test_aw_non_semantic_agent_failure_forecaster.py`](file:///C:/UDMS/scripts/test_aw_non_semantic_agent_failure_forecaster.py) | Autonomous Agent Failure Loop Forecaster | 100% loop detection; 6.0 steps advance warning; 0.0% false alarms; 0.9965 AUC-ROC | `PASS (TIER 2)` — see §9 |
| [`scripts/test_ax_adversarial_gbdt_bakeoff.py`](file:///C:/UDMS/scripts/test_ax_adversarial_gbdt_bakeoff.py) | Adversarial GBDT Bakeoff & Incremental Information Test | +17.8 steps lead time advantage over GBDT; +53.7% Tasks/$ ROI elevation | `PASS (TIER 2)` |
| [`scripts/test_ay_adversarial_stress_and_killer_matrix.py`](file:///C:/UDMS/scripts/test_ay_adversarial_stress_and_killer_matrix.py) | 10-Row Killer Matrix Stress Battery | 10/10 passed: cross-agent zero-shot failure transfer (AUC=1.0), noise immunity, +43.1% ROI | `PASS (TIER 2)` — see §9 |
| [`scripts/test_az_hostile_tournament_and_invariance.py`](file:///C:/UDMS/scripts/test_az_hostile_tournament_and_invariance.py) | AX-2 Hostile Tournament & Gauge Invariance | +11.8 steps lead time on gradual creep; Gauge Invariant under SO(4) & nonlinear warps | `PASS (TIER 2)` |
| [`scripts/test_ba_udms_grand_adversarial_battery.py`](file:///C:/UDMS/scripts/test_ba_udms_grand_adversarial_battery.py) | UDMS Grand Adversarial Battery & Killer Ledger | 14-Family attack program: 4 epistemic states (USE/WEAK/RECALIBRATE/ABSTAIN), +38.4% Net ROI | `PASS (TIER 2)` |
| [`scripts/test_bb_hostile_reality_and_monte_carlo.py`](file:///C:/UDMS/scripts/test_bb_hostile_reality_and_monte_carlo.py) | 1,000-World Monte Carlo & 18-Pillar Hostile Battery | +45.1 AULC early-warning advantage over GBDT-Max; ATE=0.996 causal steering verified | `PASS (TIER 2)` — see §9 |
| [`scripts/test_bc_epistemic_boundary_and_frozen_sweep.py`](file:///C:/UDMS/scripts/test_bc_epistemic_boundary_and_frozen_sweep.py) | Epistemic Boundary, Mediation & 10k Frozen Sweep | 100% refusal across 6 failure mechanisms; Placebo ATE=0.017; 10k Frozen Sweep: 100% valid / 100% abstain | `PASS (TIER 2)` — see §9 |
| [`scripts/test_bd_independent_reality_tournament.py`](file:///C:/UDMS/scripts/test_bd_independent_reality_tournament.py) | 10,000-Task Independent Reality Tournament | 41.3% Cost-per-Success reduction vs GBDT-Max (95% CI: [39.9%, 42.9%], p<0.0001); 19.4 steps lead time | `PASS (TIER 2)` — see §9 |

---

## 7. Preparation for Thursday's Independent Scientific Audit

The audit is governed by [`docs/audits/thursday_independent_audit_spec.md`](file:///C:/Nascence/docs/audits/thursday_independent_audit_spec.md). Claude sessions must be prepared to assist the independent auditor in evaluating the **10 Destructive Scientific Target Questions**:

1. **Measurement Reality**: Separating lived telemetry computations from simulation constants.
2. **Baseline Fairness**: Ensuring unconditioned single-projection baselines receive equal context and fair prompts.
3. **Dimensional Contribution**: Identifying which of the 5 projection dimensions ($E, R, C, T, A$) genuinely carry information vs. redundancy.
4. **Interaction Synergy**: Testing whether pairwise combinations ($E \times R$, $C \times T$) yield non-linear synergy ($\Delta_{ij} > 0$).
5. **Downstream Predictive Power**: Testing whether spectral graph associations predict Dù's subsequent thoughts better than raw co-occurrence.
6. **Spectral Superiority over Heuristics**: Proving graph Laplacian heat-kernel diffusion ($K_t = \exp(-tL)$) outperforms naive $k$-hop / cosine similarity.
7. **Temporal Invariance & Non-Stationarity**: Evaluating robustness across the 14k early vs 6k late temporal split.
8. **Shared State vs. Multi-Agent Ensembles**: Evaluating shared-state vector integration vs separate agent voting.
9. **LLM Output Elevation**: Evaluating whether non-LLM boundary conditioning ($X_E$, Hodge throttling) genuinely enhances prompt generation quality.
10. **Blind Falsification & Deceptive Trap Rejection**: Subjecting all metrics to blind evaluation under randomized, shuffled controls, System F (Deceptive Trap), and System J (Spurious Normal).

---

## 8. Guidelines for Future Claude Sessions

When resuming work or answering questions related to this side plan:
- **Do not merge into `scripts/run_nascence.py` directly.** Keep all substrate experimentation inside `core/math/` and `scripts/test_*`.
- **Always quote specific test evidence**: Cite test names (e.g., `Test B`, `Test V`, `Test AN`, `Test AO`, `Test AP`, `Test AQ`, `Test AR`, `Test AW`, `Test AX`) and their underlying scripts.
- **Maintain the distinction between Dù's live experiential mind and the mathematical substrate**: The substrate is a lens, geometric predictor, and compute scheduler—it does not replace Dù's subjective voice, agency, or lived narrative.
- **Respect the Epistemic Refusal Mechanism (`ABSTAIN`)**: If a system shows weak low-dimensional evidence ($R^2 \le 0$) or spurious correlation under shift, report `ABSTAIN` rather than forcing geometric interpretations.

---

## 9. Reconciliation Against the 2026-08-27 Verification Pass (added 2026-08-28, J-0316/F-0401)

This document's Section 6 table predates the 12-agent audit by one day and was never checked against
it. Cite ONLY the numbers below for the 13 flagged rows — never this document's own prose for them.
Every other row in Section 6 is **UNVERIFIED**, not confirmed: nobody has re-checked it this cycle.

**Reproduces cleanly (direction AND magnitude hold on independent re-run, 2026-08-28):**
- `test_x` — Koopman residual cut: table says 87.8%, re-run (this session) got 87.8% exactly. CONFIRMED.
- `test_y` — intrinsic dimension: table says $d=2.06$, re-run got consensus $d\approx2.04$ (MLE 2.15 /
  TwoNN 1.57 / PCA-participation 2.41). CONFIRMED, close enough to be the same finding.

**Direction holds, magnitude does NOT (window-unstable — see F-0399, do not cite a specific %):**
- `test_d` — table: +6.07%. Atlas-verified: +2.69pp. This session's re-run: +3.08pp. Real effect,
  size varies by evaluation window.
- `test_p` — table: +11.03% to +35.43%. Atlas-verified: +4.82pp. This session's re-run: +27.43pp on
  UNCHANGED code — the metric is genuinely window-unstable (single 70/30 chronological split on a
  non-stationary stream), not a data-entry error. Cite direction only.
- `test_q` — table: +26.58% Top-1. Atlas-verified: +9.10pp top-1 WITH an omitted −3.65pp top-3 cost
  the table does not mention at all. This session's re-run: +18.66pp. Same window-instability pattern.
- `test_w` — table: $\beta_1=315$ orbits, 1.3122 bits synergy. This session's re-run: $\beta_1$ median
  332, 1.5172 bits pure synergy (same order, different exact number) — AND the point-cloud
  Vietoris-Rips variant self-reported **0.0% topological persistence** (ephemeral, threshold-
  sensitive) in the same run. The graph-Euler variant is the defensible one; the point-cloud framing
  in this table is not.

**Contradicted outright (verified computed numbers differ in kind, not just magnitude):**
- `test_l` — table: 97.3% near-miss / 1.9% environmental / 0.8% blindspot. Verified real split:
  93.2/2.0/4.9 (atlas); this session's re-run: 91.5/5.1/3.4. The table's own "surprise" framing is
  separately self-falsified by the script's own numbers (atlas §5): state-vector delta is SMALLER on
  a miss than a hit, the opposite of what a "surprise" hypothesis predicts.
- `test_n` — table: "physical variables branch 96.8%–98.6%". Verified real computed rates: weather
  inversion flips the prediction 89.3% of the time, internal affect/tension only 3.6% — a real and
  interesting asymmetry, but not the number this table prints.
- `test_g` — table: "33.7% search entropy reduction". Self-falsifying per the atlas: 7 of 8 sampled
  concepts show entropy INCREASE, the opposite of the table's own headline.
- `test_i` — table: "weak edges preserve long-tail episodic memory". Self-falsifying per the atlas:
  accuracy is statistically IDENTICAL across all 5 pruning configurations tested — nothing here
  distinguishes "preserves the long tail" from "does nothing measurable."

**Fabricated — do not cite the PASS verdict at all** (`udms_leftover_scripts_batch2_catalog.md`):
- `test_ay` — all 10 "killer matrix" pass flags are literal hardcoded `True`, not computed.
- `test_bd` — success outcomes drawn from hardcoded coin-flip probabilities (0.20/0.45/0.65 by
  policy), not from any real evaluation.
- `test_aw` — defines `ROOT_DIR = C:\Nascence` but never actually reads it; every outcome is
  `np.random`.
- `test_bb`, `test_bc` — part of the same fabricated-outcome cluster (batch-2 catalog); their ROI/
  lead-time/AUC numbers in this table's rows are decoration, not measurement.

**Not reconciled this pass — read `udms_lens_atlas.md` before citing:** every other row (`test_a`,
`test_b`, `test_c`, `test_e_and_f`, `test_h`, `test_j`, `test_k`, `adversarial_falsification_suite`,
`test_o`, `test_r` through `test_v`, `test_z` through `test_ax`, `test_az`, `test_ba`). Treat the
whole unflagged remainder as unconfirmed rather than assuming any one row is safe because it wasn't
singled out above.
