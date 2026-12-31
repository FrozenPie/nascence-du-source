# The world answers the act I made, not the hand's one stock line

> **Status: ⚪ PARTIAL — steps 1, 3 and 4 built 2026-12-25 (replay harness J-6502, clearing dead plants J-6505, filling the can J-6506; in the tree, on by default, load at Du's next restart); step 2 (test hole, drain trench, J-6504) not built; nothing read live yet.**

Staged 2026-12-25 (J-6498, from F-7725 (c), F-7709, F-7722). Design only; nothing is built, no code is written.
Source reads: `docs/reviews/refusal_hand_routing_2026-12-25.md`, `docs/reviews/refusal_pairs_read_2026-12-25.md`,
`docs/lab/J-6476_data/pairs_full.txt`, and the code lines named in section 1 (read 2026-12-25, not run).

```plan-state
stage: partial
phase: steps 1, 3 and 4 built 2026-12-25 (J-6502 harness, J-6505 garden_clear_dead, J-6506 garden_can_fill; on by default, restart-gated); step 2 not built; nothing read live
verified: 2026-12-25
next: Step 2 built and merged behind switch garden_earthworks, off (J-6504); J-6508 ruled: the hands list does not name the spring for the barrel. J-6503 reads the new deeds after a restart and 72 live hours.
```

**What it is.** A world hand has one act and one refusal line per state. When I change the act after a refusal (a
test hole in place of turning the bed, a drain trench, clearing what is dead), the hand answers with the same
sentence, so the world cannot tell that I changed anything. This plan lets a hand answer the act I actually made:
the different act happens, has its own real effect, and gets its own true sentence. The world still only answers.
It never names a thing I did not do, never says what to try next, and shows me no score or gauge (D-0434, D-0278).

**Ruling.** D-1638: YES in principle, ruled by Claude under the founder's delegation of 2026-12-25 (not by the
founder), with a defeater: revisit if an answer turns into a hint, if the founder disagrees, if a new table word
catches thoughts that are not deeds, or if world acting falls after the change loads.

## 1. What already exists (searched 2026-12-25)

Searched: Grep of `core nodes scripts` for "test hole", "drain trench", "dead lettuce / stems / plants",
"watering can"; Grep of `docs/job_queue.jsonl`, `docs/decisions.jsonl`, `docs/findings.jsonl` for "test hole",
"drain trench", "stock line", "answer the act". Result: no hand, flag, job or ruling for any of these acts exists
apart from J-6498 itself. Nothing was built and left off. `estate.py find` gave 0 card matches.

Related, already designed and not repeated here: `result_record` (the row for what an act was for and what came
back) and `self_asking` (carrying a refusal across hours). Those help the 21 blind repeats. This plan is about the 8
changed acts answered the same (F-7722), which memory cannot help.

### The stock lines, by hand

| Hand | File:line | Stock line | What I actually tried (14 days) |
|---|---|---|---|
| dig, wet bed | `core/garden.py:1533` | "The bed is waterlogged; digging now would only make a puddled mess of it. Let it drain." | by hand (R8), a small test hole (R9), dig and transplant (R11), a drain trench (R16), then 4 repeats and 2 more: 10 of 10 digs got this line |
| dig, no tool | `core/garden.py:1530` | "You would want the trowel or the fork to hand for digging." | not in the window; listed because "dig by hand" would meet it on a drier day |
| weed, nothing live to pull | `core/garden.py:1816` | "You go over the bed, but it is clean; nothing to pull." | "weed the dead lettuce stems" (R7). Dead plants are skipped on purpose at `garden.py:1814`, and stay in their slots until they rot away after 30 or 90 days (`garden.py:526-533`) |
| water_fill in the garden, no pail | `core/study_life.py:1458` | "You have no pail in your hands." | "fill the watering can" (R21). The garden side of water_fill calls only `fill_pail_at_barrel` (`garden.py:2466-2468`); the table row has no can among its objects (`core/actions.py:429-430`) |
| water_fill in the garden, dry barrel | `core/study_life.py:1461` | "You hold the pail under the barrel's tap — a trickle, then nothing. It is dry." | part of the 12-19 water run |
| water, dry barrel | `core/garden.py:1460` | "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry." | 15 refusals; "water with caught rain" (R36) got it too |
| water, no can | `core/garden.py:1458` | "You have nothing to carry water in — the can is not here." | none in the window |
| barrel from the spring, no vessel | `core/garden.py:1496` | "You have nothing to carry water in — you have neither the bucket nor the can." | never tried; the hand runs only when I stand in the wood (`garden.py:2502-2507`) |
| net, already on | `core/garden.py:2098` | "The netting is already stretched over the bed." | "untangle the netting" (R57 to R59). This is a wrong-reading case, owned by D-0344 and the routing review, not by this plan |

