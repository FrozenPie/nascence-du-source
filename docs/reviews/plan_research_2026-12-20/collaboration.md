# Where the plans can work together (2026-12-20)

For a future session with no memory of today. Research only. Nothing was built, run, switched or changed except this file. No model calls. No new web searches: outside research lives in each area's `_research.md`.

**Read with:** the 14 `<area>_recommendations.md` files in this folder. This file names what crosses them.

**Labels.** **verified** = I opened the code, data or ledger row today. **area** = stated in an area file (its own label applies there). **inferred** = my reasoning. **unknown** = not established.

Short area names used below: affect, goals, memory, thought, deeds, knowledge, identity, social, school, senses, sleep, world, models, instruments.

## 0. Short answer

1. No area found an idea that should be retired (area). The narrow "failed" verdicts are about methods: self-report as proof, one-text or one-call judging, similarity as proof of a link, confidence numbers where there are no errors.
2. The same few things are being designed many times: a with/without replay, test rules, a count of real opportunities, a labelled sheet of real cases, a record of what happened after an act.
3. The biggest shared gap: **the result of an act does not come back to anything** (need, goal, claim, self-claim, intention). (inferred from seven area files)
4. Nothing needs a new plan per area. It needs about six shared pieces, in the order in section 7.

## 1. New cross-area findings (checked today)

| # | Finding | Label | Who it changes |
|---|---|---|---|
| X1 | **The most-quoted lab (F-6754) is narrower than several areas read it.** Pool: mid-thread, non-wandering prompts (48 of 97 rows). The "recall line did nothing" result is the founder-recall line measured on **act rate** only (-2.1 and +3.1 points). It says nothing about whether recall changes what he says. | verified (F-6754, J-5152_data) | senses, memory, sound plans, social: do not cite it as "a reminder line does nothing". deeds, thought, world, senses: the boredom result is mid-thread only, where live code holds the note back (affect section 1) |
| X2 | **F-6754 already gives a noise floor for act rate**: the unchanged arm ran 13.5 to 20.8 percent over four runs, so shifts under about 8 points are inside the spread. | verified | models and affect say none exists. Use it as a first guide, then measure per setup |
| X3 | **Goal lapses and lost threads share one cause, at least in part.** A goal from a question is marked "lapsed: frontier faded" when its frontier row fades (`core/goals.py:600`). Rows fade after 21 days unvisited, or when more than 24 are open (`core/frontier.py:39-40, 560-563`). | verified code; how much is the cap is unknown | goals (endings mostly lapses, the softmax read), thought (return, follow-line closes nothing), goals curiosity (96% of births fade, F-4707) |
| X4 | **Dream symbols compete for the same 24 places** (`nodes/dream_node.py` `_ground_symbols` to the frontier, at most two a night). | verified call; effect unknown, probably small | sleep, goals, thought |
| X5 | **The knowledge area already owns the senses area's "untested" founder test.** Senses says no plan tests "percept beats memory". `plans/executive_world_grounding` (D-0068, PERCEIVE overrides RECALL) does; its read had 4 usable conflicts, inconclusive (F-5080). | verified | senses, knowledge, memory: one test, not three |
| X6 | **A "no" from fieldcraft is a dice roll, and it now counts as a skill failure** (`core/fieldcraft.py:105`; `core/procedures.py` `_ROLL_FAILED`, J-6385). Today: 32 procedures, 0 failures. | verified | knowledge: a dice failure must not lower a claim. identity: "I am capable at fieldcraft" rests on these. deeds: "gets better at deeds" cannot be read from success. school: said the same |
| X7 | **The possible gauge leak in memory 2.14 is a different path from the one already fixed.** `emotional_prior_best` scans every `shadow_events` row with no source filter (`core/memory/store.py:3316`); gauge rows carry "self-prediction on ..." (`core/prediction_error.py:136`). F-6777 lists the J-5805 exclusions and this scan is not among them. No such line found in idle prompt captures. | code verified; reaching a prompt unknown | memory, instruments. Do not refile J-5805; this needs its own item (a later session) |
| X8 | **Models says no outside work was searched on whether labels on prompt lines change behaviour.** Knowledge research P3 did find some: certainty and source wording change answers, not in a predictable direction. Nothing found on labels on recalled memories. | verified (knowledge research file) | models, knowledge, memory |

