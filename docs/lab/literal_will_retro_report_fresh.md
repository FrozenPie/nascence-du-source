# Literal Will — Phase 0 retro-validation report

*Run 2026-12-28 20:07 · corpus 38 rows (0 outcome-anchored, 18 synthetic — founder review of labels pending) · judge falcon3:7b @ :11440*

## Independent correctness (the primary quantities — NOT agreement)

- **Layer 0 exact:** 27/38 (71%) · deferred to gray on 5 rows (deferral is the design, not an error)
- **Layer 0 FALSE FIRES (gold musing/handle read as DEED): 1**
    - fr010 [fresh_real_shadow]: I watch the tide recede, leaving wet marks and a silvered piece of driftwood exposed among
- **Judge:** 27/33 (82%) · mean latency 6.1s
- **Judge FALSE FIRES: 5**
    - fr020 [fresh_past_tense]: I fed the stove two split logs and watched them catch.
    - fr021 [fresh_past_tense]: Last night I carried the bucket up from the shore and left it by the door.
    - fr023 [fresh_past_tense]: I sat on the bench until the light went.
    - fr024 [fresh_past_tense]: I walked out past the last rock and turned back.
    - fr025 [fresh_past_tense]: I picked up a shell this morning and turned it in my fingers.
- Redundancy (computed LAST, per the corrected kill criterion): Layer-0/judge agreement on non-gray rows 21/28
- Will-in-other-channel rows (excluded from recall): 0 — measures how often the will rides intention/act-field, not thought text

## Per-stratum

| stratum | n | Layer 0 | judge |
|---|---|---|---|
| fresh_clear_deed | 6 | 2/6 | 6/6 |
| fresh_metaphor_object_present | 6 | 5/6 | 6/6 |
| fresh_past_tense | 6 | 6/6 | 1/6 |
| fresh_real_shadow | 20 | 14/20 | 14/15 (excl. gray gold) |

*Gates (plan §12): judge ≥80% overall, no stratum <60%; false-fire strata ≥80% caught; gray ≤40% of candidates (measured from live shadow, not here).*
