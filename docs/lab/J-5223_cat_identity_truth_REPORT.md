# J-5223 Cat identity truth: why 14 of 16 tom-labelled look rows fall outside tom visit windows

Read-only; Du down (nascence.log ends "Nascence shutting down." 12:43:47). Counts: `docs/lab/J-5223_data/J-5223_counts.txt`.
The truth rule (window = visit_begin to next visit_end) and every judgement here are Claude's, not the founder's.

## Counts (verified, computed from data/cat_*.jsonl)
- 26 windows, median 48 min, none before the referent ledger starts.
- All 70 seen/standoff rows (33 seen) and every growl/yowl/fight/hides row sit inside a window (0 outside). The windows do not miss visits as recorded by their own generator; this is circular (same writer), so it says nothing about visits that never logged.
- Look rows 391: tom 16, grey 3, unlabelled 372. Tom-labelled: 2 inside a window, 14 outside; padded 5 or 30 min still 2. Nearest distances of the 14: 34 s to 19 min (6 within 5 min, 12 within 15 min).
- Unlabelled look rows: 8 inside a window, 11 within 5 min. So presence of tom in a window does not make a look row labelled tom (8 of 10 in-window look rows are unlabelled).
- All 16 tom look texts are noun phrases ("the cat on the wall" x11, "the black cat" x5; "the cat on the ridge" x2), none contains "tom". core/cat_referent.py `classify` assigns tom by regex text cue (lines ~89-110), so the label is a text cue (place word "wall"/"ridge", "black"), not presence.
- Same pattern outside look: census tom 28 of 334 in windows, react tom 4 of 65.

## Grey
No world window. cat_presence_gauge (391 rows, 31.7 days) has her_location every ~hours; the 3 grey look rows map to under_desk, by_the_fire, garden at gauge lag median 16 min. n=3 is too small for any claim; cat_tier_ledger carries her location (779 rows) with no per-look link. A co-location rule would be Claude's and would need a live join.

## Reading
Inferred: the label tracks wording ("on the wall" is where tom is described), and a look at a wall cat outside a logged visit is either the grey cat on the wall (gauge has garden_wall 62 rows) or a visit the ledger did not log; the files cannot separate those. Tom truth is thin for subject tests: 2 of 16 labelled rows agree with the window.
