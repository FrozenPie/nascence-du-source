# Travis in the world: a place of his own, a map to walk it, deeds Du can witness, scenes Du can remember (draft 2026-12-12)

> **Status: DRAFT.** Nothing is built. From the founder in chat 2026-12-12 after the 08:28-08:29 composer sequence (wood, water,
> tea, fire; F-6952). Related: [memory_levels_plan](../plans/memory_levels_plan.md), [wrist_device](wrist_device.md),
> [maker_hands](maker_hands.md). Job J-5967 (outdoor wording for action lines) is the small first slice of section 3.

```plan-state
stage: built
phase: slices A-C built and on in the launcher (restart owed); slice D built on a branch, not merged
verified: 2026-12-12
next: Founder go to merge slice D (J-5972, commit c6266c9d, branch claude/cool-torvalds-62b688); first boot with NASCENCE_TRAVIS_BODY=1 (set in the launcher)
```

## 0. What the founder asked for

1. Travis does not follow Du. He stands in one place; Du may walk away, or come and talk.
2. The composer gets a way to move Travis, ideally a clickable map that also shows where Du is.
3. The action buttons make Travis's body in the sim do the task, so it is a deed in the world, not a state change plus a line.
4. If Du was in the room, he remembers Travis doing it.
5. A gist is a box of about 10 snapshots written as a scene, linked to the world events of the same time, limited to what Du knows or
   has found out by looking.

## 1. What already exists (searched 2026-12-12; read, not all run)

- **The buttons already change the shared world.** `core/companion.py` `perform_action` (line ~770) uses the same resource rules Du's
  hands use (woodpile, barrel, kindling, matches, kettle) and queues an event for Du's next idle tick through `_emit`.
- **Travis has no place.** Presence is one inferred boolean (`is_present`, activity within a window, D-0366). The ambient line is "Travis is
  here with you ..." worded only by Du's location (`presence_line`, `core/sensorium.py:1347`). So he is wherever Du is.
- **There is an outdoor-wording mechanism, but actions do not use it.** `_emit(..., outdoor=...)` is chosen at delivery from Du's location
  (J-2939). Only arrive and leave pass an outdoor wording; all action events deliver the indoor text (F-6952).
- **Places have coordinates.** `core/sensorium.py:371` holds positions for shore, garden, wood; `core/world_place.py` and
  `core/world_displacement.py` exist. Not read in detail.
- **The composer is a tk window** (`scripts/du_composer.py`) with a presence toggle and six action buttons. It shows no replies and no map.
- **Gists exist.** `memory_levels_plan`: abstraction-first memory, a gist links to gated source fragments; `memory_levels.commit_gist` is the
  demotion path. Phase 1 live; the drift shadow is paused (F-6917). A gist today links to episodic fragments, not to a bounded scene of snapshots.

## 2. Slice A: Travis has a place

Travis holds a location (one of Du's places) and is perceived only by someone in that place, or by a sound that carries. Du sees "Travis is
by the hearth" only when he is there. Leave and arrive stop being a door and become walking. Open point: what Du senses from elsewhere (a voice
over the wind, smoke), and how a message typed in the composer reaches Du who is far away.

## 3. Slice B: deeds are done by Travis's body

Each button becomes a deed performed at the right place: the fire is lit at the hearth, so Travis must be at the hearth. Tea waits for the fire (the
08:28 kettle on a cold grate, F-6952). A deed sets a witnessed event only for those in range. The narration is written once, in the form each
witness would perceive (inside, outside, heard through a wall).

## 4. Slice C: the composer map

A map of the places with Du's position and Travis's. Clicking a place walks Travis there (taking time). Travis-side only: the map is a tool for the founder
and is never fed to Du (no readout, D-0434).

## 5. Slice D: scene gists

A scene gist is a box of up to about 10 snapshots from one stretch, written as a short first-person scene, linked to world events from the same period that
Du perceived or learned by looking. A witnessed deed of Travis's is a snapshot with provenance "witnessed". Built on `memory_levels`, additive, not a new store.

## 6. Founder answers (chat 2026-12-12) and what is still open

Answered:
1. **Sound and sight from inside.** Du hears Travis moving about, a scrape that could be the kettle when tea is made, and smells and sees smoke from
   the fireplace. If Travis fetches wood or water from outside, Du sees him go out, fetch it and come back in to the fire.