## 2. Shared problems

| Problem | Where it shows | What it means |
|---|---|---|
| **Act results are not written back** | affect (deed and pursuit outcomes write nothing to affect), goals (rewarded choice never run), knowledge ("did not hold" never written; dry barrel refused again 17 times), deeds (no expected result), identity (stands not scored against deeds), memory and goals (nothing moves an intention on), sleep (nothing from night reaches day) | One gap, seven views |
| **Supply: the event almost never happens** | deeds, knowledge, social, identity, school, sleep, affect item notes | Waiting on live rows cannot settle these. Count chances first, or construct cases in a lab |
| **A measure pinned at one value** | stand integrity 1.0; recall wager 0.5; drill ratings 0.95+; epistemic grade nearly all "suspect"; surprise "looping" 98%; demo B | Pre-check for every measure: does it vary |
| **Echo counted as effect** | name uses, mood words, image reuse, peer voices, second voice, shore words | Score an act or a named thing not in the prompt; add a made-up-name arm (thought) |
| **Text likeness used as proof** | memory meaning keys, sleep links (F-6904), knowledge claim matching, re-encounter resolver, achievement judge | Keep likeness to find candidates only |
| **A model that says yes, or a pass a constant answer would also get** | follow-line Phase 0, T4, self-interrogation grader, achievement judge, J-5033 labels | One entry check (section 3) |
| **One labeller, not blind (Claude)** | nearly every label in all 14 areas | A second reader on a sample is a shared resource, not a per-plan job |
| **Fixed word lists deciding meaning, failing silently** | Lane 2 percept bar, study-note mystery words, grounding words, wish detector, "given" detector, correction detector (0 of 261), disagreeing friend (0 of 22,406), challenge trigger | See section 4, the sentence reader |
| **Written but never read** | spatial store, call provenance, narrative log, affect labels, modulation field | Every shadow names its reader and end date (instruments) |
| **Prompt lines alone are a weak way to get new behaviour** | naming hands (E6), wrist teaching, reminders (J-6404: nothing followed in 25 of 34), loop lines no better than a neutral line (E14) | Mostly shown for acting, mostly mid-thread. A felt state line is the one exception seen |

## 3. Shared tests and measures (write once)

### 3.1 One paired replay
Proposed separately by affect, thought, senses, memory, knowledge, social, identity, sleep and world. Build none of them alone.

- **Arms:** item in; item out; item swapped or wrong; irrelevant line of equal length; made-up name where the item holds a name; unchanged arm run twice.
- **Must-haves:** neutral arm (in E14 every added line raised acts, neutral too); positive control (boredom note, **only** on mid-thread prompts in the lab wording, per X1); prompts checked against live capture; only prompts where the choice can depend on the item; score choice and act, then wording; pass line and count fixed first.
- **Existing start:** `docs/lab/J-5152_data/e1_mini.py`. Its prompt pool and system prompt are frozen from late November, and it calls the old chat endpoint (verified); whether it runs on today's engine is unknown.
- **Chain mode** (outputs fed back, 5 to 20 thoughts) is needed for: repetition and sampler (thought, models), injected-line uptake, interrupt and resume, felt state over several steps.

### 3.2 One interrupt-and-cue test
These are the same experiment with different payloads: goals 14 (planted intention, gap, cue), memory T-NEED (planted fact needed, not asked), thought (side matter, then does the line resume), conversational redirect, senses change-while-away, ask-back claim return. Score "noticed" and "acted" apart; include quiet cases where nothing should come back.

### 3.3 One conflict test
Old belief against new evidence, counterbalanced: executive_world_grounding, object permanence violation, memory staleness, error correction then re-assertion, senses contradiction arm. Count both "stopped asserting the old" and "did not just stop saying anything" (knowledge).

