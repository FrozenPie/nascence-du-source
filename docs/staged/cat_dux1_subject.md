# The cat as the first DuX1-first subject (Phase 4 test)

```plan-state
stage: partial
verified: 2026-12-08
evidence_read: 2026-12-08
next: A second entity kind (I-0230: penpals, Visitor, books) through PEC-1 Phase 0 (J-5398). Unruled: refers_to on his records.
```

Staged 2026-12-01 from chat (T-0216, I-0224, I-0225; findings F-6301 cat inventory, F-6302 cross-volume code read; ruling D-1192).
Related: [jsondu](jsondu.md) (the format; Phase 4 and sec 3.4b), [factory_flow_plan](factory_flow_plan.md) (workstream D),
[cat_overhaul](../plans/cat_overhaul.md), [cat_observations](cat_observations.md) (W1, the first native writer), [cat_hole](cat_hole.md),
[pec1_entity_world](pec1_entity_world.md) (added 2026-12-02: a generated world with known answers, to test DuX1 entity handling against plain stores before the build order D-1241 is ruled; check it when this plan is picked up).

> **Status: PARTIAL (checked 2026-12-08).** Sidelined by the founder 2026-12-01 as the Phase 4 subject; since then the entity key was built in the DuX1 lab (J-5404) and the two leaked Ember rows were hidden in live memory (D-1248, J-5410).

## 1. What the founder said (chat, 2026-12-01)

- The cat is an entity with its own data. Du runs without it. That is what "detached" means here.
- It is proposed as the Phase 4 subject for when DuX1 gets there, and named now so that what DuX1 must do is factored in while it is built and tested.
- The cat can hold everything it perceives and influences. Du still holds anything directly his.
- A more ambitious later test is the sensorium (`core/sensorium.py`, 4,575 lines, 53 importers). Not planned here.

## 2. What exists (F-6301, agent-read with one spot check; inferred)

- Cat-only code: 10 modules, about 9,200 lines (`core/cat.py`, `cat_tom.py`, `cat_harm.py`, `cat_sounds.py`, `cat_call.py`, `cat_ears.py`, `cat_loop.py`, `cat_hole.py`, `cat_referent.py`, `cat_content.py`).
- Stores: `data/cat_state.json` (saved every heartbeat tick), `cat_tom_state.json`, 12 ledgers, about 7.8 MB together.
- Coupling to plan for: 15 non-cat modules read `data/cat_state.json` by path (checked by Grep); the cat is ticked from `sensorium.tick` and reads sensorium state; `cat.react` writes into provisions, the memory store, commitment trials and life deeds.
- The name Smoke-Root is only a field in `cat_state.json`; no code or helper prompt knows it.

## 3. What the cat asks of DuX1 (founder ideas and rulings, moved here from jsondu Phase 4)

- **Named first subject: the cat (founder, chat, 2026-12-01; I-0224, F-6301).** Named now, built at Phase 4, so the format is
  tested against it on the way. The factory flow plan also runs on DuX1 in shadow (factory_flow_plan sec 5 D).
- **Two accounts per entity (founder idea, I-0225).** The entity's own account at 99% confidence and Du's account of it at his
  confidence, both timestamped and revision-stamped. Already in the spec: `by` / `via` / `src` / `visibility`, the typed `times`
  map (event, experienced, recorded, revised), `rev`, origin and claim status. Not yet in the spec, to settle before Phase 4
  (Claude's reading, not ruled): (1) a numeric confidence on every record, not only through ASSESS records; (2) a typed link
  from a Du percept to the world record it is a percept of, hidden from reader `du`; (3) relations across volumes, since one
  writer per volume puts the cat's account and Du's account in different volumes; (4) state written every tick (cat_state
  saves each heartbeat): record on change, with the journal's growth measured.
- **One source, no second copy (founder, chat, 2026-12-01).** The entity's records are the only copy of what happened. Du's
  side is not a duplicate entry: his recall references the entity's record, and a script prepares what he gets from that one
  source. Consequences (Claude's reading, not ruled): Du's record is a thin reference holding only what is his (which parts he
  perceived, when he experienced it, his confidence, and anything he perceived differently from the truth); the reference
  pins the revision it was perceived at (`id` plus `rev`), so a later correction of the entity's record does not rewrite his
  memory; the script is the query door, which applies visibility before it returns anything, so the unperceived parts of the
  record never reach him. This makes point (3), relations across volumes, a requirement and not an option.
- **Several confidence ratings per record (founder, chat, 2026-12-01).** Du's own, an outside grader's, human X's, and others;
  overlapping tuples, tags and indexes on the same record were the founding concept. This replaces point (1): not one
  confidence field but one rating per rater, never averaged (the ASSESS pattern of the first native writer, F-6108), each with
  its own rater, method, time and visibility. Founder confirmed in chat: a rating by anyone but Du is hidden from reader `du`.
  Links across volumes are now sec 3.4b.
- **The entity holds what it perceives and influences; Du holds what is Du's (founder, same chat).** A mistake of his (he
  thought he saw the cat and did not) is stored whole as his record, and carries a marker in the format so the process that
  should receive it recognises it. Claude's reading: the marker is a claim whose reference to the entity finds no matching
  record, plus a hidden rating by the world saying so; [error_pathway](../plans/error_pathway.md) is the receiving process
  (not checked against its code). His own rating changes only when he learns by consequence.
- **Large and small linked alike (founder, same chat).** A situation is a bracket whose members are references to records of
  any size in any volume, so the knowledge of a situation is stored once and found from any member.
## 4. Path, when Phase 4 is reached (proposal, not ruled)

1. Derived cat volume from the existing cat files, shadow only, nothing in Du changed. Pass line: one question with no hand-written join, for example every time he called her, whether she came, and what he thought next.
2. One cat state door, so the 15 raw readers of `cat_state.json` go through one function. Worth doing with or without DuX1.
3. The volume becomes the source and `cat_state.json` a projection. Needs the founder's Phase 4 ruling. Per-tick state is recorded on change and the journal's growth is measured first.

## 5. Not done, not verified

Nothing built. The inbound and outbound coupling counts (about 18 and 25) are the inventory agent's and were not re-counted. The link from the mistake marker to the error pathway was not checked against `error_pathway` code. `engine/` and most of `hud/` were not searched.

## Current State — verified 2026-12-08

- **2026-12-08** (F-6566): J-5581: after-restart check done (F-6566). No logged thought, prompt text or new memory row since the Ember mark carries the leaked deed; D-1248 defeater not fired. Full prompt text is only partly logged. His own 11-24 thought naming Ember stays.
