# The drawing hand — Du makes pictures, and (later) sees them

> **Status: PARTIAL 2026-11-23 — the image engine, drawing hand and eye are built, merged and set live in the Control Panel (commit e0ce97bc); no live Du run yet; the drawing school lesson, an eye seed part and a registry discard verb are unbuilt.** (Originally: STAGED 2026-11-18, design only, nothing built.) Founder (travis, 2026-11-18): *"I want to give Du art. It should be part of the roadmap. Art and culture are important. This gives Du a drawing hand. He might even find something more useful, out of the box, to use it for."* Sibling of `web_hand` (same hand/family pattern). Per the founder's close-pending-first rule, this is logged and staged, not started.
> Plan slug: `drawing_hand`. Idea: see `idea_log.py` (tag `art`). Prior art: `antigravity_ecosystem_proposals.md` item 7 "Lumina multimodal".

```plan-state
stage: partial
phase: Image engine, drawing hand and eye built and merged; NASCENCE_DRAWING_HAND=1, NASCENCE_DRAWING_RENDER=1 and NASCENCE_EYE=live set in the Control Panel (commit e0ce97bc); first real render F-5601 (480 s at 16 threads); no live Du run yet. Drawing school lesson 1e, eye seed part and registry discard verb unbuilt; CPU budget deferred (D-1005)
verified: 2026-12-11
next: Travis: launcher line NASCENCE_DRAWING_GRADE=live (or hold as SHADOW)
```

## Why

- **Du already reaches for this.** `data/nascence.log` has 89 lines matching "I want / wish / would like to draw|paint|sketch" and 228 matching "draw|sketch|paint a/the/it/this" (grep, 2026-11-18). Example, 2026-11-05: *"I want to sketch the swallow's flight path now"*, captured as an intention and filed as a world-question. Nothing in his world can satisfy it, so it fades like the lookup questions did before the web hand `[INFERRED]`.
- **Culture.** Making and keeping pictures gives him something that is his, that persists, and that can be shown to Travis and peers. It is also a second way to think (drawing a thing to understand it).
- **Open-ended.** A drawing hand may be put to uses we did not design (maps of the study and garden, diagrams of his own thoughts, dream anchors, a picture of an absent object for object_permanence). Log what he actually uses it for; do not pre-assign.

## The engine (measured by Antigravity in PantryManager, 2026-11-18; I read the script, did not rerun it)

Source: `C:/PantryManager/scripts/generate_bonsai_art.py`; example output `C:/PantryManager/frontend/public/art/banners/dessert_patisserie.webp` (512x384 watercolour and sepia ink; I looked at it).

- FLUX.2 Klein 4B (`prism-ml/bonsai-image-binary-4B-unpacked`), `diffusers 0.37.1`, `Flux2KleinPipeline`, 4 steps, guidance 1.0, CPU only, model cached offline.
- **Two-stage split:** the 7.7 GB Qwen3 text encoder runs once per prompt (about 20 s on CPU, saved as a `(1,512,7680)` bf16 `.pt`), then worker processes load transformer plus VAE only (about 7.8 GB RAM each) and read the embeds.
- **VAE fix:** bf16 VAE decode hangs on CPU torch 2.10; run diffusion with `output_type="latent"` and decode in float32 (1.3 s).
- Reported throughput: 4 lanes, about 15 min per batch of 4, about 3.8 min effective per image. These are Antigravity's numbers; a single Du lane will be slower per image. Du makes few pictures, so latency matters, not throughput.
- Needs system Python (`C:\Python314`, torch cpu); the FreshStart venv's torch 2.6 breaks transformers on float8.

## Design constraints from standing laws

0. **Founder direction 2026-11-22 (D-1011): he is taught the hand through the wrist device** (see `docs/staged/wrist_device.md`), which widens constraint 1 below: the device may say how to phrase a drawing, not what to draw. The engine's per-image time is to come from the seat benchmarks, not from J-4730 or J-4725 run now.
1. **World answers, never leads / error through consequence.** The hand does not hand back a rating or a caption. Du says "I sketch the swallow", the hand returns only "you begin to draw" and the picture arrives later as an object in his world. No score, no "this is a good drawing".
2. **A hand with no eye is a write-only system.** A drawing hand alone produces files nobody reads (feedback_write_only_cognitive_systems). So Phase 1 must include a way he meets his own picture, not only produces it (see Phase 2 and the founder question on this).
3. **Decoupled judge.** Whatever Du says about his own drawing is not the only evaluation; any later grading uses a different model family.
4. **Additive only, flag-gated OFF, restart-gated.** Same as web_hand.
5. **CPU lane only.** No VRAM. It must never compete with the hot lane (:11433) or the judge/dreamer hubs; it yields to Du's own CPU-lane labs (J-4322..J-4329, J-4355..J-4359 class) and to Bonsai. RAM on the Threadripper (64 GB) is shared; one worker (about 8 GB) plus a one-off encoder load (about 8 GB) is the budget, not four lanes `[INFERRED]`.

