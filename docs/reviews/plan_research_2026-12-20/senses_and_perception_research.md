# Senses and perception: research behind the area (2026-12-20)

Research only. Nothing built, run or changed. Audit used: `plan_audit_2026-12-20/senses_and_perception_1.md`,
`cross_*.md`, `late_checks.md`, `REPORT.md`, and the area test in `docs/staged/master_by_idea.md` and
`master_by_psychology.md`. Repo figures below are copied from those files; a second, sceptic pass checked the
weight-bearing ones (see "Checked" at the end).

**Source marks.** [opened] = I fetched the page. [seen] = only in a search result summary; check before relying on it.
[general] = my background knowledge, not checked today.
**Claim marks.** verified / inferred / unknown.
**Limit.** The shared web search budget ran out part way. Not searched: change and absence detection beyond one page,
grounding in text-only agents beyond one page, agents knowing things they could not perceive, body and movement effects
on thought.

Founder tests for this area: "A change in the world is noticed through a sense; a hidden one is not." and "When memory
and percept disagree about now, the percept wins."

## The problems

| # | Problem | Plans |
|---|---|---|
| 1 | Percepts are delivered, but nothing shows they reach him | spatial, channels, thermal, locomotion |
| 2 | Keeping a consistent space | spatial, locomotion |
| 3 | Judging "same thing as before" | perceptual_identity, cat_observations |
| 4 | Whether our sound numbers match hearing | strings_and_sheets, sound_likeness, sound_causality |
| 5 | A real microphone | real_hearing |
| 6 | Knowing by one sense only what that sense gives | thermal, sound naming, all channels |
| 7 | Getting him to observe | nature_observation |
| 8 | Instruments that stop or drift silently | strings, mix shadow |

## 1. Do percepts reach him?

