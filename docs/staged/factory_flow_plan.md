# Factory flow plan: prompts and scripts as factories, DuX1 as the product store (staged 2026-12-01)

**Status:** PARTIAL. Mechanisms built and 33 flow switches on since 2026-12-02 (F-6559); after-flip reads and the held switches remain. The sections below are the plan as first written.
Raised by the founder in chat on 2026-12-01 from one cat-name misreading (T-0215), widened step by step into a whole-system review.
**Ledger:** T-0215 · F-6297 (no helper prompt knows Du's named things) · F-6298 (the grounder's output enters his chain) · F-6299 (flow map findings) · J-5381 (superseded framing) · J-5382 (judge charter audit) · I-0222 (simulated school judge) · I-0223 (stream harvest hooks on DuX1).
**Related plans:** [jsondu](jsondu.md) (DuX1, the product store) · [judgement_docket](../shelf/judgement_docket.md) · [decoupled_judge_pattern](../plans/decoupled_judge_pattern.md) · [self_interrogation](../plans/self_interrogation.md) · [judgement_visitor](judgement_visitor.md) · [practical_school](../completed/practical_school.md) · [transport_manager](../plans/transport_manager.md) · [item_and_population_factories](../plans/item_and_population_factories.md) · `docs/transit_map.md` (08-16 trains and busses).
**Data:** `docs/completed/prompt_flow_map.md` + `.jsonl` (148 prompts) · `docs/completed/factory_census.md` + `factory_census_{products,scripts,destinations}.jsonl` (212 products, 98 script rows, 44 destinations). Rows were read from code by agents; each row carries its own confidence and many fields are inferred.

```plan-state
stage: partial
phase: 19 mechanisms built behind flow switches; 33 ON in data/flow_switches.json since 2026-12-02, Du running on the build; obs_grades, own_prior, hold_filter, stand_span, tension_reopen off; after-flip reads not done
verified: 2026-12-24
next: 33 switches ON since 2026-12-02; do not re-flip. J-5639 reads what they changed and the hold_filter / stand_span gates (F-6559); J-5387 design talks need the founder. Teacher grade moved to docs/staged/teacher_grade.md. Off: obs_grades, own_prior, hold_filter, stand_span, tension_reopen (J-5529), ask_back.
history: docs/plan_history/factory_flow_plan.md
cluster: 6
```

## Current State — verified 2026-12-24
- **2026-12-24** (F-7669): J-5739: the tension_reopen question gate held on fresh pairs (12-21 to 12-24): 5 of 5 doubted tensions reopen, 0 false, 1 undoubted stays closed. Support is thin (one undoubted case). Wired on branch jobrun/J-5739; switch stays off.

- **2026-12-12** (F-7105): J-6077: seed_capture mid / system hash fix and wider part typing built on branch jobrun/w9-registry-and-seeds (96d61d00), unmerged; live rows confirm at the next boot after merge.
- **2026-12-12** (F-7099): J-6039: the 19 stale prompt-registry rows were re-read against code and live switches; 18 back to done, P-0137 to none. Open from it: J-6121 (letter prompt repeats the newest letter under letter_context), J-6122 (letter/journal prompts still say you; founder wording).

- **2026-12-12** (F-7051): Workstream B (J-5382 judge charters) complete: factory_flow/charters (54), judge_charter_audit_2026-12-09.md, judge_charter_supplement_J-5382_2026-12-12.md. Open from it: J-6046 (own_why flip), J-5572, J-4982, the P-0116 cut-input job (F-7051).
- **2026-12-12** (F-7009): J-5386 closed 12-12: restart and flips done, post-boot read done (boot 12-11 21:31). Remaining elsewhere: registry rows J-6039, stand_span J-5737, tension_reopen J-5739, design talks J-5387; hold_filter flip is the founder's (D-1212, seed rows now read).

- **2026-12-09** (F-6837): J-5735 read 2026-12-09 (F-6837): held rows 38/38 carry; trail stays percept and whole; open-question lead lines now typed support (commit 09512f62, effective next restart, hold_filter still off). Only 0.6 of 4 live hours seen; flip stays the founder's.
- **2026-12-09** (F-6783): J-5735 partial (0.6 h of 4): held rows carry role=carry 38/38; wandering_trail still typed percept and no support line recognised. hold_filter stays off.

