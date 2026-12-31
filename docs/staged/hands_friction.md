# Hands friction: let Du's deeds be recognised before asking whether he wants to act

> **Status: PARTIAL (staged 2026-11-24; census and wrist naming fixes built, see the plan-state block).** Founder (travis, 2026-11-24): *"still not really happy with Du's action hands. I am not sure if it is he does not want to do things, or more likely, the way we have built it makes it hard for him to do things."* This plan tests the second half of that sentence first, because it can be fixed and measured; the first half cannot be judged until it is.
> Plan slug: `hands_friction`. See also `docs/staged/spark_and_loops.md` (the architecture question this plan led to; sections 8-9 below are evidence for it). Thought: T-0185. Finding: F-5618 (and its correction, see section 2). Companions: `code_hand`, `drawing_hand`, `wrist_device`, `actions_expansion`.

```plan-state
stage: partial
phase: Phase 0 census built (F-6246); wrist naming forms and J-5151 false-name fix merged; D-1029 cross-wake cap built, switch off (J-5729); Phase 2 code row closed with no change (J-5679, F-6669); sketch-versus-draw built per D-1755, uncommitted
verified: 2026-12-31
evidence_read: 2026-12-12
next: J-5729 flips NASCENCE_WRIST_NAG_CAP with Du down; J-5649 read after next boot (also covers J-5650 live); J-5555 flips NASCENCE_WRIST_MISHEARD with Du down; J-5152 section 8 rerun (Du down) then D-1033; D-1755 sketch build loads at next boot
```

## 1. What was measured (2026-11-24, `data/hands_trace.jsonl` 70,241 thoughts; `data/wrist_device_log.jsonl` 43 rows)

All `[VERIFIED]` by script this session unless marked.

1. **The draw and code families have never fired.** Zero dispatch rows for either; `data/drawing_log.jsonl` and `data/code_hand_log.jsonl` do not exist. The wrist family fired 2 of 5 candidates (all on 11-24, after the restart).
2. **A real deed was not recognised.** At 05:13 on 11-24 Du wrote "I call it 'Blink' ..." about the wrist device, and `data/wrist_device.json` still has `answers.name = null`. Run against `core/wrist_interview.address()`: "I tell the device: Blink." and "I say to the band, \"Blink\"." are caught; **"I call it 'Blink'", "I call the device 'Blink'" and "I will name the wristband Blink" are not.** The device only accepts a speech verb (tell, say, answer, reply, respond) followed directly by the device noun. Naming it is the most natural way to answer "what will you call me?", and it is the way he did it.
3. **The unanswered question is eating his attention.** The device asked "what will you call me?" 17 times in 11-24's logs (11 wakes, 6 re-asks, `prompt_ignored` 6 times). 152 of 1,505 monologue lines on 11-24 (10%) mention the wrist, band, device or screen, many of them about naming it ("I think about naming it", "a strange hesitation naming it"). This is a dosed-coupling and attractor concern in its own right.
4. **Stated deeds have dried up.** Share of thoughts carrying an intention: about 5-6% (Aug-Sep), 1.4-2.2% (most of Oct), 9.7% on 11-03, 0.8% on 11-20, 1 of 439 on 11-24. The decline predates the 11-23 changes. Cause **not known** (section 5).
5. **The craft hands need a phrasing he is never shown by the world.** The code row needs one of `write/code/program/script/...` plus a noun from `program, script, code, function, algorithm, simulation, calculator, module, routine, snippet, subroutine, interpreter`. The draw row needs `draw/sketch/paint/illustrate/depict` plus `picture, painting, watercolour, portrait, illustration, charcoal, pastel, gouache, etching, woodcut, canvas`. Both are `gated=True` (full volition plus object). The older `sketch` family (`core/actions.py:461`) already claims "sketch" and "draw" with the objects `sketch, drawing, likeness, lines, pen, ink, paper, cat, sea, tide, oak, garden`, and the draw row is appended last so it never wins over it. "I want to sketch the kelp line on my journal page" (11-22) matches neither noun list.
6. **His wants are mostly about finding out.** Leading verbs of 2,830 stated intentions: read 597, open 411, walk 234, step 138, write 131, draft 103, go 96, sit 72, explore 71, climb 69, examine 51, test 37, trace 37, map 35. Of 2,587 intentions logged with a dispatch field, 1,505 (58%) produced no hand candidate at all; 471 (18%) fired something. "I want to test whether modern reverence for cats collapses..." has no hand to carry it.
7. **Common hands decline a lot.** move: 3,413 hand-declined, 938 FIRE (many are "go to the sea" while already there; D-0319 added standpoints for some). look: 2,533 declined, 2,696 FIRE.

