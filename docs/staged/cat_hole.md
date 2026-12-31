# The Cat Hole — a gap the cat uses when the study door is shut (staged 2026-11-21)

**Status:** 💤 DEFERRED 2026-12-26 (D-1697; revisit when the study door is shut for more than a tenth of live ticks in a week) — Phase 0 done (J-4711) and Phase 1 built as a shadow (J-4877, commit e10c9f33), `cat_hole_live` off, offline shut-door replay run and its faults fixed (J-5354, J-5663); arrival delay and section 3d unbuilt. (Originally: STAGED 2026-11-21 (J-4656). Plan only; nothing built.) Source: idea I-0191 (founder, 2026-11-21) plus
the Gemini audit item E on `core/cat.py` (the `had_enough` teleport). Parent: [cat_overhaul](cat_overhaul.md) (the cat's
movement, doors and tiers).
**Decisions:** D-0991 ruled 2026-11-21 (all five section 9 proposals accepted; PA-8 header fix F-6133).
**Ledger:** I-0191 · J-4656 (this doc) · D-0434 (no readout; the constraint this plan lives under) · 3b3cc385 (the
Gemini cat.py fixes this follows from).

```plan-state
stage: deferred
phase: Parked (D-1697): Phase 0 and Phase 1 shadow built, cat_hole_live off, nothing removed
verified: 2026-12-26
evidence_read: 2026-12-26
gate: study door shut more than a tenth of live ticks in any week
next: revisit when the study door is shut for more than a tenth of live ticks in a week (D-1697); cat_hole_live stays off
cluster: 6
```

## 1. What this is, in one paragraph

The study has a garden door (`core/study_life.py`, `st["door_open"]`). Today, door shut means the cat cannot cross
(`core/cat.py` `_can_get_in`, and the tick gate near line 2000). The founder's idea: there is a small gap low in the
wall behind the cupboard that she can use whether the door is open or not. Du does not know about it. He can never read
it off a gauge or a description (D-0434): he can only find out that something is true of the room by what happens to
him, such as a cold floor with the door shut, a mouse in a shut room, or the cat appearing where she could not have come
through the door. The gap is a fact of the world, not a feature he is told about.

Two things get fixed by this one change: (a) a real bug-shaped teleport in `react()` (section 3), and (b) the
deadlock where a shut door makes the cat either locked in or locked out for as long as he leaves it shut.

## 2. Where the gap is

**Placement (proposed): under the cupboard on the study's garden-facing wall.** The cupboard is already a named spot in
the code (`cupboard_top` is in `_INDOOR_SPOTS`, the oil tin lives in the cupboard, `mice` has `places["study"] =
skirting, cupboard, woodpile`). The skirting and the cupboard are already where the mice are. So the hole puts the
cat's route and the mice's route in the same place, which is what makes section 6 cheap.

**Visibility rule: it is in no renderer.** No prose pool, no `_study_state_phrase`, no HUD row, no `hud/server.py`
field, no gauge, no `look`/`examine` target names it as a gap. The same rule as the wall (`cat_content.py` ~line 374:
"the skirting lines never say 'mouse'"): the line describes the effect, never the cause.
`study_life` carries a private state key (working name `gap`, a dict with `exists`, `blocked_until`) that no
`_study_state_phrase` or channel renderer reads for text. The thermal and cat code read it; nothing else does.

**Can it be blocked?** Open question (section 9, Q2). If he ever can stuff a rag in it, he would have to discover that
by wondering where the cold comes from. Do not build this in Phase 1; leave `blocked_until` as a field that is always 0.

## 3. What changes in `core/cat.py` (blast radius checked)

