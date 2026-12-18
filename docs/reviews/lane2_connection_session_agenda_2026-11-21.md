# Lane 2 connection session: agenda (J-4645)

Status: agenda only, 2026-11-21. Prepared by job J-4645. No code, flag, data or server was touched; Du is down. Plan: `docs/plans/emissary_lane2.md`.

Purpose: the founder wants Lane 2 connected to the rest of Du in small ways, in one dedicated window. This lists what to bring, what is already settled, and what is genuinely open, so the window starts with evidence and not a re-read.

## Settled rulings the session must respect

- D-0970 (travis, 11-20): ALLOW, shadow first. Lane 2's own unresolved "why" may surface as a salience lean, logged in shadow first. World-never-leads means no object answers from the simulated world. Answers from Du himself, his LLMs or memories are fine. Defeater: revisit after the first 20 World Ledger ask rows are read, or if any trace of the lean reaches a prompt as a hint. The previous ledger status "still open" in the job briefing is stale: it is ruled.
- D-0971 (travis, 11-20): B, World Ledger ask stays shadow-only. Read J-4629's consequences analysis and the first 20 `data/world_ledger_ask_shadow.jsonl` rows before any live consumer. Defeater: shadow rows show the earned per-property label surfacing facts Du has not earned. The shadow file now has 4,909 rows (checked 11-21), so the "first 20 rows" read is possible now.

## Agenda items (in suggested order)

### 1. Why the Witness cup is empty (F-5441, J-4626)
- Verified: 27 of 17,453 witness-cup read rows in `data/coupling_rides.jsonl` carry a value, 0 per day 11-14 to 11-21. `data/lane2_would_ride.jsonl` last written 11-14 13:14 (re-checked, unchanged).
- Cause is not established. J-4626 (open, isolation required, read-only) is the job that settles it: no breaks, gate too strict, placement bug, or Du down.
- Leads already in the ledgers, to feed J-4626 and not to be taken as the answer: F-5346 (the broke share of prior verdicts fell from 69.7 to 4.0 percent after the 09-27 three-way verdict change, so breaks are supplied far less by design), F-5344 (about 3 judged breaks since the 11-09 window), F-2722 (shared break-habituation state is 99 percent driven by Curiosity wonders, only a few gate rows), F-5353 (hub :11444 about 3x slower since the 11-12 restart).
- Decision for the session: run J-4626 first; the rest of the agenda depends on whether the cup can ever fill.

### 2. Lane 2 outputs nothing consumes (F-5439, F-5441)
- Knowledge regularities: `_consolidate_knowledge` (core/lane2.py:2868, F-2016) derives per-(topic, place, daylight) regularities into Lane 2's own store. Within core/ and nodes/ the only callers are inside core/lane2.py itself (grep 11-21). No reader outside Lane 2 was found.
- Wonder output: the wonder/would-ask rows feed break habituation state (F-2722) but F-5439 and F-5441 record no live reader that delivers them to Du. Confirm in the session which wonder path, if any, reaches a prompt.
- Related: `lane2.note_question` is not called (F-5439, lane2.py:286 at the time; re-verify line before acting), while `core/frontier.py:385` `note_question` exists and is the likely small connection point for a Lane 2 "why" that resists working-out.
- Questions for the founder: which one small, dosed consumer first (idle-seed part per the frozen-function rule, a `nodes/idle_thought/seed_part_<topic>` helper, not a block in `_think`)? Shadow first per D-0970.

### 3. The salience lean (D-0970 implementation)
- Scope the shadow-only courier: what record is written, where, and the exact test for "no trace reaches a prompt as a hint". Needs a Dosed Coupling dose and rate (D-0149) and a Phase-gate in `docs/plans/emissary_lane2.md`.
- Prerequisite: item 1 (a courier that rides the same cup would starve the same way).

### 4. World Ledger ask consumer (D-0971, J-4629)
- J-4629 is in progress in another session (started 11-21 00:59). Do not duplicate it. Bring its consequences analysis into the session.
- Then read the first 20 rows of `data/world_ledger_ask_shadow.jsonl` with Travis against the epistemic boundary (earned per-property only, no hidden truth, no unperformed actions). That read is the D-0970 and D-0971 shared defeater trigger.

### 5. Close-out
- Record a finding for each answered question, spawn a job for each build, and use `decide open` for anything only the founder can rule.

## Open jobs adjacent to this session
J-4626 (cup cause), J-4629 (World Ledger consequences), J-4567 (Witness post-boot read, gated on live hours), J-4562 (founder: Ramses hub half speed, needs input), J-3777 (wonder repeat semantic field, needs input).

## Not done here
This agenda does not decide the cause of the empty cup and does not recommend a live flag. Nothing was run against live state.