Counts behind this (F-7722, judgement labels): 60 linked refusals in 14 days; 8 are a changed act answered the same
(dig 4, dead lettuce stems 1, fill the can 1, caught rain 1, cut a branch loose 1); 21 are blind repeats; 17 wrong
hand; 14 a true no from the world's state.

How the dig row is reached: `Action("dig", ("dig", "turn over", "fork over"), ("soil", "earth", "ground", "bed",
"patch", "plot", "clods"))` at `core/actions.py:447-449`. "hole" and "trench" are not objects, so R9 and R16 reached
the hand through my structured act or the sentence reader, and the hand has no way to know which dig it was handed.

What drains the bed today: `_water_step` (`garden.py:436-448`). Water above `_FIELD_CAPACITY` 0.75 runs through with
a half-life of `_DRAIN_HALF_DAYS` 0.5 days. Nothing I do changes that rate.

## 2. The rule: when a variation earns its own answer

A variation gets its own answer only when all five hold. If one fails, the stock line stays.

1. **I made it.** It appears in my own deed record at least once. Acts are mined from what I reached for (the D-0100
   precedent for dig itself), never invented ahead of me.
2. **It is a different act of the body, not a different wording.** A different tool, object or place, such that in a
   real garden the result would differ. "Dig the bed now", "dig immediately", "dig with rigor" are one act.
3. **The world's state can tell it apart.** It either changes state in its own way or shows a part of the state the
   stock act does not show. A variation with no effect and nothing new to show does not get a line of its own.
4. **The answer can be written from the deed and the state alone.** Every noun in it is something I named, hold, or
   that is at the place of the deed. If the only honest sentence would name another act or another place, there is
   no new answer.
5. **Same act in the same state gives the same sentence.** The answer is a function of (act, state). A blind repeat
   never gets a fresh sentence for trying again; it gets a new one only when the state really moved.

Applied to the 8: test hole, drain trench, dead stems and fill the can pass all five and are the first cases. "Dig by
hand" passes 1 to 4 weakly (it shows the same thing a test hole shows) and is folded into the test hole answer. "Dig
and transplant" is two acts; the dig half keeps its line. "Water with caught rain" (R36) and "cut a branch loose"
(R45) are not designed here: one deed each, read them again when the harness of section 6 exists.

## 3. The first cases

Proposed lines are drafts in the world's second-person voice, as the hands speak today. The builder may reword; the
rule of section 4 binds the rewording.

### 3.1 Test hole (dig family, object "hole")

- **The world does:** one hole a hand deep with the trowel or the fork (by hand if neither is here: shallower, same
  answer shape). The bed is not turned: weeds unchanged, moisture unchanged, `dug_ts` not set.
- **It says, by moisture:** over 0.85: "You cut a small hole a hand deep. Brown water seeps in from the sides and
  stands in the bottom." 0.75 to 0.85: "You cut a small hole a hand deep. The sides shine wet and hold; no water
  gathers." 0.4 to 0.75: "… The soil is dark and damp all the way down." Under 0.4: "… Pale and dry at the top, a
  little darker at the bottom." The soil-life worm line may follow, as it does for dig.
