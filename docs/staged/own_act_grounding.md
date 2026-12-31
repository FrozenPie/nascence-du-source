# Own-act grounding: a world claim is grounded by something Du does (staged 2026-12-02)

> **Status: 🔵 DESIGNED — five founder rulings in (D-1215 to D-1219, 2026-12-02); the ask-back (Option 3) is built behind switch `ask_back`, off, never run against a model; the link record with its standing words is built behind switch `own_act_link`, off (J-5424); the claim return is not built. D-1251 ruled: offline replay first (J-5422), switch stays off.**

Jobs J-5392 (design), J-5408 (rulings and the ask-back). Founder ruling D-1190: "A now, C as the goal". A is done by the switch `obs_deliberation`. This plan is C.

```plan-state
stage: designed
phase: D-1215..D-1219 ruled; ask-back built behind switch ask_back (off, unit-tested with a fake model only); link record with standing words built behind switch own_act_link (off, J-5424); claim return not built
verified: 2026-12-28
next: Reword and replay ask_back (job spawned from F-6755); J-5560 flip own_act_link and J-5557 flip skip_pass3 after a restart that carries them; claim return J-5425 waits on 24/30 linked rows
```

## 1. What already exists (searched 2026-12-02, code and ledgers)

Read in code, not run. Most of C's parts are built. What is missing is the link between a claim and the act that tests it.

| Part | Where | State |
|---|---|---|
| Grounder and pass 3 as observer only | `core/deliberation.py:305-320`, switch `obs_deliberation` | on for the next boot. F-6317: his thought is kept raw, but both model calls still run |
| What he perceived, by moment | `core/percept_ledger.py` (`data/percepts_by_moment.jsonl`), switch `percept_ledger` | on for the next boot |
| A deed joined to the thought that asked for it | `nodes/idle_thought/after_thought_bind.py` step 2 (`data/deed_records.jsonl`), switch `deed_record` | on for the next boot |
| A deed kept as a memory, `origin=action` | same file, switch `deed_memory` | on for the next boot |
| Only percepts he is placed to perceive | switch `earned_only` | on for the next boot |
| His own open questions about the world | `core/frontier.py:411-446` (`note_question_ex`, kinds `question` and `claim`), `:1152` seed-back | live |
| Things out of sight he still believes in | `core/belief_ledger.py` (plan `object_permanence`) | L0 only |
| Being wrong, kept | `core/retraction_ledger.py` (1 row ever, I-0142) | live, almost unused |
| What his hands can do | `core/actions.py` (46 hand families), `core/affordances.py`, `docs/guidelines/du_hands_manual.md` (given to him 12-01) | live |
| Looking things up himself | `core/web_hand.py` (plans `web_hand`, `wrist_device`, `closure_producer`) | built |
| Evidence recall when he voices a want | plan `thought_grounding` (routes 1-3), `core/evidence_recall.py` | built; the judge half is now observer only (`obs_evidence`) |
| Reading his intent without a menu | plan `deed_reading` (ask-back faculty, shadow tests only) | staged |
| His notes as dated records, not live world | `core/conversation_records.py`, switch `conv_records` | on for the next boot |
| Reading kept as `origin=reading` | switch `raw_thought` | on for the next boot |

Ledger search (counts, files not read whole): "own act" appears in 7 jobs, 7 decisions, 61 findings, nearly all about Route 2 "own-act pairs" (D-0523) and deeds. No job, decision or finding designs grounding of a claim by his own act. "belief ledger" appears twice per ledger (object permanence only).

So the plan starts here: the percept ledger and the deed record already say "I did this and the world answered that". Nothing yet says "and this is the claim it was about".

## 2. The problem

A thought can state something about the world as if it were so. Until now a model (the grounder) corrected it from its own world knowledge and the corrected thought became his. That path is closed. Now such a claim just stands. It should be able to stand as his belief, be tested by him when he cares to, and change only through what he does or what happens to him.

Laws this must keep: the world answers, never leads. Judges never feed world truth into his chain. Nothing is a fact for him: every kept thing has a source and a confidence in words, never 100%. He learns he is wrong through consequence, not a readout. No keyword lists for reading his meaning (plan `deed_reading`). No text a model reads is cut.

## 3. How a claim is noticed without a judge rewriting him

Three ways, in order of how much they are his own.

