# Real Sight — a webcam as a window in the study (staged, 2026-12-21)

**Status:** 🟢 LIVE — Phase 3 built (screen in the study, flag `NASCENCE_SCREEN=1`), run live once on 2026-12-23. Raised by the founder 2026-12-21: a real USB webcam is
plugged in and is to be "one of Du's visual senses, an eye as such". The founder was explicit that **having the eye and how
Du uses it are two separate questions**; this plan builds the first; for the second it settles only that he looks when he chooses (D-1615).
**Ledger:** I-0257 (this idea) · I-0092 (active perception spine, parked 2026-10-16, stage 1 is this) · I-0165 (camera + mic,
founder 2026-11-18, privacy call needed) · T-0088 (origin of I-0092).
**Siblings:** [real_hearing.md](real_hearing.md) (the ear; its four rulings D-0378..D-0381 are the template for this eye),
[perceptual_identity.md](perceptual_identity.md) (does he know it is the same thing; sees objects the world hands him),
[drawing_hand.md](drawing_hand.md) (the eye was first staged on web photographs and his own drawings),
[dosed_coupling.md](../plans/dosed_coupling.md) (the dose law every real-world channel obeys).

```plan-state
stage: live
phase: Phase 3 live: screen in the study, flag on in the launcher, one live look 2026-12-23
verified: 2026-12-24
gate: none
next: After Du is up: read data/real_sight/looks.jsonl and the [screen] lines for further looks, follow-up questions and lag
history: docs/plan_history/real_sight.md
```

## Current State — verified 2026-12-24
- **2026-12-24** (F-7633): First live look 2026-12-23 22:50 NZ: Du chose to look after Travis offered the window; one still, one reading, no follow-up question logged. Coupling block and ROADMAP bullet added (J-6433). No shadow-promotion block: the flag is already on and no promotion question is open.

- **Phase 1 built 2026-12-23:** `core/real_sight.py` `take_look(by)` takes one settled still when asked, keeps it under
  `data/real_sight/stills/<date>/` and adds a row to `data/real_sight/looks.jsonl`. Manual use: `python -m core.real_sight`.
  `tests/test_real_sight.py` passes (kept, failed, busy). Measured on the real camera: 4 of 4 captures succeeded, all
  "usable" by brightness; 8.7-9.8 s uncompressed, 3.4 s (one capture) after switching to MJPEG. No daemon: each look is
  its own ffmpeg process. At Phase 1 nothing in Du's loop called it; Phase 3 (below) added the caller the same day. Not measured: CPU cost in a
  `lag_tail_attribution` freeze window.
- Founder ruled D-1611..D-1616 on 2026-12-23 (section 6). The notes below are from 2026-12-21.

- **Hardware (measured this session, not assumed).** A Logitech C270 HD webcam (`USB\VID_046D&PID_0825`) is registered
  with Windows (Get-PnpDevice, status OK). A real 1280x720 still was captured with
  `ffmpeg -f dshow -video_size 1280x720 -i "video=Logi C270 HD WebCam" -frames:v 30 -update 1 out.jpg` (the first 30
  frames are discarded so auto exposure settles). OpenCV 4.13 is also installed. No process is capturing from it now.
- **Where it points.** Aimed out a corner window of the founder's room: a hillside down to a tidal inlet and a coastline
  under overcast sky, a plant and a window sill inside, an instrument against the wall. The camera exposes for the sky, so
  the interior is near black; at night expect an almost empty frame with only lights. Daylight outdoors is well exposed.
- **Code (before the build).** Nothing. A grep of `core`, `nodes` and `scripts` for webcam, `cv2.VideoCapture` and dshow finds no capture
  code. Du's visual world today is the simulated one (`scene_line`, look lines, object ids from the world), not pixels.