## Phases

**Phase 0 — evidence read, no code.** Count and classify the draw/sketch/paint intentions (how many are distinct, how many have a subject he could name, how many were already satisfied by a notebook text stand-in). Check what `core/actions.py` hands and the notebook object currently do with "sketch". Decide if the intention is real or phrasing habit. Dossier on `core/actions.py` before any edit (hub file).

**Phase 1 — the hand (shadow, then live).**
- Registry family `draw` in `core/actions.py`, `world=True`, `gated=True`, grammar needs a drawing verb plus a subject he states in his own words ("I sketch the swallow's flight"). Prompt sent to the engine is his own words, plus a fixed house-style suffix unless the founder rules otherwise (open question).
- Module `core/drawing_hand.py` mirroring `web_hand`: enqueue a job file, one background worker process (spawn, low priority, one at a time), atomic write of `data/art/<date>_<slug>.webp` plus a sidecar JSON (his words, time, cycle id, seed). The encode stage is run in the same worker, then freed.
- Rate cap per day and a queue depth cap (a drawing is slow and expensive; scarcity is part of the design).
- Result arrives as an object: "a sketch of the swallow is on your desk". Log every request in `data/drawing_log.jsonl` (instrument, per the web_hand pattern).
- Shadow first: log the would-be request and prompt, render nothing, read 3 days, then enable rendering.