### 3.4 One rulebook
Merge the rules written in models (judge entry check), instruments (measurement contract), memory, affect, goals, social, school and deeds into one guideline. Core lines, all already in one area or another:
1. Say whether a fail would fail the idea, the test, the model or the wiring.
2. Beat "always yes", "always no" and "item removed".
3. Planted false cases, including same-topic hard ones.
4. Count chances before uses; state the sample needed; if the pool cannot fill it, say "cannot decide".
5. Check the lab condition against live capture.
6. Check what fills an outcome measure (lapses counted as "acted on").
7. A shadow shows rate, cost and safety, never benefit.
8. Name the labeller; keep a held-back set; nothing shown to Du (D-0434).

## 4. Research or a test from one area that answers another

| From | To | What it answers |
|---|---|---|
| deeds: deed vote asks "what kind of sentence is this" first, beat word lists on unread rows (F-7596) | knowledge, social, goals, world, school | A candidate replacement for the failing word-list gates, including "is this about the thing or a figure of speech". Still misses some metaphor and other-person cases; one labeller |
| goals: acting = lapsing in the softmax read | thought, instruments, identity | Any "acted on" or "reaffirmed" measure needs its contents checked |
| thought: follow-line cap and revival paths | goals | Why so many goal endings are timeouts (X3) |
| thought: wonder stand-ins checked only against asked wonders | goals curiosity | The "no gain" from re-ask is mostly how it was built |
| affect: felt note suppressed mid-thread live | deeds, thought, goals, world | The strongest acting lever is unproven where it fires |
| knowledge P3: corrections often leave the first claim in force; wording effects unpredictable | memory source labels, identity, goals | Test two or three wordings; a label alone may not work |
| memory J-6292: recalled passages change what he says, once making him wrong | knowledge, sleep, social | Uptake in speech exists; its method (returned against rejected) suits importance, doubt seed and dream carry-over |
| instruments: persistence beat every mood forecaster | affect | Any mood-based prediction needs persistence as its baseline |
| school: practical success is chance | deeds, identity, knowledge | X6 |
| senses F-3407: the small model copies per-stop facts, code integrates | deeds (chaining), memory (situation recall), knowledge (object graph) | A tested shape for jobs the model cannot do in one shot |
| goals, J-6404: right place in 94% of lapsed intentions | memory, item_recall, deeds | The failure is not access; it is that nothing brings the intention up and moves it on |
| sleep F-6904: similar is not connected | memory, knowledge, identity | Already seen independently in all three |
| models: balanced banks and planted faults (J-6133) | every area with a judge | A ready instrument pattern |

## 5. Work done, or about to be done, twice

| Duplicate | Areas | Suggested single owner (inferred) |
|---|---|---|
| With/without replay | nine (3.1) | instruments, with memory's J-6318 as first user |
| Judge cards and judge entry check | models, instruments, identity, social | one document: the check admits a bank, the card records a seat |
| Does a second model's objection move him | identity (second voice), instruments (design 2), thought (train fork), knowledge (outside check) | models and judges; one frozen item set with a re-ask-without-objection arm |
| Felt boredom line | affect, deeds (hands friction), goals (spark and loops), thought | affect owns the line and its test; others read the result |
| Unused hands | deeds (opportunity census), world (four-cause table), goals, school (drawing) | deeds, one table using world's four causes |
| Census of chances in stored logs | knowledge, goals, deeds, social, world, identity | one read-only pass, one row shape |
| Labelled real cases | deeds (intention sheet), social (human turns), goals (hard negatives), memory (judged key), knowledge (claim links) | one labelling convention and second-reader sample; sheets stay separate |
| Asking channel | deeds (self_asking), social (ask-back, missing argument), knowledge (ask-back), goals | self_asking, one rate limit |
| Constant wager score | memory 2.14, instruments arm 2 | instruments (predict, then find out) |
| `epistemics_phase_c` home | school (with self-rating) against knowledge audit (into knowledge) | **unsettled**; my lean is school, with knowledge reading it |
| Claim or intention record | knowledge (claim history), goals (occasion), identity (claims against the record), social (what became of a turn), deeds (intention row) | one row shape, separate homes (section 6) |
| "What I see against what I recall" | senses, knowledge, memory | knowledge (executive_world_grounding) |
| DuX1 side tests | memory, instruments | `jsondu` (both agree) |

## 6. Gaps no plan covers

