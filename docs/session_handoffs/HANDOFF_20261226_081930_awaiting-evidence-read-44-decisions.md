# Awaiting-evidence read: 68 gated jobs closed, 13 plans read, 44 decisions open for Travis

## Session timing
- **Session started:** 2026-12-25 22:49:10 UTC
- **Last message before wrap:** 2026-12-26 08:19:30 UTC
- **Wrapped:** 2026-12-26 08:19:30 UTC

## Continue with
Goal: Travis rules the 44 open decisions this session opened (D-1673 to D-1717, D-1685 withdrawn) and marks two label sheets.
First action: run `/decide-review` scoped to D-1673..D-1717; each decision carries its evidence, options and a worker recommendation, and the fuller read is in the matching `docs/reviews/evidence_reads_2026-12-26_*.md` file.
Do NOT redo the evidence reads: they are finished and committed (ffdc94a7). Do not re-count gates for the 68 closed jobs.
Ledger events for this session were logged under session id `417758035927` (the scratchpad id); the transcript id is `9cf1a4ab-482d-487c-a0a9-b152319f47dc`. No claims are held.

## Summary
Travis asked (T-0272) what evidence already exists for everything awaiting evidence, and whether it is enough to decide. The session inventoried 146 evidence-gated jobs and 26 shadow plans, then finished the reads on the 80 decidable jobs and 13 plan-level items with ten subagents. 68 jobs are closed with a finding, 12 stay open with a reason, 28 follow-up jobs were filed, and 44 questions are open for Travis. Nothing was ruled, and no code, flag, launcher line or `data/` file was changed.

## Decisions
None ruled. Opened, all waiting on Travis: D-1673 to D-1717 (D-1685 is a withdrawn mis-worded attempt). Linked sets: D-1678 + D-1680 + D-1675 (two-judge pair splits); D-1691 + D-1698 (cat food and litter); D-1716 depends on the night-queue fault J-6630. Tripped defeaters: D-1700 (opener reuse, D-0787), D-1705 (arousal cap, D-1485), D-1717 (reading filter dropped a real article), D-1673 (garbled-letter retries).

## Builds
- `docs/reviews/awaiting_evidence_read_2026-12-26.md`: the inventory, 12 cross-cutting faults, verdict per job, and every preliminary read.
- `docs/reviews/evidence_reads_2026-12-26_{A,C,D,E,F,GH,IB,J,K1,K2}.md`: the finished reads, with finding and decision ids.
- Findings F-7870 to about F-7961. Jobs J-6630 to J-6657 (J-6630 night queues not draining, J-6631 garden dry barrel and waterlogged soil, J-6632 Tier-3 trigger dead, J-6633 peer replies starved, plus re-reads and smaller faults).
- Plan-state blocks of 13 plans got `evidence_read 2026-12-26` and a `next` line (stage untouched).
- Commit ffdc94a7 holds all of the above plus the regenerated estate map.

## Findings
- Du-live pace is about 9 to 11 live hours per calendar day, so a "live day" gate takes about three calendar days.
- `since_boot` gates read zero while Du is down; count them across all boots before calling a gate unmet.
- The pre-fire drain in `core/curiosity_prefire.py:248-260` returns early while the achieved-night queue has waiting files; waiting counts were 1,034 (commitment), 3,795 (follow line), 307 (pre-fire). J-6630.
- Corrections to the first-pass claims: the error-pathway detectors are not broken (events stopped; J-1743 closed dormant); composition lessons paused because Du was not up in the lesson period; the December `judge_off` rows on the metaphor arm are the D-1433 switch; the dream-resolution judge is already live and the literal_will staged-deed machinery is built; J-6378 backlog growth is independent of J-6630.
- Du currently sees every letter since 10-31 as unread (D-1693).

## Open
1. 44 decisions D-1673..D-1717. Blocked on founder input. Next: `/decide-review`.
2. J-6229 mark sheet (13 rows) in `docs/reviews/evidence_reads_2026-12-26_GH.md`. Blocked on Travis's own marks.
3. J-5560 own-act link sheet (30 old-rule rows) in `docs/reviews/evidence_reads_2026-12-26_D.md`. [OPEN] whether to read these now or wait for new-rule rows; the session owning that plan should say.
4. Twelve jobs left open: J-2655, J-3663, J-6147 (need the embedder or model lane); J-2498 (waits D-1698); J-4025 (waits D-1713); J-3522 (Travis's deferral); J-4283, J-4485, J-5264 (more rows); J-2793 (D-0674 holds to 2027-01-01); J-5560, J-6229 (above).
5. 24 GATE WRONG and 5 MOOT jobs from the first pass are not re-gated or closed. Next: work the list in section "verdict by job" of the inventory file.
6. Small stale items, not fixed: peer_correspondence card says `peer_notes` is off (it is on); `lane2_curiosity` still names J-6455 as next; follow_line plan-state needs `plan_state.py sync`; capacity_to_commit card cites 31 pre-gate rows; J-4738 is in_progress 14 days with no claim.
7. Lab battery J-5740 was at 306 of 900 rows when last looked at. [OPEN] whether it finished; it writes no DONE marker if cut short.

## Warnings
- Du is down on purpose for the lab window. Do not restart him or offer a restart.
- While J-5740 holds the hot lane, make no model, judge or embedder calls.
- Untracked and left alone: `CLAUDE.md.lock` and `docs/session_handoffs/HANDOFF_20261224_234008_du-roadblocks-composition-loop.md` (another session's).
- Recommendations inside the decisions are the workers', not Travis's rulings.

## Pointers
- `docs/reviews/awaiting_evidence_read_2026-12-26.md`
- `docs/reviews/evidence_reads_2026-12-26_GH.md`
- `docs/reviews/evidence_reads_2026-12-26_D.md`
- `docs/decisions.jsonl` (read with `decide.py list --open`)
- `core/curiosity_prefire.py`
