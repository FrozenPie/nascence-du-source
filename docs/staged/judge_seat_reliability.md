# Judge Seat Reliability — rulings that rest on an unreliable judge seat are blocked, not footnoted (staged 2026-11-20)

**Status:** 🟡 STAGED, not built. Drafted from the evidence review of 2026-11-20
(`docs/reviews/evidence_review_2026-11-20/_CANDIDATES.md`, section B2, P2). Founder ruled two principles on 2026-11-20:
D-0899 (a ruling resting on a judge seat more than 25 percent unavailable is BLOCKED until the seat recovers) and
D-0901 (a tiebreak judge may not override a one-directional v1/v2 split until it passes a labelled reference set).
Nothing built; no code, flag or prompt changed by this draft. Sibling of [decoupled_judge_pattern](../plans/decoupled_judge_pattern.md).
**Origin:** I-0168, I-0169, I-0170, I-0171, D-0815, D-0889, D-0897. Confidence: the hub1 rate is verified; the shared
mechanism is inferred.

```plan-state
stage: designed
phase: Phase 0 closed as moot per the plan defeater (F-7748: 8 traffic days in a row under 10 pct on :11440, 12-10 to 12-21); Phase 1 settled by D-1453 (one voter) with the D-1530 no-verdict guard in code; Phase 2 re-run register not built
verified: 2026-12-25
evidence_read: 2026-12-25
next: Nothing scheduled. Watch :11440: 12-23 read 11.0 pct (34 of 310), then 3.9 and 4.9. Reopen Phase 1 if a second judge seat is restored (D-1453, D-1530 defeaters): score a tiebreak seat on a labelled reference first. Phase 2 re-run register still unbuilt.
```


## Current State — verified 2026-12-25

- **2026-12-25** (F-7748) [SUPERSEDES the earlier note 'F-7137' - where they disagree, this bullet wins]: J-6522: Phase 0 closed as moot per the defeater. :11440 unavailable share was under 10 pct on 8 traffic days in a row (12-10 2.3, 12-11 1.3, 12-12 1.4, 12-13 0.0, 12-18 3.0, 12-19 2.1, 12-20 0.8, 12-21 0.9); the 7-day mark was reached on 12-20. Phase 1 is settled by D-1453 (both seats one model, the panel asks once, one voter); D-1530 guard is in core/judge_panel.py. After the run: 12-23 11.0 pct (34 of 310), 12-24 3.9, 12-25 4.9, nearly all timeouts. Detail: docs/reviews/met_gates_read_2026-12-25.md.
- **2026-12-15** (F-7282): J-6216 (F-7282): D-1530 built on branch jobrun/J-6216 (e6e64361, awaiting the run's merge step). A split with no referenced tiebreak seat returns no verdict; TIEBREAK_REFERENCE_PASSED in core/judge_panel.py is empty; on by default, takes effect at Du's next start after merge. Before a second seat is restored: score a tiebreak seat per key on a labelled reference, else every split stays unjudged.

- **2026-12-13** (F-7177): J-4705: lab-only falcon3 hub built on :11447 (scripts/lab_hub.py, branch jobrun/J-4705, F-7177): start on demand, lab_hub.use_for_judges() in the lab process; not in the supervisor (D-1543 asks).
- **2026-12-13** (F-7137): J-5286 re-check 12-13: 10 pct defeater not met (12-08 14.3, 12-09 90.3 from the hub outage; only 3 clean days since). Re-read after 4 more days of traffic.

- **2026-12-01** (F-6259): J-5253: peers.py idle-unload retry wait gated off for resident :11439 (commit f5664d73, restart-gated); log confirms no unload since 11-27.
- **2026-11-30** (F-6169): Phase 0 read done (J-5252, F-6169). Since the 11-25 reroute both judges v1 and v2 run on :11440 (not :11439); :11440 unavailable 2.0 pct since 11-26 (all timeouts), :11438 retired. Timeout-budget half of Phase 0 is moot for the serving seat; latency-vs-prompt-length cannot be computed (log has no prompt length field). Defeater not yet formally met: only 5 days since 11-26 and 11-28 was 11.7 pct. Phase 1 stays open: v1 and v2 share one hub, so independence is the live issue.

Problem: one seat (11438) is unavailable 26.3 percent of the time, and five rulings (D-0815, D-0530, D-0437, D-0424,
D-0565) rest on seats like it.

Plan, in order:
1. **Phase 0:** per-key latency versus prompt length from the panel log; one decision (timeout budget or move the seat).
2. **Phase 1:** tiebreak independence rule and a labelled reference check before a tiebreak may override a one-way split.
3. **Phase 2:** re-run register for the five judge-dependent rulings once the seat is under 10 percent unavailable
   (job J-4506 first lists which rulings actually rest on a seat above 25 percent).

Defeater: if hub1 is repaired by restart or hardware alone and unavailability stays under 10 percent for 7 days, close
Phases 0 and 1 as moot.