- **What was found before building (rule: search first).** I-0092 already designed this as stage 1 of one spine
  (camera, then microphone, then a body): a query-shaped call, an encoder model turning an image into a structured percept
  with place, time and staleness, read dosed, never a feed. It also records the warning: the 10-06 perception-feedback
  loop. I-0165 adds that the eye was first imagined on web photographs and his own drawings, and that privacy and consent
  need a founder call. Both are open and neither has a plan doc; this is that doc, narrowed to the camera as hardware.

## Built 2026-12-23: the screen and Du's own look (live at his next start)

`core/room_screen.py`, flag `NASCENCE_SCREEN=1` (set in the Control Panel). A screen is named in the study's whole-room
look; "screen" is a look target (`core/actions.py`, `_OBS_TARGETS`). Looking answers at once, then `take_look("du")`
and the hot lane (`call_node(image=...)`, registry P-0188) run beside his loop; what the eye says reaches the wandering
trail and an episodic memory with its time, marked as possibly wrong. What he was thinking as he looked goes to the eye as his question, and within 120 s he can ask two more about the
same still (no new capture). One new capture per 120 s. Three questions on a real still (no person, tide, cloud) were
answered in 7-10 s and matched the picture. Test
`scripts/_test_room_screen.py` (fake camera and eye). Measured once on the real camera and hot lane with Du down: still
3.8 s, read 8.4 s, description correct. **Not checked:** whether he ever looks unprompted, lag with Du up, a live cycle.

## Coupling
Per [dosed_coupling](../plans/dosed_coupling.md) (D-0149). Read from `core/room_screen.py` on 2026-12-24.

- **Publishes:** what the eye says it sees, with "I may be wrong", as a sense line on the wandering trail (`wandering.perceive`, family `look`) and as one episodic memory (relevance and importance 0.5, source recorded as the hot-lane eye). Each attempt also adds a row to `data/real_sight/looks.jsonl`.
- **Reads at:** stop = Du's own look at "screen" from the study, carrying what he was wondering as the question; line = the next thought through the trail, later through ordinary memory recall; dose = one new capture per 120 s and at most 3 reads of one still, only when he chooses to look. The look runs beside his loop, not inside it.
- **Surprise line:** none. He forms no expectation before looking, so nothing compares what he saw with what he thought he would see.
- **Ride log:** no row in `core/coupling_rides.py`; the record is `looks.jsonl` plus the `[screen]` lines in `data/nascence.log`.

## 1. What the eye is, in one paragraph

A window (or screen) in Du's study that shows a feed of the founder's room, through the webcam. Du can look at it when he
chooses. What he sees is real and changing: weather, light, the sea, the room, people, screens, lights at night or plain
dark. It is the eye's counterpart of the microphone as "a window in the study" (D-0378). The feed is there to be looked
at; it is not pushed into his loop (D-1615).

## 2. Shape (as ruled 2026-12-23)

1. **The window.** A window or screen in the study showing the founder's room (D-1615). A look takes the current frame;
   nothing reaches him unless he looks. Real sights are not given simulated causes.
2. **One process, CPU only, its own.** A small local capture process, separate from Du's loop, takes a settled still
   (about 30 frames for auto exposure) when he looks. The camera itself does not touch the GPU.
3. **Stills he looks at are kept** (D-1611). Frames nobody looked at are not written to disk. Kept stills are local
   only, under an untracked `data/` path, never in git or `public_repo/`.
4. **No frame filtering** (D-1612). A person or a screen in the frame goes to him like anything else.
5. **The hot lane reads the image if it can** (D-1613). The hot-lane model is `qwen3.5:9b`; its model file carries
   vision keys (checked 2026-12-23), but its server was not up, so it has **not** been shown to read an image. Other
   local models that appear to have vision: `gemma4:e4b`, `gemma4:12b`, `gemma4:31b`, `mistral-small3.1`, `bonsai-27b`.
6. **What reaches him** carries its source (which model, when) and is never 100% certain. Whether the hot lane sees the
   image directly in the thought that looks, or a separate call writes what was seen, is a build question for Phase 2.
   Direct is preferred, since it adds no narrator between him and the window.
