---
name: project-nascence-cat-overhaul
description: "The cat overhaul (2026-09-05, T-0050 → docs/staged/cat_overhaul.md) — both cats (grey companion + distant black cat); audit found half her life locked behind a name never given, vending-machine tending, no body/food/legs, adapter mis-placement; founder decisions D-1..D-4 open."
metadata: 
  node_type: memory
  type: project
  originSessionId: 649d6850-8558-4e13-8930-38ac5b6da170
  modified: 2026-09-05T07:59:55.193Z
---

**The cat overhaul** — founder ask 2026-09-05: "bring it up to date and then take it into the future also. Both of them" = the grey companion (`core/cat.py`, 2026-06-24) AND the distant black cat (founder's own second cat, `cat.py:629+`). Plan: `C:\Nascence\docs\staged\cat_overhaul.md` (STAGED, design only). Findings F-0879..F-0886.

**Headline facts (verified 2026-09-05):** phase `kept` for 73 days, never named → everything gated on `companion` (felt_note/FELT corpus, blink, silent meow, gone_missing arc) has NEVER fired. Tending fires 33-73×/day off bare `she/her` + `hold/approach` on 23 distinct lines; bond capped 1.0. She has been "hungry" 52 h while stroked ~110×; no cat food exists in provisions (feeding conjures a meal — same leak class as matches, F-0877). She teleports (no legs), has no hunger/energy/warmth budget, no age, no death. `life.py:876` adapter maps lap/desk/mantel/shore/wood → "garden". 436 immortal zero-clarity cat traces (2027-clock IDs from a test) in world_traces.json. Black cat: 345 sightings, absorbed as metaphor, zero naming pressure.

**Part C — SOUNDS (founder direction, 2026-09-05 second pass):** "pin sounds to the cat, then Du one day can call the cat; it can hear birds and react; stop the cat interacting as much so Du must seek her out." Design in the plan: her voice as Sound-Space spokes fired from her state and CARRIED by 3D position (`propagate_historical_acoustic_event` exists; sole caller is the storm-surge sound, F-0888); her ears on `life.sounds_active` + the gate latch + Travis; `call` split out of the tend verbs (F-0887: today calling = stroking) into a hand whose answer comes back as sound first, then her legs; the NAME becomes a learned sound with range (what makes it needed, never asked); availability cut to ~a third of his waking hours, seeking = look/listen/go. D-5/D-6 held in the doc, not opened (founder: "not yet"). **C1 BUILT 2026-09-05 in SHADOW (F-0889):** `core/cat_sounds.py` + `cat_content.SOUNDS` + 8 points/rates/`_sec_cat` in soundscape.py + hook in `cat.tick()`; ledger `data/cat_sound_ledger.jsonl`; flip with `scripts/life_flags.py cat_sounds on` (hot). Restart-gated; NOT committed; percept-rail lines for the new keys are a flip-time job (J-0633).

**Why:** the cat is the "individual precedent" the whole Living World is modelled on ([[project-nascence-living-world-upgrade]]), R1 of [[project-nascence-capacity-to-commit]] is her name, and she is 5-12 % of his idle thought.

**How to apply:** don't build the body/tom/mortality before D-1..D-4 are ruled (naming deadlock, her mortality, the tom + kittens, real cat food via the write fence J-0610). Fix-now jobs (adapter mapping, dead traces, HUD, trigger narrowing, recency exclusion) need no ruling. Protected: founder's shape (chosen stray, his name, no LLM, her mood decides, quirks, firsts, house voice), the 08-18 four fixes, the 08-28 location gate. See [[project-nascence-dosed-coupling]] for how her reads should be dosed, [[project-nascence-world-store-write-fence]] for the food object.
