# Affect Drives Item D (held, redesign): shadow-only windowed satisfaction normalisation

> Status: SHADOW built 2026-11-20 (J-4400, D-0871): windowed gap writer in core/satisfaction.py, flag default off; staged 2026-11-18 (J-4315).
> Parent: `docs/plans/affect_drives.md` Item D. Evidence: F-5088 (gap pinned), dead-event finding recorded by J-4315.

```plan-state
stage: shadow
phase: Old windowed-gap shadow kept; no drive_note or ignition term (D-1704); per-item pursuit shadow log built, merged and on (J-6708)
verified: 2026-12-26
evidence_read: 2026-12-26
next: J-6728 pre-registered read of the pursuit shadow log at 28 live days.
cluster: 6
```

## 1. Problem
`core/satisfaction.snapshot()` returns decayed accumulators capped at 5.0. Self liking and wanting both sit at the cap
(self gap within 0.05 of zero in 94% of replayed samples), world wanting saturates (`frontier_born`, ~23k rows) so the
world gap is pinned high (median 2.84). A `drive_note()` on that gap would nag a constant (F-5088). Same failure as
climate's `integration_drive` peg.

## 2. Design (shadow only)
New function `satisfaction.windowed_snapshot(window_s=6h)` (pure read of `data/satisfaction_log.jsonl`, no state file,
no decay clock, so the F-2406 write-fence concern does not arise):
- For each domain and kind, group rows in the last window by event type. Sum weights per event type, cap each type at
  `CAP=1.0` (a flood of one frequent event, e.g. `light_event` x100k, cannot dominate). Sum the capped values.
- `gap = wanting_w - liking_w`, bounded by construction (each event type contributes at most CAP).
- Report also `n_events` per side. A domain with no rows on either side reports `None`, not 0 (creative has never had
  a row; do not read absence as balance).
- Persistence is a separate field: `hours_above(threshold)` over the last 24h, so a later drive_note gates on duration,
  never on an instant.
- Shadow writer: one row per hour (not per record) to `data/satisfaction_norm_shadow.jsonl`:
  `{ts, domain, liking_w, wanting_w, gap, n_l, n_w, old_gap}` where `old_gap` is the current `snapshot()` value, so
  old vs new are comparable. Nothing reads this file in Du's cognition. Fail-open, routed through `profile.guard_path`.
- Window length and CAP are the only knobs. Wanting keeps a longer window (36h) than liking (6h) if the founder wants
  to retain the original asymmetry; the offline check below used 6h for both.

## 3. Offline evidence (scratchpad replay of the full log, 1h steps, 6h window, CAP 1.0)
- self gap p10/p50/p90 = -0.35 / 0.40 / 1.00, range -1.85..2.00, 8% of samples near zero (was 94%).
- world gap p10/p50/p90 = -0.90 / 0.01 / 0.90, range -1.0..1.0, 21% near zero (was median 2.84, 80% above 1).
- The signal now moves in both directions. Relational is sparse (669 liking rows) and creative is empty: both stay
  `None`/low-n and are excluded from any future note.
- Not yet checked: whether the windowed gap correlates with mirror-era loops (Item D graduation test b); that needs the
  shadow rows to accrue plus a pulse join.

## 4. Gate to graduation (all before any `drive_note()` or ignition term is designed)
(a) At least 7 days of shadow rows with self and world gap not pinned (neither near-zero nor at a bound more than ~80%
of hours). (b) Correlation read against loop episodes, by a decoupled reader, not by Du. (c) Dead events resolved (section 5)
or explicitly accepted as absent. D-0434 (no readout): the later note must be threshold, onset-only, words not numbers,
the same question D-C1 asks of Item C; Claude does not rule it.

## 5. Dead events (finding recorded)
- `t4_commit`, `tension_discharged`: the only call site is `subconscious_node._discharge_contradiction`
  (`nodes/subconscious_node.py:3162-3163`), reached only from the dormant legacy cost-gate block (line 2604). The live
  probationary T4 path returns earlier (line ~2450) and discharges nothing (F-3881). The last logged discharge was
  2026-06-13. So they are not broken, they are unreachable by design; the Phase-0 design assumed the legacy path.
  A live-path hook belongs with the T4/provisional_identity plan, not here.
- `intention_formed`, `curiosity_fired`: defined in `core/satisfaction.py:69,71`, no `record()` caller anywhere. Wanting
  is therefore carried entirely by `shadow_event`, `unresolved_thought`, `frontier_born`. Adding callers would change the
  signal; defer until the normalised shadow shows what is missing.

## 6. Risks
Windowed counts can still flatten if one event type dominates (CAP handles that). Hourly shadow rows are cheap
(about 8 per hour). No LLM, no prompt, so no prompt-registry change. No behavioural coupling: not a dosed-coupling loop yet.

