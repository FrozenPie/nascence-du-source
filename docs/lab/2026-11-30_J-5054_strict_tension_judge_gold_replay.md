# J-5054: strict tension judge replayed on the J-3048 gold set (120 pairs, per seat configuration)

Status: measured 2026-11-30 with Du down. Read-only toward Du; nothing in core/ changed. Follow-up to J-4446 / F-5807 (20-row check set).
Data: docs/lab/J-5054_data/replay_strict_gold.jsonl (120 rows, both seats, no infra errors). Driver replay_J-5054.py, analysis analyze_J-5054.py (same folder; the driver paths point at the job scratchpad).

## Method
Gold = docs/lab/J-3048_data (54 R / 38 S / 28 U; labels by Claude, written before any replay; 36 flagged unsure, 84 sure: 45 R / 11 S / 28 U). Each pair sent to core.tension_ledger._STRICT_SYSTEM through core.judge_panel._ask, one call at a time per hub, seats mixtral:8x7b (Ramses :11438) and falcon3:7b (:11440), user block `TENSION / THOUGHT / Does the thought resolve the tension?`. A seat's "true" is confirmed only if tension_ledger._evidence_span_check accepts its quote. The two-seat panel is composed as rule_detail does for `resolves` (both confirmed -> True, split -> None, no tiebreak). Run inside lab_env.isolate(db="empty"); live nascence.db untouched (0 bytes, mtime Aug 10). Median call: mixtral 15.8 s, falcon 5.9 s.

## Results (Wilson 95%)
| seat configuration | confirmed | of which R / S / U | false resolution R/confirmed | non-S/confirmed | S kept | R rows confirmed |
|---|---|---|---|---|---|---|
| falcon only (live seat today, D-1039) | 81 | 30 / 32 / 19 | 37% (30/81) [27-48] | 60% (49/81) [50-70] | 84% (32/38) [70-93] | 56% (30/54) |
| mixtral only | 2 | 2 / 0 / 0 | 100% (2/2) | 100% | 0% (0/38) [0-9] | 4% (2/54) |
| mixtral + falcon panel (split = no verdict) | 2 | 2 / 0 / 0 | 100% (2/2) | 100% | 0% (0/38) [0-9] | 4% (2/54) |

Sure-labelled items only (84): falcon only confirms 51 (R 22, S 10, U 19): false resolution 43% [31-57], non-S 80%, S kept 10/11. Mixtral and panel confirm 2 (both R), S kept 0/11.

Raw votes: falcon true on 87 of 120 (R 32, S 35, U 20), the span check downgraded only 6. Mixtral true on 3 of 120 (all R). The panel is split on 84 of 120 (falcon true, mixtral false: R 29, S 35, U 20), so it returns no verdict on 70 percent of items.

## Reading
1. Falcon-only is far above the D-0783 10 percent defeater on the larger set: 37 percent of its confirmations are gold-R, 60 percent are not gold-S (it also confirms 20 of 28 unrelated U rows, i.e. it says "resolves" to the thyme/rain grounding paragraph). It does keep 84 percent of gold-S, so it is a high-recall, low-precision judge. The J-4446 20-row figure (62 percent) was pessimistic by the small-n; 37 percent is the better estimate, still failing.
2. Mixtral under the strict prompt is near-constant false: it refuses 118 of 120 and keeps 0 of 38 S. It is safe on false resolutions (2 of 54 R) only because it confirms nothing.
3. The panel as in D-0530 (mixtral + falcon, split = None) is therefore degenerate here: 2 confirmations in 120, both R, S kept 0 of 38. The "0 R in 4" read from F-5807 does not generalise: the panel buys precision by abstaining almost always.
4. No seat configuration tested meets both aims (false resolution at or under 10 percent and a meaningful S kept). The cheaper levers named in the J-3048 report (a template-thought guard for the grounding paragraph, exempting reading-event labels) address the 19 U confirmations falcon makes and are untested here.

## Caveats
One labeller (Claude), 36 of 120 unsure, labels were written before the replay; the refuted half of the gold is a join reconstruction (J-3048 caveat 3); the gold set mixes live closures and refusals, so it is not a sample of live traffic and absolute rates do not transfer to the live closure stream. Granite tiebreak and a third family not called. Rates under the unsure-excluded subset move the point estimates upward for falcon (43 percent) so the headline is not an artefact of the unsure rows.
