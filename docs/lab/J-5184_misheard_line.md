# J-5184: the wrist device's "I misheard" line (D-1100 B)

Candidates, all in the device's voice, none saying what the misheard words meant:

1. "Sorry, I misheard earlier. I still have no name."  (chosen)
2. "Oh dear. I got that wrong before: I do not have a name yet."
3. "A small correction from your wrist: I misheard, and I am still without a name."

Chosen: 1, the plainest. Ruled by Claude 2026-12-07 (J-5184 addendum, FQ-03).
Defeater: the founder writes his own line; replace `LINE` in `core/wrist_misheard.py`.

Switch: `NASCENCE_WRIST_MISHEARD`, default off. It stays off until the name parser fix (J-5151) is committed.
