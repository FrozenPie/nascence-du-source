# Evidence Gate Hygiene — every shadow-read gate counts the right unit on the right boot (staged 2026-11-20)

**Status:** SHIPPED, Phases 0-2 done by 2026-12-01 (F-6187, F-6264, F-6270). Drafted from the evidence review of 2026-11-20
(`docs/reviews/evidence_review_2026-11-20/_CANDIDATES.md`, section B2, P1). Founder ruled the principle on 2026-11-20
(D-0902: every shadow-read gate declares its unit of count and carrying boot, and uses one live-days definition).
The code lives in the job-queue skill (job_gate.py, job_queue.py); no Du code, flag or prompt changed.
**Origin:** I-0176, I-0177, F-5176, F-5218, F-5273, F-5274. Confidence: the wrong-unit pattern is verified in 8 reads;
the cure is inferred.

```plan-state
stage: shipped
phase: Phases 0-2 done: census, unit-of-count and carrying-boot gates, one live-day definition, burst-log jobs re-gated (F-6270)
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Nothing owed.
```


## Current State — verified 2026-12-01

- **2026-12-01** (F-6270): D-0902 Phase 2 done. One live-time definition = heartbeat rows x 65 s (gaps removed), live day = 24 live hours, unit live_day in job_gate. Seven open burst-log jobs re-gated by unit. Findings: J-3864's old match token claim_control had no key=value so it could never count (the data sits nested at claim_control.available); J-3664's since_boot gate reset to 0 at the 11-30 restart and now reads 63/30 but 54 of the 63 asks are one day (11-07), so the read must report the by-day split; J-4023 counted unasked v3 rows (8) not askable asked ones (6); J-2615 raised 20 to 40 because its own defeater needs 40 own-act pairs.
- **2026-12-01**: Phase 1 built outside the repo in the job-queue skill (job_gate.py, job_queue.py): count gates take a unit (row/day/cycle/field) and an after_commit carrying-boot anchor; every gate read quotes both (F-6264). Existing gates unchanged and still read as row (undeclared). Next: Phase 2 live-days definition and a re-gate of the burst-log jobs.

- **2026-11-30** (F-6187): J-5268 Phase 0 census done (F-6187, scripts/rows_per_unit_census.py, docs/reviews/rows_per_unit_census.md): 8 burst logs beyond the six file-gated known reads, so the D-0902 defeater is not met. Phase 1 (unit-of-count and carrying-boot in job_gate) can proceed.
- **2026-11-30** (F-6153): 2026-11-30 audit PA-1: Phase 0 census job spawned (J-5268).

Problem: 8 evidence reads counted rows, not units (a burst log writes many rows per unit); there are 3 different
live-day definitions across gates; and in two closed jobs 95 percent of the rows straddled a restart-gated change.

Plan, in order:
1. **Phase 0 (read-only):** a rows-per-unit script over every shadow log (I-0176); publish the list of burst logs.
2. **Phase 1:** `job_gate` gains a declared unit-of-count and a carrying-boot (`after_commit`) check; reads quote both.
3. **Phase 2:** one live-days definition (dense hours, gaps removed) used by all gates; re-gate the open jobs once.

Defeater: if Phase 0 finds fewer than 3 further burst logs, drop to a report-header convention only (D-0902 carries the
same defeater).

Constraints: additive only; no gate is retired by this plan; reading tools stay read-only on `data/`.
