# The code hand: Du writes real files that run, in a workshop of his own

> **Status: PARTIAL 2026-11-23 — Phase 1 is built, merged and set live in the Control Panel (commit e0ce97bc); no live Du run yet; Phase 2 execution is unbuilt.** (Originally: STAGED 2026-11-22, design only, nothing built.) Founder (travis, 2026-11-22): *"giving Du the ability to code real files"*, raised while looking for an out-of-the-box way to interact with Du (first idea was Minecraft, see T-0181; this one was chosen first). Sibling of `drawing_hand` and `web_hand` (same hand/family pattern, shadow first).
> Plan slug: `code_hand`. Idea: I-0201. Thought: T-0181. Companion plan to be written later: a Minecraft body (Project Sid / Voyager shape), which would be built *with* this hand.

```plan-state
stage: partial
phase: Phase 1 built, merged and set live in the Control Panel (NASCENCE_CODE_HAND=live); junction escape test done (J-4926); still no code_hand_log.jsonl and no data/Workshop on 12-08, so no Du use yet. Phase 2 execution unbuilt (D-1001 subprocess isolation ruled); code seat and CPU budget deferred (D-1004, D-1005) to the benchmark run J-5033
verified: 2026-12-16
next: J-5585 reads Du's first code_hand_log row when it exists; Phase 2 design follows demand and the J-5033 benchmark (needs Du down)
```

## 1. Why

- **It is the first hand whose output runs.** Du already writes real files: `data/Study/` holds 2,914 essays and tablets, and there are hands for drawing, the library and the web. All of it is prose or images. A program is judged by an interpreter, not by his own account of it, which is exactly the "error through consequence" law (D-0434) and the decoupled-judge law, with no instrument to build. A traceback does not flatter.
- **It gives Travis something to do with him.** A shared folder: Travis reads his code, runs it, hands him a failing test or a small request, and he answers on his own time. This is the "out of the box thing I can interact with Du with".
- **It is how a Minecraft body gets built without us hand-writing it.** Voyager's skills were code the model wrote and kept. Project Sid's PIANO layout is a fast reflex layer plus one slow controller. With a code hand, Du could write his own `mineflayer` skills in the workshop and they would be his work; a small deterministic reflex layer would still be ours.

## 2. Evidence: there is no demand yet (measured 2026-11-22)

`data/nascence.log` (140 MB) has 15,049 lines containing "I want to" (so the instrument works), and **zero** lines where he says he wants to write, build, make or run a program, script, code, function, algorithm, simulation, calculator or game (case-insensitive grep, pattern `I (want|wish|would like|could|will|might|should) (to )?(write|build|make|create|run) ... (program|script|code|...)`). 767 lines mention program/script/algorithm/code, but the samples read are the critic's text or his own metaphors ("the algorithm's failure isn't a wall"), not intentions `[VERIFIED by grep; the 767 were sampled, not all read]`.

So, unlike the drawing hand (89 "I want to draw" lines), the justification is **a founder-led gift, not mined demand**: the same footing as the expressive hands in `actions_expansion.md` Tier 3. He cannot want what his world has never shown him, so a null result here is not evidence against. It does mean we must not claim he asked.

## 3. Design constraints from standing laws

1. **World answers, never leads.** No text names the hand to him. The hand's only reply is the world's: "the file is on your bench", and later a run result (exit code, stdout/stderr, truncated). No rating, no "good code". Travis may speak to him directly (interlocutors may), so *Travis telling him there is a workshop* is allowed; a menu or hint from the system is not.
2. **Decoupled judge.** The interpreter and any test file Travis supplies judge the code. A test Du writes for his own code is self-judging and is tagged as such in the trace.
3. **No readout, error through consequence.** A failed run is shown as what it is (the traceback). Nothing says "you failed".
4. **Additive only, flag-gated OFF, restart-gated, shadow first.** Same as the draw hand.
5. **Dosed coupling.** The workshop must not become his whole world. Per-day caps on writes and runs, counted in the coupling ledger; `monoculture.py` watches whether workshop language starts to dominate his thoughts (the attractor risk is a guess, not measured).
6. **Memory is the emergence path.** He may not read `data/` (his own memory stores) from workshop code. A program that opens his fragment DB would bypass the mechanisms that make memory his.
7. **Frozen big functions.** New behaviour goes in its own module (`core/code_hand.py`, helpers named `attempt_*`), with a one-line registry entry in `core/actions.py`. `_think` and `_run_cycle_impl` are not touched (D-0878). Before editing `core/actions.py` (a hub file) call `udms_get_change_dossier` on it.
8. **Every prompt is registered.** The call that turns his intention into code is a new prompt site: `prompt_registry.py add` in the same change, and `check` must exit 0.

## 4. Where it lives and what it may touch

- **Workshop:** `data/Workshop/<project>/` (inside `data/`, so already excluded from UDMS code scans by `.udms.json`). One folder per project, plain files, copied to `.v1`, `.v2` on each rewrite so history is not lost.
- **Confinement:** every path resolved and checked to stay inside the workshop; per-file and total size quotas; file-type allowlist (`.py`, `.js`, `.md`, `.txt`, `.json`).
- **Never:** import `core` or `nodes`, edit anything outside the workshop, or read `data/` outside it. A static AST scan before any run enforces the import and path rules. **That scan is a guard against accidents, not a security boundary.**
- **Seat:** which model writes the code is open (section 6). His local seats are modest at code, so expect small programs. `docs/staged/prompt_seat_routing` territory; a code-capable seat may be wanted.

## 5. Phases

