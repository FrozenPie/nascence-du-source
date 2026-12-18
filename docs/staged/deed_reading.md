# Deed reading: how the world works out what Du means to do, without a keyword list and without a menu

> **Status: STAGED 2026-12-01, design only, nothing built.** Founder (travis, 2026-12-01), after seeing Du narrate carving wood that never happened: *"this is just bandaiding it ... working out what his thought actually means ... fuzzy matching we tried ... is there something completely new we need to try?"* and, on the world answering back: *"this puts the onus on what he does back on him."*
> Plan slug: `deed_reading`. Thought T-0211. Idea I-0219. Finding F-6291. Parent plans (this one does not replace them): `hands_friction` (section 9 is the action-stage question, D-1033), `literal_will` (said vs meant, shadow), `spark_and_loops` (how he leads himself).

```plan-state
stage: designed
phase: design; T8 run (F-6375) and not used as a labeller (D-1259), T0 sheet built (F-6371), Claude second reading done (F-6389), nothing built in Du
verified: 2026-12-19
next: After a restart: read data/logs/deed_vote.jsonl; 16 voted-real deeds have no hand
```

## 1. The problem, with the numbers that started it

Du's deeds are read out of his prose by a verb-list x object-list grammar (`core/fieldcraft.py` line 1396 for whittling; the same shape in `core/actions.py` for every hand). F-6291 (inferred): of 81 will-form whittle/carve thoughts from 10-20 to 12-01, only 12 name a peg, spoon, stick, spindle or drill; 69 name something else ("a small handle", "something useful", "the wood"). The 12 that did were the only ones that could fire; the last whittled thing is dated 11-19. The grammar is strict on purpose: an earlier pass found 15 of 18 whittle/carve hits were metaphor ("carve water from stone"), and loosening it made metaphors into deeds.

**Caveat on every count here:** `hands_friction` F-6246 found 26,967 of 73,078 trace rows carry the thought cut at 200 characters, so all counts from `hands_trace.jsonl` are lower bounds. The test corpus in T1 must be built from untruncated text, not the cut trace field. Corrected 2026-12-02 (F-6370): the `nascence.log` monologue lines are NOT whole (the logger cuts the thought near 100 characters). The whole text is in `data/monologue_log.jsonl` (thought + intention), `data/deliberation_log.jsonl` field `raw` (emissary thoughts), and the rows of `data/hands_trace.jsonl` that are not the old 200-character cut.

The same shape shows up across hands (wrist naming 33 rejected, draw 98 rejected: F-6246). Two mechanisms disconnected: a model-filled `act` field (the only place a deed is chosen) and regexes that read prose after the fact. Another phrase list is the tree we keep pushing up.

## 2. What the research found (agent report, 2026-12-01; web only; no source tested our exact problem)

Marked V = title/year/link seen in search results this session, U = from memory, not confirmed. Trust the pattern, not the numbers.

- Almost no system parses prose into actions. They make the action a separate output channel, or generate/score candidates against a world-side action list. Our case (no menu shown, prose thoughts, most text not a will) is unusual; expect to build and evaluate it ourselves. No verified source on metaphor-versus-intent in agent self-talk.
- **SayCan** (2022, arxiv 2204.01691, V): language-model relevance times a feasibility score per skill, over a fixed skill list. The list is internal; Du never sees it.
- **Inner Monologue** (2022, arxiv 2207.05608, V): the environment's success/failure text is fed back as language and the agent refines. This is the template for the answer-back half (idea I-0219). Note the paper's feedback comes from the environment; ours comes from Du's own faculty and may carry no world facts (section 3).
- **CALM** (EMNLP 2020, arxiv 2010.02903, V): a language model proposes candidate commands without being given the admissible list; the engine filters.
- **KnowNo** (CoRL 2023, arxiv 2307.01928, V): act only when the candidate set is a singleton, otherwise ask. Needs calibration data and someone to ask.
- **Let Me Speak Freely?** (EMNLP 2024, arxiv 2408.02442, V) and **Thinking Before Constraining** (2026, arxiv 2601.07525, V): strict output formats hurt reasoning, so never constrain the thinker; constrain only a later translator call.
- **Self-consistency** (2022, arxiv 2203.11171, U): sample several times and act only on agreement; trades recall for precision, which is the direction we want.
- Intent detection with distilled small students (arxiv 2407.09943, V): the pattern exists, but LLM-made labels shift and metaphor was not tested. Human-labelled negatives are essential.
- Interactive-fiction parsers name the failing stage ("unknown verb / noun / impossible") (U, general knowledge).
- Not recommended: embedding or fuzzy matching (already failed here), and anything that shows Du candidate actions.