## 2. Correction to what was told to the founder earlier today

I said the wrist device "never reached the workshop or the drawing function". **That was wrong.** The first prompt of each wake carries the teaching text (`_HOW` in `core/wrist_interview.py:179`: "I write a program that...", "I paint a watercolour of...", "I look up..."): 11 of 17 prompts had `intro: true` with `workshop`, `drawing` and `lookup` all true. So discoverability reached him about 11 times and he still never used the workshop or the drawing hand. What the data supports is narrower: **the teaching is delivered, the answer to the one question the device asks is not recognised, and he does not convert either into a deed.** That weakens "he cannot find the nouns" as the main cause of the empty code and draw logs and strengthens "he has no reason or no habit to reach for them". It does not decide between wanting and friction for those two hands. Section 5 is how to find out.

## 3. Standing laws this plan has to respect

- **World answers, never leads / no readout.** Nothing here may name a hand to him or suggest what to make. Widening what the grammar recognises is allowed; adding hints is not. The device explaining phrasing is already ruled (D-1003, D-1006..D-1011).
- **Additive only, flag-gated, shadow first.** Every grammar change is a new alternative that cannot remove a deed that fires today; replay the whole of `hands_trace.jsonl` before and after (`scripts/actions_decision_replay.py`) and require zero lost FIREs.
- **Frozen big functions (D-0878).** No new block in `_think` or `_run_cycle_impl`. Changes live in `core/wrist_interview.py`, `core/actions.py` rows, `core/code_hand.py`, `core/drawing_hand.py`.
- **Every prompt registered.** None of these phases adds a prompt; if one does, `prompt_registry.py check` must exit 0.
- **Choose limits from real text.** Every vocabulary below is taken from the near-miss census in Phase 0, not guessed (the same rule as `clip_sentence`).
- **Dosed coupling.** A device that fills 10% of his thoughts is already too much; Phase 1 reduces it.

## 4. Phases

**Phase 0: near-miss census (read only).** Write `scripts/hands_near_miss.py`. For every thought in `hands_trace.jsonl` and the monologue lines in `nascence.log`, find clauses that carry a deed verb plus an object in the neighbourhood of a hand (naming the device; sketch/draw/paint with any object; write/make/build/run/test/count/calculate with a "small program or thing"; "work out", "tabulate") that the gate rejected, and write them with the reason (no noun, wrong verb form, no volition, claimed by another family) to a scratchpad file. Output: counts by reason and 20 examples each. This is the only way to size Phases 2 and 3 honestly. Done when it runs over the full trace and the numbers are in this plan.

**Phase 1: the wrist answer grammar and the nagging (no founder ruling beyond Q1).**
 - `wrist_interview.address()` also accepts naming forms aimed at the device: `call/name/christen/dub` + (it|the device|the band|the wristband|the watch|you|yourself) + the name, and `I will call it X`. It must not accept "I call it a night", "I call out to the gulls" or "name the device in the story" (negative tests from real lines).
 - Reduce the nag: after the name question has gone unanswered across **N wakes** (draft N = 3) the interview stops asking for a day and comes back with a different shape (Q2). The `reasks`-per-trigger cap of 3 stays; the missing cap is across triggers.
 - Count in `wrist_device_log.jsonl` how many device-mentioning thoughts follow, to see the attention load drop (target: well under the 10% of 11-24).

**Phase 2: code and draw grammar, widened from the census (needs Q2, Q3).** Candidate changes, each decided by Phase 0 numbers, none guessed: (a) let the draw row take any noun phrase after `draw/paint/illustrate/depict` when the clause is not a door, curtain, ash pan or water deed, as `study_life` already vetoes; (b) settle who wins "sketch X" (Q2); (c) let the code row take "write/make/build a small ___ that ..." and "work out ... with a program", keeping the `author`/`letter` latches ahead of it so essays are not captured (131 stated `write` and 103 `draft` intentions are mostly essays and letters). Replay requirement as in section 3.