1. **He asks.** His thought holds a question about the world. This is already caught without a model (`deliberation.holds_question`, `frontier.is_world_question`) and stored as a frontier entry.
2. **He doubts.** He says in his own words that he is not sure. There is no clean reader for this today. A keyword list is ruled out. A model reader would be an observer: its tag may be stored, but must never enter his prompt as text.
3. **He meets it.** Later he perceives the thing by his own act, or a deed fails, or a person disputes it. The meeting is found by comparing his own earlier words with the new earned percept (embedding distance, no model, no world knowledge).

A plain statement he never questions, doubts or meets is not noticed at all. That is intended. It stays his belief.

## 4. The acts open to him, and how the answer comes back

| Act | Hand today | The answer comes back as |
|---|---|---|
| Look | glance, look at (sensorium asked-for percept) | an earned percept row, `asked=true` |
| Go and look | move hand, then the look | the same, held until he is there (`earned_only`) |
| Read | book hand, reading latch | a passage, `origin=reading` |
| Ask a person | conversation with Travis, a letter to a friend | their words, labelled with who said it. People can be wrong |
| Look it up | wrist device, `web_hand` | an extract, labelled with the source |
| Try it with his hands | fieldcraft, whittling, fire, knots, shore hands | what the world did in reply, or a decline line (`deed_told`) |

Every one of these already writes an asked-for percept or a stored reply. The new part is one link row: which claim or question of his this answer met. The link is made from his words and the answer's words. It adds no fact.

## 5. What he keeps

One record per claim that was noticed, in a sidecar first (`data/own_act_links.jsonl`), later a DuX1 stream:

- the claim or question, whole, in his words, with the thought's fragment id
- how it was noticed: I asked, I doubted, I met it later
- the act: the hand, his deed phrase, where he was
- the world's answer, whole, with its source (I saw, I read, Travis told me, the lookup said)
- his next thought after the answer, whole. This is his revised view in his own words
- standing, in words: "unchecked, mine", "checked by me once", "told to me", "did not hold when I tried"

There is no number and no "true". A claim checked once is "checked by me once", not a fact.

## 6. If he never checks

The claim stays his belief with standing "unchecked, mine". No timer closes it, lowers it or nags him. It can lose later: a deed built on it fails, a percept he earns disagrees, a person disputes it. Then the record gains the losing event and his words after it, and the existing retraction ledger gets its row. Nothing tells him "you were wrong". He has the consequence and his own record.

## 7. Options

**Option 1. Record only.** A join, no model, no prompt change. When a deed record is written at bind, find his open frontier questions that the deed's answer is about, and write the link row with his next thought. He sees nothing new.
Cost: one helper file, one embedding compare per deed. No model call. Risk: near zero. Gain: we learn how often he already grounds his own questions by acting, which nobody has measured.

**Option 2. Unchecked mark, and my own claim returns when I meet the thing.** Adds standing words to kept claims, and one recall rule: when I perceive something by my own act, my earlier unchecked claim about it may come back beside the percept, labelled "I thought this before; I had not checked it". He does the revising or does not.
Cost: a recall change in the seed (a new `seed_part_` helper, registry SEEDS change), and a decision on who may mark a claim (section 3, way 2). Risk: a returned claim is a soft steer; a wrong match puts an unrelated old line in front of him. Gain: the loop closes in his own voice.

**Option 3. My own mind asks me back.** A first-person faculty with no world facts (the `deed_reading` ask-back shape) that sometimes asks, after a world claim, "How do I know this?" He answers: I saw it, I read it, I was told, I am guessing. He may then act.
Cost: one more hot-lane call per fired thought, a new registered prompt, tuning of the rate. Risk: highest. It can become a nag, a readout by another name, or a habit phrase. It also needs something to decide which thoughts hold a claim, which is a judge near his chain.

**Recommendation as staged (overruled):** Option 1 now, Option 2 after two weeks of rows, Option 3 held.

**Founder rulings, 2026-12-02 (each has its defeater in the ledger; `decide.py show D-NNNN`):**

| Decision | Ruling | What it changes here |
|---|---|---|
| D-1215 | c first: the ask-back. Against the recommendation above. Options 1 and 2 are not ordered by the ruling | Option 3 is the first build (section 8). Defeater: the same question wording in more than a quarter of the thoughts that carry it over 14 live days, or no deed or look following it |
| D-1216 | a and b: a claim is marked by his own voiced question, and by a later meeting (an earned percept or failed deed about his earlier words, matched by embedding, no model). An observer model tag for doubt only if a and b catch too little | Section 3 ways 1 and 3 stand; way 2 (doubt) is not built |
| D-1217 | b then c: run the grounder only and skip pass 3 for two weeks, then stop both | A change in `core/deliberation.py`; not built by J-5408 |
| D-1218 | b: a lookup or a person's word is kept as told to me, with its source, below seen or tried | Section 5 standing words: "told to me" never becomes "checked by me" |
| D-1219 | a: any unchecked claim of his may return beside the percept when he meets the thing by his own act, labelled mine and unchecked | Option 2's return is allowed for every unchecked claim, not only voiced questions; not built |