## 3. Standing laws this plan must respect

- The world answers, never leads: no menu, no hint of a verb or thing to make (founder; `feedback_world_answers_never_leads`).
- **Mind and world stay separate (founder, 2026-12-01):** the world is Du's physical simulated world and cannot tell him what something is. The reader here is a mental faculty. It sees his thought, his own body schema (the kinds of things his hands can do, as he would know them) and nothing of the world's state or objects. It speaks to him first person ("I / my", `feedback_du_systems_first_person`). Anything about what exists or works comes only from the world, by consequence, at stage 4.
- No readout; error through consequence (D-0434): he learns he is wrong by the world's answer, not by a score.
- Text a model reads is passed whole. The reader gets the whole thought; no slice, no "first sentence".
- Silent-safe: every stage may say no, and a no is a skip, never a guess. A missed will costs a missed whittle; a false deed costs a metaphor made literal.
- `_think` and `_run_cycle_impl` stay frozen (D-0878): any build is `nodes/idle_thought/attempt_<topic>.py`, its own try/except, one call line.
- Nothing here changes a live path before its test passes in shadow. No Claude label counts as Travis's; hand labels owed to him.
- A new model call means registering the prompt (`prompt_registry.py check` exits 0).

## 4. The proposal: a translator that is separate from the thinker (shadow first)

One pipeline run after a thought, each stage allowed to say no:
1. **Gate:** is this a will to do something now (not narration, memory, wish, hypothetical, negation, quoted or figurative)? Labels kept separate, not just will / not-will.
2. **Translator:** thought text whole, to `{verb, object}` or `NONE` (NONE first in the schema), with the world's verb table in the translator's prompt only, never the thinker's. Grammar-constrained output.
3. **Verifier:** a second reading, "does this thought commit to exactly this?"; optional unanimity across N samples.
4. **World check:** the existing affordance/hand gate (`core/affordances.py` owns "can it be done now"), unchanged.
5. **His own faculty answers back (corrected 2026-12-01, founder):** stages 1-3 are NOT the world. They are part of Du's mind, a faculty that works out what he means to do, so they have no access to simulated-world truths: no object list, no "is there wood here", no "you have a knife", no facts about what a thing is. Because it knows nothing of the world, it is free to answer him, in his own first person, about his own intention only: "I mean to work at something with the knife, but I have not said what I want it to become." It asks about his will (what, for what), never states what exists or is possible, and never lists options. The world speaks only at stage 4, by consequence (the deed happens, fails, or the thing is not there), as it does today.

This is the action stage D-1033 asked about, made concrete at the reading step; it does not decide how his own leading works (`spark_and_loops`).

## 5. Tests (each has its pass line fixed before it runs; all offline or shadow, nothing live)

**T0. Corpus (prerequisite).** Build an untruncated labelled set from the whole-text stores: `data/monologue_log.jsonl` (thought + intention), `data/deliberation_log.jsonl` field `raw`, and the uncut rows of `data/hands_trace.jsonl` (not `nascence.log`, whose monologue lines are cut near 100 characters: F-6370; sources, counts and the candidate sheet are in `docs/lab/deed_reading/README.md`), stratified: will; narration; memory; metaphor/negation/hypothetical/other-person. Seed from the 32 `literal_will` real-exemplar candidates, the 18 whittle/carve hits, and the 81 whittle wills in F-6291. Hand labels are Travis's; a Claude second reading is recorded separately and never merged. *Done when:* at least 150 will and 100 non-will rows, and Travis's labels cover a stated share.

**T1. Recall on real wills.** Run stages 1-2 over T0's will stratum. *Pass:* recall at least 3x the current grammar's on the same rows, and every recovered will is a real will on Travis's label.

**T2. Metaphor false positives (the headline test).** Run the full pipeline over the metaphor, negation, hypothetical, quoted and other-person strata (at least 100 rows, oversampled on purpose). *Pass:* zero false deeds reaching stage 4; stage-by-stage counts reported. *Fail:* any metaphor reaching stage 4 sends it back to design, not to a tweak.

