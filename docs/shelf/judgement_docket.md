# The Docket — one silent queue for every judgement call (staged 2026-11-18, J-4349)

> **Status: STAGED, design only. Phase 0 census script built (scripts/docket_phase0_census.py, J-4404); D-0859 approved the sealed-ruling experiment.** Plan A of two (I-0153 / I-0154 split by founder ruling 2026-11-14).
> Sibling: [[judgement_visitor]]. Not merged with Lane 2 ([[lane2_the_witness]]); see "Lane 2 boundary".

```plan-state
stage: deferred
phase: Phase 0 complete (J-5249, J-5316, F-6261); threshold adopted (D-1176)
verified: 2026-12-15
gate: D-1552 ruled
next: D-1552 (lean: close the experiment; no visitor-talk arm to be built for it).
open_decisions: D-1552
cluster: judges
```

## What it is
Silent and invisible to Du. Every judgement call the code makes is written to ONE queue with its inputs (a docket
row), instead of each being a synchronous LLM call. Rulings happen later, in batches, by a cascade: a small model
first; a large CPU model (slow is fine) for rows the small one cannot settle. Du never sees a docket row or a
verdict (D-0434: no readout; a verdict he can see is a verdict he can write for). Aim: fewer calls on the 1080 Ti hot lane.

## Measurement (read-only; registry `calls_7d` only, no LLM calls, no log scans yet)
- `docs/prompt_registry.jsonl`: 132 rows, calls_7d recorded on 60, sum 13,010. The registry has NO per-row count for
  the judge panel / `judges_lanes` hubs; the 2026-10-31 inventory puts the panel at about 2,400 raw calls a day on
  the CPU hubs, invisible to the latency log. A count source for those is Phase 0 work.
- The four per-thought satellites (current registry): P-0035 deliberation pass 3 = 1,991 (LIVE, replaces the idle
  thought); P-0036 self-implication scan = 1,366 (WRITE-ONLY); P-0038 commitment scan = 1,134 (LIVE side effects);
  P-0039 condensed twin = 737 (SHADOW). Sum 5,228 = 40.2% of 13,010. The 2026-10-31 figure was 49.6% of 12,457;
  the difference comes from the registry summing only rows with counts and P-0034 (421) now being RETIRED. Both
  are approximate; not a verified trend.
- Classification by "must answer before his next thought":
  - MUST answer first: P-0035 (its output is the thought). Cannot enter the docket.
  - COULD wait: P-0036 (write-only; nothing reads it), P-0039 (shadow log), P-0040 stability loop (144), P-0045
    re-entry phase 2 (105). Docket candidates, about 2,350 calls a week, no behaviour change.
  - MIXED, needs a read of the code: P-0038 commitment scan. Shadow by charter but with live side effects (a stand
    taken or dissolved); whether the next thought reads the stand before the scan finishes is unmeasured.
- Honest limit: those deferrable rows are already shadow-only, so docketing saves hot-lane compute, not judgement
  quality, and only if the batch runs on a different lane (CPU hubs) than the hot one.

## Design sketch
1. Docket row: id, call site (registry P-id), inputs verbatim, timestamp, urgency class (blocking / deferrable).
2. Blocking calls stay synchronous. Only deferrable classes enter the docket.
3. Cascade: small model pass; rows below a confidence floor, or flagged hard, go to the large CPU model.
4. Result written to the existing consumer's store with a ruled_at stamp so a reader sees staleness.
5. The sealed-ruling experiment (below) checks that batching does not change rulings.

## Sealed-ruling experiment (write-up)
Question: does talking to a visitor change what a judge would have ruled, or only how it is justified?
1. Blind ruling: a judge rules on a labelled sample of docket rows with no conversation. Seal it (hash + timestamp).
2. Talk: the visitor ([[judgement_visitor]]) discusses the same items with Du.
3. Third blind judge: a different model family, given the row only, rules again with no sight of either earlier result.
4. Compare sealed vs third judge (baseline drift between blind judges) vs the post-talk ruling. If the post-talk
   ruling moves away from both blind judges by more than they differ from each other, the conversation is leaking in.
Needs: labelled sample (suggest 60 rows, stratified by call site), a pre-registered threshold, no LLM calls until the
founder rules. Du's explanation must never reach the third judge.

## Lane 2 boundary
Lane 2 (the Witness) perceives current reality, shadow-only, LANE2_LIVE False. The docket is a call queue. Shared
idea only: a slow CPU model. No shared store, no shared constitution. Merge is a founder question, default no.

## Phase 0 (no LLM calls)
Count judge-panel calls from logs per call site; read the consumers of P-0038 to see if the next thought reads its
output; produce a table. Exit: a list of rows safe to defer.

## Open founder questions
Opened as decide entries (not ruled); ids are in the J-4349 job note.

## Phase 0 result (2026-11-18, J-4404, F-5115)
D-0859 ruled (approve experiment; count from logs; separate from Lane 2). `scripts/docket_phase0_census.py` counts `data/judge_panel_log.jsonl` rulings: about 11,300/week over the last four weeks (11,870 in the week of 11-12). Defeater (under 1,000 deferrable/week) not triggered even counting only shadow-only families (lane2 + follow_line, about 2,800/week). `evidence|bears` (about 6,900/week) is unclassified blocking vs deferrable; P-0038 consumer read still open.

## Current State — verified 2026-12-15
- **2026-12-15** (F-7248) [SUPERSEDES the earlier note 'F-7075' - where they disagree, this bullet wins]: J-5580 done (Claude): 60/60 rows ruled blind and sealed (S falcon panel, T gemma-4-26B; docs/lab/J-5580_data). D-1523 ruled by Claude: 8 rows replaced. Blind-vs-blind drift 19/60 = 0.317, over D-1176's 0.30 line, so the pre-registration says report and stop (F-7248). D-1552 open: close, or pre-register a new run.

- **2026-12-12** (F-7075): J-5580: sealed-ruling harness built (branch jobrun/w6-lab-harness-a), 52/60 inputs rebuild; rulings wait for the lab lease and the replacement-row decision
- **2026-12-01** (F-6260): J-5316: Phase 0 call-site work finished (F-6260, F-6261). All five unclassified sites are non-blocking (pursuit sweep, self_interrogation, condensed_thought, P-0038 background; tension|resolves is inline-awaited but its verdict is not read by the thought that produced it). follow_line and goal_conflict inputs rebuild from existing shadow logs (join 99-100 percent), no replacement stratum. Phase 0 is complete except D-1176 (threshold, founder). No code, no LLM calls.

- **2026-11-30**: 2026-11-30 PA-5: no open job existed; J-5249 spawned for Phase 0 finish and 60-row sample sizing
### What we have
- Design only; Phase 0 census done (J-4404, F-5115): scripts/docket_phase0_census.py exists, counts data/judge_panel_log.jsonl rulings (about 11,300/week); D-0859 ruled (approve experiment, separate from Lane 2).
### What we need
- Read of P-0038 consumers, a count per call site, and the list of rows safe to defer; sealed-ruling labelled sample (about 60 rows) with a pre-registered threshold.
### What we're doing next
- Phase 0 table of deferrable rows; no code and no LLM calls until the founder rules the remaining docket questions.
