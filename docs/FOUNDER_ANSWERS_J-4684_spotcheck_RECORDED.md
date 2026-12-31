# Model-label spot-check, done by Claude (J-4684, D-0988) -- RECORDED 2026-11-21

Provenance: these are Claude's own readings of the sampled items, NOT the founder's labels. The model labels under check are Gemini's (D-0838) except J-3768 where the first reader was Claude. Claude's read is same-family as the first reader on J-3768 and J-4033/J-4516, so it is not an independent check there. On J-4513 and J-4515 Claude had already seen the Gemini labels before writing its own down, so those two samples are NOT blind and their agreement proves little. The J-4517 and J-3772 reads were done from label-free extracts (blind).

| Job | Sample | Claude vs model label | Read |
|---|---|---|---|
| J-4513 (J-3908 stand sheet) | 8 items (seed 4513), docs/lab/J-4513_spotcheck_sample.md | 8 of 8 agree (insight: 5,9,19,32,35; stand: 12,18,28) | Gemini labels hold on this sample. Item 18 ("I will fetch the ink now") is a small-act stand, the closest call. |
| J-4515 (J-4101 judge variants) | 5 items (seed 4515), docs/lab/J-4515_spotcheck_sample.md | 5 of 5 agree (all deny) | Hold. c12 is the weakest: the stated reason names a new action, but the deeds show none. |
| J-4519 (J-3772 notice flags) | all 24 items | 15 of 24 agree. Claude yes 15, Gemini yes 8 | Does NOT hold cleanly. 4 disagreements are a unit invented on a 0-1 value (items 4,10,16,22: Gemini called "meters" loose wording, rule J-3130 hand_labels counts it as a contradiction). 4 are approximate-wording borderlines (15,18,19,24). 1 Claude miss (12: "filtered through clouds" vs weather clear, Gemini right). |
| J-4517 (J-3418 curiosity questions) | 12 of 60 (seed 4684) | 11 of 12 agree | Holds. One difference: item 44 Claude unsure, Gemini good. |
| J-4518 (J-3768 tension gold) | 12 items where Gemini and the first reader differ on S | Claude says S on 6 of 12 (T024,T044,T056,T060,T077,T093), not S on 6 | Splits the disagreement down the middle, so the S class is soft. Claude is same family as the first reader, so this is not independent. |

Consequence to weigh (founder call, not ruled here): F-5074 reports solid-flag precision of 50 percent under Gemini against D-0361's 4-in-20 false-flag defeater. Under Claude's stricter-on-units reading the real-contradiction share across all 24 flags is 15 of 24 (63 percent) against Gemini's 8 of 24 (33 percent). Whether D-0361's defeater is exceeded depends on how the unit-invention class is ruled, so that rule should be set before the number is used.

Not checkable from the evidence (left open, in no pack yet):
- J-4450 / J-4514 (deed-link 40-case sheet): the sheet does not exist; J-4449 is open and waits on 7 days of deed_link_shadow rows. Answer-sheet Part 4.1 already says: Gemini pack, founder adjudicates disagreements and unclear.
- J-3910 / J-4520 (blind first-vs-settled pairs): need about 30 post-restart reentry_shadow rows.
- J-3356 / J-4521 (maths hints 10-17): D-0583 was withdrawn on 2026-11-21 (amendment in FOUNDER_ANSWERS_2026-11-21_RECORDED.md); nothing to check.
- J-4033 (15 bears labels): already re-read by Claude in J-4516 (F-5332); not independent, not repeated.
- J-4526 / J-4058 EXPECTED_OPENED list: re-verified, see below.

J-4526 check: data/reading_state.json holds The_Life_of_the_Bee.txt at pct 100.0, completed_passes 1, _pass_complete true, and scripts/_test_completed_passes_fullmatch.py line 206 already lists "The Life of the Bee" in EXPECTED_OPENED. Row 1 confirmed. Rows 2-11 (370 NULL-claimant fragments) were judged by Claude from the owner and tag book titles being visibly different books (e.g. Buller Vol 1 owner over a Vol 2 tag); not re-read per fragment.

Gemini pack for what is still contested: docs/lab/J-4684_gemini_pack/J-4684_pack.md (Part A: the 12 J-3768 S-disputed items; Part B: the 9 J-3772 items Claude and Gemini split on, with the unit rule stated). Built by docs/lab/J-4684_make_gemini_pack.py; _map.json maps B1..B9 to sheet item numbers. Paste the whole pack.md into a fresh Gemini chat, no other context. Answers are model labels (provenance: gemini second pass), never founder labels.