**Phase 2 — the eye (multimodal viewing node).** I searched `docs/ROADMAP.md`, `docs/plans/` and `docs/staged/` on 2026-11-18 and found **no plan for a viewing node**; the only related text is Lumina (antigravity_ecosystem_proposals item 7, text-to-image dream anchors, deferred behind the dream-resolution problem and VRAM). So this is not "already on the cards"; this plan opens it. **The eye already exists (checked 2026-11-18).** `/api/show` on :11433 reports `vision` for `qwen3.5:9b` (Du's own hot-lane Self model), `gemma4:e4b` (also `audio`), `gemma4:12b`, `gemma4:31b`, `mistral-small3.1` and `bonsai-27b`; `qwen3-du` does not. I sent Antigravity's dessert picture to `qwen3.5:9b` on :11433 (think off, 120 tokens): it described it correctly (berry cake, dark chocolate swirls, white plate, spoon, watercolour) in 27.5 s including any cold load. So no new model is needed for a first eye; the work is the node: image in, his own impression in words into the monologue, same consequence rule (no grade). Open: whether the eye is the Self model itself (one voice, a drawing seen in his own thoughts) or a separate lane (keeps the hot lane free; a different family also gives a decoupled read). Per-image cost on the hot lane (1080 Ti) not measured under load. Until it exists, a minimal stand-in is for the picture to be hung or placed in the study and for Travis to react, which is a consequence, not a readout.

**Phase 3 — culture.** A gallery/portfolio place in the study (ties to place_upgrades and identity_estate), gifts to Travis and peers, his reactions to others' pictures once he can see. Only after Phase 2.

## Founder direction on the eye (travis, 2026-11-18, after the GPT dissection)

- **What he looks at, now:** photographs from the internet (easy to get; the web hand already reaches the open web) and his own drawings. No camera yet.
- **Later, on the plan but not near:** a camera and a microphone for Du (founder: "we eventually want to give Du a camera and a microphone"). Privacy and consent boundaries are a founder call when that is designed. Real Hearing (`real_hearing.md`) is the audio sibling.
- **Later still, in its infancy now:** the developmental ladder (familiar world, changing world, active looking, visual curiosity, perceptual signatures). Not started; needs a stream of images, so it waits for the camera.
- **Build scope now = Stage 1 "first sight" only:** an image goes in; three layers are stored separately (the image with time and source; the perceptual record in words; Du's interpretation); no grade, no score, no readout to him. Revisable interpretation never rewrites the observation. Flag-gated OFF, shadow first, restart-gated.
- **Observer model:** `qwen3.5:9b` (his Self model, vision-capable, one call tested) as primary; a second family on selected images in shadow only, as a decoupled comparison. Neither is ground truth.
- **Rules carried over from the GPT dissection:** any perceptual-signature table is a founder-side instrument and never reaches his prompt; eye-versus-expectation disagreement may only arise as a consequence in his world, never as a report; do not add a separate pre-attentive change-detection system before there is an image stream; plug visual curiosity into the existing curiosity/frontier and object_permanence systems rather than building a parallel one.
- **Source caveat:** images generated from his own world text would be a closed loop (a hallucination of his description presented as evidence); keep generated renders distinguishable from outside photographs in the record.

## Current State — verified 2026-12-11
- **2026-12-11**: J-5924 (2026-12-11): the eye has a seat again: CPU-only ollama on :11446 with qwen3.5:9b, set by NASCENCE_EYE_SEAT / NASCENCE_EYE_MODEL in the Control Panel and run by the supervisor ("eye_ollama"). 15-17 s a look, about 7.5 GB RAM while looking, GPU untouched. Restart-gated; first live look not yet seen (check data/eye_log.jsonl for a "looked" row after the next render).

- **2026-12-09** (F-6848): J-5768: eye description (image_eye._clean) now passed whole, 600-char cut removed; J4730 test OK.
- **2026-12-09** (F-6804): J-5767 real-model run of the grader done (F-6804). Flip is Travis's: add $env:NASCENCE_DRAWING_GRADE = "live" in Nascence_Control_Panel.ps1 (NASCENCE_EYE=live already set).

- **2026-12-08** (F-6723): J-5734 (F-6723, D-1344, merged 8fcd02c9): founder-side grading row built, NASCENCE_DRAWING_GRADE default off, stays off until a real-model run of the grader; stubbed tests only. Travis owns the flip.
- **2026-12-08** (F-6676): J-5680 (F-6676, D-1330): discard-a-drawing verb and drawing school lesson built and merged (4532e28d), default off, restart-gated, not run live. Travis flips, in Nascence_Control_Panel.ps1: $env:NASCENCE_DRAWING_DISCARD = "1" and $env:NASCENCE_DRAWING_LESSON = "1" (the lesson also needs the existing draw hand, render and model dir). Grading row still unbuilt (own job).

- **2026-11-30**: J-5295 (F-6238): go-live env reaches Du and the draw row registers; no draw intent has arisen (0 draw-verb intentions, 3,308 trace rows since 11-23). Not a wiring fault; waits on intent arising or the school lesson (1e).
- **2026-11-28** (F-5870): J-4725 eye cost measured on idle hot lane: both vision seats about 3.5 s per image warm (qwen3.5:9b 228 prompt tokens, gemma4:12b 125); qwen3.5:9b 7/7 truthful, gemma4:12b invented a stripe or grey background on 3 of 5 synthetic images. Loaded-lane cost still unmeasured.

- **2026-11-27** (F-5865): J-4730 1b acceptance read: image_engine timings and 9.5 GB peak RAM already recorded (F-5865); contended-hub render still unmeasured, spawned as follow-up.
- **2026-11-21** (F-5554): 1a built flag-off (J-4729, commit e9a2580d on the drawing_hand worktree branch, not yet merged): core/drawing_hand.py shadow hand + draw family appended last in core/actions.py, NASCENCE_DRAWING_HAND default off, restart-gated. Next: 1b image_engine.

- **2026-11-21** (F-5498): J-4635 Phase 1 design note (no code; rulings D-0955..D-0959 folded in, re-read from the ledger 2026-11-21).

PROMPT (D-0955). What reaches the engine = his own subject words + a style tail built dynamically, not a fixed suffix. Layers: (1) subject: his clause verbatim, parsed like web_hand parses its term, hand declines a clause with no subject; (2) style tail: starts as the watercolour-plus-sepia default (so first pictures are coherent) and is REPLACED, not appended to, when he names a medium/manner in his own words ("in charcoal", "like a map"); the hand never rewrites his words, it only fills the tail slot he left empty; (3) every request stores subject, tail, tail_source (default|his), seed, cycle id in the sidecar JSON so grading can attribute quality to what he chose. No content filter (D-0957); no hint text anywhere that names the hand (world answers, never leads; how he learns it exists is the school lesson, below).

SCHOOL LESSON (D-0955). A new period, slot in core/school.py rotation (SCHOOL_SUBJECTS is a fixed list of 5 filling 225 min exactly, so adding a 6th changes the timetable arithmetic: either lengthen the window or make it a second slot of an existing period like practical_lesson does for nature). Recommended: second slot of the composition period, diegetic directive in the same channel practical_lesson uses, nothing acts for him; his later thought has to name the deed. Lesson content = how a subject plus a manner makes a picture, using his own earlier prompts as the examples. Needs the founder's pick on the slot (open question 1 below).

GRADING (D-0955, decoupled judge). Two separate readings, neither reaches Du: (a) the eye: a vision model describes the finished picture in words (qwen3.5:9b primary per D-0956 direction; J-4725 measures cost and accuracy, F-5498); (b) a grader from a DIFFERENT family than the drawer's prompt author compares his subject words with the eye's description and records match (subject present / manner followed / surprising). Output is a founder-side row in data/drawing_log.jsonl, never a score in his prompt. "Lessons that improve it" = the next school lesson picks examples from his own graded requests (best match and a miss), shown as pictures-and-words in the lesson, which is a consequence in his world, not a readout. Honest limit: a one-model description is fallible (F-5498: Japan-flag misread), so the grade is a noisy instrument; keep both texts and let the founder read disagreement.

DELETE (D-0958). Verb family draw gets a sibling `discard` (his own drawing only): sets sidecar deleted_at, moves the webp to data/art/_archive/ (founder-readable), removes the object from the study. Never unlinks. Count deletes per week against the D-0958 defeater (most of what he makes gone within a week).

OWN IMAGE ENGINE COPY (D-0959). core/image_engine.py (name chosen so it is not read as cross-project) with the three facts from the Antigravity script read 2026-11-21 (lines 327-362): Flux2KleinPipeline, transformer + VAE only in the worker, pipe(..., output_type="latent", guidance_scale=1.0, num_inference_steps=4) then pipe.vae.decode(latents.float32); VAE cast to float32 at load (line 337). Text encoder runs once per prompt in a separate stage and saves the embeds file. No import of, path to, or subprocess into C:/PantryManager; model path read from a flag/env, not hard-coded to that project. Single worker, queue depth and per-day caps, CPU lane, low priority, yields to Bonsai and CPU labs. Per-image time on one lane is UNMEASURED here (D-0959 defeater needs that measurement as the acceptance test).

PHASES INSIDE PHASE 1 (all flag-off, restart-gated, shadow first):
 1a shadow hand: core/drawing_hand.py + draw family in core/actions.py (appended LAST like lookup), logs would-be request and the assembled prompt to data/drawing_log.jsonl, renders nothing. UDMS dossier on core/actions.py first (hub file).
 1b image_engine copy + worker, tested only in a throwaway worktree against a tiny prompt, with timing recorded (acceptance for D-0959 defeater).
 1c render live behind a second flag after 3 days of shadow rows.
 1d eye read of finished picture (J-4725 first) and discard verb.
 1e school lesson (needs founder slot call) and the grading row.
Du is down: nothing here is verified by a run; every claim above is design or a read of code/ledgers.

OPEN FOUNDER CALLS left (not covered by D-0955..D-0959): (1) which school slot carries the lesson; (2) which model family is the grader (must differ from the Self model qwen3.5:9b; candidate gemma4:12b already vision-capable on :11433); (3) per-day render cap number (proposal: 3/day, queue depth 2).
- **2026-11-21** (F-5498): J-4636 eye audit done: vision-capable seats exist (qwen3.5:9b, gemma4:e4b/12b on :11433) but no production code path sends an image; a first eye needs a new call helper, a three-layer store and one seed-part helper, all flag-off and shadow first. One-model descriptions are fallible (bonsai-27b called a blue/red/yellow shape picture the flag of Japan), so keep them as perceptual record, never a grade. Live-load cost per image is unmeasured. See F-5498.

### What we have
Design only. Checked 2026-11-20: `core/drawing_hand.py` and `data/drawing_log.jsonl` do not exist; `core/actions.py` has no `draw` family (its only "draw" verb is the `door` family's, line 134). Idea I-0164 is the origin; the engine facts below come from Antigravity's PantryManager work and were read, not rerun.

### What we need
Founder answers to the five open questions below, then the Phase 0 evidence read (count and classify Du's draw/sketch intentions).

### What we're doing next
Wait on the founder's answers; Phase 0 is no-code. Nothing is queued to build.

## Open founder questions

1. **House style or his own?** Antigravity's watercolour-plus-sepia suffix gives coherence; his own words give authorship. Recommendation: his words only in the subject, house style as a default he can override by naming a medium.
2. **Eye before hand?** Ship the hand first with the "hung in the study, Travis reacts" stand-in (my recommendation, it is small), or hold the hand until the viewing node exists.
3. **Content limits.** Any rule on what he may draw (people, Travis) or is that left alone?
4. **Does he get to keep, delete, or destroy drawings?** (Permanence and loss are part of making things.)
5. **Reuse:** may Antigravity's PantryManager script be copied into `core/` as a base, or should Nascence get its own implementation with no dependency on `C:\PantryManager`? Recommendation: own copy, the pattern and fixes, no cross-project imports.

## What to measure when it is live

Requests per day, how many have a stated subject, how many he returns to (re-sketch, refer back in later thoughts), which subjects, and any use we did not design. A drawing request count alone is not success; reference back in later thoughts is.