## 8. First step: the ask-back (built 2026-12-02, J-5408, switch off)

Searched first (code `core nodes scripts`, and the job, decision and finding ledgers): no ask-back existed. The only mentions were D-1215 itself, this job, and the `deed_reading` plan's shadow-test design, which has no code.

**What was built.** `nodes/idle_thought/after_thought_ask_back.py`, behind flow switch `ask_back` (default off, `core/flow_switch.py`).

- After a bound idle thought, `after_thought_bind` step 5 schedules `after_thought_ask_back` in the background. The thought does not wait on it.
- One hot-lane call (registered P-0152). The system text is first person ("This is the part of my own mind that asks me back"). The user text is my thought, whole, and nothing else: no scene, no memory, no world fact. The reply is one question about how I come to know a thing I said about the world, or nothing. The prompt forbids answering, forbids saying right or wrong, and forbids adding anything about the world.
- The question comes back as one seed line (registered P-0153): "After my last thought I asked myself: " and the question, whole. It is offered at each seed build until a thought is bound, then it is gone. While a train of thought is held it waits. One call line in `_think` (`_ask_back_seed`); the size ratchet shows +1.
- Rate: at most one call every 1800 seconds (`NASCENCE_ASK_BACK_MIN_GAP_S`), none while a question waits, none on a system note, none on the thought that follows a shown question.
- Record: `data/ask_back.jsonl`, rows `asked`, `none`, `error`, `shown`, `after`, every text whole. The `after` row holds the thought that followed the question. A look or deed that followed is found by joining its fragment id to `data/deed_records.jsonl`.
- Test: `scripts/_test_J-5408_ask_back.py`, 28 checks, a fake model and temp paths only.

**What decides when it asks.** As built, the faculty itself: the model reads the thought and may ask nothing. That is the "judge near his chain" risk named in section 7, read here as part of his own mind (the D-1195 reading). D-1251 asks the founder whether that stands, whether it is narrowed to thoughts the no-model checks say hold a world question, and whether an offline replay is read before the flip.

