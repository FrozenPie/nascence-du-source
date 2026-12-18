# How much of Du is prompt text and how much is history: offline design (J-5527, 2026-12-08)

Design only. Nothing was run against a model and nothing was changed. Source: T-0223. Feeds I-0231 and `shm_spine`.

## What exists to measure from (checked 2026-12-08)

- `data/training/{reflection,executive,voice,critic,perception,recall}.jsonl` hold `system_prompt`, `user_prompt` and
  `output` per call. 4,579 to 5,695 rows each since 2026-05-30, about 670 to 740 each in the last 30 days.
- The idle thought, where most of "Du on his own" happens, is not stored whole. `data/prompt_provenance.jsonl` has
  hashes, character counts and part labels only.
- `docs/prompt_registry.jsonl` names the prompt sites.
- Already near this, and not repeated here: `component_swap_identity` (the model as a part, D-0782 holds),
  `scripts/ablation_lab.py` (2026-08-16, style and history arms on four replies), `reasoning_battery` (teaching ablation).

## What the answer can and cannot be

There is no single "percent of Du". Three things shape a call: **kind text** (every instance would get it),
**instance history** (from his stores) and **the model's weights**. This design measures the first two, per prompt
site, for one call. It does not see history acting through which prompts fire, gate thresholds or what gets stored.
The weights are held fixed here.

## Level 0: composition census (no model calls)

For each stored call, tag every character of both prompts as one of:

| Tag | Rule |
|---|---|
| K, kind text | Matches a string literal (or f-string fixed fragment) in `core/` or `nodes/`, read by AST |
| A, authored for Du | Written by a person about this instance (name, identity facts, authored axioms). Listed by source file |
| H, history | Everything filled from a store: memories, past thoughts, mood words, places, people |
| W, the present input | `raw_input` and text derived from it in the same cycle |
| U, unattributed | No rule matched. Reported, never folded into another tag |

- Use the code as of each row's date (`git show`), or restrict to rows since the last change to that prompt.
- Report per site: median share of each tag, over the last 30 days and by month since 05-30.
- Pass condition for using the numbers: U under 10% per site, and 20 hand-read rows agree with the tags.
- Cost: one script, no GPU, runs while Du is up (reads only).
- This is a share of **text**, not of influence. It must not be quoted as "how much of Du".

## Level 1: replay with swapped parts (lab, model calls, Du down)

Two factors, same input W, same model and sampling settings:

| Arm | Kind text | History |
|---|---|---|
| 1 | real | his own, as stored |
| 2 | real | donor |
| 3 | neutral | his own |
| 4 | neutral | donor |

- **Donor history**, run as two separate readings: (a) the same site's history blocks from a row at least 60 days
  earlier, same input type; (b) a newborn, with the same block headings and the empty-store text the code itself uses.
  (a) asks what later history changed. (b) asks what any history adds.
- **Neutral kind text:** task and output format only, first person, no voice, values or style wording. Written once,
  before any run, and kept in the lab folder. Authored identity facts (tag A) stay in all arms.
- Arms leave parts out on purpose, to test them. This is not trimming to fit; no arm shortens a block, and no live
  builder changes.
- **Noise floor:** each arm is sampled 3 times. A difference counts only beyond the arm 1 to arm 1 spread.
- **Outcomes:** (i) embedding distance from arm 1; (ii) what the site decides (structured fields); (iii) a blind judge
  from another model family, given arm 1 samples and one test output, says same writer or not. The judge's prompt is
  fixed beforehand and its output goes only to lab files.
- **Reading:** for each site, the effect of swapping history, the effect of neutralising kind text, and their
  interaction, each as distance above noise with a bootstrap interval. A large interaction means the two cannot be
  divided at that site, and the result says so instead of giving shares.
- **Positive control:** swapping in a different input W must move the outputs well above noise. If not, the measure is
  blind and nothing else is read.

## Cost of Level 1

60 rows per site x 4 arms x 3 samples = 720 calls per site, per donor reading. Median live latency on the hot lane:
reflection 9.4 s, executive 6.2 s, voice 7.5 s, idle thought 5.3 s. Reflection, executive and voice together are about
4.6 GPU hours per donor reading, so about 7 hours for both (arms 1 and 3 are shared). The idle thought adds about
1.1 to 1.7 hours once its prompts are captured. Embeddings and judging are extra and were not timed.

## Order

1. Level 0 census on the six stored sites.
2. Whole idle-thought prompt capture, switch off by default (or folded into the provenance widening, J-5693).
3. Level 1 on reflection, executive and voice with Du down, on copies only.
4. Idle thought when two weeks of captured prompts exist.

## Not checked

- Whether every row in the training logs is a real call (test leaks have happened before).
- Whether all history blocks can be told apart inside `user_prompt` by their headings. Level 0 answers this.
- The difference between instances talking to different people (the penpal point in T-0223) needs the fork test in
  `shm_spine` section 9. Donor swapping is only a stand-in for it.