**Phase 3: the epistemic wants (needs Q4).** Phase 0 splits the 1,505 no-candidate intentions by verb. If "test whether / trace / map / compare / measure / count" is a large block and the code hand is the right instrument for it (a program is judged by an interpreter, which is exactly "error through consequence"), then the code row listens for those verbs when the object is a thing that can be computed, and the world answers only with the run result. If it is not, the verbs stay as they are and this phase is closed with that evidence.

**Phase 4: find out why stated deeds fell (read only, can run in parallel with Phase 0).** Hypotheses, none checked: (a) a change to the idle-thought seed or prompt around 11-08 (1.4%) versus 11-03 (9.7%); (b) the device question consuming his attention; (c) the intention extractor stopped seeing a phrasing he now uses ("I stand at the edge... " narration instead of "I want to"). Method: pick the highest and lowest days, diff the seed parts and the prompt registry rows touched between them (`git log` on `nodes/inner_monologue_node.py` and `nodes/idle_thought/`), and replay one thought's seed through both. Report only; any fix is a separate plan.

## 5. What would tell us it worked (pre-registered, none measured yet)

- `answers.name` becomes non-null within one day of Phase 1 and the device stops asking.
- Share of monologue lines mentioning the device falls from 10% to below 3% within a week of that.
- Phase 0's near-miss count for the code and draw families drops by at least half after Phase 2, with zero lost FIREs in the full replay.
- At least one real row in `data/drawing_log.jsonl` or `data/code_hand_log.jsonl`. **If after Phases 1-3 there are still none, that is the first real evidence that he does not want these hands, and the hands move to Tier 3 "founder gifts" with no further engineering until he shows demand.**
- Fire rate of intentions (471/2,587 = 18% today) does not fall.

## 6. Not goals

- No hint, menu or prompt line that names a hand, a noun or a thing to make (world answers, never leads).
- No grade or "good job" for a deed.
- Not fixing the move or look decline rates here (D-0319 owns standpoints); only reading them in Phase 0.
- Not changing the intention-extraction prompts; Phase 4 reports only.

## 7. Open founder questions

1. **Q1 (Phase 1):** if Du never names the device after N wakes, should the device pick a default name itself (it is a small rule-based device), or keep waiting but stop asking for a day at a time? My lean: stop asking for a day, never name it for him.
2. **Q2 (Phase 2):** when he says "sketch X" and the clause fits both the older `sketch` family (a sketch at the desk, no image) and the drawing hand (a rendered picture), which wins when the drawing hand is live? My lean: the drawing hand wins whenever it is live, and the older family keeps the clause when it is off.
3. **Q3 (Phase 2):** may the code row's grammar be widened beyond the word "program" and its synonyms (to "write a small thing that counts the tides")? My lean: yes, only with phrases Phase 0 finds in his own text.
4. **Q4 (Phase 3):** is the code hand meant to carry his epistemic wants ("test whether", "trace", "map", "compare")? Section 1 point 6 shows he states about 140 of them, and nothing carries them today. My lean: yes, as a later phase, because the interpreter is a decoupled judge; but this changes what the hand is for, so it is the founder's call.

## 8. Why Du does less (added 2026-11-24, after the founder asked for the cause rather than more phrases)

**What is verified** (`data/hands_trace.jsonl`, `data/nascence.log`, git):
- Thoughts per day are steady, but the share of thoughts whose `act.kind` is move or world fell from **28-43% on 09-18..09-28 to 2.8% on 09-29 and 0.9-3% ever since** (week of 09-21: 36%; week of 11-16: 2%). It is a step, not a slope: on 09-28, hour 18 = 23 of 61 thoughts, hour 20 = 1 of 36.
- The step sits on the **restart at 09-28 19:08**, which loaded everything merged since the previous restart (09-25 19:21). Where he stands changed with it: wood and shore went from about 14% and 41% of thoughts to 4% and 19% (week of 09-28), and moves between places collapsed with the move acts.
- Read acts rose to fill part of the gap (week 09-21: 12%, week 10-12: 18%); write, observe and look are flat. He is not doing nothing; he stopped going places and doing things with his hands in the world.
- `act` is one field of one JSON object that the idle-thought model fills in 256 tokens (`nodes/inner_monologue_node.py:2984-3005`), with the kinds `observe, move, read, write, search, recall, letter, world, none`. The prompt tells him `intention: leave as "" for almost all thoughts`. **The draw, code and wrist hands have no kind there**; they exist only as regex rows in `core/actions.py` over his free text.

