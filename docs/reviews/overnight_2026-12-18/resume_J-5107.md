# J-5107 resume
Hub: `python docs/reviews/overnight_2026-12-18/serve_gemma4_NIGHT-LB.py 11439` (own, stop after). Also :11440, :11442.
Run: `LAB_SESSION=NIGHT-LC python docs/lab/J-3593_backfill.py` (skips done cycle_ids; stops on data/night/STOP or 07:30).
Done rows: docs/lab/J-3593_data/social_shadow_backfill.jsonl of 2213. Then scripts/build_voice_set.py on the augmented copy.
2026-12-19 07:30 (NIGHT-LC): stopped by the night rule at 539 rows (20.7 s/row); about 1,685 left, about 10 h.
Note: the tiebreak on :11442 is now gemma-4-26B, not yi:34b as the script's docstring says; rows carry no model name.