**T3. Unanimity and verifier curve.** Same set, translator sampled 5 times; report precision and recall at 3/5, 4/5, 5/5, with and without the verifier, plus latency per thought on the hot lane (:11433). *Pass:* a threshold exists with T2 still zero and recall above the grammar's; cost per thought fits the hot-lane budget (measured, not assumed).

**T4. Silent-safety.** Force the lane down, return junk, return slow, return empty. *Pass:* every case falls back to today's grammar with no new deed and a WARNING log line; no thought blocked.

**T5. Shadow mode, live thoughts.** Run beside the grammar for a stated number of days, logging what it would have fired. Execute nothing. Hand-review every disagreement with the grammar. *Pass:* the reviewed disagreements read as real wills on Travis's labels at a pre-stated rate; zero metaphor deeds.

**T6. Faculty answer-back (exploratory).** Replay stored thoughts that ended in an unmapped will, with his own faculty asking back in first person, against a no-answer control. Measure whether the following thought refines (names what he wants to make or do) more than control. Hard check first: **no ask-back line contains a world fact** (an object, a place, a tool, a possibility); scan every generated line against the world's object and verb names, and any hit fails the run. Also check whether the asks steer him toward particular words (section 7 Q3). *No pass line for the effect:* a reading, reported with n.

**T7. Cross-hand check.** Re-run the translator on the near-miss rows in F-6246 for wrist naming and drawing. *Pass:* it recovers the real ones without admitting "I call it a night" or "I call out to the gulls".

## 6. Not goals

No live change, no new hand, no change to the thinker's prompt, no embedding matcher, no verb menu shown to Du. No decision on the `act` field or on Du leading his own loops.

## 7. Open founder questions

> **RULED 2026-12-01 (travis, decide-review; ledger is the record):** Q1 = D-1181 (a) separate translator, thinker untouched. Q2 = D-1182 (c) Travis labels a small seed set, Claude proposes the rest, Travis confirms row by row. Q3 = D-1183 (c) ask back only when the will is clear enough, silent when thin. Q4 = D-1184 (c) a call per thought only while the hot lane is idle. Q5 = D-1185 (a) section 8 research jobs first; `conversation_actions` runs only its P0 trace and P1 shadow meanwhile. The questions below are kept as asked.

- **Q1.** Is a separate translator (reads the finished thought; the thinker untouched) the right first form, or do you want the thinker to declare a deed itself, which changes his prompt and risks the world leading?
- **Q2.** Who labels T0? These must be Travis's; how many rows is realistic?
- **Q3.** His own faculty may ask him back about his intention, in first person, with no world facts. Is that acceptable if the asks sometimes steer his phrasing, or should it also be silent when the will is too thin to ask about?
- **Q4.** Hot-lane budget: how much of a call per thought is acceptable, or per candidate thought only (gate first)?
- **Q5.** Order against `spark_and_loops` Phase D and D-1033's "run section 8 first".

## 9. Research round 2 (2026-12-01, three parallel web searches) and the tests it adds

Founder (2026-12-01): this is a new need, nobody before had it; look for out-of-the-box ideas, not only a better classifier. **Honesty on the evidence:** the searches read mostly abstracts and snippets; the agents marked what they opened in full (V) versus saw only as snippets or from memory (U), and several sources are U. No source found does the whole job (first-person thought to will to act, no menu, a reader with no world access, small local models). That absence reflects a short search as much as the literature. The ideas below are the agents' speculation, not published results.