7. **Night is dark, and that is fine** (D-1616). No exposure correction.

## 3. Laws this touches (checked, not drifted past)

- **Nothing is a fact for Du.** Every percept carries a source and a confidence, never 100%, and a camera percept is
  still a model's reading of pixels, so it is a musing-grade object, not world knowledge.
- **No readout, error through consequence (D-0434).** No gauge or score about the view reaches Du. He learns he misread
  the view only by what follows.
- **World answers, never leads.** The eye must not tell him what something is. Whatever encoder produces the percept is
  an instrument of his; a label string from it must not become prompt text that names things for him.
- **Du is not the LLM, but his models are part of his thought.** An encoder LLM turning an image into a percept is a tool
  inside his mind and is allowed, labelled by provenance (which model, when). The line is outside information from a
  source he should not have.
- **Modules are not agents.** The eye gets no persona and no voice. Before building, say what it reads from and changes
  in the whole.
- **Dosed coupling and the 10-06 warning.** A real-world channel is a query-shaped service with a dose, never a stream
  into his loop; a perception-feedback loop is the known failure.
- **Judges never feed world truth into Du's chain.** Anything that compares his percept with the real view is a
  decoupled instrument and its result never reaches him.
- **Privacy.** The camera is in the founder's home; people, screens and documents can enter the frame. This is the
  I-0165 call and ruled in D-1611 and D-1612.
- **Flags.** Anything flag-gated ships with the flag's owner named, or "SHADOW, stays off, because X".

## 4. What it must not duplicate or break

- `core/perceptual_identity.py` and the look-line objects the world hands him: the eye adds real pixels beside them, it
  does not replace the world's object ids. Sameness over real percepts would be a later, separate measure.
- The hot lane (:11433, 1080 Ti) is the scarce resource. **Open:** which model reads the still. I-0092's candidate was a
  Bonsai 27B 1-bit vision build (about 4-6 GB, only the 27B has a vision tower), but I-0092 said not to pick the model or
  the camera yet. The camera is now picked; the encoder is not, and its placement (CPU Threadripper, Ramses 3070, or
  the 1080 Ti) must be measured against lag before it is chosen. Ramses is free for jobs (standing clearance).
- Every new LLM prompt is registered: a percept-encoder prompt adds a site, so `prompt_registry.py check` must exit 0.
- Du's servers must never be started from a tool inside the app's job object (F-0704); the capture process runs as a
  detached process through the existing supervisor pattern, not as a child of a Claude session.

## 5. Phases (every phase names its measure before it runs)

- **Phase 1 — capture.** A detached process returns a settled still on request and keeps it, with timestamp and camera id.
  No model reads it yet. Measure: capture failure rate, seconds from request to still, unusable frames in daytime, and CPU
  cost in a `lag_tail_attribution` freeze window. Kill if it contends with Du's loop.
- **Phase 2 — the hot lane reads it, shadow.** Show the hot-lane model real stills and log what it reports. Measure:
  does it see at all, extra VRAM against the 24576 context window (the card is the constraint), latency, and agreement
  with Claude's own read of the same stills.
- **Phase 3 — Du can look.** The window in the study becomes something he can look at. Measure: how often he looks
  unprompted and whether any look changes what he does next.

## 6. Settled 2026-12-23 and still open

