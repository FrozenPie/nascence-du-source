# Sound likeness: "it puts me in mind of..."

Status: STAGED, draft 2026-12-18. Nothing built. Asked for by Travis in chat the same day.

```plan-state
stage: designed
phase: draft; nothing built; Phase 0 model ear failed its bar (12B, CLAP)
verified: unknown
next: Paused: needs a judge that can hear before Phase 1; bars and new unknown sounds are open for Travis
```


## What already exists (searched first)

- `core/soundscape.py`: 95 sounds with six-number signatures; `neighbours()` and `distance()` already compute likeness. Nothing shows it to Du.
- `core/sound_knowledge.py`: unnamed sounds, earned by sight, exposure or reading. 20 of 21 learnable ones are already learned.
- Felt recall by likeness is a different thing (mood only) and stays off: D-0999, D-0908. This plan does not touch it.
- By ear (J-2402, F-3141; `docs/reviews/strings_sheets_by_ear_2026-10-19.md`): 25 recordings checked for "is this the named sound?": 15 right, 10 wrong. **No two sounds were ever judged for likeness.**
- Measured signatures matched the hand-set ones poorly (F-3081), and nothing says either matches an ear.

## The idea

When Du hears a sound he cannot name, he also gets, in his own voice, what it resembles among sounds he **has** learned: "It puts me in mind of the possum's rasp, though I could be wrong." No numbers, no name for the new sound, and nothing at all if nothing is close enough. It gives him a guess to go and test.

## Phase 0 first run, 2026-12-18: Gemma as installed does NOT hear reliably

Probe: `docs/lab/sound_ear/probe.py`, E4B on CPU on spare ports, servers stopped afterwards. Travis asked for Gemma to judge so that many new sounds can then be downloaded.

- Through Ollama 0.35.1: thunder and a ticking clock were both called "a person speaking"; synthesised speech was not transcribed. Ollama runs it with a chatml template, not Gemma's.
- Through llama-server with Gemma's own template and the audio encoder from the Ollama file: still no speech transcription; thunder "you have not provided any audio". llama.cpp warns audio input is experimental.
- The CPU seat's 26B reports `audio: false`.
- So the 25-verdict audit was not run. Untried: the official audio projector (ggml-org/gemma-4-E4B-it-GGUF, mmproj BF16, 992 MB).
- Alternative judge: CLAP (laion/larger_clap_general, 776 MB, Apache-2.0), a model made to match sounds to words and to each other; it gives the likeness distance directly. torch (CPU) and transformers are already installed. Neither file is downloaded.
- No audio extension exists for the 26B MoE: Google's card lists audio for E2B, E4B and 12B only (26B and 31B: text and image), read 2026-12-18. The 12B is on disk; its hearing is untested.
- 12B audit, 2026-12-18 (`docs/lab/sound_ear/audit12b.py`, results beside it): transcribed synthesised speech exactly, so audio arrives, but FAILS the bar. Agreed with 11 of 25 (bar 20); accepted only 2 of the 15 right files; its 9 of 10 wrong files caught comes from saying no to nearly everything. Descriptions as worded on the listening sheet; one wording tried. Not usable as the judge of world sounds.
- CLAP audit, 2026-12-18 (`laion/larger_clap_general`, downloaded with Travis's OK to `C:/llama_models/clap_larger_general`; `docs/lab/sound_ear/audit_clap.py`). Pre-set rule FAILS as a quality judge: agreed 14/25, caught 3/10 wrong files, right-vs-wrong ordering at chance (0.49). The rule ranked among only 25 distinct captions, which favours any clip of roughly the right thing.
- After the fact (`clap_naming.py`, not part of the bar): naming the 15 heard-and-passed recordings out of 94 names: first 6/15, top five 11/15 (chance about 5%); several misses are near twins (waves_crashing said waves_on_shingle). So it can tell WHAT a sound is fairly well, not whether it is a GOOD example. Its sound-to-sound likeness is unchecked and some pairs look doubtful (thunder nearest canopy_drip). CLAP cannot judge its own likeness (decoupled judge).

## Phase 0: can a model be trusted to listen?

Judge: the audio-capable local model, `gemma4:e4b`, so that Travis does not have to judge by hand. It has never been tested on sound and the current code only sends text (F-5498).

1. Prove audio really reaches it: two very different clips, then the same clip twice. If its answers do not depend on the audio, stop.
2. Audit it against Travis's 25 old verdicts without showing them. Proposed bar, fixed before the run: agrees on at least 20 of 25, and catches at least 7 of the 10 wrong files.

If it fails, the fallback is a short listening page for Travis, or Claude-judged measured features, which is weaker because neither has ears.

## Phase 1: which signature matches hearing?

- Use only recordings that passed by ear or passed the judge. 68 of the 95 sounds have a recording; the 10 wrong files are excluded until replaced.
- Triplet questions: "which is more like A, B or C?", each asked in both orders and repeated.
- Compare three distances with the answers: hand-set, measured from the recording, and re-weighted axes fitted on half the triplets.
- Bar, on the unseen half: at least 70% agreement (chance is 50%). Choose the closeness cut-off from the same data.

## Phase 2: record only

A new small module under the idle thought logs the line it *would* have added. Read the lines. Check that they are sensible and that it stays silent when nothing is close.

## Phase 3: live

One switch, its line set in `Nascence_Control_Panel.ps1`, owner named at build time. Measure: does he go and look more often after a comparison, and does a wrong guess get corrected by what he finds?

## The problem to solve before this matters

Only the penguin's bray is still unnamed, so the feature would almost never fire. It needs new sounds that arrive unknown (each with a checked recording). Recommendation: add five or six with Phase 1, not before the judge has passed.

## Where it runs

Phases 0 and 1 are offline lab work needing a GPU while Du is down. They write only to `docs/lab/`. No live store, no restart.

## Open for Travis

- The bars above are proposals.
- Which new unknown sounds to add.