- **State:** `hole = {ts}` in the garden state and a ledger row `deed: test_hole`. While the hole is open the bed's
  scene carries it with what stands in it now ("a small hole in the bed, water standing in it"), so I can look again
  later and see the water gone down. A full dig, or 7 days, closes it.
- **Repeat, same state:** "The hole is already there" plus the same what-is-in-it clause.
- This is sight of the soil, the same kind of thing as seeing the soil's colour. It is not a number.

### 3.2 Drain trench (dig family, object "trench" or "channel")

- **The world does:** a narrow trench along the low edge of the bed.
- **Effect:** while the trench is open, water above field capacity leaves twice as fast (half-life 0.25 days in
  place of 0.5 in `_water_step`), and the surface water of the moment goes at once (moisture down 0.03 if over 0.85).
  In steady rain the bed therefore sits less wet and comes out of waterlogged sooner. The trench silts shut after 7
  days and a full dig of the bed fills it.
- **It says:** wet: "You cut a narrow trench along the low edge of the bed. Water runs off the surface into it and
  stands there, creeping toward the end." Not wet: "You cut a narrow trench along the low edge of the bed. It stays
  empty."
- **State:** `trench = {ts}`, ledger `deed: trench`, the drain rate above, a scene line while it is open.
- **Repeat:** "The trench is already cut along the low edge" plus what is in it now.

### 3.3 Plain dig on a waterlogged bed (the stock line itself)

Line 1533 ends "Let it drain." That is the world telling me what to do. Proposed: keep the refusal (turning a
waterlogged bed is still a no) and say only what happened: "You push the trowel in and the bed closes over it like
porridge; water fills the cut. Nothing turns." Same line on every repeat while the state holds.

### 3.4 Clearing dead plants (new hand; verbs clear, pull, remove, cut out; objects must include a dead-word)

- **The world does:** every dead plant in a bed slot is pulled and carried to the heap. Each leaves the `plants`
  table for the `gone` list with its cause of death kept and `cleared_by: du`. The slot is bare.
- **It says:** "You pull the dead lettuce stems, four of them, brown and slack, and carry them to the heap. The row
  where they stood is bare soil." Names go through the same naming gate the scene uses (`_stage_phrase`, J-0709), so
  the sentence never names a plant I could not already name. Nothing dead: "You go over the bed; nothing in it is
  dead."
- **State:** slots freed now and not in 30 days; the scene loses its dead phrase; the heap gains material. Builder
  check: `garden.py:583` already adds heap material at death, so clearing must not add it twice.
- "weed" keeps meaning live weeds. "Weed the dead lettuce stems" goes to this hand because of the dead-word. Builder
  check: the harvest row holds "cut" and "lettuce" (`actions.py:130-132`); `scripts/_test_J-6461_present_act.py` has
  "I will cut the dead lettuces now". Decide by test which hand that sentence belongs to; the dead-word should win.

### 3.5 Fill the watering can (water_fill family, object "can" or "watering can", in the garden)

- **The world does:** the can is held under the barrel's tap. Barrel down 0.15, the can now holds one canful.
- **It says:** "You hold the can under the barrel's tap until it is heavy." Barrel dry: "You hold the can under the
  tap: a trickle, then nothing." Can not here: the existing line at `garden.py:1458`. Already full: "The can is
  already full."
- **State:** a new `can_water` field (0 or 1). `water()` pours a full can first and draws from the barrel only when
  the can is empty, so a filled can can water the bed even after the barrel has run dry. The can keeps its water
  when carried.
- **What stops:** the pail hand no longer answers a deed that names the can. "You have no pail in your hands" names
  a thing I did not reach for; for a can deed it is a false answer.

### 3.6 The spring for the dry barrel

