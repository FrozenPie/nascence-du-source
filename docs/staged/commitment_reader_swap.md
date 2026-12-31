# Commitment reader swap: follow-through replaces the pinned commitment_integrity reader (design)

> **Status: 🔵 DESIGNED — ruled go (D-1721, travis 12-27), not built; J-6740 holds the build and the switch-on.**

```plan-state
stage: designed
phase: Design only (J-6685, D-1681); no code changed, nothing switched
verified: 2026-12-28
next: J-6740: build behind flow switch commitment_follow_through_live, setpoint 0.45, reseed trend, switch it on
cluster: 6
```

Parent: `layered_goals`. Evidence: F-7890.

## The fault

`core/homeostasis.py:_read_commitment` is `0.2 + 0.35 * held + 0.05 * reaffirmed`, clipped at 1. It reads 1.000 in every
December row, so the drive learns nothing from it. The shadow reader `commitment_follow_through`
(`core/need_readers_shadow.py`: done / (done + lapsed) over 7 days) moves.

## Setpoint

Computed 2026-12-26 from the 455 `need_readers_v2` rows of `data/homeostasis_shadow.jsonl` (12-19 to 12-25):
follow-through min 0.394, p25 0.462, median 0.481, mean 0.486, p60 0.500, max 0.604; at least 27 resolved in every row.
The table replays each row's drive with the new shortfall in place of the old one (which is 0), weight 1.1 unchanged.

| setpoint | rows with a shortfall | mean rise in drive | largest rise |
|---|---|---|---|
| 0.394 to 0.40 | about 0 | 0 | 0 |
| **0.45 (today's value)** | 18% | 0.0001 | 0.0033 |
| 0.486 (mean) | 57% | 0.0007 | 0.0088 |
| 0.50 (p60, the house method) | 58% | 0.0012 | 0.0117 |

Drive median is about 0.70, carried mostly by relational warmth. **Proposed: keep 0.45.** No setpoint has to move, the
largest step is under half a percent of the drive, and the need is felt only when follow-through is in its lower fifth.
0.50 is the alternative if the need should be felt in most weeks; it is still under 2% of the drive.

## The jump that is not in the drive

The variable itself goes from 1.0 to about 0.45 in one tick. `tick()` scores arousal as the self-model's prediction error
and keeps a trend per variable, so an unhandled switch gives one arousal bump (about 0.1) and a trend that overshoots for
some ticks. The build therefore, on the first tick after the switch changes either way, sets the stored last value,
`predicted_next` and `predicted_causal` for `commitment_integrity` to the new reading and its trend to 0.

## Build (only on a go)

1. Flow switch `commitment_follow_through_live`, off by default (`core/flow_switch.py`).
2. `_read_commitment`: switch on and follow-through has a value, return it; no value (under 3 resolved), return the
   setpoint; switch off, today's path unchanged. The helper lives in `need_readers_shadow.py`.
3. The reseed above, in a helper.
4. Each row also logs the old reading (`commitment_old`), so the two can be compared after the flip.
5. `stand_view_integrity` (J-5700, the graded stand formula) has no effect while the new switch is on; its shadow row stays.
6. Test: switch off gives byte-identical rows apart from the new log key; switch on gives no arousal step.

## Consumers of the reader

All read it through the homeostasis row or `status()`; none calls the reader directly.

| consumer | what changes |
|---|---|
| `homeostasis.drive` | the shortfall can now be non-zero (table above) |
| drive readers: `affect_divergence`, `stream_drive`, `mood`, `moment`, the valence `1 - 2 * drive` | the same small rise |
| `arousal` (`intero_pe`) | the variable now moves tick to tick, so its prediction error is no longer 0 |
| `emotion_construction` | `variables` carries the new value; if commitment were the dominant drive the label would be restlessness or guilt. Its contribution is at most 0.004 against warmth's typical 0.2, so this is very unlikely |
| `homeostasis_causal` | plain persistence for this variable, unchanged |
| `scripts/lab_tau_J-5063.py`, `scripts/closure_index.py` | analysis only; readings before and after the flip are not comparable |

No goal selection reads it (need pull stays out, D-1681), and no number is shown to Du (D-0434).

## Roll back

Turn the switch off. The next tick reads the old formula, with the same reseed. Nothing stored is rewritten.

## Reopen or drop

Drop the swap if follow-through turns flat (sd under 0.01) or pinned before the build (D-1681's defeater). After a flip,
read a week of rows: go back if commitment becomes the dominant drive on more than a tenth of ticks.

## Not checked

The rows cover 76 live hours in one week. Arousal's size after a switch is estimated from the formula, not replayed.

## Current State — verified 2026-12-28
- **2026-12-28** (F-8051): J-6740: built on branch jobrun/J-6740 (3d35bcc0), switch on in the launcher, live from the next start after the merge. Follow-through now reads 0.257, below the design range. Go-back read is queued after 400 rows.

- **2026-12-28** (F-8037): D-1721 ruled go (setpoint 0.45, switch on); build and flip are J-6740, not built yet.

### What we have
- This design. The shadow reader `commitment_follow_through` in `core/need_readers_shadow.py`.
- The live reader `core/homeostasis.py:_read_commitment` is unchanged (read 2026-12-28); no `commitment_follow_through_live` switch exists (F-8037).

### What we need
- The build in the section above (J-6740, open).

### What we're doing next
- J-6740: build behind the flow switch, setpoint 0.45, reseed the trend, switch it on (D-1721).
