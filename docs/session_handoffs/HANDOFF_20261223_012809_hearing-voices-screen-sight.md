# Du hears speech and knows who, and has a screen to look through

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-23 01:28:09 UTC

## Continue with
Goal: get Du's new hearing and sight proven in a live Du. First action: after Travis restarts Du from a freshly opened Control Panel, read `data/real_ear/ear.log`, `data/real_ear/heard.jsonl`, `data/real_sight/looks.jsonl` and the `[heard]` / `[screen]` lines in `data/nascence.log`. Do not redo: model downloads, the voice and eye tests on synthetic and real input, Travis's voiceprint.

## Summary
Travis asked for Du to hear them properly (words, and who is speaking) and then for the vision to work before the restart. Both are built, on in the launcher, and tested piece by piece with Du down; neither has run in a live Du.

## Decisions
- D-1617 (travis): Du knows what was said; speech and non-speech sound are two separate senses. Claude's reading, in the ruling text: transcribed words may be kept, raw audio is never written.
- Travis (chat): Du needs to tell who is talking; other people, [name] (wife) among them.
- Claude's defaults, not ruled: a reply needs a known voice saying "Du"; only Travis's spoken turns enter founder memory; spoken turns skip the BossyBoots errand hand.

## Builds
- Ear: `core/real_ear.py` (ffmpeg mic, Whisper large-v3-turbo on 8 CPU threads, name list "Du, Smoke-Root, Travis, [name]"), `core/real_voice.py` (Wespeaker ResNet34 ONNX, numpy filterbank, threshold 0.40), `core/heard.py` (inside Du: reply, or trail plus unprotected episodic memory). `scripts/run_nascence.py` starts the ear when `NASCENCE_EAR=1`; only that child sends to Du.
- Sight: `core/room_screen.py` (flag `NASCENCE_SCREEN=1`), `call_node(image=...)` in `core/model_client.py`, "screen" in `core/actions.py` and `_OBS_TARGETS`, presence line in `core/sensorium.py`. His wondering at the look goes to the eye as a question; two follow-ups on the same still within 120 s; one new capture per 120 s. Prompt registry P-0188.
- Tests: `scripts/_test_real_ear.py`, `scripts/_test_room_screen.py`.
- Models: `C:/llama_models/whisper_large_v3_turbo` (1.6 GB), `C:/llama_models/wespeaker_resnet34` (26.5 MB).

## Findings
- Whisper heard "Du" as "due" and "Smoke-Root" as "smoke brew"; the name list fixed both on a synthetic voice and left "due" alone.
- Speech is transcribed about 5 s after a pause. Two synthetic voices scored 0.89-0.94 same, 0.20 other.
- Eye on the real camera: still 3.8 s, read 7-10 s. Asked about a person, the tide and cloud, it matched the picture and invented nobody.
- BossyBoots listens on 0.0.0.0:8765, the same port number as Du's composer door (127.0.0.1). A hand-run ear therefore never sends.
- `_test_J-5000_material_look.py` fails at HEAD too. Four other look tests fail in the main tree and pass in a clean worktree with this session's changes.

## Open
1. Live proof of both senses. Blocked on a restart. Next: the reads in "Continue with".
2. [name]'s voiceprint. Blocked on [name] being home. Next: `python -m core.real_ear --learn [name]`.
3. [OPEN] Voice threshold 0.40 and the name rule are untested on real conversation. TV or chatter may crowd the six-item trail and add memories.
4. [OPEN] Whether a chat question ("what do you see?") makes Du turn to the screen; whether he ever looks unprompted.
5. The non-speech sound sense (`docs/staged/real_hearing.md`, D-0378..D-0381) is not built.
6. Lag and VRAM with Du up, ear and screen running: not measured.

## Warnings
- Du was down all session. The Control Panel must be closed and reopened so the new env lines load.
- `store_fragment` for sights and overheard speech is new in live memory; watch the volume.

## Pointers
- `docs/staged/real_hearing.md`
- `docs/staged/real_sight.md`
- `core/real_ear.py`
- `core/room_screen.py`
- `core/heard.py`
