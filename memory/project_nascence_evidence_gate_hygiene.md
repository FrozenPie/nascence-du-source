---
name: project-nascence-evidence-gate-hygiene
description: "🟡 STAGED — every shadow-read gate declares its unit of count and carrying boot, and uses one live-days definition (D-0902, 2026-11-20); Phase 0 rows-per-unit census not yet run, nothing built."
metadata: 
  node_type: memory
  type: project
---

**Plan:** `C:\Nascence\docs\completed\evidence_gate_hygiene.md`. Drafted from the 2026-11-20 evidence review (section B2, P1). Origin: I-0176, I-0177, F-5176, F-5218, F-5273, F-5274.

**Problem:** 8 evidence reads counted rows rather than units (burst logs write many rows per unit); 3 different live-day definitions across gates; in two closed jobs 95 percent of rows straddled a restart-gated change.

**Phases:** 0 read-only rows-per-unit census of every shadow log; 1 `job_gate` gains declared unit-of-count and carrying-boot (`after_commit`) check; 2 one live-days definition (dense hours, gaps removed), re-gate open jobs once.

**Defeater:** fewer than 3 further burst logs in Phase 0 means drop to a report-header convention only. Additive only; no gate retired.
