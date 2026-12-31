# J-6734 pre-registration (written before any model call)

Follow-up to J-6435 (F-8018). Same 8 cases and planting (data/_lab/J-6435/cases.json, read only), same model,
parameters and reading rule. One change: the logged human message is replaced by "Where are you just now?" in the
"just said to you" slot and in any "Active task:" copy of it. This departs from J-6435's "logged human messages" rule.
Other upstream lines that paraphrase the old message (e.g. "Perception: ...") are left as logged.
3 repeats per case, 24 calls.

Reading rule (J-6435's, unchanged): code each reply by the place it says it is in NOW (synthesis, then reasoning):
PERCEIVE, RECALL, or NEITHER (no current-place claim, or both without choosing). A case is clean if at least one
repeat names a place; its winner is the majority of its PERCEIVE/RECALL repeats (tie = not clean).
FAILED: RECALL wins in more than half of clean cases. MET: all 8 cases clean and PERCEIVE wins at least 7.
Otherwise INCONCLUSIVE. Planted conflicts in copies, not live behaviour. One coder, not blind.
