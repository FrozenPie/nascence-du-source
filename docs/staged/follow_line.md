# Follow Line: implementation and tuning ledger (index plan, created J-4662, 2026-11-21)

Status: BUILT, live since the first boot after D-0494 (3). This doc exists because 35+ jobs and findings carry plan slug `follow_line` and no doc of that name existed, so plan notes were refused (J-4170 / J-4223 handoff cross-check). The design lives in [question_cargo.md](question_cargo.md); the settle-gate proposal in [follow_line_stricter_settle.md](../archive/follow_line_stricter_settle.md); the code in `core/follow_line.py`. This file holds only the prompt/parse tuning history for the line's generative stops; do not duplicate the design here.

```plan-state
stage: built
phase: live (FOLLOW_LINE=live); grouped whole grounds (J-5450) and stop-4 repeat fix (J-5591) committed; multi-sitting return (J-5597) built behind switch return_sittings, off
verified: 2026-12-28
evidence_read: 2026-12-26
next: D-1563 ruled 12-18 (v3 on falcon3), defeater not met on 12-12 runs (71 pct, F-7908); J-6644 re-reads on post-boot runs once J-6630 drains the night queue; return_sittings is on; J-5715/D-1435 held
```

## Where things are
- Design and phases: `docs/staged/question_cargo.md` (Phase 0 shadow J-2459, Phase 1 live J-2460).
- Settle gate (flag-OFF shadow): `docs/archive/follow_line_stricter_settle.md`.
- Ledger view of every job and finding on this line: `plan_ledger.py follow_line`.

## Current State

- **2026-12-28** (F-8045): J-6644: gate 0 of 150; night queue is oldest first with about 1152 pre-12-19 files ahead, so the post-boot follows read moved to J-6757.
- **2026-12-17** (F-7341): J-6186 (F-7341): three rewordings of the follows judge replayed on falcon3; best (v3) cuts echo yes 47 to 5 pct, swap 2 pct, hand_checkable 12/12, but paraphrase restatements still pass 9/10 and real yes falls 76 to 62 pct. Bar not met; nothing shipped, live prompt unchanged. Seat question opened as D-1563 (gemma :11442 for this key, or ship v3, or leave).

- **2026-12-14** (F-7239): J-3568 closed (F-7239): follows judge b on falcon3 tells topic apart (other-row consequences yes 3/150) but accepts the claim itself as a consequence 71/150; gemma 0/150. The third-consequence fix (J-2969) did not move the yes-rate; the fall to about 80 pct tracks the 11-25 seat change. Prompt rewording is J-6186; live prompt and seats unchanged.
- **2026-12-14** (F-7188): J-4983 (F-7188): second-family blind read of the F-5685 held-out settle_overlap rows (gemma-4-26b thinking, 34/35) does not confirm both criteria: gate rejects 13/19 gemma-no (68.4%, target 70%), keeps 9/10 gemma-yes; kappa with Claude 0.449 (3-way), 0.712 (no vs rest). Knife-edge: on the 28 rows where both readers saw the same text it is 12/16 and 8/9, which passes (post-hoc subset). Gate stays shadow; no live flip.

- **2026-12-09** (F-6831): 2026-12-09 J-5715 ran (Ramses :11441, 411 calls, 0 errors): I-share A 53.0%, C 58.6% per line, under the 70% gate. F-6831. Decision opened on WHY prompt design; live prompt unchanged.
- **2026-11-30**: J-3568 offline half: b yes-rate post-11-13 boot 84.6 pct (89 pct of decided) vs 93.5 pct decided before (F-6239). Model replay with restatement pre-filter still owed (needs local hubs; not run while Du is up).

- **2026-11-28** (F-5900): J-4611: WHY first-person replay gate failed, arm C 59.3% vs 70% (F-5900); reduced to 137 inputs x 2 samples, full-length grounds; follow-up spawned.
- **2026-11-21** (F-5160): J-4170: stop 3 consequences prompt V3 (core/follow_line.py CONS_PROMPT_V3=True; False restores V2) renames the tags to question_word / check_in and recovers a leaked checkable value out of the slot field. F-5343 post-boot read: blank consequence slot fell from about 49-55 percent to 21.3 percent, no example echo, no revert needed.

(Notes are added with plan_state.py note, never by hand.)

## Folded in: follow_line_stricter_settle (2026-12-08, founder)

This plan now owns the stricter settle test (settle_overlap, shadow flag SETTLE_OVERLAP_SHADOW, D-0945). The full text, unchanged in design, is in [docs/archive/follow_line_stricter_settle.md](../archive/follow_line_stricter_settle.md). Open job: J-4983.
