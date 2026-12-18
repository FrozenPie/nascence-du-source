---
name: project-nascence-recall-confidence-graded-loss
description: "Recall confidence graded loss (J-4180, D-0803): wagers at confidence >= 0.85 now lose at gap >= 0.30 instead of 0.40, closing a free edge at 0.85. BUILT 2026-11-17, restart-gated, flag core.recall_wager.GRADED_LOSS."
metadata:
  type: project
---

Plan: `docs/staged/recall_confidence_graded_loss.md` (arm 2 of measurement_to_action).

- Finding: in `data/logs/recall_wager_shadow.jsonl` (455 rows) measured is constant 0.5, and prediction_error counted a loss only at gap >= 0.40, so 278 of 278 rows at 0.85 lost nothing while 176 of 176 at 0.90-0.95 lost. Du sat on the cheapest "high" confidence.
- Fix: `WAGER_LOSS_GAP` 0.30 for wagers; optional `gap_threshold` on `prediction_error.observe` and `competence.record_drill_accuracy` (None = unchanged). Rows carry `graded_loss`. No readout to Du (D-0434).
- Risk: escape to 0.80-0.84. Real fix is REAL_OUTCOME (J-3613, founder call).
- Defeater (D-0803): fed-window variance within SUSPECT above 0.0029 over 100+ rows post-restart. Test: `scripts/_test_recall_wager_graded_loss_j4180.py`.