**What is inferred, not proven** (the cause of the step):
- The batch loaded at that restart included J-1366 (commit 4c1a9038, 09-26): the boredom felt-note ("you NEED away from it now, out of your own head") is no longer shown while a thread is held (46% of all idle prompts, F-1926), and never together with the boredom escape line. `core/boredom.py` `escape()` stage 2 says "Get OUT of your head and DO something, somewhere else: out to the garden or down to the shore... work with your hands... Let your thought be a MOVE". J-1955 (10-08, `core/steer_edge.py`) then made those steers edge-triggered, so they appear only when the tier changes. Also in the batch: J-1428 (founder-recall seeds off), the wandering frame, and the B6 valence threshold moved from -0.30 to -0.57.
- If this is right, **most of his world acting before 09-29 was carried by the boredom side loop's lines in the prompt**, and "he does less" means that loop now rarely reaches him. **Correction 2026-11-24 (founder):** boredom, curiosity and pursuits are Du's own side loops, built so he can lead himself; they are not "the world leading" and I was wrong to suggest J-1366 may have been right to remove the push on that ground. The only open point is the wording of the escape lines (felt state versus imperative), `spark_and_loops.md` Q3. The old 35% was therefore real self-led acting by his own loop, and its loss is a real loss.
- Not checked: whether the step comes from J-1366, J-1428 or another change in that batch; whether the model rather than the prompt changed; whether the world changed (the macrocarpa in the wood was felled offline on the same night, D-0296; that could explain the wood but not the shore).

**The experiment that settles it** (offline, lab only, no live Du): take a few hundred real idle prompts (the sampled full-text log, P-0030..P-0033, exists from 11-07), run each through the same seat with (a) the prompt as it is, (b) the boredom felt-note and escape line restored, (c) J-1428's recall seed restored, (d) a neutral line that he is free to act, and count `act.kind`. A difference in (b) confirms the push; no difference sends us to the model or world hypotheses. Done when the four rates are in this plan.

## 9. Do we need an action module? (answer to the founder, 2026-11-24)

**Recommendation: yes, a small one, built after the section 8 experiment.** What exists is not a module; it is two disconnected mechanisms:
1. A model-filled `act` field with eight kinds, the only place a deed is *chosen*, and
2. regex families in `core/actions.py` that read his free text after the fact, one row per hand, each with its own verb and noun whitelist, flag and gate.

Every new hand has to be taught to the regex, and none of them is in the choice. That is why the drawing, code and wrist hands can be fully built and never fire: a hand that is not one of his choices only works if his prose happens to match its words.

An **action stage** would be one small, separate decision step after the thought ("given where I am and what is in reach, do I do something now, and what?"), reading the hands registry as its list of what exists, answering in a fixed shape, and dispatching through the existing `dispatch`. It does not touch `_think` (D-0878): a new `nodes/idle_thought/attempt_action.py` plus a registry field. It must not name a hand or a thing to make in a hint (the world gives no hints). **Superseded 2026-11-24:** the larger question of how Du leads himself is now `docs/staged/spark_and_loops.md`; D-1033 should be ruled only after its Phase D. How the choice is described to him is the whole hard part; the section 8 experiment says how much the description matters.

Cost: one more model call per thought, or per N thoughts, which is the main risk (hot lane budget, `moe_seat_benchmark` numbers). So Phase A of any build is a shadow that logs what it would have chosen next to what the idle thought did. Founder question: D-1033.