1. **Result comes back.** A shared row: what was held (aim, claim, intention, self-claim), the moment, what he did, what the world or a person answered, could it have said no, what changed. Feeds needs, goals, knowledge, identity. It is a record shape, not a readout to him.
2. **Return and resume** (thought). No plan tests it.
3. **A meant thing comes back at its cue** (goals). No owner.
4. **Percept changes a choice** (senses). No plan tests it.
5. **Night changes the next day** (sleep). No test.
6. **Self-claims match the record over time** (identity). No plan scores it.
7. **Needs meet goals** (F-7600): no need value is read where goals are born or chosen.
8. **Control and recovery**: can he do anything about a bad state (affect).
9. **Holding back**: nothing counts "I do not know", so a change that makes him assert nothing would pass (knowledge, memory).
10. **The world side of being wrong**: beliefs must be able to rise again (the barrel refills).
11. **Founder test reach.** Several master tests have no working instrument (goals, identity, sleep, thought, school). One table of "founder test, instrument, state" would show this on one page. Not written here.

## 7. Order of work, by dependency

**Step 0. Write, no dependencies.** The rulebook (3.4). The result-row shape (section 6 item 1). Specs for 3.1 to 3.3, as arms of J-6318 and not a second harness.

**Step 1. Desk reads, no model.** Independent of each other; step 0 only sets labels.
- Census of chances over stored logs (knowledge 4.1, goals occasions, deeds 282 unreasoned declines, social 13 letters, world unused hands).
- X3: how many question lapses were the cap and how many the 21 days.
- Return and resumption against a random control (thought).
- Prompt leak audit and "which prompts have a choice that depends on this line" (senses). This also sizes step 3.
- X7: does the gauge text reach Reflection.
- Read repeat-after-refusal runs (knowledge).

**Step 2. One founder sitting.** Cross-area calls first:
- May random withholding be used on the live mind (recall asks, ask-back, ignition promotion, sit gate, night items, demo blocks)? Six areas depend on it.
- Does D-1034 (state, no offer) cover world lines? It affects world, motor (the fire line confounds its tests) and the D-0663 world cue.
- Hold the D-0663 felt-note retirement until it is tested where it fires?
- May an expected result and a claim id travel with a deed? Needed by knowledge, deeds, identity.
- Who owns cue-return intentions, and what words for met, settled, faded, set aside?
- The one effect a night should have.
- An absolute floor for seat verdicts (changes D-1000).

**Step 3. One Du-down window, in this order.** Each depends on the one before.
1. Noise floor (unchanged arm twice) and a harness check on the current engine.
2. Boredom note where it fires live (affect).
3. Label absent, true, swapped on recalled memory (knowledge, memory, models). It decides how much of the knowledge chain is worth building.
4. Percept four arms (senses), with the conflict arm (3.3).
5. Memory J-6318 stage 0, then its arms.
6. Chain mode: sampler, one injected line, interrupt and resume.
Then as time allows: judge cards and J-5033 (needs positive labels first), school held-out items, maths ladder, sleep seed-shuffle control, maker design turn.

**Step 4. Later builds these point to (not for now).** Result rows; holding out replay items; first-attempt logging for composition; a log line for instant moves; J-2615 overflow. A restart, whenever it comes anyway, also loads today's uncommitted fixes several areas wait on (take hub, sound sidecar, nature observation, deed-vote provenance) (area; not tested).

**Step 5. Live time.** Needs from step 4 or the founder before weeks of running can mean anything: rewarded and devalued pursuits, interruption survival, night outcomes, self-claim trend, care for the cat.

## 8. Checked and not checked

**Checked today:** F-6754 claim and evidence text, `e1_mini.py`, arm counts; `core/goals.py:585-614`; `core/frontier.py:39-40, 500-567, 1095-1098`; dream call into the frontier; `emotional_prior_best`; the F-6777 text; `core/procedures.py` refusal kinds and `observe_hand`; `data/procedures.json` counts; `fieldcraft._try` and `_graded`; `executive_world_grounding` current state; knowledge research P3; J-6404 showing counts.

**Not checked:** the 14 `_research.md` files other than the lines above, and the audit files; most area figures; how much of goal lapsing is the cap; whether the gauge row ever reaches a prompt; whether the old harness runs today; anything needing a model or live time. I did not open the plan documents except where listed.