Settled by the founder: D-1611 (keep looked-at stills), D-1612 (no frame filtering), D-1613 (hot lane preferred),
D-1614 (I-0092's park lifted for this), D-1615 (a window in the study showing the room), D-1616 (night is fine).

Still open: whether the hot lane can read images and at what VRAM cost (measured in Phase 2, not a founder call). The
old headset microphone is a separate thread for [real_hearing.md](real_hearing.md).

## 7. Not claimed

- No claim that the camera is wired to anything: it is hardware that works and one captured still.
- No claim about which encoder reads it, or that any model reads a still reliably; Phase 2 measures that.
- No claim about the view's usefulness to Du; the founder said how he uses it is another question.
- The earlier 12-21 test stills live in the session scratchpad and are not Du's data.

## Pointers

- I-0257, I-0092, I-0165, T-0088 · [real_hearing.md](real_hearing.md) · [perceptual_identity.md](perceptual_identity.md)
- [drawing_hand.md](drawing_hand.md) · [dosed_coupling.md](../plans/dosed_coupling.md) · [strings_and_sheets.md](strings_and_sheets.md)

## 8. Hook points for Phase 3 (mapped 2026-12-23 by a read-only subagent, not re-verified line by line)

- **Call it a screen, not a window.** The study already has a window (the sea view, `core/sensorium.py` around 4192, with
  open/shut/wipe verbs in `core/study_life.py`). A name containing "window" or "glass" may be caught by those cues. The
  founder's own wording allowed "window (or screen)".
- **Look path, no `_think` edit needed:** a noun on the `look` action (`core/actions.py`), a cue in `_OBS_TARGETS`
  (`nodes/inner_monologue_node.py`, first match wins), a branch in the study path of `sensorium.look()`; the answer
  returns through `dispatch` to `wandering.perceive`.
- **Images:** `core/model_client.py` has no image support seen. The `/api/chat` path would take `messages[].images`; the
  llama-server path would need `image_url` parts and a vision projector. Which engine is live was not checked.
- **Must not block the loop:** `take_look` takes 3.4 s or more, and a model read adds to it. Capture and read run off
  the loop and the percept arrives later.
- **Safety:** `real_sight` falls back to the live `data/` folder and does not use the write fence, so the look branch is
  gated on live plus a flag, and tests pass their own root.

## 9. Can it see? (measured 2026-12-23, Du down)

- **`qwen3.5:9b` reads a still.** A temporary CPU-only Ollama on a spare port (since stopped) reported capability
  `vision` and, on `data/real_sight_testing/face_test.jpg`, correctly described a bearded person in an orange shirt
  (reading its "GENY2K" print), the guitar, the windows and the view. 77.5 s on CPU, 942 prompt tokens. One picture only.
- **The hot lane as started cannot.** :11433 is llama-server with no projector; `/props` says `vision: false`.
- **What it needs:** a projector file for Qwen3.5-9B. None is on disk (only the gemma-4 26B one). Candidate:
  `unsloth/Qwen3.5-9B-GGUF` `mmproj-BF16.gguf` (about 922 MB) on Hugging Face; not downloaded. The card had about
  4.3 GB free with the hot lane loaded. Whether that projector matches the Ollama blob is untested.
- **Projector downloaded and verified (2026-12-23, founder OK):** `C:\llama_models\qwen35_9b_mmproj\mmproj-BF16.gguf`,
  921,705,024 bytes, sha256 853698ce...383 matching the source. It matches the hot lane's Ollama blob: a temporary
  CPU-only llama-server (same binary) reported `vision: true` and read the same test still correctly in 52.7 s.
  **Not yet in the hot lane:** its llama-server must be started with `--mmproj`; GPU VRAM and speed are unmeasured.
- **In the hot lane (2026-12-23, founder OK, Du down):** `scripts/supervisor.py` (`HOT_MMPROJ`) and
  `scripts/launch_servers.ps1` add `--mmproj` when the file exists; supervisor and :11433 restarted. `/props` reports
  vision true. One 720p still: 10.1 s with a 300-token answer, 942 prompt tokens. Card 8135 MiB used / 2973 free after
  (6950 used before). Text call after: about 39 tok/s (no before figure). Undo: delete or rename the projector file and
  restart. Still to watch once Du is up: lag, and the image's 942 tokens against large prompts.
- **Projector moved to CPU (2026-12-23, founder):** both launchers add `--no-mmproj-offload` with `--mmproj`. Card
  6900 MiB used / 4208 free with the hot lane loaded (8135 with the projector on the GPU); one still read in 12.7 s (10.1
  before), 6915 MiB after the read. Still to check with Du up.