**To turn it on** (founder's act, after D-1251): `python scripts/flow_switch.py on ask_back`, or the launcher line `$env:NASCENCE_FLOW_ASK_BACK = "1"` in `Nascence_Control_Panel.ps1` beside the other restart flags. No launcher line was added.

**How it is measured** (14 live days, from `data/ask_back.jsonl`; the two D-1215 defeater lines are the pass lines):
- share of `asked` rows whose question wording repeats (defeater: over a quarter)
- share of `after` rows followed by a look or a deed within the next three thoughts (defeater: none)
- share of read thoughts where the faculty asked nothing (over half asked = a nag, D-1251 defeater)
- 30 `asked` rows hand-read by the founder: does the question add any world fact, and is it about something the thought said

## 8b. The link record (Option 1, built 2026-12-07, J-5424, switch off)

Switch `own_act_link`, default off, in `core/flow_switch.py`.
New helper `nodes/idle_thought/after_thought_own_act_link.py`, called by one line from `after_thought_bind` after the deed record step (not from `_think`; the size ratchet is not touched). For each new deed record: compare the answer and the deed phrase with his open frontier entries of kind `question` that came from his own thought; on a match over a fixed threshold, append one row to `data/own_act_links.jsonl` (question id and text, deed record, answer, source). The next bound thought is added to the row. No prompt reads the file. No model is called. Text is stored whole.

As built (J-5424, `nodes/idle_thought/after_thought_own_act_link.py`): thresholds 0.65 (question) and 0.70 (earlier thought), chosen by reading sampled pairs per score band on logged data (`docs/lab/J-5424_data/`); questions are source `asked` only; the later-meeting pool is the last 200 thoughts of the running process; no failure flag exists, so "did not hold when I tried" is never written.

Measured after 14 days of rows, numbers fixed before the read:
- share of his own world questions that met an own-act answer (the base rate; unknown today)
- for linked pairs, does his next thought use the answer more than his next thought after a deed with no linked question (matched control)
- median time from question to act
- 30 linked rows hand-read by the founder: is the link real (pass line 24 of 30)

Read as: under 5% of questions met by an own act means the offer is not enough and Option 3 gets a hearing. A link precision under 24 of 30 means the match rule is fixed before anything is shown to him.

## 9. Founder questions

D-1215 to D-1219 are ruled (table in section 7). Open: D-1251, what decides when the ask-back asks and whether a replay is read before the flip.

## 10. Not done, not verified

- The ask-back has only been run against a fake model. Its prompt has never reached a real model, so the wording of its questions, how often it asks nothing, and whether it stays inside the thought are all unknown. Du was down when it was built.
- The claim return (D-1219) is not built. The link record (section 8b) is built and off; its match precision is not measured.
- Part 1 (F-6317) was read from code, not observed after a boot.
- The match rule (embedding threshold) is untested; link precision is unknown.
- The separate Emissary "take" (`core/orchestrator.py:780-784`, `left_lane.dispatch`) still reaches Reflection and Executive and is not covered by `obs_deliberation`. It is outside this plan; it belongs to the factory flow leak list.
- How a "doubt" is read without a keyword list or a judge stays unbuilt (D-1216: only if questions and meetings catch too little).
- An ask-back question still waiting when Du restarts is lost (process memory only); the `asked` row stays in the file.

## Related

`factory_flow_plan`, `deed_reading`, `thought_grounding`, `object_permanence`, `closure_producer`, `web_hand`, `hands_friction`, `spark_and_loops`. Findings F-6298, F-6317.

## Current State — verified 2026-12-28

- **2026-12-28** (F-8060): J-6619 embedder re-join done: J-6540 rules give 1.47 meeting links a day (floor 1.2), one reader 22/32 same thing, 5 loose, 5 not. The rule is live (4 J-6540 rows in data/own_act_links.jsonl on 12-28). J-5425's 30 linked rows need about 3 weeks of Du running. 5 replay rows carry a world line that disagrees with the claim and the row does not say so: check this in J-5425's read and before claim return is built.
- **2026-12-16** (F-7320): J-6132 not built: it is only worth doing if the founder's 30-row link read shows paraphrased failed-deed echoes matter, and that read (J-5560) has not happened. Held needs_input; no code changed.

- **2026-12-14** (F-7207): J-6026 (F-7207): if the grounder is ever revived (D-1217 defeater), do not port the model-only named-entity judge as Q1: it missed 7 of 9 added names on real groundings. Use a code scan for new capitalised or digit tokens, with the judge's v2-filtered list only as a second source for sentence-initial names, and give the shadow a judge seat from a family other than the grounder's (F-6896). Nothing was changed in core. J-5558 predates deliberation.ENABLED=False and should be re-checked against it.
- **2026-12-13** (F-7122): J-6094: match rule fixed (failed-deed echo of the matched thought skipped; deed phrase only when the answer is about it); branch jobrun/w10-voice-and-links unmerged, switch unchanged.

- **2026-12-12** (F-7046): J-5425: claim return not built. 100 link rows by 12-12; Claude pre-read of 30 = 16/30 against the 24/30 line (not the founder's read). Two match faults (failed-deed self-echo, deed-phrase-only question match) queued as J-6094, to land before the founder's read.
- **2026-12-11**: J-5906 (F-6899): about 15 missing-argument refusals in 30 days of 460 declined hand rows, 9 of them move with no destination; founder steer D-1430 (ask rather than fail, I-0235); live-trial draft docs/staged/ask_back_live_trial.md (J-5899)

- **2026-12-10**: J-5870 (12-09): measured loop. Latest 2000-thought window top-10 24.8 vs 45.4 baseline (still-loops mark not met); deliberated vs control same weeks: concentration -6.4 (CI excludes 0) but near-repeat -0.8, so grounding-reduced-looping mark not met. See docs/reviews/loop_measure_2026-12-09.md. No recommendation made.
- **2026-12-09** (F-6840): 2026-12-09 J-5798: reworded ASK_SYSTEM (lab copy, docs/lab/J-5798_replay_v2.py) replayed on the same 100 rows: asked 15, stem share 1 of 15, fabrication 0, self-ask 1 -- all three J-5422 limits met, but 85 of 100 ask nothing. Old vs new wording and pairs for the founder in docs/reviews/ask_back_replay_v2_2026-12-09.md. Switch ask_back off; nodes/ not edited.

- **2026-12-09** (F-6755): J-5422 replayed ask_back on 100 thoughts: it fails all three limits (F-6755); 30 pairs in docs/reviews/ask_back_replay_2026-12-09.md; switch stays off.