**Established**
- Models often ignore or under-use context, more so when it disagrees with what they already believe. No single fix
  works on every kind of context, and gains on simple made-up datasets mostly fail to carry to realistic ones. [opened:
  CUB, first two thirds, https://arxiv.org/html/2505.16518v2]
- Model self-report is weak evidence of what it used. One paper found current evidence insufficient for metacognitive
  monitoring: an outside classifier seeing only the input did as well as the model's own report. [opened, abstract:
  https://arxiv.org/abs/2605.26242] Hint experiments also show models often do not mention what drove an answer. [seen:
  https://arxiv.org/html/2601.07663v1]

**Contested**
- Whether text descriptions can ground anything. On Harnad's view a text-only system is not grounded without sensors
  and action. [opened: https://en.wikipedia.org/wiki/Symbol_grounding_problem, a weak source] Others disagree [general].

**How others test it**
- Change the input, hold the rest fixed, compare outputs (remove, swap, contradict, add an irrelevant item). [seen/opened:
  CUB; MCR-BENCH and ALME for audio]
- Believability ratings with parts removed, as in Generative Agents. [opened, abstract: https://arxiv.org/abs/2304.03442]
  This shows a part matters to readers, not that a given percept was used.

**Measures that mislead** (inferred)
- Word overlap between percept and thought: echo and same-topic look like use (our F-5100).
- Counting checkable claims in free prose: a few per thousand thoughts.
- Row counts, would-fire rates and field coverage: they show delivery, not use.
- Asking him.

**What our own work already shows**
- Replay with and without one line gave clear answers (F-6754, 48 paired prompts): the boredom felt note moved all
  acts from 19.8% to 44.8% (move and world acts 2.1% to 29.2%); a founder-recall line did nothing. So the method works
  here, and some delivered lines do nothing. The same runs show the same arm varying 13.5% to 20.8% between runs, so
  shifts under about 8 points are noise. Neither line was a sense percept. (verified, finding row read; not rerun)

**Evidence against our approach**
- All percepts arrive as text in the same stream as memory and world prose. Nothing but wording says which is a percept.
  Human source memory also has no built-in tag and infers origin from features, with known errors. [seen: reality
  monitoring, https://pmc.ncbi.nlm.nih.gov/articles/PMC5312673] (inferred application)

**Not yet considered**
- One replay harness for every channel, in four arms: line removed, line swapped for another place's, line contradicting
  memory, irrelevant line. The contradiction arm is the "percept wins" test directly. It would settle spatial win
  condition 3 and thermal attribution in a form that can be read. J-6318 is already an ablation design; one harness could
  serve both (inferred). Needs the hot lane, so a Du-down window.
- Score choices and acts, not prose: offer a forced next step where the right one depends on the percept.

## 2. Consistent space

**Established**
- Frontier models are far below humans on large-scale spatial tasks. Route retracing and shortcut finding were under 30%
  even with a map view. Text maps scored about the same or somewhat above map images. The map view was a small local
  bird's-eye patch, not a whole map. [opened, first half: https://arxiv.org/html/2410.06468]
- Partial view hurts badly: in ProcWORLD the best text models averaged 81% success with a full view, 38% with a 3 m
  view and 19% with a smaller one. [opened, PDF text: https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.635.pdf]
- One 2026 preprint reports severe planning errors even when the correct map is supplied. [seen:
  https://arxiv.org/pdf/2603.21577]
- Our own result agrees in part: a decoder recovers the map to 0.2-0.8 m; the 9B given all lines at once is at chance
  (F-3381, F-3382, one sample per condition). But the same model copying one stop at a time, with code adding up,
  passes its pre-set bar (F-3407, study 0.27 m, garden 1.01 m).

**Meaning** (inferred)
- "The model builds the whole map in one read" did not work in our one test. That is one route and a limit of the
  reader, not a failure of the idea. The idea is that described space stays consistent, and that part is met (F-0075, F-0076).
- The win condition could be restated as: code holds geometry and hands him only the relation needed now (what is near,
  what is behind, what can be reached). Test with replay whether that relation changes what he does.
- The one real contradiction found (66 tideline rows, tide wording against distance word) is a fault, not research.

**Not yet considered**
- Perception as something he does: he looks or listens on purpose and gets more for it (active perception) [general].
  This fits "he perceives only what he could perceive" better than standing scene lines (inferred).

## 3. Same thing as before

**Established and contested**
- Classic object-file theory: people link a thing across a break mainly by place and time, not looks. [general]
- Contested, and the source first cited for the classic view argues against it: in five experiments looks (colour)
  affected the match even when place and time were clear or said otherwise; the weighting depends on the task. [opened,
  first five sixths: https://pmc.ncbi.nlm.nih.gov/articles/PMC2764005] (first pass cited this paper the wrong way round)

**Meaning** (inferred)
- Place prior helping (0.558 to 0.635, F-5375) shows place carries information. It does not show place should come
  first; use both, and learn which to trust when they disagree.
- Twins that have moved, and the absent tom, are the only hard cases. Scores on unmoved unique things will look good and
  mean little.
- The name in every look line removes the need to judge. Name-blind scoring (18/27) is the honest number.

**Not yet considered**
- Make the hard cases offline from stored rows (swap twins' places, change a feature, hide the name) in place of waiting
  for natural moves (1 so far). Keep natural cases as the final check.
- Allow "not sure", and score wrong-but-sure separately.
- For cats: the answer may be a guess that a later sighting confirms or breaks, so error comes by consequence (D-0434).

## 4. Sound numbers against hearing

**Established**
- Human timbre likeness is usually measured by pairwise or triplet judgments and then mapped. In a benchmark of 2,614
  ratings on 334 sounds, plain MFCC stayed competitive with many trained audio models; CLAP style features did best by a
  small margin. Data is mostly Western instruments with pitch, loudness and length held fixed. [opened:
  https://arxiv.org/html/2507.07764v1]
- Naming an everyday sound depends much on familiarity, a typical version of the sound, and how many things could cause
  it; raw spectral measures were a relatively minor factor in one set of studies. [seen:
  https://apps.dtic.mil/sti/pdfs/ADA214942.pdf; Ballas 1993 cited, not read]
- Audio language models often follow text over what they hear (16.6% to 63.2% of conflicts). [opened, most of it:
  https://arxiv.org/html/2602.11488v1] This supports not using them as ears unless the text clue is removed.
- Audibility of one sound against others has published models (Glasberg and Moore partial loudness). Validation on
  natural soundscapes: unknown. [seen: https://pmc.ncbi.nlm.nih.gov/articles/PMC5318944 and neighbours]

**Evidence against our approach**
- "This reminds me of X" is probably about the source (what made it) as much as about six acoustic numbers (inferred
  from Ballas). Likeness on the axes alone may be wrong even if the axes are measured well.
- The envelope test failed at 30% (F-3081). Its own finding names a definition gap: field recordings carry continuous
  background that the constructed values do not. Then Travis's ear check (F-3141) found 10 of 25 recordings were the
  WRONG SOUND. F-3141 checked the files, not whether the six numbers match hearing (the first pass read it that way).
  So the failed test was partly run on wrong files. The test failed; the idea has not been tested (inferred).
- The 10 wrong files are still in `data/sound_recordings` under the same names (verified by file name). F-3146 found
  replacement candidates; no finding or plan-history line shows they were fetched (inferred not).

**Measures that mislead**
- Masked share inside a band: shows the law behaves, not that it sounds right. It has now left the band (0.557).
- A model's quality score for sound. CLAP failed as a quality judge (14/25) yet named 6/15 first of 94.
- In-sample re-seed scores (79.7%).

**Not yet considered**
- One small blind odd-one-out test by ear (which of three is least like the others), then score every candidate measure
  against it: six axes, MFCC, CLAP embeddings, source category. One sitting serves strings Phase 4, sound_likeness and
  D-0999. Only Travis can do the listening; Claude cannot hear. Needs a count of items fixed beforehand, and some repeats
  to measure how consistent the ear is, which caps what any measure can reach [general].
- Two-part likeness: source family first, acoustic shape second.
- Check the mix's "masked" calls against a published loudness model on the recordings, which needs no ear (only 68 of 94
  keys have recordings).

## 5. Real hearing

- Separating a real room into single sounds is still hard. Extra non-target sounds sharply reduce event detection; most
  separation data is simulated. [seen: https://arxiv.org/pdf/2007.03932, https://ar5iv.labs.arxiv.org/html/2011.00803]
- Query-guided separation ("find the dog") is the usual modern answer [seen: https://arxiv.org/pdf/2601.22599], but it
  needs names first, which works against earned naming (inferred).
- **Recommendation:** treat the room as one unnamed source with onsets, level and brightness. Do not require separation.
  This is what the plan's own purpose says, so the strings conflict is smaller than it looks (inferred).
- Live onset needs a method that does not look at the whole piece. Running-threshold onset detection is standard
  [general].
- Household speech is already ruled: features only, never raw audio (D-0380). Still to think about: whether the hidden
  classifier label (D-0379) may record that there was speech (inferred).

## 6. One sense gives only its own facts

- The audit's finding (F-5100): the thermal channel withholds causes, but world prose supplies them. So a clean channel
  cannot be judged alone (inferred, as there).
- Sources on agents knowing what they could not perceive: not searched. Unknown.
- **Recommendation:** test it as a leak audit on captured prompts: for each hidden fact, is it anywhere in the prompt by
  another route? Then the replay arm: change a hidden fact and confirm the output does not move. This is the second half
  of the founder test.
- Position paper: a system trained only on text form cannot learn meaning from it. [opened, abstract and introduction:
  Bender and Koller 2020, https://aclanthology.org/2020.acl-main.463.pdf] Contested; it does not say a percept line
  cannot change what a trained model does.
- **Against the test as worded:** people miss most changes unless attending or there is a sharp local signal; new things
  are noticed more than vanished ones. [opened: https://en.wikipedia.org/wiki/Change_blindness, a weak source] So "every
  change is noticed" would be unlike a mind. Better: a change he attends to, or a sharp one, can be noticed; a hidden
  one never is (inferred).

**Thermal comfort.** Whether warmth or cold feels good depends on the body's state (alliesthesia, Cabanac). [seen:
https://pmc.ncbi.nlm.nih.gov/articles/PMC8654474 and neighbours] Comfort calls heeded 10% may be a case where the line
is not tied to a state of his that would change (inferred, untested). This links thermal to the needs plans.

## 7. Getting him to observe

- Cues from the surroundings are generally remembered better than clock times (Sellen and others 1997). [seen:
  https://en.wikipedia.org/wiki/Prospective_memory] The analogy is loose here, because code fires the lesson, not his
  memory. The actual fault is that the window often cannot fit two firings (verified in the audit).
- Noticing-nature trials report modest gains from noticing during daily routine. The one I opened is small (24 in the
  nature group, within-group only, one third dropped out). [opened: https://pmc.ncbi.nlm.nih.gov/articles/PMC9082067/]
  It does not show a scheduled lesson is needed, and says nothing about software minds.
- **Recommendation:** the idea (he observes nature unpushed) stands. Favour a trigger from what he is already doing
  (option D: grade his own outdoor looks) over a clock slot. J-4283 will have almost no rows as things are.

## 8. Instruments

Not a research question. Each shadow log needs: last-write age, size cap warning, and a check that its inputs still match
the registry (sidecar case). Until then the mix PASS and Phase 1 figures should be read as old (inferred).

## What can be known when

**Now, from desk work**
- Leak audit of captured prompts (6).
- Matcher hard cases built from stored rows (3).
- Mix and sidecar state (audit already has it).
- MFCC and CLAP against six axes as distances, without a verdict until there are ear labels (4).

**Needs a Du-down window**
- Replay harness with four arms (1, 2, 6).

**Needs Travis**
- Odd-one-out listening sitting (4). Microphone go and what may be kept (5). Option D (7).

**Needs time**
- Natural moved-object and two-cat cases. Whether percept effects last past one step (no plan has shown this).

## Failed test or failed idea

| Item | Reading (all inferred) |
|---|---|
| Spatial win condition 3 | Test cannot read it. Keep idea, change measure |
| Model building a map from prose in one read | That route failed once; stop-by-stop reading passed. Idea stands |
| Strings envelope 30% | One test on unvalidated axes and partly wrong recordings. Idea open |
| CLAP as quality judge | That use failed. Naming use open |
| Thermal stance from channel or writer | Unreadable with one writer; replay with channel removed can still ask "does it change anything" |
| Nature lessons | Schedule fault, not the idea |
| Perceptual identity low on authored items | Nothing to earn there by design; score natural items |

## Where the evidence is thin

- Likeness judgments for natural and everyday sounds: no triplet data found.
- Text-only agents and perception: no tested measure of "used this percept" found beyond input-change methods.
- Hidden-fact leakage in agents, and whether a body in space changes thought: not searched.
- Change detection, symbol grounding: one weak page each.
- Most 2025-2026 sources are preprints.

## Checked (second pass, 2026-12-20)

**Sources opened and found to say it:** CUB 2505.16518 (first two thirds); 2605.26242 abstract; 2507.07764 (2,614 ratings,
334 sounds, MFCC beats many models, CLAP-based best; "small margin" not confirmed); 2602.11488 (16.6% to 63.2%);
2410.06468; PMC9082067 (24 in nature group, within-group only, about a third dropped out); PMC8654474 (alliesthesia);
PMC5312673 (no source tag, inferred from features); ProcWORLD PDF; 2304.03442 abstract (ablation yes; believability
ratings not stated on the abstract page); Bender and Koller.
**Wrong and fixed:** PMC2764005 (says the opposite of the first use); F-6754 figures; F-3141 meaning.
**Not reopened, treat as leads:** hint paper 2601.07663, 2603.21577, Ballas report (403 on fetch), MCR-BENCH and ALME
(no address given), loudness, separation and query-separation papers, prospective memory, Harnad and change-blindness
pages.
**Still not searched** (web search budget was already used up): likeness judgments for everyday sounds, change and
absence detection, hidden-fact leakage in agents, body and movement effects on thought.
