---
name: project-nascence-tiny-bonsai-tricks-benchmark
description: ⚪ Staged plan (2026-11-21) to test whether a tiny Bonsai-4B on CPU can do interesting tasks via control vectors and other inference-time tricks; Phases 0, 1, 1b done in the lab, 2-4 not started
metadata:
  type: project
---

Plan `docs/staged/tiny_bonsai_tricks_benchmark.md` (idea I-0192, thought T-0176, Gemini six-framework paste checked offline in `scripts/_lab_gemini_geometry*.py`). Founder ask: benchmark a tiny Bonsai with the tricks. Bonsai-4B Q1_0 on CPU, spare port 11455, never Du's ports.

Results so far (reports `docs/reviews/bonsai4b_cvec_phase0_2026-11-21.md`, `bonsai4b_phase1_*`, `bonsai4b_phase1b_*`): control vector mechanism works (calm axis rho +0.90, usable scale about +-0.3 to +-0.6; +-1 collapses). Versus prompt-worded mood: calm is parity in tone with half the overt mood words; agitated is a clear win on naturalness and echo (0% vs 30%) at about half the tone strength. Caveats: one judge model, one tiny model, one mood-worded axis.

Dropped offline: persistent homology as rumination gauge, DMD/Koopman, hyperbolic space. Kept: Ollivier-Ricci bridgeness gauge, expected-information-gain prior for lane2 (AUC 0.862).

Open: Phase 2 (gold-set Du prompts), optional second judge. Control vectors are a new route for affect to reach a model: check with the founder against D-0434 before any live use. Sibling: `du_prompt_model_benchmark.md`, [prompt seat routing](project_nascence_prompt_seat_routing.md).
