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
phase: Staged, not built. Since writing: 11-25 reroute of :11438 judge work to :11439 (D-1038); :11439 resident since 11-27 (J-4706 live); J-4506 done
verified: 2026-12-15
next: J-5286 re-check the 10 pct defeater once 7 consecutive days with traffic exist (F-7137: at least 4 more); Phase 1 (v1 and v2 share :11440) needs a founder look; D-1530 and D-1543 open
```


## Current State — verified 2026-12-15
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