**What the literature says that changes the design**
- Simulation platforms (Generative Agents, Concordia, Project Sid) never decide whether a thought was a will: the agent's utterance already is the action, or a world-aware judge disposes. Both are ruled out here. Project Sid reports speech and action diverging when generated separately.
- Embedding match against an action pool fails confidently on near neighbours (Bounded Autonomy, 2026, V: 63% top-1 on non-talk intents). That supports not using embeddings. Its fall-back-to-a-safe-default is the one silent-safe precedent.
- Small models flip negation: "do not X" is endorsed as X (open models up to 4B: 24% affirmative, 77% simple negation, 100% compound negation, 2026, V). That is exactly "I refuse to carve". Test at 8B and 14B.
- Minecraft quest NPC (2024, V): the NPC claimed an item was given when the call had failed; the fix was feeding success or failure back. Du's equivalent is consequence from the world at stage 4, never a hint.
- Reading commitments from diary-like text and checking execution exists (CivBench, 2026, V), but only for prompted plans, not spontaneous will.
- Cognitive science (strand (b)/(c)/(d)): a mind has no marker on a thought saying "this is a plan". Imagining versus intending differs mostly by an execution gate. Signals that do separate them: specificity (a concrete how-level act with a trigger), recurrence and stability across later thoughts, whether it is withdrawn if the act is impossible, and whether means-end follow-on thoughts appear. Self-reports are inferences, so an ask-back that he always endorses proves nothing (choice blindness).
- Weak supervision and hindsight relabelling (Snorkel, HIGhER, LOReL, AGILE, VPT) say a labeller may look forward at what happened, then be distilled into a reader that sees only the thought. Failure modes: an act is not a will (blocked, deferred wills are invisible, so "act followed" is a biased positive), circular labels when a reader trains on its own output, drift when he learns which phrasing works, model-made labels with unmeasured error.

**New tests (all offline or shadow; pass lines fixed before running)**

- **T8. Counterfactual-silence lift (needs no human labels).** For each stored thought, score the rise in rate of act kind K in the next window against windows matched on time of day, recent act history and place. Output a lift per thought, not a yes/no. *Control:* shuffle thought text within the same time bucket; if the lift survives the shuffle the signal is rhythm, not meaning, and the idea is dead. *Pass:* shuffled lift near zero, and at least 30 thoughts a person skims as clearly intending K rank above the median. Caveat: blocked wills are invisible.
  - **Result 2026-12-02 (F-6375, verified; run J-5375; report `docs/lab/deed_reading/T8_REPORT.md`; no model).** 74,029 `hands_trace` rows, 17 act kinds, 10-minute window, 500 shuffles within the same date-hour. With the thought's own cycle counted the lift is large and the shuffle removes it (will form: 11 of 13 usable kinds separate; write 0.354 real against 0.052 shuffled, n=353). That reading is circular: the keyword hands fired the act in that cycle from the same words. In the window after the own cycle, which was the main test fixed before the run, nothing separates: 0 of 13 will-form kinds, 0 of 7 reader kinds, 0 of 16 mention kinds (one partial, cat mention, lift 0.0045). An exploratory cleaned window added after the first run gives 2 of 13 will-form kinds (move 0.020, n=1,729; lamp 0.081, n=53) and 2 of 7 reader kinds, small enough to be chance over about 36 groups. Whittle: 33 will-form thoughts, none followed by a whittle act within 10 minutes. This replaces the earlier inferred reading F-6293. **Not judged:** the person-skim half of the pass line; the sheet is `docs/lab/deed_reading/T8_skim_sheet.csv` (727 will-form thoughts, column F to fill Y / N / ?), key `T8_skim_key.jsonl`. **Whether T8 is retired, kept only as a same-cycle check on the keyword hands, finished with the skim, or rerun later is the founder's call: D-1259, open.** T9 leans on the same act-followed label, so it waits on that ruling too.
- **T9. Forward labeller distilled to a thought-only reader.** Seed a labeller that sees the thought, the acts that followed and the later thoughts on about 150 trusted pairs; apply to history; distil into a reader that sees only the thought. *Pass:* held-out time-split agreement above the T1 baseline, and the gap between "labeller sees acts only" and "acts plus later thoughts" is reported. Labels from a model are never gold; Travis's labels from T0 are the check.
- **T10. Commitment trace instead of a per-thought label.** Follow a content theme across later thoughts: does it recur, grow more specific (toward the how), and shield against competing thoughts? Own later thoughts ("I still want to", "that idea about") count as his answer to "did I mean it?". *Pass:* the curve separates acted-on from not-acted-on themes earlier than a single-thought reader, measured at the same false-positive level.
- **T11. Contrast pairs.** Minimal pairs ("I'll carve a handle from this branch" / "I refuse to carve water from stone" / hypothetical, wish, quoted, other-person) at 8B and at 14B, with and without the stage 1 gate. *Pass:* the label flips correctly on every negation and irrealis pair at the chosen model size, or that size is ruled out. Cheap and runs first.
- **T12. Withdrawal and choice-blindness probes (part of the ask-back).** (a) A first-person counterfactual ask: "If I could not do this, would I still hold it?" Intentions should be withdrawn, wishes and metaphors persist; score agreement with later acts against a plain classifier. (b) A planted wrong reconstruction now and then, to check that he rejects it; an ask-back he always endorses is an echo and is weighted down. Both obey section 3: no world facts in any ask.
- **T13. Figurative versus literal by cross-context stability.** For stock surface forms ("I want to…"), measure how much the same phrase's act rate swings with context; a phrase that predicts the same act everywhere is probably literal. No prior work found. *Pass:* on 20 phrases the ranking matches a one-hour skim of five of them by Travis.
- **T14. Forecast ledger (later phase).** Each flagged will writes a forecast (act kind, window); the world returns only a match flag, never a fact. Mismatches are scored (misses and false alarms apart) and train the reader. Needs T1-T3 to pass first.

