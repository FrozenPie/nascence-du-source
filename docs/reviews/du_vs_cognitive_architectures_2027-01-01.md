# Du beside LIDA, NARS, ACT-R, Sigma and Generative Agents (T-0290, 2027-01-01)

Travis passed in a GPT comparison and asked what each project does best, how, and what Du can learn. Three agents read
the papers and one inventoried Du. Claude did not re-open the papers or re-check the code lines; marks below are the
agents'. Nothing was built or run.

## Short answer

Each of these projects has at least one **number computed from experience that changes what happens next**, and at least
one **test that could have failed**. Du has a much wider running system than any of the experiments, but keeps few running
tallies of how his own judgements turned out, and has not run a controlled test that a learned thing carries to a new case.

Their evidence is also narrower than it sounds: tiny hand-built tasks, mechanisms often added for the study, and nothing
I found that tests months of operation.

## What each does best, how, and what Du can take

### NARS: learning from a few events, and unlearning

- **How.** Every belief keeps positive and negative evidence. Frequency = positive / total; confidence = total /
  (total + 1), so it never reaches certainty. A belief predicts; when its condition occurs, a small negative is entered
  at once and success outweighs it. Attention priority, truth and long-term usefulness are three separate numbers.
  It acts only above a threshold, and tries things at random when nothing passes.
- **Shown.** A Skinner-box study (simple, reversed and context-dependent choice; test scores about 92-100%). A
  same/opposite study where untrained pairs were answered correctly.
- **Limits.** Symbolic input, explicit feedback, no noise; the relation machinery was added by the authors for the study;
  no baseline or ablation seen.
- **For Du.** His own parts judge whether an expectation of his held and how sure he is; code only keeps the tally, so
  one judgement builds on the last. Travis, 2027-01-01: a judgement made by any part of Du is Du's own work, including
  one about himself. Where the judge is a different one of his models from the writer, it is also better evidence.
  Pieces exist: capability beliefs (`core/competence.py`), a procedure ladder that counts refusals
  (`core/procedures.py`), prediction error into the tension ledger, an object-permanence ledger in shadow
  (`core/belief_ledger.py`). What `competence.py` does today (read 01-01): a fixed formula moves the number, fed mainly
  by the scene model's own coherence rating, plus user corrections and drill scores. That rating was read on 12-11
  (J-3557) as mostly restating whether any contradiction was listed. So the first gap is that he is not yet asked the
  question directly: did this work, and how sure am I. No general confidence on ordinary memories was found.

### ACT-R: what gets remembered, and when nothing does

- **How.** A memory's strength is the log of all its past uses, each fading with time (ln Σ t^-0.5). Cues spread
  activation to it, but a cue linked to many memories gives each one less (the fan effect). Near matches count with a
  penalty. Below a threshold the memory is **not retrieved at all**.
- **Shown.** Decades of fits to human response times, errors and some brain data.
- **For Du.** His main retrieval scores similarity × recency × seed weight (`core/memory/store.py:2435`). No use count, no
  fan penalty, no "cannot recall". Only 6-14% of served memories get used (F-4273). The strength formula is a ready,
  tested shape for the read-count question (D-1758), and the fan penalty is the textbook answer to hub memories. Replay
  logged queries with each term on and off before switching anything.

### LIDA: one bottleneck for attention, action and learning

- **How.** Small watchers each look for one concern and form coalitions. One wins per cycle and is broadcast. **Only what
  was broadcast is learned from.** After a win there is a refractory dip, so the same thing does not take the next slot.
- **Shown.** Four small agents matching human timing and attention results, including the attentional blink.
- **Limits.** Timing was tuned to fit; the four agents did not learn; no ablations.
- **For Du.** His broadcast has one consumer, the idle thought. An additive version: what wins attention is what gets
  strengthened in memory and procedure (strengthen only; block no writes). The refractory dip is what the habituation
  parts, reported as shadow, are for, and bears on the repeated-topic question (D-1757).

### Sigma: feeling-like signals computed from one substrate