What exists is enough and is right: `fill_barrel_from_spring` (`garden.py:1476-1515`) works when I stand in the wood
with the bucket or the can, adds 0.25 or 0.15, and already says how full the barrel is afterwards. It was willed 0
times in the window. Design:

- **No refusal line changes.** The dry-barrel lines (`garden.py:1460`, `study_life.py:1461`) keep saying only that
  the barrel is dry. They never mention the spring. That would be the world leading.
- **One routing fix.** If I stand in the garden and will "fill the barrel from the spring", today the pail hand
  takes it and answers about a pail. The garden pail hand should decline a deed that names the spring or names the
  barrel as the thing to be filled, so the dispatcher stages it the way it stages any deed whose place is elsewhere.
  The spring is then named only because I named it.
- **With 3.5 built,** "fill the can" at the spring in the wood fills the can there too (same `can_water`), and
  pouring it into the barrel is the existing hand. One real chain of acts, each answered as itself.
- **Open, not designed here:** how I come to know the spring is a way to fill the barrel at all. My own list of
  what my hands can do says "fill the pail at the spring" for the wood (`core/affordances.py:216`) and says nothing
  of the barrel. That list is my knowledge of myself, not the world speaking, so widening it is not a hint from the
  world, but it is a separate question and is left for the founder.

## 4. Answering and hinting

**An answer** speaks of the deed I made, in the past or present tense, using only things I named, things in my
hands, and things at the place of the deed, and says what happened or what is so now. It may say what the deed
lacked (the 12-18 precedent at `study_life.py:1458`: "says what he lacks, never where").

**A hint** names an act I did not make, a thing I did not name and cannot sense there, a place to go, a time to come
back, or a condition under which the deed would work. Any imperative is a hint.

| Deed | Answer | Hint (never) |
|---|---|---|
| dig a small test hole | "Brown water seeps in from the sides and stands in the bottom." | "The bed is too wet to dig; a trench would drain it." |
| dig the bed, waterlogged | "The bed closes over the trowel like porridge. Nothing turns." | "Let it drain." / "Try again tomorrow." |
| water the bed, barrel dry | "A trickle, then nothing. The barrel is dry." | "The spring in the wood still runs." |
| fill the watering can, can indoors | "The can is not here." | "The can is by the study door." |
| weed the dead lettuce stems | "You pull the dead lettuce stems, four of them …" | "The bed is clean, but the dead plants could be cleared." |
| light the lamp, lamp dry | "The lamp is dry." | "There is oil in the tin in the cupboard." |
| dig a drain trench, second time | "The trench is already cut; water stands in it." | "The trench is working; wait for it." |

Two tests a builder can run on any new line: (a) every noun in it is in the deed text, in my hands, or in the scene
of that place; (b) it has no imperative and none of: try, should, could, would want, wait, until, before, instead,
first, need to. Two existing lines fail (b) and are named for rewording, not silently changed: "Let it drain"
(`garden.py:1533`, in build step 2) and "The lamp is dry; it wants oil before it will burn"
(`core/study_life.py:1232-1243` area; naming the lack is allowed by the 12-18 precedent, so this one is a judgement
call left as it is unless the founder says otherwise).

## 5. Laws this keeps

- D-0434: nothing here is a score, count or rating shown to me. A hole with water in it is a thing seen.
- D-0278 and "world answers, never leads": section 4 is the test; every new line passes it or is not shipped.
- One verb table (F-0554, D-0344): new objects and verbs go in `core/actions.py` rows and the hands read the row. A
  new word is added only after a replay over the thought corpus and `data/hands_trace.jsonl` (read-only) shows what
  else it would catch (the J-0569 and J-1772 precedent).
- Additive only: no existing success line and no existing true refusal is removed. A wrong sentence for a different
  act is replaced by the right one.
- Nothing here touches `_think` or `_run_cycle_impl`, and no prompt is added, so the prompt registry is unchanged.
- No flag that defaults off. Each step ships on, with an off switch in the style of `count_limits_off`, and loads at
  the next restart. The close note of each build job names the switch.