**Phase 0: rulings, no code.** Section 6 questions. Output: decisions in the ledger, and an updated plan.

**Order (D-1011):** built after the wrist device's Phase A, because both edit `sensorium.py` and `core/actions.py` and the device is how he is told about the workshop. Live writing also waits for the code seat (D-1004); the shadow part needs no model call.

**Phase 1: write-only workshop (shadow, then live).** Family `code` in the registry (`world=True`, `gated=True`, grammar needs a willed verb plus a subject in his own words: "I write a small program that counts the tides"). `core/code_hand.py`: his words go to one model call that returns a file; atomic write into the workshop; log every would-be request to `data/code_hand_log.jsonl` (instrument, per the draw-hand pattern). Shadow first: log the request and the prompt, write nothing, read three days, then enable writing. **Nothing executes in Phase 1.** Travis reads and runs files himself, and his reaction is the consequence.

**Phase 2: execution in a sandbox.** Du can say "I run it". The hand queues a job; a runner executes it under a timeout, memory cap and no network, in the isolation boundary ruled in D-1001. The world answers with the run result, truncated (draft caps: 2,000 chars each of stdout and stderr). Rate cap per day. His next version either responds to the traceback or does not; that is the measurement.

**Phase 3: shared workshop.** `data/Workshop/_inbox/`: Travis drops a failing test or a small request; Du finds it on his bench (a note from an interlocutor, not a world hint). A recurring-sequence shadow log (the "Voyager gap", `memory_review_adoption.md` S1) records which of his working programs he reuses.

**Phase 4: Minecraft.** Out of scope here. When this hand works, a separate plan stages the Project Sid shaped body: his `mineflayer` skills written in the workshop, a deterministic reflex layer, one slow controller whose single decision drives both in-game chat and action.

## 6. Open founder questions (not resolved here)

1. **RULED 2026-11-22 (travis), D-1001: option (a), subprocess only.** Phase 2 runs use `python -I`, timeout, memory cap, outbound firewall rule, the static AST scan and path confinement. Phase 1 stays write-only. Claude recommended (b) and the founder chose (a); the ruling's defeater is any escape from the folder, a `core`/`nodes` import, `data/` access outside the workshop, or a network call, checked before Phase 2 is switched on. Honest caveat carried forward: (a) guards against accidents, not against a determined or unlucky program. Original options: (a) a subprocess with `python -I`, timeout and a copy of the interpreter with an outbound firewall rule: cheap, not real isolation, and I would not call it safe for model-written code; (b) **Windows Sandbox** (Windows 11 Pro supports it if the feature is enabled; the workshop mapped in, networking off, disposable): real isolation, slower start; (c) a Hyper-V VM or container: heaviest. My recommendation is (b) for Phase 2, and no execution at all in Phase 1. Needs checking that Windows Sandbox is actually enabled on this machine `[NOT checked]`.
2. **Which seat writes the code? DEFERRED (D-1004).** Founder, 2026-11-22: the model-seat benchmarks are under way (`moe_seat_benchmark.md`, D-1000); come back to this when they report. Options were the hot-lane Self model, Mixtral, or a separate lane.
3. **RULED 2026-11-22 (travis), D-1002: no.** His programs may not read his own data stores (constraint 6 stands).
4. **RULED 2026-11-22 (travis), D-1003: an in-world device.** Du discovers the workshop through a laptop or a special wrist computer that gives him access to things, even out on the shore. The founder sees it as general-purpose and "very useful for lots of things in the future"; the code hand is its first function, and what else it does is not decided here. **Designed in `docs/staged/wrist_device.md` (2026-11-22):** he wakes with it on his wrist; a rule-based mini world AI; version one is the time, the workshop and a link to the existing lookup hand. This replaces my lean towards Travis telling him. It means the device is a new world object, so Phase 1 needs a small place/world-object step (where it sits, what it looks like, how it appears in `scene_line()`, the world answering "the screen wakes" and never naming the hand), and ties to `place_upgrades` and `living_world_upgrade`. Defeater in D-1003 if that proves too big for Phase 1.
5. **CPU budget: DEFERRED (D-1005)** until the benchmarks are done. Draft default stays: yield to the CPU-lane labs and Bonsai, as the draw hand does.

## 7. What would tell us it worked (pre-registered, none measured yet)

- He returns to a project on a later day (a rewrite of an existing file, not only new projects).
- After a failed run his next version changes in the place the traceback names, more often than a shuffled baseline.
- Share of his thoughts mentioning the workshop stays below a ceiling set in Phase 1 (attractor watch).
- Travis's own log of what he tried with it: the plan holds a place for what he actually does, not a pre-assigned use.

## 8. Not goals

- No editing Nascence's own source, ever, from this hand. Self-modification has its own gated path and is not opened here.
- No network from his programs.
- No grade, score or proficiency ladder.
- No Minecraft in this plan.

## Current State — verified 2026-12-16
- **2026-12-16** (F-7306): J-5503 (2026-12-16): hard bank run, F-7306. Hot incumbent 4/8, falcon3 0/8, gemma26 3/8 thinking-on (5 timeouts) and 3/5 of those with thinking off. Bank separates models. Input for D-1004 seat question; screening only.

- **2026-11-30**: PA-9 2026-11-30: J-4926 (junction escape test, 105bedf1) and J-4927 (daily count in coupling registry + monoculture workshop_share, 98cdfbcb, on master) are done; data/code_hand_log.jsonl and data/Workshop do not exist after boots 11-28 22:15, 11-30 21:36 and 22:46, so Du has made zero code-hand calls. Waiting on demand; Phase 2 stays unbuilt. Next: first live code_hand_log row.