- **How.** Surprise = how much a learned expectation had to change. Desirability = how close the state is to a goal.
  Surprise plus goal difference steers attention to use what he knows; surprise plus unfamiliarity steers curiosity to
  explore. A recalled episode may be a composite of several.
- **Shown.** Toy data and simple game tasks; no human comparison.
- **For Du.** Du computes surprise but nothing combines it with goal relevance to change priority. This is direct input to
  the core affect and appraisal plan (D-1610). Recalled composites should be labelled as composites.

### Generative Agents: memory, reflection and planning over days

- **How.** Retrieval = recency + importance (model-rated 1-10) + relevance. When recent importance passes a total, the
  agent writes questions and then insights that cite their evidence. Plans are day, hour, then minutes, and can be redone.
- **Shown.** Removing reflection, planning and observation each lowered how believable 100 human raters found the agents.
  Believability is all that was measured.
- **Trap.** The released code weights the three terms unequally, and its recency line appears to favour the **oldest**
  memory (read, not run). Do not copy it.
- **For Du.** Mainly the method: remove one part, keep everything else, and compare.

## The experiment worth doing first

Transfer. A test is already specified and never run (`transfer_reuse_test_spec_J-6355_2026-12-19.md`: taught, not taught,
taught something unrelated, with a 0.20 pass line). Three changes from this reading:

1. **Use invented material.** The model inside Du already knows real principles and "same/opposite", so a NARS-style task
   on real content tests the model, not Du. Invented creatures or world rules cannot be known in advance.
2. **Probe untrained combinations** (learn A-B and A-C, ask B-C), as NARS did.
3. **Compare with the bare model** given the same recalled text, so a pass says whether Du's memory and study did more
   than put a sentence in a prompt.

## Suggested order

| # | Work | Kind | Already logged |
|---|------|------|----------------|
| 1 | Run the transfer test with the changes above | lab, needs local model | J-6355 spec, I-0255 |
| 2 | Offline replay of retrieval: use strength, fan penalty, threshold | lab | D-1758, J-5275 |
| 3 | Du judges for himself whether his expectation held and how sure he is; keep the tally (plan on existing parts) | plan | belief ledger |
| 4 | Surprise × goal relevance into the appraisal plan | plan input | D-1610 |
| 5 | Refractory dip and strengthen-on-broadcast | check shadow data first | D-1757 |

Also already logged and relevant: stuck point as its own small goal (I-0246, from the Soar survey).

## Where the GPT text was wrong or too strong

- NARS reached 100% from the second training block, not throughout training.
- "Learned relational rules" leaves out that pretraining reinforced those patterns and new machinery was added.
- LIDA's 283 ms is slower than the human 200 ms it was compared with, on tuned timing. 107/213/427 ms are the tested gaps,
  not results.
- Generative Agents: the crowdworker did not differ significantly from the fully stripped agent. The "not evidence of
  agency" caution it attributes to the authors was not found in the parts read.
- "Du has a broader demonstrated picture": broader operating picture, yes; demonstrated under controls, no.

## Not opened

Sigma's 2015 emotion paper, the ACT-R city-size full text (its claim rests on a search summary) and reference manual,
LIDA's attention and learning papers. The NARS Frontiers texts were only spot-searched.

## Sources

- LIDA 2014: https://ccrg.cs.memphis.edu/assets/papers/2013/franklin-ieee-tamd11.pdf
- LIDA attentional blink: https://iccm-conference.neocities.org/2012/proceedings/papers/0069/paper0069.pdf
- NARS operant conditioning: https://arxiv.org/html/2405.19498v1
- NARS same/opposite: https://arxiv.org/html/2505.07079v2
- ONA paper: https://cis.temple.edu/tagit/publications/ONA.pdf
- ACT-R chapter: https://www.ai.rug.nl/~niels/publications/taatgenLebiereAnderson.pdf
- Sigma episodic memory: https://escholarship.org/content/qt1tt4x02k/qt1tt4x02k.pdf
- Sigma agents: https://arxiv.org/pdf/2101.02231
- Generative Agents: https://arxiv.org/abs/2304.03442 ; code https://github.com/joonspk-research/generative_agents