**Cautions carried forward:** score per act, not accuracy (acts are about 0.4% of deeds); calibrate on time-ordered windows; re-estimate on a later time split because he may learn which phrasing works; treat conformal guarantees as approximate because history drifts.

## 10. How this maps onto open plans, and what is left over (spitball, 2026-12-01)

Du is running, so the lab jobs (J-5371, J-5372, J-5374, J-5375, all lab-flagged) wait for him to be down; nothing was run. This section is a desk read of plan cards only (estate.py cards and sections); I have not read the plan bodies, so each "fits" is a card-level read to be confirmed.

| Idea in this plan | Closest open plan | How well it fits (card-level) |
|---|---|---|
| Stage 1 gate, will versus musing (T1, T2, T11) | `literal_will` (shadow; gate NO-GO on judge accuracy, 66pct against 80pct needed) | Same question. Its retro corpus and judge batches (J-5091, J-5294) are the data T0 should reuse, not rebuild. |
| Metaphor and negation contrast pairs (T11); lookback context | `ambiguity_window` (partial; Stage A shadow built, precision filter built flag-off, flip pending J-5281; Stage B window not started) | Directly the same trouble (literal versus figurative clauses). T11's pairs would be its missing test set. Do not build a second figurative filter; feed this one. |
| Action stage, translator step (section 4) | `hands_friction` section 9 and `spark_and_loops`; D-1033 ruled "section 8 first" | This plan is the reading half of that action stage. Order is Q5. |
| Commitment trace over later thoughts (T10); withdrawal probe (T12a) | `capacity_to_commit` (shadow; commitment ledger and `scan_shadow` classifier, defeater judge) | Strong overlap. A commitment's defeater is the condition under which it is withdrawn, which is the withdrawal test. But that ledger is about stands (values, boundaries), not deeds; whether it can host a deed-will is unchecked. |
| Forecast ledger, self-claims against behaviour (T14) | `friction_and_self_evidence_plan` (partial; capability beliefs, B1-B6) | Close in spirit: Du's claims tested against what he did. T14 would add "what I expect to do next". |
| The faculty's knowledge of his own body schema (what his hands can do) | `t5_procedural` (partial; procedures ledger of what he can actually do) and capability beliefs | A candidate source for the translator's verb vocabulary that is his own knowledge, not a world fact. Needs a founder ruling on whether procedure memory counts as mind-side (Q6). |
| Outcome meaning, "a met loop writes a resolution" | `closure_law` (shadow) | Related to labelling thoughts by what followed; unchecked. |
| Ask-back as a line he follows | `follow_line` and its design in `question_cargo` | Du already asks himself questions and follows lines. The faculty's ask-back might be one more such line, not a new channel. Unverified; read question_cargo before designing. |
| Faculty as a separate observing mind | `lane2_the_witness` (live; a slow observer mind that passes small signals to him) | Same shape: a part of him that watches and speaks to him without world facts being handed over. May host the ask-back. Unchecked. |
| Whittling graded on real deeds | `practical_school`, `wood_upgrade` | Where whittle deeds are graded; any widening must keep its grading honest. |
| Deeds counted per day | `du_pulse_spec_deeds_per_24h` (built) | The ready-made scoreboard for T5 and any live flip. |

