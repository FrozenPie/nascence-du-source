# Deed-link spot check, second blind read (J-4450, 2026-12-25)

Labeller: Claude (a second read, recorded as by claude, not by the founder). The founder said on 2026-12-25 that Claude
takes the label sheets and blind reads. Sheet: `docs/reviews/deed_link_spotcheck_sheet_2026-12-11.md` (8 of the 40 cases,
seed 4514, whole texts, no judge verdict or earlier label on it). The eight labels were written to a file before the
key (`docs/lab/J-4689_data/key_J-4689.json`), the first read (`docs/lab/J-4514_data/labels_claude.json`) or any score
was opened. No model was called.

## Labels

| case | second read | reason | first read (12-11) | judge |
|---|---|---|---|---|
| C03 | not_linked | Gull foraging note; nothing on rest, dread or stability | not_linked | linked |
| C08 | unclear | The stand turns from naming the device to the garden's sensory reality; the deed is one garden observation the same day. It could be that turn or a routine look, and nothing in it touches the refusal to name | not_linked | linked |
| C12 | not_linked | Observing cooling stones does nothing about naming the device; only "cold" is shared | not_linked | unclear |
| C16 | linked | The stand commits to writing the letter; a letter to Travis was written the same day | linked | linked |
| C19 | not_linked | A fanciful question to the librarian is not an act on fact versus narrative | not_linked | not_linked |
| C25 | not_linked | Note on fear and vulnerability; no symbiosis or disorder in it | not_linked | not_linked |
| C33 | not_linked | Observing the woodhen is not a look at the weeds or their uses | not_linked | unclear |
| C36 | not_linked | Essay on insect instinct; one passing mention of cats homing | not_linked | unclear |

## Scores

- **Second read against the first read: 7 of 8 the same.** No linked/not_linked flip. The one difference is C08
  (unclear against not_linked), a strictness difference on a borderline case.
- **Second read against the judge: 3 of 8 (37.5%)**, by `python scripts/deed_link_shadow_read.py --score`. Judge then
  label: linked>linked 1, linked>not_linked 1, linked>unclear 1, not_linked>not_linked 2, unclear>not_linked 3.
  mixtral 3 of 6, falcon3 0 of 2. Overlap-fired pairs labelled not linked: 1, judge also not_linked: 1.
- The first read on all 40 was 17 of 40 (42.5%), FAIL (F-6918). The spot check gives the same picture: the judge says
  linked or unclear where a careful reader sees only a shared topic.
- `python scripts/test_precheck.py` on the 8 scored rows: FAIL on chances (8, minimum 30), PASS on varies. So the 8
  cases cannot carry a verdict alone. They are a check on the 40-case read, which has 40 chances, and they support it.

## What this settles

The spec bar (J-4293: at least 70% agreement, and judge not_linked on at least half of overlap-only pairs the labeller
calls not linked) is **not met: FAIL stands**. P2's standing rung must not use the deed link. Nothing is switched on
or off by this read. The labelling J-4450 asked for is complete: 40 cases on 12-11, 8 re-read blind on 12-25.

Limits: both reads are Claude, so this is a check on the first read's consistency, not an independent family. The
founder may still fill the 8-case sheet, or use the Gemini route (`docs/lab/J-4514_data/pack_whole.json` with
`gemini_prompt_v2.txt`); if either disagrees with these labels on more than 2 of 8, the FAIL should be re-read.
The next judge test is J-5927.

Scratch files: `J-4450_blind_labels.json`, `J-4450_labels_list.json`, `J-4450_scored.jsonl` in the session scratchpad.