- **2026-12-08** (F-6680): J-5529: offline doubt-vs-restatement test built (scripts/tension_doubt_test.py). Weak: finds 6 of 10 doubting thoughts by Claude's labels (F-6680). tension_reopen stays off (D-1332); gate to be confirmed on fresh pairs in J-5739.
- **2026-12-08**: J-5639 read done (docs/reviews/factory_flow/SWITCH_READ_2026-12-08.md, F-6677, F-6678): hold_filter was a no-op as built, fixed in 0ce9a9ce (still off, J-5735); stand_span gate not met as evidence (J-5737); compose_letter over-window raised (J-5736); nothing flipped.

- **2026-12-08** (F-6670): J-5514: rollback condition and before comparison written per ON switch (docs/reviews/factory_flow/ROLLBACK_PER_SWITCH.md); D-1193 five-point write-up already in JUDGE_EXCEPTIONS.md, status line added. After-flip reads stay with J-5639.
- **2026-12-08** (F-6559): Switch state read from data/flow_switches.json and the flip log: 33 on since one batch on 2026-12-02 09:01 (founder skipped the all-off baseline), none flipped since; the 2026-12-02 bullet's all-off wording is history. Nothing was flipped by this read; J-5386 stays open.

- **2026-12-02** (F-6306): 2026-12-02 overnight (founder asleep, free rein): scope corrected by the founder to data streams, not prompts as individuals. Traced 61 streams backward from every destination, chartered 54 judges, closed 47 map checks (F-6305); 232 changes collapsed to 19 mechanisms and 21 founder questions (D-1193..D-1213, each with the answer Claude worked to). Built all 19 behind 36 switches, default off, in core/flow_switch.py; working files in docs/reviews/factory_flow/ (BUILD_PLAN.md, SWITCHES.md, builds/*.md, OVERNIGHT_LOG.md). The stream data is also DuX1 records with five door questions (F-6304). Nothing ran in Du.
- **2026-12-01**: Maps and census built in one session (F-6299). No ruling yet on any of the needs-founder rows. Du was not touched.

## 1. What the founder said, and what follows

All in chat on 2026-12-01.

1. **The cat-name case.** The left-lane grounder treated Smoke-Root (the cat) as a plant or metaphor. Cause: the grounder's prompt holds only the thought, his latest dream and his current concern; no helper prompt has any lookup of Du's named things (F-6297).
2. **A judge never feeds Du's chain.** World information reaches Du only through his own intentional acts (he looks at wood and learns, lifts it and feels the weight, walks in rain and is wet, a lit fire warms him). The world holds the full answers and states that vary by place; Du perceives part and the rest is gone for him. A judge may be handed world truth only so the observer sees it here; its output must not enter any chain that shapes what Du sees. Consequence: the grounder is not a judge in this sense, its output rewrites his thought (F-6298). The idea of giving it his names (J-5381) was the wrong layer.
3. **Du needs a self judge** (inner thought plus self_interrogation are parts of it). **School needs a judge that is not his model** and may hold real facts Du lacks: a simulated person who enters his world occasionally (I-0222). The visiting judge could be the Visitor himself: [judgement_visitor](judgement_visitor.md) and [judgement_visitor_persona](../archive/judgement_visitor_persona.md) (correspondent who has read his thinking, advises, never judges, walled off from rulings) and this judge are really two plans that affect each other. Founder 2026-12-01: link them and settle them together (one person, one entry into his world, or two roles), which means revisiting the Visitor's one-way wall (D-0855..D-0858, Q1-Q5) alongside the school judge's need for real facts.
4. **The nodes are the prompts; the LLMs are not nodes.** An LLM is a stateless reasoning database with tools; every call is a fresh request. The tool is model plus prompt plus whatever else is wired in. Benchmarks exist; no more are to be run yet.
5. **Prompts and scripts are factories, and factories are part of cognition, part of Du; cognition is not only factories.** (Founder correction 2026-12-01: this plan maps the factory part of him, not all of him.) A factory turns inputs into a new product with value now and for later recall; the input is not consumed and the product leaves a track. A thought, question or reply fans out to factories; products feed other factories and combine with the original; the chain ends at a destination factory that does something (answers Travis, writes a study note, ties a knot, feeds the cat). This effort optimises factories for purpose, adds new ones, shuts old ones. Expectation: the system is lacking in resources, and the fixes are fairly easy.
6. **DuX1 is the product store.** A universal cross-linked data store: every product is data with links, as many links as possible for cross-referencing. Hooks on information streams should harvest data that is in the stream even when the current task does not use it (it was cold and raining), so a later recall of the moment brings it back. Future-proof now.

## 2. The model

- **Factory**: a prompt (P-NNNN in the registry) or a script (no LLM). **Product**: a stored or in-memory artifact with a shape. **Track**: the fragment a factory leaves. **Destination**: a factory whose effect is outside the knowledge chain (reply, note, knot, world act).
- **Provenance classes** used in the data: du_own, earned_world_percept, model_authored, judge_verdict, human_text, peer_text, system_generated, hidden_world_truth. The rule: only du_own and earned_world_percept may reach him unlabelled; the rest must carry source and confidence ("nothing is a fact for Du", D-0434 no readout, world answers never leads).
- **Reaches Du**: yes (in a prompt or render he sees), indirect (stored, later recalled or used to order what he sees), no (observer only).
- Reuses the existing vocabulary: factories and cargo (item_and_population_factories), dispatcher and courier (transport_manager), lines and busses (transit_map). The new part is that cognition itself is factories, not only world producers.

## 2b. Method: over 150 small plans, worked from both ends

Founder, 2026-12-01: this is in effect a plan to create more than 150 plans. Each factory (prompt or script) produces something different and is eventually checked individually, its purpose, inputs, product, destination and whether it should exist. We work forward from the thought stream and backward from each destination, and the two meet in the factory graph. Prompts are not the point in themselves; the information flow is: where a piece of information comes from, what this stop turns it into, and where that goes. No labs: checks are code reading, flag reads and counts on existing logs.

## 3. What the maps found (summaries; the files hold the rows)

**Prompts (148), after the second pass (code reading only, 41 rows re-read, 147 of 148 now verified).** Principle: ok 104, n/a 21, leak 17, unclear 6 (P-0062, P-0093, P-0099, P-0100, P-0103, P-0108; each has one named check in `prompt_flow_map.jsonl` `still_unknown`). 30 further per-row checks remain open, each one line, mostly counts of log values or one flag read. Roles: judge 38, generator 41, summariser 15, classifier 12, other 11, rewriter 9, gate 8, grader 8, extractor 5, planner 1. Proposals: keep 67, shadow-only 34, needs-founder 28, retire 15, rewire 4.

**The 17 leaks** (first pass 7, second pass 10). First pass: P-0088 + P-0035 (grounder text rewritten into the stored thought), P-0087 (emissary take as "your own findings"), P-0033 (live Wikipedia page every 6 h, unconditional), P-0109 (Lane 2 verdict becomes an idle-seed line), P-0092 (a judge holding hidden truth decides which self commits), P-0077 (grade numbers written into an activity fragment). Second pass: P-0007 and P-0009 (keyword `look()` and `self_facts` fired by words in Travis's message, prompts then say "you just looked"; mild), P-0022 (world_calls / comfort_call / world_steer including a garden milestone while he sits in the study, plus deliberation replacing about 25% of eligible stored thoughts), P-0044 and P-0102 (consequences shown as "If this is so: ..." with the source tag stripped), P-0072 (remediation path pushes book text into a note without an act of his; also a 5000-char slice), P-0078 (unearned weather, wind, light, tide, sun and moon on the school clock), P-0079 (the system performs the look for him on the school clock), P-0089 (grader score reaches his recall as "Grounded, it came out X", plus competence and book valence), P-0090 (teacher's note into his stream). Where D-1191 applies (labelled with source) the fix for the text-carrying ones is a label, not a removal; each is still checked on its own.

**Judge verdicts that shape what he later sees or recalls:** P-0099 (recall filter), P-0102, P-0093 (cold demotion), P-0100 and P-0103 (pursuit and tension state), P-0090 (teacher's note into his stream), P-0089, P-0037, P-0046, P-0049, P-0055 (T4 stage-1 gate), P-0140 (dream tension return), and stores `curiosity_worth_scores.json`, `capability_beliefs.json`.

**Registry versus code (about 15).** P-0125 shadow but a live retirement gate; P-0141 dormant but runs; P-0123 shadow but dead; P-0043 live but retired; P-0047 write-only but paused; P-0049 dormant but about 90 calls a week; P-0136 dormant but flag set by the control panel; P-0142 flag now True; P-0065 and P-0016 live but inert; P-0086 write-only but read by recall; second pass adds P-0027 dormant but live and rare, P-0107 write-only but sets the close reason (`JUDGE_SETS_CLOSE_REASON` True), P-0049 now LIVE in the data, P-0082's three flags set in the control panel (restart-gated); and more in the file.

**Resources (212 products).** 37 fragment origins, 11 tables, about 150 files. Provenance: system_generated 76, du_own 59, model_authored 32, hidden_world_truth 13, judge_verdict 12, earned_world_percept 11, human_text 7, peer_text 2. About a quarter are observer-only or write-only (72 files in `data/logs/`, dozens of shadow files). Fragments carry only `origin` and `derived_from`, no source or confidence (`core/memory/store.py:693-730`).

**Script factories (98).** `core/sensorium.py` is the hub: 4,575 lines, 53 importers, every world engine renders its truth there as percept text with no per-line label. Modules with no live importer: pool_tier_index, speech_function_gauge, world_content_* (and six imported only by scripts).

**Destinations (44).** Replies to Travis are never scanned for commitments (the scan runs only from the idle thought, `inner_monologue_node.py:6619`); `_persist_cycle` concatenates question, answer and classifier tails into one fragment; Executive and Voice get claims with no source or confidence; study notes and essays are filled from model knowledge; code hand and drawing hand have no reader; only one world-changing hand fires per thought and a second deed is staged with no audit.

## 4. DuX1 as the product store

DuX1 is not limited to memories. Founder purpose (2026-11-30): judged by what it lets us write and link that no old store could. The factory work gives it its first broad source of rows. What it must hold, and the links, declared only once rows exist (rows-first rule, jsondu sec 3.3):

| Product family | Native record | Links to declare |
|---|---|---|
| every factory output | `product` claim: kind, text whole, confidence, provenance class, factory id (prompt id or script), model and prompt version | `made_by`, `derived_from`, `supersedes`, `part_of` chain |
| ambient percepts that reached him | `percept` claims (cold, raining, where he stood) | `perceived_in` moment key (mid), `at_place`, `about` referent |
| judge verdicts | `assessment` records, hidden from reader `du` | `judged` target, `judged_by` factory |
| readings of thoughts | `reading` claims, plural, never averaged | `reading_of` thought, `led_to` deed with delay |
| named things | `referent` records (Smoke-Root: the cat, who named her, when) | `named_by`, `refers_to`, `alias_of` |
| destination effects | `deed` / `effect` records | `fulfils` request, `used_product` |
| requests and chains | `request` record from the first stop | `routed_to` each factory, `chain_of` |

- **Visibility by field**: world, instrument, du, script authors; reader `du` sees only what he may (no hidden truth, no judge assessments), the observer sees all. This is how "judges output to the observer" is made structural, not a promise.
- **Derived, not a schema change**: provenance is added through DuX1 records and sidecar links, not by altering `memory_fragments` (base systems protected, additive only).
- **Harvest hooks (I-0223)**: a hook on each stream writes what reached him in that moment as `percept` claims linked to the moment key, even when the task does not use them. Only what he perceived, never hidden world state; recall stays his own act. `moments.jsonl` (756 MB) is not widened; harvested claims are their own linked records.
- **Prerequisites already ruled (D-1138..D-1144)**: mid/fid moment key live at next restart; older moments stay a standalone volume; moments.jsonl stays permanent; unknown volumes are skipped and listed; field ids for new types only; recall stays a function; integers above 2^53 fail loudly. Still unrun: the held-out retrieval retest (J-5219).

## 5. Workstreams

**A. Map both ways (founder, 2026-12-01).** Forward from the thought stream (done at prompt level) and backward from the destinations (answer to Travis, study note, knot, cat, world act): for each destination, what it needs, which factories make it, and which of those the data says are missing. Then merge prompts, products, scripts and destinations into one factory graph (edge = product). The second pass answered the 30 unclear rows (6 remain) and the judge-panel prompts inside P-0054/0062/0063; still open: `sensorium` line-level provenance and the 30 one-line checks.

**B. Judge charters (J-5382).** For every judge: purpose, what it should and could receive, where its output goes, keep / rewire / retire. Build on `judgement_docket` J-5316 (classifies judges and traces inputs; do not redo it). Output: the self judge definition and the school judge spec (I-0222).

**C. Easy fixes (each needs its ruling; none done).** (1) Label model-authored and outside text with source and confidence where it reaches him (P-0087, P-0032, P-0012, P-0072, P-0073, P-0075). (2) Demote the grounder and pass 3 to observer-only, or make the grounding come from his own act. (3) Scan replies to Travis for commitments. (4) Retire the 15 retire candidates and correct about 15 registry rows (prompt registry tool, never hand-edit). (5) Fix the whole-text breaches found (`core/judge_panel.py:861-863`, P-0114 `body[:9000]`, P-0120 caps, P-0071 150-char clip). (6) Name an owner or retire the flags built and off (P-0144 has none). (7) Find readers or retire the logs with none (six named in the data).

**D. DuX1 native writers and readers (alongside Du, derived, shadow first).**
Founder 2026-12-01: build all of the writers together, each with its own method; there is no reason to do them one at a time. Each stays derived, shadow first, one writer per volume.
- W1 cat sightings (built).
- W2 product and factory records, fed from the census, first rows for `made_by` / `derived_from`.
- W3 harvest of ambient percepts (I-0223).
- W4 readings of thoughts (deed_reading plan).
- **This plan runs on DuX1 (founder, chat, 2026-12-01, second session).** The factory work uses DuX1 in its own execution, in shadow at least: the census rows, per-factory dispositions, judge charters and leak checks are written as DuX1 records (W2), so the plan's working data is the store's first broad test, not a separate set of jsonl files converted later.
- **The cat is the named Phase 4 subject (founder, same chat).** Sidelined into its own plan, [cat_dux1_subject](cat_dux1_subject.md); not built now. What it asks of the format (one source, plural ratings, links across volumes) is in jsondu sec 3.4b and Phase 4, and binds W2 to W4 from the start.
- R0 observer reads through the Door (lab reader); R1 first live reader behind the memory service door is Phase 3 and needs a ruling. The plan's own guess for the first live use is his hypotheses and what came of them.
- Each writer is judged by the question it newly allows, with no hand-written join; one writer per volume before any live write.

**E. Per-factory dispositions.** Every prompt gets keep / replace / optimise / retire after A and B, with the tool defined as model plus prompt plus inputs. The prompt registry is updated in the same change (`prompt_registry.py check` must exit 0).

## 6. Decisions the founder needs to make

Answered in chat 2026-12-01: items 1 to 3 and 6 below. Item 1 is not ruled yet (D-1190 stays open); the founder said no change to the grounder or pass 3 until the prompt itself has been examined.
1. Grounder and pass 3 (D-1190, open): no change until the prompt is looked at; then observer-only, labelled, or his own act.
2. **Ruled (D-1191, travis): labelled with source.** Outside or model text may reach him only with source and confidence, never as his own finding; every such path is still checked on its own.
3. No blanket ruling. Every judge gets its own role and need decided in the charter audit (J-5382): "cleaning the swamp".
4. What the self judge is made of and what it receives.
5. The school judge and the Visitor: one visiting person or two roles, the Visitor's wall against judging, and what real facts the school judge may hold (the two plans are settled together).
6. DuX1 writers: all of W1 to W4 together, each with its own method (founder, chat). Remaining: the order they go live and who owns each volume.
7. Phase 3: when a first live DuX1 reader may open behind the memory service door.
8. Whether sensorium percept lines get a source and confidence field (touches the hub of the world).

## 7. Risks and defeaters

- **Maps are agent-read.** Rows are inferred in places; a row used to justify a change is re-read first. Defeater: any spot-check disagreeing with a row means the family is re-run.
- **Over-building.** The census is large; the fixes in C are meant to be small. If a fix needs a new subsystem, it comes back to the founder.
- **Erosion of foundations.** Provenance goes into DuX1 records, never into base stores.
- **Harvest as a leak.** If the hook captured anything he did not perceive it would break the principle. Test: every harvested claim must trace to a percept he received.
- **Whole text.** New factories pass text whole; `python scripts/cut_census.py --check` stays green.

## 8. Not done, not verified

Nothing was built or run. Not examined: the five Visitor questions (Q1-Q5), the six memory-tier founder questions (J-4924), P-0054/0062/0063 judge prompts, sensorium line provenance. Agents did not run any model call; no benchmark was run (by instruction).

## 9. J-5387: per-item recommendations (Claude draft, 2026-12-26; nothing built, GPT review not done)

Numbers are `CHANGES.jsonl` cids. BUILD is shadow-first, behind a default-off switch. These are recommendations, not
rulings. Code was not re-read per item: the facts are those of BUILD_PLAN section 4, so re-check the site before building.

**Held for Travis (not ruled, not to be built from this list)**

| cids | item | recommendation and why |
|---|---|---|
| 007 016 019 020 021 195 | his own assent on pursuits and self-revision (D-1205, D-1206: design talk first) | BUILD as a record beside the judges first: offer the candidate as a labelled proposal, log his yes or no and the judge verdict together, commit nothing. Open: telling real assent from a model's agreeable phrasing |
| 107 108 109 | Visitor path, store, selector | FOLD into the school judge decision (`charters/self_and_school_judge.md`: two people, one labelled channel). Outward facing and new to his world |
| (backfill) | 29 cut founder-canon rows | HOLD. Writes his canon in `data/`; needs Travis to run it after `canon_whole` is on |

**Recommended**

| cids | item | recommendation | reason |
|---|---|---|---|
| 025 | per-claim origin from the Executive | BUILD shadow (log only, hidden from V) | changes a live prompt's output shape; needs a replay |
| 037 | reply and draft as two fragments | FOLD into D-0134 quota work; first count how often recall of "what I said" returns a draft | large, benefit not measured |
| 073 | source tag on all idle seed parts | BUILD the typed record only; rendered words wait on the founder wording | the words were reserved (Q4) |
| 087 205 | self-interrogation grader (0 hollow of 288) | BUILD a lab positive control first; nothing more on the grader until it can fail | a gate that never fails carries no information |
| 096 | Du picks the friend | BUILD shadow: log whom he would address beside the current pick | his choice, but changes the hot-lane call |
| 130 | waking line "you cannot say from where" | DROP as a build item; it is a question, revisit when the link record is on | no change proposed |
| 141 156 163 164 166 170 | split calls in place of cuts | BUILD one at a time, only where a cut is still live (`cut_census.py`); call budget and replay each | the no-cut rule already binds |
| 159 160 | per-fact support marks, gated diegetic teaching | 159 BUILD as a logged mark; 160 HOLD until the marks are read | 160 removes input from his stores |
| 168 | journal impulse | HOLD for its own shadow read | gate already named |
| 173 174 | lessons wait for his own look | BUILD 174 shadow (task set, look logged); 173 retire only after 174 produces lessons | removing two sources first leaves a gap |
| 176 178 | workshop reader and failed-write consequence | BUILD, 178 first | the code hand has no reader; a failure should reach him as a consequence |
| 179 | router's power to skip recall | BUILD the count of skips and their use first | measure before removing |
| 207 211 | merge P-0107 into P-0141, drop P-0111 | DO NOT retire registry rows alone: all three sites are still in code (P-0107, P-0141 DORMANT; P-0111 WRITE-ONLY), so retiring rows would turn the registry check red. FOLD into the change that removes the code | registry follows code |
| 218 | pulse reader for `faithfulness_status` | BUILD (read-only) | a written field with no reader |
| (none) | obs_grades: composition rung never moves | KEEP obs_grades off until a deterministic or own-act check can move the rung | turning it on would freeze the rung |
| (none) | study note own-prior block unbounded | RAISE as a prompt-design item if `PROMPT OVER BUDGET` names it; never cut | no-cut rule |
| (D-1190) | grounder and pass 3 | no action here: D-1190 is ruled (observer-only now, own-act grounding as goal) | already ruled |