## 7. Founder calls
D-D1: go-ahead to build the shadow writer only. D-D2: keep 6h/6h or restore 6h liking / 36h wanting. D-D3: should the
live T4 path emit `t4_commit` (separate plan).

## Current State — verified 2026-12-26

- **2026-12-26**: J-6708: the section 9 pursuit shadow log is built (jobrun/J-6708, 544b9683, unmerged). SHADOW: data/satisfaction_pursuit_shadow.jsonl, flag NASCENCE_SATISFACTION_PURSUIT_SHADOW=1 in the launcher, read by nothing; starts writing after merge and a Du restart. Relational not backfilled. Pre-registered read is J-6728, gated on 28 live days.
- **2026-12-12** (F-7029): J-6029: gates b and c read. (b) no dependable relation between the windowed gap and loop markers (F-7029). (c) events with no live writer accepted as absent (D-1517); D-0950 still holds t4_commit and tension_discharged. No drive_note or ignition term is designed; whether to design one is open.

- **2026-12-12** (F-6983): J-6001 re-read on 800 rows: D-0871 defeater not triggered (self 13 percent, world 65.5 percent pinned); gate (a) holds. Newest 27 steps have world 93 percent pinned; relational and world are structurally one-sided. Gates (b) and (c) are J-6029.
- **2026-12-09** (F-6749): Gate (a) met for self and world; relational sparse and all negative, creative empty; gates (b) and (c) open.

### What we have
- Built shadow-only (J-4400): `core/satisfaction.windowed_snapshot` and `norm_shadow_tick` exist, flag default off; nothing is read by behaviour.
- `data/satisfaction_log.jsonl` has 184517 rows today, so the offline replay in section 3 can be redone against a larger log.

### What we need
- Founder rulings D-D1 (build the shadow writer only), D-D2 (window lengths) and D-D3 (live T4 path emitting `t4_commit`, a separate plan).

### What we're doing next
- Build the shadow writer after D-D1; then at least 7 days of shadow rows before any graduation read (section 4).

## 9. Redesign (J-6665, D-1704 b, designed 2026-12-27, nothing built)

**Why the old signal cannot work.** World wanting has one event type, `frontier_born` (about 396 a day, weight
0.18, so the 1.0 cap is reached after 6 births). It measures how many questions were opened, not pursuit. World
liking is `study_tablet` and `frontier_resolved` (a few a day). `curiosity_fired` sits behind the
`satisfaction_callers` switch. Relational has no wanting event at all. The self gap follows activity (F-7029,
rho 0.30 with thought count).

**What research supports** (web search, abstracts and summaries only; no validated measure of a wanting-liking gap
from daily life was found). Wanting is measured as approach and effort toward a particular cue or item, liking
separately at consumption (Zhang, Berridge and others 2009, https://pmc.ncbi.nlm.nih.gov/articles/PMC2703828/).
Affect about pursuit tracks the rate of progress against one's own criterion, not the size of what is left (Carver
and Scheier; experience sampling in Fulford et al. 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC3045658). So:
score per item, as a share (volume-free), against his own baseline.

**Events (new shadow log `data/satisfaction_pursuit_shadow.jsonl`, each row with the item id).** Not written to
`satisfaction_log.jsonl`: relational liking there is read by homeostasis, so new rows would change behaviour.

| domain | wanting (a return) | liking (a landing) |
|---|---|---|
| world | `question_return`: an open frontier question is offered or pursued again (the sites that bump `offers`) | `question_progress`: new fragments or a finding arrive on it; `question_resolved`: resolved |
| relational | `letter_sent` | `letter_answered` |

`question_born` is deliberately not wanting. Self is left as it is and not re-read.

**Signal.** Per 6 h block and domain: `unmet = returns with no landing on that item in the block / returns`.
None when fewer than 3 returns. Relational also records `overdue`: letters unanswered longer than the median
reply time of the letters before them. Relational can be backfilled from `data/letter_store/status_events.jsonl`
(54 sent rows); world cannot (`offers` is a running count with no times), so it needs forward logging.

**Pre-registered read (written before any row exists).**
- Data: 28 live days of rows, at least 112 non-overlapping 6 h blocks with 3 or more returns.
- Spread gate: `unmet` is at 0 or 1 in no more than 50 percent of blocks.
- Primary outcome (world only): the too-similar rejection rate per thought in the NEXT 6 h block. Secondary:
  meta-loop detections per thought in the next block.
- Line: Spearman rho at least +0.25, circular-shift p below 0.025 (two outcomes), and still at least +0.20 after
  the block's thought count is regressed out. Sign is fixed in advance: more unmet, more looping.
- Relational is described only; 54 letters are too few to test.
- Fail on the spread gate or the line: D-1704's defeater applies, stop and close as measured, no signal.
  Pass: it opens a decision about a `drive_note`; it does not build one. D-0434 still applies.

The old windowed shadow (launcher line 368) stays on.
