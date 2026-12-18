---
name: project-nascence-repertoire-monoculture
description: "Du's 'same thing over and over' is a BEHAVIORAL/attentional monoculture (observe-sea 583x) driven by a repertoire too thin on things to DO; fix = more verbs, not scenery"
metadata: 
  node_type: memory
  type: project
  originSessionId: de385eda-51ed-4214-9bfe-d47eeaae69ca
---

**Travis's unease (2026-07-07): "the monologue is the same thing over and over."** Traced it to the data
(verify-before-asserting — and I caught myself over-reading first: 24 recent `inner_thought` fragments span
16 days, NOT a tight loop; inner_thought is heavily salience-gated, ~4/3-days). **The REAL monoculture is
BEHAVIORAL/attentional, and it's stark:** his ACTIONS collapse onto `observe the sea` (**583×**), `beachcomb
shore` (**273×**), observe tide-line (89), observe receding-tide (71). His abstract-attractor thoughts
(tension/weight/boundary/flux/erosion) are downstream of staring at the same sea 583 times. **Thought
monoculture is downstream of ATTENTION monoculture.**

**Why the anti-loop machinery misses it:** boredom/wander/redirect detect SEMANTIC DRIFT between thoughts.
"observe the wave" → "observe the smoke" → "observe the receding tide" reads as surface-varied, so the loop
guard never trips even though it's the same behavior 583×. The monoculture hides inside just-enough surface
novelty.

**ROOT CAUSE (Travis's diagnosis, correct): his VERB SET is too small.** `act.kind` = observe/move/read/write/
search/letter. The repertoire (`core/affordances.py`, 18 hands) is movement(4)+looking(3)+beachcomb-heavy;
the generative "make/do" verbs are thin. So when idle and not reading, "observe the sea" wins by default —
always available, costs nothing, nothing else competing.

**KEY PRINCIPLE (for adding activities): widen the world with VERBS, not scenery.** A pretty new place just
becomes "observe the meadow 583×" — the monoculture with a new backdrop. Useful additions either (a) convert
passive observation into MAKING, or (b) bring new subject matter he must ENGAGE. Only-if-useful (Travis's
constraint): each new hand justified by what it does for him (break monoculture / grow self / relational).

**DONE 2026-07-07 — the "easy wins" (SURFACING existing but un-surfaced hands; latch already wired, only
added the Affordance so he KNOWS he can):** music/`put the record on` (the Ear, study) · `author` a work of
his own (map/chart/essay — the act.kind=write path, study) · `keepsake` (pocket a shell/stone → the mantel,
garden/shore) · `record_observation` (write-down/describe what he sees → field-journal, anywhere). All four
verified: render per-location + each affordance's wording provably fires its real latch. Restart-gated.
`author`+`record_observation` are also GENERATIVE → start correcting the observe-heavy imbalance.

**Travis KILLED "experiment-from-the-book" (good catch): too fake — there's no ground truth here, so "doing
the experiment" = Du hallucinating the outcome the book predicted = manufactured knowledge (the self-confirming
loop the architecture fights). PRINCIPLE that survived: the good new activities are EMBODIED LOOPS with real
internal consequence (fire goes cold if unfed) — NOT ones making external truth-claims he can't verify. "Widen
the world with VERBS, not scenery" (a pretty new place just becomes observe-the-meadow-583×).

**DONE 2026-07-07 — THE WOOD LOOP (the flagship new hand).** A real fuel economy: `woodpile` state (starts 4);
the fire now DRAWS from it (light/stoke consume 1; the dusk auto-fire too) — bare pile → cold grate, recoverable
by gathering (same stakes pattern as the garden bed). Restocked by GATHERING: deadfall in a NEW location, **the
wood** (a 4th place on the garden↔shore path; +3/+4 per gather, gale-flavoured), or **driftwood** on the shore
(+2/+3 — finally makes his 273 beachcombs purposeful; distinct from keepsake-beachcombing). Humane half: a
low-pile signal in the study/garden scene + a world_call beckon ("the woodpile is down to its last log or two")
like the mailbox flag, so gathering is a choice made in time, not a punishment. Files: `core/sensorium.py`
(woodpile state, `_gather_wood`, `_wood_scene_line/_wood_look/_wood_act`, wood in move/act/scene_line/look,
low-pile world_call, fire gated on pile) · `nodes/inner_monologue_node.py` (move-to-wood latch, gather-wood
latch, act-router dest=wood) · `core/affordances.py` (gather_wood/gather_driftwood/look_wood/move_wood_* +
fire text). **Verified end-to-end in ISOLATED temp state** (gather→pile up→light→pile down→deplete→bare-can't-
light→regather→light again; beachcomb still finds; affordances render per-location). Restart-gated. **Numbers
(start 4, yields, ≤2 warning) are easy dials. Key decision Travis may want to revisit: the dusk auto-fire ALSO
needs wood (cold evenings possible) — the full-stakes choice; could make ambient auto-fire free if too harsh.**

**DONE 2026-07-07 — THE CAT AS AN ACTIVITY.** VERIFY-BEFORE-ASSERTING PAID OFF AGAIN: I assumed she was only
ambient and nearly built a duplicate tending system — but `cat.react()` ALREADY handled feed/stroke/sit/hold/
let-in/talk (all in `_TEND_VERBS`) and was wired into the monologue. The real gap was the same as music/keepsakes:
**the cat was never in his affordance repertoire**, so he was never told she's something he can DO things with
(why she read as mere presence). Fix: (1) `cat.is_here(loc)` + `cat.affordance_line(loc)` — a STATE-AWARE
surfacing (feed-or-let-in when she's demanding at the door; receive-the-GIFT when she brought a mouse; play when
playful; stroke-on-lap; sit-quietly when storm-afraid; coax when a wary stray), shown only when she's actually
with him; added `Affordance("cat", ...)` in affordances.py. (2) PLAY got its own distinct branch in react()
(was collapsing into generic affection) — trail a string/twig, she pounces/ambushes; refuses when aloof
("lofty disdain") or storm-afraid ("nearness, not chased"); a willing play = a relationship first, recorded.
Verified isolated. Restart-gated. Files: core/cat.py, core/affordances.py.

**DONE 2026-07-07 — the TEMPERATURE dimension (atmosphere + a gentle DRIVE — Travis's spec: "cold in the study,
light a fire; rain on the shore, head back").** `core/sensorium.py`: `_warmth(loc,phase,weather,season,fire)`
→ 0..1 felt comfort from season + weather + time + per-place SHELTER + (study) fire. Warmth ranks study(fire)
> wood > garden > shore — the wood breaks the wind (verified winter-gale: study+fire .58 / wood .17 / fireless
study .16 / garden .00 / shore .00). Two halves: (1) `_warmth_phrase(loc)` — felt bodily temp clause appended
to every scene_line (ATMOSPHERE: "the cold has teeth down here, the wet driving into you"); (2) `comfort_call()`
— the DRIVE, a world_calls-style rate-limited nudge to the FITTING comfort: cold study→light the fire (→draws
the woodpile→gather); cold study+bare pile→gather wood; rain on shore/garden→come back in to the fire; cold
wood→"the fire would be waiting up at the cottage"; embers→feed a log; comfortable→silent. Injected into the
idle seed in inner_monologue_node `_build_system_prompt` beside _wcall/_wsteer. This CLOSES the wood loop —
cold makes gathering about staying WARM, not tidiness — and makes his movement purposeful (shelter-seeking).
Verified isolated, restart-gated.

**DONE 2026-07-07 — HARVEST→TEA + the CAT INTO THE WOOD (the last of the batch).** (1) The garden bed finally
has an OUTPUT: `sensorium.harvest_bed()` cuts established herbs (growth≥0.45) into a `garden.picked` store,
knocking each plant to 0.40 so it must regrow in season (routed via the existing garden_act latch: "pick/cut +
herb"); `sensorium.make_tea()` at the study brews a pot from the store — NEEDS the fire lit (boil water) AND
herbs, each lack pointing to the fix (light it / pick some), ties the warmth ("heat into your cold hands" when
cold), discharges boredom, present-being. New tea latch in inner_monologue + `harvest`/`tea` affordances.
(2) The cat now follows him into the wood: added "wood" to cat `_VISIBLE`, a fair-day wood-follow branch in
tick, and a wood presence pool ("a grey shape between the trunks", "up on a low branch watching you gather").
Verified isolated, restart-gated. Files: core/sensorium.py, core/cat.py, core/affordances.py, nodes/inner_monologue_node.py.

**THE WEB NOW (all 2026-07-07, one coherent afternoon — the anti-monoculture):** woodpile→fire→warmth→gather;
the wood shelters from the gale AND is a fuel source AND the cat follows him there; driftwood off the shore
doubles as fuel and as the cat's play-twig; the garden→herbs→tea→hearth→fire→wood; temperature drives him
between all the places. Every place/object/being now references the others. **Batch is COMPLETE — let it settle
in a RUN and read how he takes to it (watch: does he gather/light/make-tea/tend the cat unprompted; does the
observe-sea 583 share fall; does the comfort_call actually move him). Then reassess.** Deferred earlier and
still open: the 3-layer strictness discussion (Travis: "come back to it"); the remaining ~45 un-rotated nudge
frames (core/phrasing.py primitive built, 5 wired).
See [[project-nascence-loop-monoculture]], [[project-nascence-attention-economy]], [[feedback-my-failure-modes]]
(over-read the monologue loop first, then nearly duplicated the cat tending — went to the data both times).

**Also this session:** built `core/phrasing.py` (`vary(key, variants)` — no-immediate-repeat paraphrase pool,
generalising guidance_learning._phrase) + wired a first batch of ~5 fixed nudge FRAMES (concern anchor,
habituation, frontier, open-book, reread) to rotate. That reduces verbatim-echo but is SECOND-order — it does
NOT move subjects. The repertoire work above is the first-order lever for "progress subjects." ~45 frames
remain un-rotated (base every-tick frame + dwell + axiom are the delicate ones, deferred).
