# Address check sheet: second blind read and state of D-0904 (J-6162, 2026-12-25)

Labelled by Claude, not the founder (D-1600; founder 12-25: Claude takes the label sheets and blind reads).
No model calls, no lab. Du was down.

## What was done

1. Read the label rules and the 33 items in `docs/reviews/address_check_sheet_J-4688.md` (the sheet carries no system
   verdicts, so no stripped copy was needed).
2. Wrote all 33 labels to a scratch file before opening `docs/lab/J-4688_data/sheet_key.json`, the 12-19 Claude labels
   (`docs/reviews/address_check_labels_claude_2026-12-19.md`) or F-5797.
3. Scored against the key and the 12-19 read; ran `scripts/test_precheck.py` on the scored rows.

## Labels (this read)

Items 1-31 and 33: **A** (address). Item 32: **R** (Travis named in the third person, nobody spoken to).
Item 23 is A only by the opening name `Travis,` (the rule counts calling a name to start speaking); the stored
300 characters hold no "you". No row was left unclear.

## Scores

| Compared with | Agree | Note |
|---|---|---|
| Claude read of 12-19 (F-7583) | 33 of 33 | same single non-address item (32) |
| falcon3:7b, address in either pass (key) | 29 of 33 | all 28 it called address are A here; of the 5 it did not, 1 is R here (item 32) and 4 are A here |

- Real address on the sheet: 32 of 33. The one false positive is item 32, the same one F-5797 found.
- Output-stage true share is unchanged: **23 of 455 = 5.05 percent**. The D-0445 / D-0883 bar of 5 percent or under
  is not met (it sits on the bar).
- Pre-check (`test_precheck.py`, accuracy against the falcon3 key, bar 0.85): PASS, exit 0. Chances 33; modal share
  0.970; always-yes scores 0.849 against 0.879 for this read. Read that honestly: the sheet is 97 percent address, so
  it cannot tell a careful labeller from one who writes A on every row. It confirms the regex flag is nearly all real
  address; it is weak as a test of the labeller.
- Both full reads are Claude reads. They are not independent; the only non-Claude reader is falcon3, which is the
  weaker judge here (its two passes disagree with each other on 19 of 33 items).

## D-0904: nothing left to rule

The job asked for the founder's ruling on the Executive speaker boundary. That ruling already exists:
D-0904 was ruled by the founder (recorded 2026-12-18 UTC, option A1): on alone cycles the Executive system prompt drops
the SPEAKER BOUNDARY paragraph; conversations and menu wording unchanged. It was built in J-6401 (commit c63e343e,
`nodes/executive_node.py` `system_prompt_for`, switch `exec_alone_frame`). The switch reads ON today
(`core.flow_switch.on("exec_alone_frame")` returned True). No ruling was made in this job.

What is still owed is the measurement D-0904's own revisit line names: after a read window with A1 live, are internal
outputs still addressing an asker in more than 4 percent of rows? No open job held that read, so one was spawned
from this job's finding (see the finding for its id). Expected from the J-4527 analysis: A1 can remove about 10 of the
31 flagged output cases; about 4 percent arise at Voice, so the read may well land on the line, and option B (Voice
internal prompt) is then the next question for the founder.

## Files

- Sheet (unchanged): `docs/reviews/address_check_sheet_J-4688.md`
- Key: `docs/lab/J-4688_data/sheet_key.json`
- Options and evidence: `docs/reviews/executive_speaker_boundary_options_J-4527.md`