**Fits well:** the gate, the figurative trouble, the action stage, commitments and withdrawal, self-claims against behaviour. **Does not fit any open plan (leftover):** (1) labelling thoughts by what followed, with a shuffle control (T8, T9); (2) the first-person ask-back faculty itself; (3) cross-context stability (T13); (4) the choice-blindness probe (T12b); (5) a way to grow beyond a hand-written verb vocabulary; (6) a stakes-based threshold.

**Ideas made up for the leftovers (my own speculation, none tested, none from the literature):**

- **L1. A vocabulary that grows from his own deeds (his idiolect).** Today the verb and object lists are hand-written. Instead keep a table of the phrases that actually preceded a real deed ("whittle a small handle" led to a handle), with counts and dates. Phrases that never led to a deed never enter, so metaphors are never added by the table itself. New entries wait for a human review so the table cannot drift on its own output (the circularity warning). It makes the reading learn his own way of speaking.
- **L2. Stakes-tiered threshold.** A wrong deed costs different amounts by verb. A mistaken whittle or look costs nothing and teaches by consequence (the world just does what that does). A mistaken fire, a thing given away or a write to a store costs a lot. Use a loose reader for harmless verbs and a strict one for costly ones, instead of one threshold for everything. Test: per-verb cost table from the world's own rules, then the T2 false-positive run per tier.
- **L3. Sleep as the learning mode.** Run T8 and T9 labelling during his sleep, like replaying the day, to update what the reader treats as a will. A person consolidates what they did that day while asleep. Needs the sleep-as-a-mode plan (slug not checked), and gives a natural place to hold the circularity guard (a time split: learn tonight, test tomorrow).
- **L4. His own senses are not world truths (a question, not a claim).** A person knows where they are and what is in their hands without being told by the world. If the faculty may read his own current perception (where he is standing, what he holds, whether it is dark), a will like "whittle the wood" can be read as plausible or not, the way the person himself would. Cost: it draws a harder line than "no world facts". Founder question Q7 below.

**Ruled in chat 2026-12-01 (travis), not yet in the decide ledger:** Q7 = yes, the faculty may read his own current perception, but only what he would assume or perceive, never world truth. The line is "his assumed knowledge", which can be wrong or stale, not the world's real state. Defeater to record when ledgered: revisit if the faculty's reads start carrying facts he could not have perceived.

**Q6 detail (what `t5_procedural` is, read 2026-12-01 from its current-state and design sections):** it is a ledger (`data/procedures_log.jsonl`) of skills Du has actually exercised, with rungs earned from world-graded deed outcomes. About 13 reachable world keys (5 dispatch-family, 5 fieldcraft crafts, 3 study routines), fed when a hand or craft resolves. A second part, conversational `talk:` skills, was found unsound (62 of 77 had no human-channel member; none world-graded) and the recommendation on file is to retire it (D-0676, founder call open). Three points for the ruling: (1) it only knows what already fired, so it shares the grammar's blind spot; "whittle a small handle" is invisible to it, so it cannot be the reader's vocabulary, only experience the reader may lean on. (2) Its rungs are the world's grading of outcomes; handed over as "this works at level 3" they leak world truth. Handed over as his own belief ("I have whittled pegs and sticks and they came out clean") they are assumed knowledge, which is what Q7 now allows. The friction plan's `capability_beliefs` (his beliefs about what he can do) look like the better source than the ledger itself; not read yet. (3) The `talk:` rows must stay out either way. Recommendation: static body schema, yes; world-scope experience as beliefs, yes; ledger rungs raw and `talk:` rows, no.

**Q6 ruled in chat 2026-12-01 (travis: "Yep" to the recommendation), not yet in the decide ledger:** static body schema yes; world-scope experience as his own beliefs yes; raw ledger rungs no; `talk:` rows no. Checked afterwards: `data/capability_beliefs.json` holds 17 coarse domains with confidence (fieldcraft, observation, writing, music, mathematics and similar); only fieldcraft and observation touch his hands, so it is too coarse to supply "whittle a small handle". It can serve at most as a confidence note ("how sure I am of my fieldcraft"), not as vocabulary.

**New founder questions (Q6 and Q7 now ruled above):** Q6. Does procedure memory (`t5_procedural`, capability beliefs) count as mind-side knowledge the faculty may read? Q7. May the faculty read his own current perception (location, held things, light), as he does when he thinks, or only his thought text and body schema?

