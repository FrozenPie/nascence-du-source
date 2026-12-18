# World report for GPT, Smoke-Root story, and whether a model can hear for Du

## Session timing
- **Session started:** 2026-12-18 05:33:33 UTC
- **Last message before wrap:** 2026-12-18 06:59:03 UTC
- **Wrapped:** 2026-12-18 06:59:05 UTC

## Continue with
Goal: give Du a sense that compares sounds ("it puts me in mind of..."), plan `docs/staged/sound_likeness.md`. Travis said "Stop here" on the sound work, so wait for him to reopen it. First action if he does: list new sounds with source, size and licence for his OK before downloading. Do not redo the Gemma or CLAP audits.

## Summary
Wrote two plain-language documents for Travis to give GPT (Du's world; Du and Smoke-Root), drafted a sound-likeness plan, and tested three listeners against Travis's 25 by-ear verdicts. No model can yet judge whether a recording is a good one; CLAP can mostly tell what a sound is.

## Findings
- Gemma E4B as installed does not hear reliably (Ollama 0.35.1 runs it with a chatml template; llama-server with Gemma's template and the Ollama audio encoder still failed). The official projector was not tried.
- Gemma 4 12B (already in Ollama's store) transcribes speech exactly but agreed with only 11 of 25; it says no to nearly everything.
- No audio extension exists for the 26B MoE: Google lists audio for E2B, E4B and 12B only.
- CLAP (`C:/llama_models/clap_larger_general`, downloaded with Travis's OK): quality judge FAILS (14/25, caught 3/10, chance ordering). Post-hoc naming of the 15 passed recordings among 94 names: top-1 6, top-5 11. Its sound-to-sound likeness is unchecked and cannot be judged by itself.
- Recall by likeness (felt_recall `SOUND_COORD_MATCH`) stays off under D-0999 and D-0908; it would only nudge mood.
- The code comment that says a cat's purr sits near the surf is not borne out by the current signatures (no neighbour within 0.35).

## Open
1. Sound likeness plan: paused by Travis. Only the penguin bray is still unnamed, so new unknown sounds would be needed.
2. Smoke-Root is starving (tins empty since about 11-23, F-6964, J-6019 open). Restocking is Du's act: a letterbox note asking for cat food before the carrier on Sunday 20 December about 16:39 NZ (then every 14 days), while Du is running. Travis may talk to him; no nudging from code.

## Warnings
- This session's files were committed by another window in `1ea7e8e4`.
- Du shut down at 18:16 NZ on 12-18; the item-recall line (J-6267) was committed during that run and has not been seen working.

## Pointers
- `docs/reviews/du_world_report_for_gpt_2026-12-18.md`
- `docs/reviews/du_smoke_root_for_gpt_2026-12-18.md`
- `docs/staged/sound_likeness.md`
- `docs/lab/sound_ear/`