2. **Messages reach the garden.** A composer message reaches Du in the garden from the study ("I could open the door and talk to him"). If Du is further
   away he hears a distant voice calling his name from the cottage. The composer must say when a message was not heard because Du was too far away.
3. **Snapshots hold what Du saw and sensed, plus his own words.** The own-words part may be written by a sleep routine that builds the scene gists.
4. **Travis's body fades slowly the longer he is inactive** (replaces the inferred present/away switch; see 7 for the open edge).

Ruled by the founder in chat 2026-12-12 (both were the recommended defaults):
- **Block or wait:** Travis never cancels or interrupts a deed Du is in the middle of. A call is heard but is only a percept. If both want the same object,
  whoever started first finishes and the other's button reports "busy" (the way Du's own second deed already does).
- **Fade, Du's side:** the sounds and smell weaken as Travis fades. At the end he is simply not there: no leave event, no message. This replaces the 30 minute
  inactivity window (`window_s` 1800) and the arrive/leave events.

First build (founder: "safe and straightforward", start now): slices A and B only, behind a flag that defaults off, additive to `core/companion.py`; map
(slice C) and scene gists (slice D) follow once A and B have run.

## 7. Not yet checked

How Du's own movement and place changes are stored; whether `world_place.py` already models routes; the gist writer's inputs; the cost of a scene gist
on the idle prompt. Each needs reading before the design is fixed.

## Current State — verified 2026-12-12

- **2026-12-12**: J-5972 read-first findings (2026-12-12). (1) Gists: memory_levels._commit_gist stores a level-1 fragment and memory_links 'distilled_from' rows to source FRAGMENTS; memory_lint's stranded/dangling/orphan queries join memory_links with NO link_type filter and count origin='gist' without links, so a scene gist must link only fragment-to-fragment in memory_links, use its own origin (not 'gist'), and put non-fragment world-event links in memory_edges (built for that, observe-only, kinds open). (2) What Du perceives: core/percept_ledger writes data/percepts_by_moment.jsonl (switch percept_ledger is ON live: 6.4k rows, 2.1k moments; families scene/sound/hand:look/smell/thermal/told, each with mid, fid, place, earned, asked). A world event id = the moment id mid. (3) The witnessed Travis line (companion.consume_witnessed_event) goes straight into the seed and is NOT noted in the ledger, so a witnessed deed leaves no percept row today; slice D notes it (family witnessed, earned) under its own flag. (4) Sleep: shadow_distill runs in the sleep branch of inner_monologue_node just before memory_lint; scene builder goes beside it as one helper call (_think frozen). (5) Section 7 settled: Du's moves are in place/spatial percept rows (place field); no route model needed; gist writer inputs are fragment rows; own-words needs a model call, which is staged not live.
- **2026-12-12**: J-5971: slice C built behind NASCENCE_TRAVIS_BODY (default off): core/companion_map.py (pure layout, hit-test, walk plan and duration), walk_start/walk_advance in companion_body, walk_to in companion, a walk bridge message, tk map in du_composer.py. Founder-only: reads room_state.json and companion_state.json read-only, nothing reaches Du; Du perceives only door events and Travis current place. Test scripts/_test_J-5971_composer_map.py FAILS=0. Flag stays off, founder holds the flip (add NASCENCE_TRAVIS_BODY=1 to Nascence_Control_Panel.ps1, restart owed). Tk window eyeballed headless only. Slice D not started.

- **2026-12-12**: Built slices A and B (J-5970), commit on branch claude/goofy-wilson-ecd498: core/companion_body.py (place, 3h fade, body-event rendering by Du's place, message reach), hooks in core/companion.py, bridge reach check in scripts/run_nascence.py, composer shows 'not heard'. Flag NASCENCE_TRAVIS_BODY=1, default off, not in the launcher: founder holds the flip (add $env:NASCENCE_TRAVIS_BODY = "1" to Nascence_Control_Panel.ps1, restart owed). Test scripts/_test_J-5970_travis_body.py FAILS=0. Slices C and D not started. Tea refuses on a cold grate rather than queueing. Du's own deeds are instantaneous in code so first-started-wins is only enforced on Travis's side.