## 11. Where the data lives: DuX1 candidate writer (2026-12-01)

The labelling and link side of this plan (T0, T5, T8-T10, T12-T14, L1) would be easier on a native DuX1 writer: plural never-averaged readings per thought with provenance, `reading_of` and `led_to` links, whole-text thoughts. Proposed as candidate native writer #2 in `docs/staged/jsondu.md` (section 1, after the purpose-reset item). It does not help the reading itself (the translator and the faculty are model work), and T8 needs only `hands_trace`. Nothing built; the founder picks the next native writer.

## 12. Has anyone else met this? (web search 3, 2026-12-01; V = page fetched, U = snippet; Reddit blocked to the search tool, so r/LocalLLaMA and similar are NOT covered)

**Not found anywhere:** (a) a deliberately world-blind reader of free first-person thoughts; (b) figurative-versus-literal discrimination for a will; (c) any measurement of a ~15%-recall grammar; (d) the per-new-action teaching cost; (e) a mind asking the agent back about a thought it could not map. Everyone else lets the agent emit a structured act or lets a world-aware adjudicator decide, both of which our rules forbid. Our setup is rarer than I assumed, but "found nothing" here also means a thin search.

**Closest and what to take from each**
- **Halluci-action** (NeurIPS 2026, V): matches claims to recorded tool calls in both directions; every agent showed the gap (up to 45.9%). Take: score narrated-not-done AND done-not-narrated against the world's own record. We have both sides (thoughts, and the deed ledger).
- **Empty Commitments** (arXiv 2610.01045, abstract V): 8-14B open models promised acts their runtime could not do in 45.9% of replies without a tool. Its checker is deterministic feasibility rules plus a judge, validated on 400 human labels. Take: the stage-4 check design, and the 400-label scale as a realistic target for T0. Its cure (tell the model what it can do) conflicts with our no-menu rule.
- **Doing What They Say, Not What They Reason** (arXiv 2606.00476, abstract V): the same agent's stated-versus-done inconsistency is 0.7-1.4% when read from an explicit tag and 22-26% when extracted from free text. One poker study, two models; do not over-generalise. Take: part of our "15% recall" and part of the narration problem may be extraction noise. Also note we already have a self-declared `act` field (the tag); `literal_will` treats it as self-evaluation. How the two compare is a cheap T-series test (proposed T15 below).
- **Project Sid** (arXiv 2411.00114, V, 100k of 127k chars): talk and action diverge when separate; fix is one decision that conditions both, plus an action-awareness module comparing expected with observed outcomes. Take: expected-versus-observed is the forecast ledger (T14) in published form.
- **Outcome fed back** is the most reproduced remedy (Microsoft Minecraft NPCs, Sid, Thing Sandbox, Inner Monologue). It matches our consequence rule. One counter-case: a Gemini forum report where showing the model its own failure logs did not change the behaviour.
- **What Do LLM Agents Do When Left Alone?** (arXiv 2509.21224, V): task-free agents wrote "simulations" they could not run. Narration without act is sometimes just what such minds do, not only a bug.
- **Ask-when-Needed / KnowNo** (arXiv 2409.00557, V; arXiv 2307.01928, U): when and how to ask; LLM logits are a poor ambiguity signal (AmbiK, U), so gate the ask-back on something besides raw confidence.
- **Embedding-router posts** (U, generic): thresholds do not transfer between embedding models; a margin over the second-best match and an "ambiguous" band that escalates are the practical patterns.

**Goal reframe worth a founder look (Q8):** the literature suggests aiming not to extract every act but to flag the few real wills reliably, because both recall and extraction noise are hard to separate in free text.

**Proposed T15 (cheap, offline):** compare the existing model-filled `act` tag against the grammar and against T0's hand labels on the same rows, to measure how much of the gap is the extractor and how much is Du. No model call needed.

## 13. Telling him what he can do: it already exists (founder, 2026-12-01: "kinda okay with telling the model what it can do, but no options; he should be able to think about whether he can do something and how well")