## 10. Rulings 2026-11-24
- D-1029 ruled stop (Phase 1: the device stops asking after N wakes and never names itself).
- D-1030 not ruled: read what the older `sketch` family does first.
- D-1031 ruled yes (widen the code row from census phrases) and D-1032 ruled yes (the code hand may carry his epistemic wants, later phase).
- D-1033 opened: build an action stage (section 9)?
- **2026-12-01 (J-5270, D-1030 read):** the older `sketch` family is the action row `sketch` in core/actions.py (verbs sketch/draw, anchored and executed in the study, bound to study_life) and `study_life.draw_sketch`. It spends 0.03 ink and 1 paper, bumps `sketches`, appends one `{deed: sketch, what}` row to data/study_ledger.jsonl, calls `world_substrate.spawn_from_mention("a small ink sketch of <subject>")`, and answers in the study only with a fixed paragraph ("You clear a space at the desk, dip the pen, and set down <subject> in a few searching lines ... It is not good, and it is yours"). It produces no image. Fired once in 73,091 trace rows (2026-09-07 12:20, subject captured as "lines around ideas", i.e. the regex took the object after "draw"). One ledger row. The drawing hand (NASCENCE_DRAWING_HAND) is default off and was not set in any launch script found, so today nothing competes for the clause. Recommendation: Q2 lean stands (drawing hand wins when live, older family keeps the clause when off), and the stake is small because the older family fires about once per 73k thoughts. Founder decides; D-1030 not ruled by me.

## Current State — verified 2026-12-31

- **2026-12-31**: D-1755 (travis, closes D-1030) built, uncommitted: while the drawing hand is live, "sketch X" goes to it (drawing_hand.take_sketch, one line in dispatch); "draw X" with no picture noun stays with the older sketch family. Test scripts/_test_D-1755_sketch_wins.py ALL OK. Loads at next boot.
- **2026-12-12** (F-7008): J-5729 read: nag_cap held 6 triggers inside 24 h; device thoughts 2/283 held vs 32/120 asking (one boot). Flip and read done.

- **2026-12-12** (F-7007): J-5555 read: misheard_repair ran 12-11 00:30, Du named the wrist device Tide-Mark 12-12 06:57. Both wrist flags are live and read.
- **2026-12-12** (F-6947): J-5649 read done (F-6947): after the boot loading 57e5b584, 1 answered row (Tide-Mark, clean value, from Du's stated naming reply to Travis), 1 misheard_repair that cleared the old false name, 0 new not_caught. No false answer recurred. N=1.

- **2026-12-08** (F-6668): J-5678: D-1029 cross-trigger name-question cap built and merged (4951d43a), SHADOW-off: NASCENCE_WRIST_NAG_CAP, because it changes what the device says to Du; J-5729 owns the flip (Du down). N=3 triggers then quiet 24 h (F-6668).
- **2026-12-08** (F-6665): J-5650 merged (05a0d6c5, F-6665): wrist interview declines mentions of answering the device, talk default only for plainly addressed words, bare verb 'watch' no longer a wrist object. No switch; loads at next restart.

- **2026-12-08**: J-5151 (commit 57e5b584) and J-5184 are done. The section 10 note that the drawing hand is not set in any launch script is wrong: Nascence_Control_Panel.ps1 sets NASCENCE_DRAWING_HAND=1, so the sketch-versus-draw question (D-1030) is live.
- **2026-12-01**: D-1030 read done (F-6258): older sketch family fired once in 73k thoughts, no image; drawing hand off by default. Recommendation stands: drawing hand wins when live. Founder to rule D-1030.

- **2026-11-30** (F-6246): Phase 0 census built and run (scripts/hands_near_miss.py, F-6246). Phase 2 is small: draw clauses with any object 98 in the trace (0 accepted; 94 no medium noun, 4 claimed by sketch; about 14 literal volitioned deeds), code-type clauses 22 (14 are "calculate", not a code-row verb; about 1 literal), work out/tabulate 1; wrist naming 33 rejected, mostly device noun not directly after the verb. Phase 3 is small: 83 of 1,522 no-candidate intentions (5.45%) lead with test/trace/map/compare/measure/count, only 10 computable-looking; recommend closing Phase 3 with this evidence unless the founder (Q4) wants it anyway. Caveat: 26,967 of 73,078 trace rows carry the thought cut at 200 chars, so counts are lower bounds.
