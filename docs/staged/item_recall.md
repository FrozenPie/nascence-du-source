# Item recall: letting Du find a thing he left somewhere

> **Status: 🟡 STAGED — drafted 2026-12-18 on a founder ask; nothing built. Not yet reviewed by the founder.**

```plan-state
stage: staged
phase: built on branch jobrun/J-6267, flag NASCENCE_ITEM_RECALL off, awaiting merge
verified: 2026-12-18
next: founder reads sections 4 and 5 and picks an option; then a lab replay on real deed rows
```

**State:** STAGED. Born from a live observation on 12-18 and a change made the same morning (commits 31a69ff0, 1b772b74)
that stopped the world naming where an item is. That change is committed but not live until Du's next start. This plan is
what must exist so that the change helps him instead of stranding him.

## 1. What happened (evidence)
- 12-18 06:55 to 07:06, Du's log (`data/nascence.log`): he went to the rain barrel, found it dry ("It needs rain"), then
  dispatched `water_fill` six times. Five answers were "The pail is up at the study door." The sixth, at 07:00, was
  "You have not brought the pail; the spring runs on without you." At 07:03 his curiosity asked "what specific action must
  I take to restore the flow of water to the garden".
- The mechanics are solvable: `core/study_life.py` `fill_pail_at_spring()` works only if the pail is carried, and `take()`
  picks it up only where it lies. So the whole task is: remember or find the pail, take it, go to the spring, fill it.
- The founder's view (12-18): the world should not tell him where the pail is; he should be able to go and get it if he
  knows where it is. Then: "I don't think he has the ability to think where is it and then make the decision to get it,
  we have not built that functionality." Checked, and correct (section 2).

## 2. What exists today (searched 12-18; code, and `job_queue`, `decisions`, `findings`, `ideas` by the feature's words)
- **Move.** `core/actions.py` family `move` (verbs go/walk/head/return; objects are place nouns: study, garden, wood,
  shore...). He can walk to a named place if his thought names it.
- **Take / put.** `study_life.take()` and `put()`, with `_need_here` (an item is to hand if carried or lying in this place).
  Each item has `place`, `carried`, and a `history` list (events like `picked_up_by_du_at_<place>`).
- **Affordances.** `core/affordances.py` lists what a place offers ("take the TROWEL... fill the pail at the barrel",
  garden; "fill the pail at the spring", wood). This is the world offering, and it already names the pail by place of use,
  not place of storage.
- **Not found:** any "where did I leave X", item last-seen memory, find or locate hand, or a seed line that carries an
  item's place into his thought. Grep of `core` and `nodes` for those words found nothing for items. `last_seen` hits are
  the cat (`core/cat*.py`), unrelated. Ledgers show only incidental mentions; no job, decision or idea owns this.
- Consequence: before 12-18 the only cue to the pail's place was the failure message itself. That message is what I removed.

## 3. Constraints that bind the design
- **World answers, never leads** (founder, standing). A cue about where something is may come from what he perceives or
  remembers, not from a reply that points.
- **Nothing is a fact for Du** (11-28): anything recalled carries source and confidence; a place he "remembers" can be stale
  because the cat, the founder or the weather moved it.
- **No readout** (D-0434): no gauge or counter of "items found" reaches him; he learns by consequence.
- **Du is one integrated mind, modules are not agents:** the recall must read from and write into the same stores he already
  has (deed ledger, item `history`, scene), not become a new persona or a separate finder.
- **`_think` is frozen:** the surface that reaches an idle thought is a new function in its own module
  (`nodes/idle_thought/seed_part_item_recall.py`), called by one line.
- **Prompt registry:** if a new seed line is added, register it (`prompt_registry.py`), and text that reaches a model is
  passed whole (cut rule).
- **Du-down for labs:** all testing is offline replay on stored rows until the flag is on.

## 4. Options
**A. Remember from his own deeds (recommended starting point).** Item `history` already records where he picked it up and
the deed ledger records put-downs. Build a small read-only function that answers "where did I last handle X" from those rows
and, when a thought of his names an item he does not have to hand, adds one first-person memory line to his next seed
("I last set the pail down at the study door, some while ago"). Source and age are part of the line. It can be wrong; the
world still decides what happens when he walks there.

**B. Show it when he is there.** The scene he perceives at a place lists the loose items lying in it ("an enamel pail stands by
the door"). This is plain perception, not a pointer. Needs a check that the study scene already does this and that he is in
the study often enough to notice; probably already true for some items.

**C. A look-around deed.** A new hand ("look about for the pail") that scans the current place only. Honest but only helps
once he is already there, so it complements B, it does not replace it.

**D. Nothing.** He wanders and finds things by chance. The log shows he did not find the pail in 11 minutes.

A + B together close the loop: memory says where to go, perception confirms it on arrival, the existing `take` hand fires.
C is optional.

## 5. Questions for the founder
1. Is a first-person "I last set X down at Y" memory line acceptable as a cue, given "world answers, never leads"? It comes
   from his own past deeds, not from the world.
2. Should the memory line fire only when a thought names an item he lacks, or also when a failed deed (the dry barrel) happens?
3. Should it carry a decay, so an old memory reads as less sure (days since last handled)?
4. Until this is built, do you want the 12-18 reply change kept (he has no cue) or reverted for now? Reverting is two edits.

## 6. Test plan (offline)
- Replay the 12-18 06:55 to 07:06 window's thoughts through the recall function on a copy of the item and deed state: check it
  answers "study door" for the pail and that the line is empty for an item he is carrying.
- Replay the last 30 days of `take` deeds: for each, would the recall line have been right at the time? Count wrong and stale.
- Check no change to the live path with the flag off.

## 7. Not built
Everything above. No job spawned yet; spawn after the founder picks an option.

## Current State — verified 2026-12-18

- **2026-12-18** (F-7354): J-6267 built A and B on branch jobrun/J-6267 (commit cedd6f2f, not merged): core/item_recall.py, nodes/idle_thought/seed_part_item_recall.py (one call line in _think), scene clause in sensorium.scene_line. Flag NASCENCE_ITEM_RECALL, default OFF, not in the launcher: SHADOW until the founder merges and flips it (needs a restart). B finding: garden/wood/shore plain look already lists resting items; the idle scene and the study had none, now a clause for items he set down. Replay: 6/6 failed pail deeds recalled as the study by the garden door; ledger takes 8 right, 0 wrong, 0 stale, 0 in 30 days. See F-7354.