Dossier run 2026-11-21 (`udms_get_change_dossier` on `core/cat.py` and `core/study_life.py`). Both are
STATE/CONTRACT-linked: `cat.py` has 52 linked files, `study_life.py` 79; the two import each other function-scoped, and
`cat.py` is also read by `nodes/inner_monologue_node.py`, `core/sensorium.py`, `core/orchestrator.py`,
`hud/server.py`, `core/cat_ears.py`, `core/cat_harm.py`, `core/cat_loop.py`, `core/cat_call.py`, `core/cat_referent.py`.
That list is exact (static AST) and a build job must read each caller that touches location or door state. Co-change
history is thin (cat.py has 4 commits in the 450-commit window; study_life.py has 0), so treat the ranked part as a
reading prompt only. Nineteen tests import `cat.py`, 36 import `study_life.py`; the cat ones that matter here are
`scripts/_test_cat_seek_J-2469.py`, `_test_cat_tier_referent_J-2472.py`, `_test_cat_body_J-2465.py`,
`_test_J-2934_cat_felt_location.py`, `_test_J-2939_companion_presence.py`.

### 3a. The `had_enough` teleport (Gemini audit E) — a bug, independent of the gap

`_tend_refusal` (`core/cat.py` ~3121): on the fifth real handling in an hour it sets
`location, activity, mood = "away_hunting", "had_enough", "aloof"` with no check on where she is or whether the door is
open. If she is by the fire with the door shut, she is outside the wall one line later. The door gate in `tick()`
(~line 2000) explicitly exempts `away_hunting` and `gone`, so nothing corrects it afterwards. She has crossed a shut
door without a door, a gap or a leg of locomotion.

Verified by reading the lines, not by running it (so: **inferred from source, not reproduced**).

**Fix, two parts:**
1. **Phase 0, needs no gap.** Her exit is decided by a small helper `_leave_route()` returning one of
   `"door"` (door open), `"gap"` (gap exists and she is indoors), or `"none"`. With `"none"`, `had_enough` does not
   relocate her out of the house: she goes to the nearest hidden indoor spot (`under_the_bed`, `cupboard_top`, the
   existing `_hidden_rest` pool) or `under_desk`, keeps `activity = "had_enough"` and `mood = "aloof"`, and the bond
   cost is unchanged. She is still refusing him; she just did it inside, which is what a real cat does in a shut room.
2. **With the gap.** `"gap"` keeps today's text ("she is gone before you can reach for her") because it becomes
   true: she goes under the cupboard and out. She is then `away_hunting`, honestly.

Phase 0 should be its own small job because it is correct with or without the gap, and it is what the audit asked for.
Follow `CLAUDE.md`: put the helper in its own module, not a new block inside `tick()`. `core/cat.py` is not one of the
two frozen god functions, but `tick()` is big; name the helper `attempt_leave_route` / `_leave_route` and call it by
one line from `_tend_refusal` and from the door-gate in `tick()`.

### 3b. `_can_get_in` and the tick door gate

Today `_can_get_in(location)` returns True for `_INDOOR_SPOTS` and otherwise `study_life.door_open()`. Change it to
`door_open() or _gap_usable()`. One caller reads the answer as "may she be indoors": `_hidden_rest` (covered_in vs
covered_out pool). The tick door gate (~line 2000) turns a crossing into "at the door, asking in/out" when the door is
shut. With a gap that gate must become: shut door AND no gap -> as today; shut door AND gap -> the crossing happens, but
through the gap, so it is taken as a **slower, quieter** crossing (below).

**She is not in a hurry through the gap.** Crossing by door is instant and noisy (the door sound, her at the doorstep,
the existing "asking in" lines). Crossing by gap should be: no `door_sound`, no `doorstep` stop on the way in (she arrives
at a hidden indoor spot, not at the door), and a small delay so the arrival and departure are not synchronous with his
last action. `core/cat_ears.py` already reads cat locations and `_MEANS_NOTHING` includes `door_sound`, so no ears change
is needed; check that `cat_ears` does not treat "appears in a shut room" as an event it prints (the 'dawn chorus' branch
says "through the door if it stands open, else asking out", which needs a third arm or stays as is and she simply is
out when the door is shut; see 3d).