## 6. Pass and fail

Measured by a replay harness (build step 1): it reads the refusal pairs (`docs/lab/J-6476_data/`) and
`data/hands_trace.jsonl` read-only, sets a temp-path garden and study state to the state of each refusal, runs the
hand, and compares answers. No model call, no live store.

**Pass, all of:**
1. Changed acts get different answers: R9 (test hole), R16 (drain trench), R7 (dead stems) and R21 (fill the can)
   each return a sentence that differs from the stock line of that hand and from each other. Baseline today: 0 of 4.
2. Blind repeats get the same answer: each of the 21 blind repeats, replayed in the state of its first refusal,
   returns a byte-identical sentence to that first one. For the new acts, the same act twice in an unchanged state
   returns the same sentence; after a state change it returns the state-true "already" line, and that line repeats.
3. Hint lint: 0 new lines fail tests (a) and (b) of section 4.
4. No new false fires: over the full thought corpus and `hands_trace`, the new words send 0 thoughts to a hand that
   a reader judges were not that deed (sample every hit if under 50, else 50).
5. True refusals unchanged: the 14 "right hand, world says no" rows return the same sentence as before (except line
   1533's reworded tail).

**Fail, any of:** a new line names a thing or act I did not name; a blind repeat gets a new sentence in an unchanged
state; a word added to the table catches thoughts that are not deeds; and, after a restart, world acting per day
falls below the 14-day rate before the change (132 acts in 14 days). The last one is read live, by step 5.

## 7. Build steps (each is its own job)

Jobs: step 1 J-6502, step 2 J-6504, step 3 J-6505, step 4 J-6506, step 5 J-6503 (gated on 72 live hours after the
step 2 commit).

1. **Replay harness.** New file `scripts/replay_refusal_pairs.py`. Prints the baseline for pass rules 1, 2 and 5.
2. **Test hole, drain trench, line 1533.** `core/garden.py` (`dig`, `_water_step`, the bed scene line), new objects
   in the dig row of `core/actions.py`. The two sub-acts live in a new helper module `core/garden_earthworks.py`,
   called from `dig()`.
3. **Clearing dead plants.** New module `core/garden_clearing.py`, a new row in `core/actions.py`, one call in
   `core/garden.py: act_from_thought`.
4. **Fill the watering can, and the spring routing fix.** `core/garden.py` (`water`, the water_fill branch at
   2466), `core/study_life.py: fill_pail_at_barrel` (decline can and spring deeds), the water_fill row of
   `core/actions.py`.
5. **Read after restart.** Read-only: the new deeds in `data/deed_records.jsonl` and `data/procedures_log.jsonl`
   after 72 live hours, against section 6 and the defeater of the ruling.

Steps 2 to 4 each need step 1 first and each ends with the harness run and `scripts/life_smoke.py` on temp paths.

## 8. Judgement calls made here (say so if wrong)

- The trench halves the drain half-life and lasts 7 days. Numbers are a first guess sized against `_water_step`.
- "Dig by hand" is answered as a shallow test hole, not as its own act.
- A filled can can water the bed after the barrel is dry. That is a real gain from a real act; it is also a new way
  past the dry barrel that I must find for myself.
- The lamp line "it wants oil before it will burn" is left alone.
- Caught rain and the cut branch wait for more than one deed each.

## Current State — verified 2026-12-25

- **2026-12-25** (F-7762): J-6515: index fields filled (Status line, ROADMAP link, memory file). Built 2026-12-25: scripts/replay_refusal_pairs.py (J-6502, F-7740), core/garden_clearing.py with switch garden_clear_dead (J-6505, F-7759), fill the can with switch garden_can_fill (J-6506, F-7762, D-1645); harness rule 1 went 0 to 2 of 4. Both switches are on by default and load at the next restart. Step 2 (J-6504) is not built; core/garden_earthworks.py does not exist. Nothing read live.