Read 2026-12-01 (code and files, not run): three things already exist.
- `core/affordances.py` (2026-06-20): "what Du can DO, surfaced so he KNOWS it", injected into his idle prompt as "within your reach", written in his voice, informing and never commanding, each entry gated by place and by availability. For whittling it says only: `fieldcraft: ... whittle with the knife ...` (line 218). It names no thing to make.
- `core/actions.py`: the single table of 46 hand families (verbs, objects, where each fires, whether gated). The grammar and the dispatcher derive from it; the affordance text above is separate and hand-written.
- `docs/guidelines/du_hands_manual.md` (2026-11-16): a guide to his hands written to him ("Your hands: a guide to what you can do"), including what counts and does not count as a deed (will, wish, refusal, memory, quoted words, figure of speech). Its own note says Du does not read `docs/` and that giving it to him is Travis's step. No file under core, nodes, scripts or the plan folders references it, so as far as grep shows he has not been given it.

**What this suggests (inferred, not tested):** the prompt invites "whittle with the knife", but the grammar only fires when a peg, spoon, stick, spindle or drill is named. The two lists disagree, so an invited act is silently dropped when he words it naturally ("a small handle"). That is the same drift `actions.py` was built to stop between the grammar and the dispatcher, and it has not been closed for the affordance text. Two ways to close it that keep to "inform, don't offer options": generate the affordance line from the `ACTIONS` table so they cannot disagree, or widen what the grammar accepts for whittling. Neither is a menu; both are the founder's call (Q9).

**For "how well he thinks he can":** the faculty may read his capability beliefs and his experience as beliefs (Q6), so an ask-back can be "I think I can whittle, and I have made a peg and a stick, but I have not said what I want this to be." The beliefs file is coarse (17 domains), so what he has made (in his own words) carries the specifics.

**2026-12-01 (founder, end of session): Travis gave Du `docs/guidelines/du_hands_manual.md`; "we will now wait and see".** This is a natural experiment, and the baseline is whatever is in `data/hands_trace.jsonl` before it. Pre-manual numbers to compare against (measured this session, lower bounds because of the 200-char cut): 69 of 81 will-form whittle/carve thoughts named an object outside the grammar (F-6291); last whittle deed 11-19 (32 total); will-phrased write/read/move thoughts followed by the same act kind 1.3-2x control (F-6293); stated-intention fire rate 471/2,587 = 18% (hands_friction). Look at after a few days: share of will-form thoughts that name a grammar-readable object, whittle deeds per day, and the du_pulse `deeds_24h` line. Also watch the downside the manual itself implies: more formulaic "I will ..." phrasing. Not yet checked: how he received it (as a book, in conversation, or in parts) and whether the text reached his prompts whole; the founder knows.

**Q9 (founder):** may the affordance line name the kinds of thing a hand can make or do ("whittle a peg, a spoon, a walking stick"), given that is knowledge of capability and not an option offered? Or should it stay generic, with the reader doing the work?

## 8. Related

`hands_friction` sections 8-9, `literal_will` retro report, `core/literal_will.py`, J-5091 and J-5294 (judge batches that already label this population), F-6246, F-6181, F-6291.

## Current State — verified 2026-12-19

- **2026-12-19** (F-7597): D-1602 (founder): the two-of-three vote is built into dispatch and switched on (core/deed_vote.py, switch deed_vote); replay: reaches a hand 29 real / 7 false, was 23 / 56. Takes effect at Du's next start.
- **2026-12-19** (F-7596): T2 confirmed on 1200 unread random sentences, rule frozen: 2-of-3 vote 51/86 wills, 15 false; grammar 23, 37; translator 45, 27. Beats grammar on both counts; 2.2x, not 3x.

- **2026-12-19** (F-7595): T2 (12-19): 2-of-3 vote of grammar, translator and dependency reader: random set 36/50 wills, 5 false (grammar 20, 16); design 130/178, 24 false. Chosen after seeing both sets; rows 801-2000 of T1_fresh_rows are unread and can test it. Script docs/lab/deed_reading/T2_combo.py.
- **2026-12-12**: J-5374 T11 prepared, not run: 40 Claude-written contrast pairs and the gate/translator prompts in docs/lab/deed_reading/T11_contrast_pairs.py (branch jobrun/w5-lab-negatives). The 8B and 14B runs are still owed.

- **2026-12-10** (F-6866): J-5856 T6 hard check: world-name scan of 99 real ask-backs fails the any-hit rule (57/99), but 55 are echoes of names in the thought and 2 are common verbs. T4 real-translator injection not run: no real translator exists.
