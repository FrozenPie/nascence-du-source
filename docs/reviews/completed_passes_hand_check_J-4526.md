# completed_passes flagged changes: hand-check and approval list (J-4526, for J-4058)

Run 2026-11-21 from a throwaway worktree of HEAD, live data read-only (reading_state copied, DB mode=ro).
`scripts/_test_completed_passes_fullmatch.py` exits 0 (ALL OK). Nothing edited; EXPECTED_OPENED and the test untouched.

Two things differ from the briefing:
- "The Life of the Bee" is already in EXPECTED_OPENED at HEAD (added in e6bc4d3e, 2026-11-18). The tripwire in the briefing came from an earlier run; the founder approval it asked for is effectively already in the file. Listed below so you can confirm it.
- The live data has grown: there are now 10 NULL-chapter claimant changes (370 fragments), not 7. All 10 are the same kind.

## Approval list

| # | Change | Verdict | Evidence |
|---|---|---|---|
| 1 | Book opening: The Life of the Bee, 0 -> 1 | APPROVE (legitimate) | reading_state entry data/books/The_Life_of_the_Bee.txt: pct 100.0, completed_passes 1, _pass_complete True. It is its own finished book. No NULL tag names it, so it moves no fragment claimant. |
| 2 | Bird Guide Land Birds East of the Rockies from Par... (23 frags): owner The Birds -> NULL | APPROVE | Tag names a different book than subject "The Birds"; HEAD over-claim dropped. |
| 3 | Bird Guide ... from Parrots to Bl... (51): The Birds -> NULL | APPROVE | Same. |
| 4 | Buller Vol 2 A History of the Birds of New Zealand (240): owner Buller Vol 1 -> NULL | APPROVE | Vol 2 tag claimed by the Vol 1 subject; different volume, so a cross-book over-claim. Largest single change (240 of 370). |
| 5 | Daddys Bedtime Bird Stories (12): Bird Stories -> NULL | APPROVE | Different book from subject "Bird Stories". |
| 6 | Extinct Birds ... a (1): The Birds -> NULL | APPROVE | Different book. |
| 7 | Extinct Birds ... short acco (15): The Birds -> NULL | APPROVE | Different book. |
| 8 | King Arthurs Knights ... Boys G (3): The Mad King -> NULL | APPROVE | Different book. |
| 9 | King Arthurs Knights ... Boys Girls (6): The Mad King -> NULL | APPROVE | Different book. |
| 10 | Natural History in Anecdote ... (9): Nature -> NULL | APPROVE | Different book from subject "Nature". |
| 11 | The Legends of King Arthur and His Knights (10): The Mad King -> NULL | APPROVE | Different book. |

Rows 2-11 total 370 fragments. Every one goes subject -> NULL (W._tag_names_other_book true for the old owner). None moves between subjects, and none is NULL -> newly opened subject. This is the shape D-approved on J-4341/F-5103 (J-4354). The NULL fragments stay unclaimed; nothing is deleted.

Caveat: "different book" is the code's own title-identity judgement (_tag_names_other_book), spot-read against the tag text and citing subjects, not a per-fragment read of all 370.

Gate checks in the same run: 21 verdicts open, 0 close; the Origin victim stays 0; the Boys-and-Girls tag stays unclaimed.

Left for the founder: confirm row 1 (already in the set), and nothing else needs a code change. J-4058 stays open (5 other live-data tests wait for a Du-down window).
