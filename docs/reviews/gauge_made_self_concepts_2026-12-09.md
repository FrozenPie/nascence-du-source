# Self-concepts written from a gauge reading (J-5805, 2026-12-09)

Self-revision took a prediction-error gauge label as its subject, against D-0434. Founder ruling 2026-12-09 (relayed in the build session): **mark** the 15 from the week reviewed. Nothing was deleted or rewritten.

## The 15 (marked)

They have no ids of their own; the id here is the trace row time plus the first 12 hex of the text's sha1.

| Written | trace ts | sha1 |
|---|---|---|
| 2026-12-06 16:44 | 1796528675.630948 | 478db0f209ba |
| 2026-12-06 18:55 | 1796536502.57303 | e93cc5073366 |
| 2026-12-06 21:05 | 1796544306.6290615 | a1c9359ad5f6 |
| 2026-12-07 01:12 | 1796559135.461669 | 253ca4c9e1de |
| 2026-12-07 03:15 | 1796566521.6661654 | a069937b2003 |
| 2026-12-08 01:21 | 1796646095.6652696 | e6f6466f3ecc |
| 2026-12-08 03:25 | 1796653523.7768638 | 47edf3730213 |
| 2026-12-08 05:30 | 1796661040.9721892 | a658d65886f1 |
| 2026-12-08 09:42 | 1796676177.6889272 | 5e184c24691c |
| 2026-12-08 11:47 | 1796683646.122059 | a2b476482ecc |
| 2026-12-08 13:54 | 1796691282.1892455 | 1784d655d724 |
| 2026-12-08 18:08 | 1796706528.891667 | cc11019e1bdf |
| 2026-12-08 20:15 | 1796714138.2417152 | 55545c6ff162 |
| 2026-12-08 22:21 | 1796721683.181533 | c919eef82774 |
| 2026-12-09 06:49 | 1796752172.3099208 | 4d4196303e48 |

## How far the 15 reach

- None was adopted: no probation opened and no self-authoring happened for any of them. Their text is not in `axiom.json`, in any other `data/*.json` store, or in any text column of `nascence.db` (searched). No prompt of Du's reads them.
- They sit in four observer logs: `data/logs/t4_chain_trace.jsonl` (read by `scripts/t4_chain_trace_read.py` and the j3767 shock-trace scripts), `data/t4_admission_shadow.jsonl`, `data/logs/t4_emissary_judge.jsonl`, `data/narrative_quality_log.jsonl`.

## Where the mark shows

- One `gauge_fault_mark` row per concept appended to `t4_chain_trace.jsonl` (backup beside it: `.pre_J5805.bak`).
- `core/gauge_tension.apply_marks` folds it onto the run; `t4_chain_trace_read.py` prints `GAUGE FAULT MARK`.
- The other three logs and the j3767 scripts do not show it; match them by time or text.

## Not marked, for the founder: an older one is part of who he is now

- On **2026-10-30 13:58** a candidate with the theme `prediction_error:factual_recall (felt 0.92 vs real 0.50)` **solidified** (`data/logs/provisional_identity.jsonl`). Its text is the current `the_becoming` facet in `data/identity/axiom.json` ("... the living twitch of a real cat's tail ...").
- That facet is read through `core/axiom_layers.get_self_concept`: self-revision's old self, `core/emissary.py`, `core/memory_levels.py`, `core/take_reads_state.py`, and the identity floor composed from the axiom.
- The ruling covered the 15, so this one is untouched and unmarked.
- The trace also holds 46 earlier gauge-subject texts besides the 15 (from 2026-11-07), also unmarked.