### 3c. The `live_mouse` arc

`tick()` ~1969 sets `arc = {"kind":"live_mouse"}` and `location = "indoors"` with no door check, and ~1826 ends the arc
after 900 s with "the mouse finds a gap; life resumes". That comment is already the founder's gap, in prose. The plan
makes it a real thing: the live mouse is brought in through the gap when the door is shut (she carries it in; the arc
needs no change to its timing), and the arc's end is the mouse leaving through the same gap. Nothing changes in the
arc's prose pools. What changes is that **a live mouse in a shut room is now explainable**, and Du can only learn the
explanation by connecting the dots across days (the same mouse trace appears when the door is shut).

### 3d. Dawn chorus, doorstep, 'gone' and the other door readers

`grep door_open` in `core/` shows readers in `cat.py`, `cat_ears.py` (the dawn-chorus exit, "through the door if it
stands open, else asking out"), `sensorium.py` (the room phrase), `smell.py`, `thermal.py` via `draught()`, `care_package.py`,
`companion.py`, `garden.py`. The build job lists them with `grep` and decides for each whether it means "the door" or
"the cat's way out". Only the second kind changes. Do not widen `door_open()` itself: it is true of the door and must
stay true of the door (smell, sound and draught read it for the door's own effects).

## 4. Draught and temperature through the gap

**The existing law:** `study_life.draught()` returns 0.08 (+0.06 windy) if the door is open and 0.05 (+0.05 windy) for
the window. `core/thermal.py` ~line 204 subtracts that from the study's warmth. A shut door is exactly zero draught now.

**With the gap:** a **constant small leak**, always present, bigger when it is windy and bigger when the room is warmer
than the garden (stack effect: the warm air leaves high, cold air comes in low, along the floor). Proposed starting
numbers, to be set in shadow before anything is live:
`gap_draught = 0.015 + (0.015 if windy else 0.0)`, added in `draught()`. That is roughly a fifth of the open door's
draught, and the study is not meant to be airtight. It must be a **named constant** at the top of `study_life.py`
(`GAP_DRAUGHT_BASE`, `GAP_DRAUGHT_WINDY`), with the proposed values marked as guesses until a shadow read.

**Where it shows up (all through consequence, nothing named):**
- a cold floor and a slightly cooler hearth-side when the door is shut and the garden is cold (thermal read already exists);
- the fire burning through fuel marginally faster and "draws badly" interactions: leave to a Phase 3 read; do not
  touch the grate law in Phase 1;
- the damp law (`damp & dust: a cold, fireless, shut-up room goes damp`) gets a small push in winter, because the room
  is no longer shut up. The sign of this is the right one: a closed room with a leak should be a little less stuffy
  and a little colder. Check that damp's "shut" clause (the `shut-up` condition) is actually computed from `door_open`
  and `window_open` and decide whether the gap counts. **Not verified here:** the exact damp code was not read for this plan.
- the smell channel: a gap lets the garden's smell in faintly. Do not add. The smell channel reads `door_open` for the
  big garden smells; a leak that small should not trigger it. Phase 3 only, if at all.

**Constraint:** the draught constant is a hidden world truth. No renderer prints "a draught from under the cupboard"; the
existing "a draught from the open door stirs the page" pool stays gated on `door_open`. The only way Du learns of it is
that the room is colder than a shut room should be, which is a real inference he can make and be wrong about.

## 5. Du can only learn this through consequence (D-0434)

The rule from D-0434 and `feedback_no_readout_error_through_consequence`: no gauge, no readout, no hint from the world.
For this plan that means:

| What happens | What he can see | What he can infer |
|---|---|---|
| Door shut, cat leaves and returns | she is not in the study, then she is; no door sound | there is another way out |
| Door shut, warmth lower than the fire explains | a colder floor / a bad fire | air is coming in from somewhere |
| Door shut, a live mouse in the room | a mouse arc he did not let in | the room is not shut |
| Mice traces (droppings, gnawed paper) in a shut room | existing `traces` pool | same |

Nothing here is a statement. He is never told. If he goes looking (the existing `look`/`examine` paths on the cupboard),
the cupboard's own prose may, **at a low dose and only once discovered by a real look**, mention a gap at its foot. That is
the one place the world answers a question he asked; it must go through the existing cupboard look pool, not a new
channel, and it needs a founder yes (section 9, Q3).

## 6. Rodents using the same gap

`core/life_mammals.py` has a `mice` row: `places study = skirting, cupboard, woodpile`, nocturnal, winter-weighted,
`sound_at study = wall_scratch`, `eaten_by cat, morepork`. They are already in the study's walls. The plan's job here is
small and conservative:

- **Phase 1 (no change to mice).** The mice are already in the study; the gap gives them no new reach. Leave the row.
- **Phase 2 option.** A live-mouse arc, a carried gift, or a mouse found in a **shut** room becomes explainable by the
  gap. That needs no new code beyond 3c.
- **Threats.** `core/life.py` has `threat_active(key, place)` and rows that name what threatens what (`eaten_by`). The cat
  is a mouse's predator. A route that lets the cat in at night makes the cat available in the study at night, which is
  already when the mice are active. Do not add a new predator/prey interaction; `cat_ears.prey_about(place)` already
  reads "what she could really catch at place now". The one real check: `prey_about("study")` must not start returning
  mice just because the gap exists. It reads `_life.activity(r, place, now)`, which is independent of the cat's route,
  so it will not. **Verify in the build with a test.**
- **Bigger rodents.** A rat (`gift_rat`) is not a mouse; do not let it through a gap sized for a cat. The gift_rat arc
  puts the rat on the doorstep. Leave it.

## 7. Harm and `cat_harm`

`core/cat_harm.py` (`LIVE = True`) has `_RAISED`, `_OUT_AT_NIGHT`, `_INDOORS` sets and per-year hazard rates for falls,
possum attacks and illness (cold raises illness by `ILLNESS_COLD_FACTOR` once `cold_hours` is high). Two real
interactions to check, neither a new hazard:

1. **Warmth.** A cat who can leave a cold shut study to find the warm spot, or who is no longer trapped outdoors in the
   rain with the door shut, is strictly better off. `_hidden_rest` already picks indoor covered spots only if
   `_can_get_in`; with the gap she can use them more. The consequence is a slightly lower exposure rate. **No tuning
   in this plan**; the cup effect is measured in shadow (section 8).
2. **Out at night.** `POSSUM_PER_YEAR` applies to places in `_OUT_AT_NIGHT`. A gap that lets her out at night with the
   door shut raises her out-at-night time. Today she is already allowed to be `away_hunting` at night independently of
   the door (the door gate exempts it). So the net effect should be near zero. State this as a **hypothesis to check
   in shadow**, not a claim.
3. **Trapped in.** With the gap, she can never be locked in a shut room for days. That removes a possible (not
   currently measured) welfare cost from the door being left shut while he is away. It should show up as
   fewer "asking out" lines, not zero: she still asks when she does not know about the gap, if she is not allowed
   to use it. (She does know. She is a cat. Do not model "learning the gap".)

## 8. Shadow-first gates

Everything below is shadow until the founder says otherwise (the `/decide` rule: no flip without a named defeater).

**Phase 0** — `had_enough` no longer teleports through a shut door. Not shadow-gated (it is a bug fix); it is gated by
its own test (section 10). Does not depend on the gap.

**Phase 1 (shadow)** — add the gap state and `_gap_usable()`; compute, but do not apply:
- what the new `_can_get_in` **would** have said versus the old one, logged per tick where they differ;
- what `draught()` **would** have returned with the gap added;
- what location the door gate would have allowed.
Write to `data/logs/cat_hole_shadow.jsonl` (kind, ts, door_open, location, old, new), rotated like the other
shadow logs. Hot flag in `life_flags.json`: `cat_hole_live` (default False). Never hand-edit the log.

**Phase 2 (live, behind the flag)** — flip only after a read of the shadow log by the founder, with these checks:
- the number of ticks where the gate would have let her through while the door was shut (expected: non-zero or the gap is dead code);
- warmth: the draught delta is below a ceiling the founder sets (`GAP_DRAUGHT_*`), and the 24-hour mean study warmth moves by less than a set margin;
- no change in `prey_about("study")` (it should be identical);
- the dossier's TEST SUITE list passes, including the five cat tests.

**Phase 3 (optional)** — damp, fuel, smell and any prose on the cupboard look, each its own job and its own yes.

**Defeaters (when to revisit, in the `/decide` sense):**
- The shadow read shows the gap never changes a crossing (door is nearly always open in the live data): revisit whether
  the feature is worth keeping; park it rather than build Phase 2.
- The draught delta moves study warmth by more than the founder's margin in a normal winter week: reduce the constant or drop it.
- Du's own writing starts to name the gap as a fact (not an inference) before he looked at the cupboard: that is a leak
  through a channel; find and close it before going live.
- Any renderer prints the gap by name: revert, it breaks D-0434.

## 9. Founder questions (to open as `/decide`, not yet opened)

1. **Does the gap exist?** (The idea says yes. This is the go/no-go for building Phase 1 at all.) Phase 0 goes ahead
   on its own either way.
2. **One gap or two?** One gap under the cupboard (proposed) or a gap that can be blocked / one that opens in summer only.
   Proposed: one, never blockable in Phase 1.
3. **May the cupboard's own look pool ever mention it, once he looks?** Proposed: no in Phase 1; revisit after a real
   shadow read.
4. **Mice: any change to rates?** Proposed: none.
5. **The draught size.** `GAP_DRAUGHT_BASE = 0.015`, `GAP_DRAUGHT_WINDY = +0.015` are guesses; the founder may prefer
   a smaller leak (or a seasonal one) before Phase 1 logs it.

## 10. Tests the build job writes (none exist yet)

- `_tend_refusal` fifth-handling with door shut, no gap: she stays indoors (hidden spot), bond falls, `had_enough` activity kept.
- Same with the door open: she leaves, as today (regression).
- Same with the gap live and door shut: she leaves.
- `_can_get_in("garden")` with door shut and gap off: False (regression); with gap live: True.
- The tick door gate with door shut and gap live: a crossing is not turned into "asking in/out".
- `draught()` with door shut: 0.0 without the gap, `GAP_DRAUGHT_BASE` with it (and windy adds).
- `cat_ears.prey_about("study")` is identical with and without the gap.
- No renderer test: grep the repo's prose pools and `hud/server.py` for any string containing "gap" tied to the study fixture, expecting none.
- The existing five cat tests plus the thermal tests that import `study_life` (`scripts/_test_j1275_sky_window_moon_coverage.py` is the dossier's pick).

## 11. What this plan does not cover

- The locomotion system's legs (`in_transit`). A gap crossing is a one-step relocation to a hidden spot for Phase 1,
  not a walked leg. If the founder wants her seen going through it, that is a locomotion change and a different plan.
- Any kind of "learning" by the cat, or by Du; neither is modelled.
- The garden-door's own prose, the smell channel and the damp law beyond the checks listed in section 4.

## Current State — verified 2026-12-26
- **2026-12-26** (F-7907): Parked (D-1697, J-6692). Door-shut share watch: the door changes only through the door_open / door_shut deed rows in data/study_ledger.jsonl (written by core/study_life.py act). Read it by taking each Du uptime sample in data/logs/du_uptime_samples.jsonl, giving it the state of the last door deed at or before its ts, and counting the shut share per ISO week; over 0.10 in any week reopens the plan. Read 2026-12-26: 0.00 in every week W47 to W52; last door deed was an opening.

- **2026-12-08** (F-6726): J-5728 (merge 3cc44e94, restart-gated): thunder storm-hide drops a walk in progress; an outdoor cat with the study door shut and no live gap shelters at lean_to or wood_shed. cat_hole_live unchanged (off).
- **2026-12-08** (F-6666): J-5688: follow and walk movement against a shut door fixed and merged (ef0de796, restart-gated, no switch); replay re-run and founder read written (docs/reviews/cat_hole_replay_read_2026-12-08.md). Still open: thunder storm-hide ignores the door (J-5728). cat_hole_live stays off.

- **2026-12-08**: J-5663: F-6600 hook faults fixed and merged (3700cc3a); replay re-run holds all 19 shut-door hunting/gone exits indoors. The shut-door fix applies with the gap off, from the next restart. cat_hole_live stays off. Unchecked: follow/leg movement and mid-leg re-aim against a shut door.
- **2026-12-08** (F-6600): J-5354 (D-1164 c): offline forced-shut-door replay built and run (docs/lab/cat_hole_replay/, commit d25c4a35). All hooks fire: 4,513 would-have rows, 627 tick-gate crossings. Found live-path faults (F-6600): quiet_arrival pulls outbound crossings back indoors; the door gate lets indoor exits to away_hunting/gone through a shut door. Not ready for a cat_hole_live flip until the follow-up fix job lands.

- **2026-11-30** (F-6180): J-5262 (F-6180): shadow log absent because the study door has stood open since 2026-11-05, so no shut-door hook can fire; hooks and write path verified working offline. Honest zero. D-1164 asks the founder to park, wait, or build an offline forced-shut replay.
- **2026-11-21** (F-5555): J-4877: Phase 1 built in shadow (worktree branch commit e10c9f33, to merge): core/cat_hole.py, flag cat_hole_live default off, shadow log data/logs/cat_hole_shadow.jsonl. Not built: the small arrival delay of a gap crossing (section 3b, no figure given) and the section 3d reviewed-but-unchanged readers (smell, thermal, care_package, companion, garden, sensorium, cat_tom visitor read are the door's own effects). Flip live needs a founder shadow read.

- **2026-11-21**: Phase 0 (J-4711) built: core/cat.py _leave_route() and _refusal_exit_spot(); _tend_refusal's had_enough with the door shut and her indoors now sends her to a hidden indoor spot (under_the_bed, cupboard_top or under_desk), had_enough/aloof kept, bond cost unchanged. Door open or already outdoors behaves as before. Test: scripts/_test_cat_leave_route_J-4711.py (9 checks pass). _test_cat_tier_referent_J-2472, _test_cat_body_J-2465, _test_J-2939 pass; _test_J-2934 T4 fails the same 2 checks at HEAD and _test_cat_seek_J-2469 times out at the same transport_cause_lines guard at HEAD (both pre-existing, not from this change). The gap ("gap" route) is not built; section 10 tests for the gap remain for a later phase.
- **2026-11-21** (F-5482): J-4685: section 9 questions Q1 to Q5 opened as one decision, D-0991 (open, founder to rule). Sweep of other plans found no further unopened questions; stale next: lines are J-4672's.

- **2026-11-21**: drafted from I-0191 and the Gemini audit item E. UDMS dossiers read for `core/cat.py` and
  `core/study_life.py`. Source lines read: `cat.py` `_can_get_in`, `_hidden_rest`, tick door gate, `live_mouse` arc,
  `_tend_refusal`; `study_life.py` `draught`, `door_open`; `life_mammals.py` mice row; `cat_ears.prey_about`. Not read:
  the damp law in `study_life.py`, `cat_harm` tick internals, `smell.py`. Nothing run, nothing built.
