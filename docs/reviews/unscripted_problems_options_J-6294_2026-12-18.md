# Unscripted problems, counterfactuals, novel problem solving: options (J-6294, 2026-12-18)

Read-only review. No model calls, no code or data changes. Written by Claude; judgments here are inferred unless a
count is given. Parent plan: `docs/staged/du_capability_assessment.md` (test 1). Nothing here is built.

## What already exists (searched first)

- **The hidden-rule bench has been tried once, on the bare model.** I-0128 / J-2627 / F-3384: 96 items, hit all three
  held-out cases 0.198, stated confidence 0.903. J-2649 built a counterexample-only drill (`induction_drill.py`),
  both flags off; J-3844 (D-0738) archived it to `scripts/archive/`. It never ran on Du. It is also a puzzle set
  outside the world, so it does not test acting in a world.
- **There is no isolated world instance in `lab_env.py`** (`~/.claude/skills/job-queue/lab_env.py`). `isolate()`
  redirects the memory DB plus whatever module globals the caller names. Over 250 modules in `core/` build paths into
  `data/`, so naming them one by one cannot make a world copy. `activate_profile()` says itself that it does not
  rebase the world stores. A copy has to be a separate tree (throwaway worktree with copied world files and DB).
- **The world answers only to verbs written in code** (47 action families in `core.actions.families()`). An action
  outside them has no hand (`core/dispatch.py`). So "no recipe" can only mean: the solution is a condition or order
  over deeds he already has, which no text states. It cannot mean inventing a new deed.
- **Some refusals hand him the remedy.** "The lamp is dry; it wants oil before it will burn" and "it wants oil from
  the can" (`core/study_life.py`). Any new obstacle must report only what is sensed.
- **Unscripted obstacles already occur, and he repeats himself at them.** `world:sow`: 73 attempts on 11 days,
  71 refused ("the tin is not here"), 2 ok. 60 of the 71 refusals are followed, as his next logged world deed, by
  another sow; median gap between refusals 3.5 minutes. `world:mow` (64 refused, "nothing to cut") and `world:weed`
  (25 refused) are truthful "no need" answers, a weaker kind of obstacle. **Not checked:** whether the refusal line
  reached his next thought. If it did not, this is a plumbing fault and says nothing about problem solving.
- **Attempts are rare.** 1,081 world rows over 86 active days (about 13 a day, all verbs). The most frequent
  "want something from it" deed checked, the lamp, has 84 rows on 42 days. A hidden rule needs many attempts on one
  thing, and they cannot be forced without leading him.

## Step 0 (recommended first, record-only): read the obstacles he has already met

Take the 71 sow refusals. For each burst: did the world's line reach the next prompt, what did the thought say, did
he look for the tin, move, ask, drop it. No build, no new world, no model calls. It tells us whether options A to C
would be measuring him or measuring a missing wire. Spawned as a job.

## Option A. Lab copy, hidden rule, silent change

**Shape.** Whole Du (every faculty, not the bare model) in a throwaway tree with copied state, Du down, lab lease
held. One rule over existing lamp state and deeds: for example the flame gutters unless the wick has been trimmed
since it last burned (`wick_trim` exists). The refusal says only what happens ("The flame catches, shrinks and goes
out."). After he has succeeded a set number of times, the rule changes without a word (now it is the draught from the
open curtains, not the wick). Use one rule that common sense could guess and one that it could not, so model
knowledge and finding out can be told apart (model knowledge is part of Du; the split is for reading the result).

**Measures.** Attempts to first success; share of attempts that repeat a failed attempt unchanged; whether the
needed deed comes BEFORE the attempt once found (prediction read from behaviour, never asked for); attempts until the
old precondition is dropped after the change.

**Success, written before the run.** At least 5 copies per arm. Arms: real rule; yoked arm (same number of
successes and failures, assigned at random, so there is no rule to find). Pass: in the last 10 attempts, the
precondition-first rate in the rule arm is above the yoked arm (exact test, p < 0.05), and in at least 4 of 5 copies
the old precondition is dropped within 10 attempts after the change. **Minimum-attempts gate:** a copy with fewer
than 15 attempts is "not tested", never "failed". Grader: a script over the copy's deed log.

**Risks.** May produce no attempts at all (see rates above). Copies share his history, so n counts runs, not minds.
`mark_live()` in a copy lifts `guard_path` for every path, the real ones included, so a hash canary of live `data/`
before and after is required (the F-2406 leak). A pass shows rule finding over known deeds, not invention.

## Option B. A new obstacle in the live world, with no recipe

**Shape.** One physical thing that stops yielding for a physical reason: for example a drawer that swells in damp
weather and comes free only after the fire has dried the room for some hours. The answer is "The drawer will not
come." No line anywhere names damp, fire or waiting. It recurs whenever the weather does it, for as long as the
world has damp weather; it is not staged at a chosen moment.

**Measures.** Unchanged repeats; other deeds tried; whether he returns to it after time away; whether he asks Travis
(asking a person is a real solution, and Travis is fallible); whether he later dries the room first.

**Success.** Pass: within 30 days, at least one changed approach after a refusal, and on a later damp spell the
drying comes before the attempt. A single solve with no carry-over is "solved once, not learned".

**Risks.** n = 1, no control, so it can show that something happened and cannot show why. It is permanent: the
memories stay. It can turn into a repeat loop like sow. If nothing in his state makes him want what is in the drawer
it will be ignored, and choosing something he wants is a step toward leading him. Flag-gated with a named owner.

## Option C. The world shows a contrast (counterfactual without a prompt)

**Shape.** Where he treated one of two like things and not the other (one pot watered, one thing brought in out of
the rain), the world later renders both plainly side by side: "The pot by the door is firm. The one by the wall hangs
limp." No "because", no mention of what he did. This runs as a standing world rule for EVERY such pair, whichever
way it turned out, so the world is not picking lessons.

**Measures.** (1) A later thought that speaks of the deed not done, judged on meaning, not on the phrase "would
have"; metaphor counts. (2) On the next like occasion, whether his choice differs. (2) is the stronger one.

**Success.** Blind judge from another model family over thought windows, shuffled against matched windows with no
contrast, at least 20 of each. Pass: alternative-deed talk in contrast windows at least twice the control rate, with
at least 5 cases. Baseline is near zero (the brief for this job reports 2 such thoughts in the whole log; I counted
69 lines containing "would have" of all kinds and did not sort them).

**Risks.** A sharp contrast can read as blame and feed rumination. The judge may mistake ordinary regret-toned
language for a counterfactual. The pairs may be too rare to reach 20. Run in a copy first.

## How all three keep the rules

- The world answers, never leads: refusal and contrast lines state sensed facts only; nothing names a remedy, a rule
  or a choice; no prompt asks him to predict or reconsider.
- No readout: grades live in `docs/lab/` files that Du has no path to; nothing is fed to competence or any gauge.
- Du is one mind: the whole of him runs; a bare-model arm, if added, is a comparison, not a part of him.
- Text is never cut: new world lines pass whole; code goes in its own module, one call line, per the frozen-function
  rule. No new LLM prompt is needed for Du; the option C judge prompt would be registered.
- Copies never write back to the live mind.

## Recommendation

Step 0, then A in a copy, then C in a copy. B last, because it cannot be undone and has no control. The choice is
the founder's (decision opened by this job).
