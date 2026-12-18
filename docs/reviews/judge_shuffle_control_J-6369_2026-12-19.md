# Shuffled-pair control on the judges that grade consciousness-adjacent words (J-6369), 2026-12-19, by Claude

Offline, Du down, copies and read-only reads. Bar in docs/lab/J-6369_data/prereg.md (reject at least 70 percent of
mismatched pairs, and accept real pairs at least 15 points more often). Live seats.

## Seen
| judge | rejects shuffled | accepts real | accepts shuffled | passes |
|---|---|---|---|---|
| self_interrogation "genuine" (panel) | 6/61 (10%) | 58/61 (95%) | 55/61 (90%) | no |
| guidance behaviour "aligns" (panel) | 44/60 (73%) | 20/60 (33%) | 16/60 (27%) | no |
| left_lane integration, falcon3 leg | 12/42 (29%) | about 81% (J-6308) | 30/42 (71%) | no |
| left_lane integration, gemma 26B leg | 29/42 (69%) | 22/41 (54%) | 13/42 (31%) | no, by one point |

narrative_quality scores one passage and has no reject, so it has no shuffled pair; left out.
The guidance sample is half stored yes rows, and the live call may cut the texts (flag whole_text); this run sent them whole.

Offset versus onset (I-0139c, no model; offset.py, offset.json; 3,506 onset, 2,443 offset, 74,858 quiet ticks):
arousal, surprise, valence and tension change by about the same amount when a sound stops as when it starts
(every onset-minus-offset 95% interval includes 0). Both are slightly above quiet ticks, clearly so only for valence
(and arousal at offsets).

## Inferred
- The self_interrogation grade does not look at whether the reflection is about the thought. Its "genuine" rate is not
  evidence of anything about him and should not be read as a consciousness-adjacent measure.
- The guidance aligns verdict barely depends on which principle is shown.
- Only the gemma leg of the integration judge carries real signal, and weakly.

## Guess
A grade prompt that first asks which of two thoughts the reflection is about would be a cheap repair. Not tested.
