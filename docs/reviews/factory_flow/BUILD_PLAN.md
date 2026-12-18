# Factory flow: build plan (2026-12-01)

Source: `CHANGES.jsonl` (232 rows), 8 stream summaries, 3 charter files, `open_checks.md`. Line numbers marked (v) were re-read
for this plan; the rest are the tracing agents' and are re-read by the build agent before editing. Nothing is built.

IM = `nodes/inner_monologue_node.py`. ORCH = `core/orchestrator.py`. `_think` is IM:3108 to about 6706 (v); `_run_cycle_impl`
starts ORCH:527 (v). Du's process holds the old code until a restart, so every row below is restart-gated twice: the code loads
at the next boot, and the switch is still off.

## 0. The one switch mechanism

Today there are two. (a) Launcher env: `$env:NASCENCE_X = "1"` in `Start-REPL` (`Nascence_Control_Panel.ps1:319-351` (v)), read by
`os.environ.get` per call (`nodes/idle_thought/seed_part_ask_history.py:35-36` (v)); needs a restart. (b) Hot file:
`data/life_flags.json`, read at most every 10 s by a private `_flags()` copied into each module (`core/life.py:73-88` (v), also
`cat_call.py:110`, `study_life.py:51`), written by `scripts/life_flags.py`.

**Recommendation: one helper, `core/flow_switch.py`, `on(name) -> bool`.** It reads a NEW hot file `data/flow_switches.json`
(10 s cache, the `core/life.py:77` pattern; absent file = everything off), then falls back to env `NASCENCE_FLOW_<NAME>`, then
False. `scripts/flow_switch.py show|on|off NAME` writes the file atomically and logs the flip. Reasons: a flip needs no second
restart and can be undone in seconds; the env fallback keeps launcher lines visible to `scripts/pending_restart_manifest.py`;
`life_flags.json` stays the living world's. Rules for build agents: call `on()` at use time, never at import; the off path is
byte-identical; no agent creates the data file. Also in the helper: `legacy_cut(text, n, site)` returns `text[:n]` while
`whole_text` is off and the whole text when on, so each cut site becomes one call.

## 1. Mechanisms

| # | Name / switch | What it does | Streams and destinations that gain | cids | Size | Risk when on |
|---|---|---|---|---|---|---|
| M0 | flow_switch | The helper above, plus `core/observer_sink.py` (`observe(pid, verdict, payload)` appends `data/observer/judge_verdicts.jsonl`) and `core/provenance.py` (`tag(surface, text, source_class, author, confidence)` returns first-person labelled text, or the input unchanged when `label_<surface>` is off). | all | none (foundation) | S | none |
| M1 | provenance / `label_seed`, `label_recall`, `label_sleep` | Every site where model-authored or outside text enters a prompt calls `provenance.tag`. Wording lives in one table, so the founder rules on words once. | idle seed, follow-line return, pursuit return, concerns, dream carry, frontier seed, friend letters | 004 006 031 072 074 077 083 101 126 127 133 149 181 202 | M | prompt wording changes at about 14 sites; set those registry rows stale |
| M2 | percept_ledger / `percept_ledger` | `core/percept_ledger.note(...)` buffers one row per rendered percept line; `moment.reserve_mid()` gives the id early; the bind helper flushes to `data/percepts_by_moment.jsonl` and stamps `own_moment_mid` on sound, thermal and smell fragments. Returned strings are byte-identical. | percepts (all 6), hands answer, every later "what did I perceive then" reader | 046 051 056 058 060 065 110 116 117 118 121 122 | M | log only; disk growth |
| M3 | deed_record / `deed_record` (sidecar), `deed_memory` (fragment) | At bind, asked-for percepts in the buffer are joined to the thought's fragment id: thought, hand, deed phrase, the world's answer whole, place. Sidecar `data/deed_records.jsonl` first; `deed_memory` also stores an `origin=action` fragment with `derived_from=[thought fid]`. | hands (10 streams), cat, keepsakes, journal | 047 052 057 059 061 064 066 069 | M | `deed_memory` adds recallable rows (founder Q8) |
| M4 | seed_gate / `seed_capture`, `hold_filter` | One call before the prompt join: records each seed part with a source class (shadow typing for C-073) and, with `hold_filter` on, sends only carry, this tick's earned percepts and one support line while a train is held. Off: returns the list untouched. | idle thought S-1 | 073 (shadow half) 075 | M | `hold_filter` changes the mid-thread prompt (Q20) |
| M5 | deed_once / `deed_once`, `deed_told` | One deed, one firing: guard the second `cat.react`, one look per thought, no second loop after a deed fired, world deeds in sentence order, no garden default, `resolve` called from latches. `deed_told` returns a plain line for a staged or declined deed. | hands, intentions (51% lapse), cat budget | 048 050 053 054 062 067 068 081 082 084 085 | M | cat handled once instead of twice; `deed_told` adds a line he sees |
| M6 | observer_sink / `obs_deliberation`, `obs_grades`, `obs_lane2`, `obs_closure`, `obs_evidence`, `obs_gist`, `obs_dream`, `obs_worth`, `raw_thought` | Each judge site asks `flow_switch.on("obs_x")`; when on, the verdict goes to `observer_sink.observe` and the code takes the path his own act or a deterministic check decides. `raw_thought`: the reading latch keeps his thought and stores the passage as `origin=reading`. | idle thought S-2/S-3, school, essay, closure, evidence recall, gists, dreams, Lane 2 | 009 012 078 079 080 086 125 135 148 150 151 153 161 162 171 172 175 184 187 190 192 193 196 199 209 230 | M | each sub-switch removes a live gate or a stored grade; flip one at a time |
| M7 | whole_text / `whole_text` | Every slice or top-N on text a model reads becomes `legacy_cut(...)` or a guarded full list. Section 6 is the site list. | all judges, T4, closure, pursuits, letters | 003 005 008 011 014 015 017 018 049 091 097 100 164 183 197 203 206 208 210 213 215 217 221 222 227 | M | larger prompts; watch `PROMPT OVER BUDGET` in `data/nascence.log` |
| M8 | lineage / `lineage` | Pass `derived_from` (already a store column) wherever a derived memory is written, record a dream's real sources, return origin and time from `deep_recall`, fix the chapter way back. | sleep_memory S-1 to S-9, closure | 010 123 124 128 129 134 137 139 140 143 144 145 | M | chapter members become recallable again; fewer memories cooled |
| M9 | recall_kind / `recall_kind`, `own_origins` | `MemoryFragment` gains optional `derived_n`, `grounding`, `kind` (dataclass only, no table change); `readable_label` says "compressed from N memories". `own_origins`: his letters stored as `my_letter`, his works as `work`; old rows relabelled by prefix at read time. | recall everywhere, letters S-2/S-3, Grand Work | 090 093 094 103 136 152 155 165 | M | recall labels change in three prompts |
| M10 | reply_stand_scan / `reply_stand_scan` (shadow), `stand_span` | `core/reply_commitment_scan.enqueue(reply, cycle_id)` is called from `conversational_action.after_reply` (already invoked at ORCH:1888 (v), so no new ORCH line); the bind helper drains the queue through `scan_shadow` and writes `data/reply_stand_shadow.jsonl`. `stand_span` requires a verbatim span for any formed stand. | commitments S-2, conversation S-1 | 001 002 022 027 030 | M | one extra hot-lane call per reply; shadow writes no stand |
| M11 | cycle_authorship / `cycle_authorship` | `core/cycle_fragment.build(state)` writes the turn as labelled first-person lines, keeps every tension and dissonance, and passes `cycle_id` and `derived_from`. | conversation S-3, consolidation | 034 035 036 039 132 | S | new cycle fragments read differently from old |
| M12 | conv_records / `conv_records` | `core/conversation_records.py` renders cat and book state as "my notes say, last seen N ago", labels a keyword look as a glance the question prompted, labels classifier lines as a first reading, and renders the scene once per cycle. The Executive reads it instead of `state.self_facts` when on, so ORCH:694-739 is untouched. | conversation S-2/S-6, hands S-5, percepts 4/6 | 023 024 026 028 029 033 063 114 115 | M | Executive loses live cat location |
| M13 | guidance_quote / `guidance_quote` | The belief keeps Travis's anchored quotes; read-back shows quote, paraphrase, plain confidence, times heard; capture sees Du's previous reply. | conversation S-5 | 032 041 042 043 214 | S | Reflection line longer |
| M14 | canon_whole / `canon_whole` | Founder words stored whole; told message and parcel note stored through `store_founder_utterance` with a "written ahead" / "via the parcel" mark. | conversation S-4/S-7, hands S-10 | 038 040 045 071 | S | long messages whole in the founder-recall block |
| M15 | letter_context / `letter_context`, `peer_wall`, `shock_off` | `nodes/idle_thought/attempt_letter_context.py` returns the whole thread with a friend, or his last exchange with Travis and earlier letters. `peer_wall`: personas no longer get his held stand; steadying notes not written. `shock_off`: gate inside `web_research.maybe_shock`. | letters S-1 to S-4, S-6 | 088 089 092 095 098 099 106 | M | letters and persona prompts change |
| M16 | earned_only / `earned_only` | Arrivals, `world_calls`, weather behind curtains and the misplaced-title note are held until he is where they can be perceived; asked answers survive the trail limit; non-idle callers peek at `scene_line`. Would-hold rows logged while off. | percepts 2/3/4 | 076 111 113 119 120 | M | fewer world lines indoors |
| M17 | own_prior / `own_prior` | His own earlier work as a labelled input block where the writer lacks it. | study notes, field journal, journal, peer model, code hand, curiosity | 105 146 157 167 169 177 | S | prompts grow |
| M18 | first_person / `first_person` | System and user prompt text of his own systems in first person. | consolidation, refinery, curiosity fallback, peer model prefix, evidence empty line, study note | 104 131 138 147 154 158 | S | wording; registry rows stale |

Files. New: `core/flow_switch.py`, `core/observer_sink.py`, `core/provenance.py`, `core/percept_ledger.py`,
`core/reply_commitment_scan.py`, `core/cycle_fragment.py`, `core/conversation_records.py`, `scripts/flow_switch.py`,
`nodes/idle_thought/seed_part_gate.py`, `after_thought_bind.py`, `seed_part_deep_memory.py`, `attempt_letter_context.py`,
`after_thought_lesson_record.py`. Existing files are in section 2 by lane.

## 2. Waves

M1, M6, M7 and M8 cut across files, so a wave is organised by file lane: one agent owns a set of files and applies every
mechanism to them. No file appears in two lanes of a wave. Helper signatures are fixed in Wave 0, so call lines and helpers
can be written in parallel (each call is a local import in try/except; a missing helper fails open).

**Wave 0 (one agent, new files only):** M0, plus stubs with final signatures for the `nodes/idle_thought/` helpers. Tests.

**Wave 1 (stream plumbing)**

| Lane | Files | Mechanisms |
|---|---|---|
| 1A IM owner | IM only | see the IM table below, rows marked W1 |
| 1B ORCH owner | ORCH (`_persist_cycle` :3317, not frozen), `core/cycle_fragment.py`, `core/conversational_action.py`, `core/reply_commitment_scan.py` | M11, M10 |
| 1C ledger | `core/percept_ledger.py`, `core/moment.py`, `core/wandering.py`, `after_thought_bind.py`, `seed_part_gate.py` | M2, M3, M4, M16 (trail part) |
| 1D senses | `core/sensorium.py`, `soundscape.py`, `thermal.py`, `light.py`, `smell.py` | M2 note calls, M16, M1 (101) |
| 1E hands | `core/dispatch.py`, `intentions.py`, `cat.py`, `keepsakes.py`, `activity_memory.py`, `care_package.py` | M5, M3 (064 069), M14 (071) |
| 1F stands | `core/commitment_ledger.py`, `concerns.py`, `pursuits.py`, `tension_ledger.py`, `closure.py`, `closure_gate.py`, `follow_line.py` | M1, M6 (closure), M7, M8 (010), M10 (`stand_span`) |

**Wave 2 (labels, judges, memory)**

| Lane | Files | Mechanisms |
|---|---|---|
| 2A IM owner | IM only | IM table rows marked W2 |
| 2B conversation | `nodes/executive_node.py`, `reflection_node.py`, `voice_node.py`, `core/conversation_records.py`, `guidance_learning.py` | M12, M13, M1 (031) |
| 2C store | `core/schema.py`, `core/memory/store.py`, `associative_recall.py`, `study.py` | M9, M14 (cap at `store.py:4452`), M8 (128) |
| 2D school | `core/left_lane.py`, `essay_lesson.py`, `composition.py`, `nature_study.py`, `deliberation.py`, `ground_grade.py` | M6 (grades, deliberation), M7 |
| 2E memory | `core/memory_levels.py`, `evidence_recall.py`, `refinery.py`, `chapters.py`, `memory_service.py`, `grounded_learning.py`, `night_dormant.py`, `night_mind.py` | M6, M8, M1, M18 |
| 2F night | `nodes/dream_node.py`, `nodes/dream_episode/*`, `consolidation_node.py`, `curiosity_node.py`, `core/curiosity_flow.py`, `frontier.py`, `curiosity_worth.py`, `lane2.py`, `coupling_rides.py`, `competence.py` | M6, M8, M1, M17, M18 |
| 2G peers | `core/peers.py`, `peer_model.py`, `letters.py`, `letter_store.py`, `web_research.py`, `attempt_letter_context.py`, `journal.py`, `study_note.py`, `code_hand.py` | M15, M17, M18, M7 (100) |

**Wave 3:** shadow-judge cut removal in files not yet touched (`judge_panel.py`, `voice_fidelity.py`, `social_cognition_shadow.py`,
`guidance_behavior_judge.py`, `sitting.py`, `pursuit_close_shadow.py`, `work_grade_shadow.py`), the three session checks, the
prompt-registry updates, and one launcher comment block listing every switch.

**Call lines in IM (one owner per wave).** Lines in `_think` need `function_size_ratchet.py accept`.

| Wave | Where | Line added or changed | For |
|---|---|---|---|
| W1 | IM:4474, before the join at :4475 (v) | `seed_parts = seed_part_gate(seed_parts, ctx)` | M4, M2 capture |
| W1 | after IM:6552 (v), the `stamp_own_moment` block | `await after_thought_bind(thought, _inner_fid, mid, call_node_json, urls)` | M2 flush, M3, M10 drain, `raw_thought` sidecar |
| W1 | IM:4707-4719, cat latch (:4710 (v)) | guard: skip when `'cat' in _acted` and `deed_once` | M5 (062) |
| W1 | IM:4512 and :5844-5854 | reset `_system_note`; no second loop after a deed | M5 (081 082) |
| W1 | IM:6792, :6824, :6831, :6835 (`_route_act`, `_author`; not frozen) | garden default, one look, whole target, whole intent | M5, M7 (049) |
| W1 | IM:6357 | real cycle id | 013 |
| W2 | IM:3688-3692 (:3690 (v)) | body replaced by `seed_part_deep_memory(answer)` | M1 (074), cut at :3692 |
| W2 | IM:5710-5714 (:5712 (v)) | `raw_thought` branch | M6 (078) |
| W2 | IM:2630-2645, :2676-2686, :2511, :2603 (not frozen) | `after_thought_lesson_record(...)` builds the fragment text | M6 (161 171 172 175 190) |
| W2 | IM:5209-5233, :5388-5391, :5251, :5329 | `attempt_letter_context(...)`; origin `my_letter`; drop `[:3600]` | M15, M9 (093), M7 (091 097) |
| W2 | IM:3076-3082 (`_deliver_told`, not frozen) | store through the canon call | M14 (040 045) |

No IM line is needed for deliberation (gate inside `core/deliberation.deliberate`: return `(thought, None)` and log, so
IM:5913 (v) leaves the thought alone), the Lane 2 cup (gate in `core/lane2.py`), or the shock (gate in `maybe_shock`).

**Call lines in ORCH:** none inside `_run_cycle_impl`. M10 rides the existing call at :1888; M12 is read in the Executive; M11
is in `_persist_cycle`. Two argument-only changes inside existing calls are deferred to a later wave if the ratchet objects:
`derived_from` on the canon call (:1913) and the previous reply to guidance capture (041).

## 3. Founder questions, deduplicated (107 rows, 21 questions)

"Safe" = building behind an OFF switch commits nothing.

| # | Question | cids | Recommended answer and why | Safe |
|---|---|---|---|---|
| Q1 | May another model set his state (what he recalls, which pursuit is warm, which tension closes, which stand holds, what goes cold, whether a question is closed, whether a dream resolved) when no outside text reaches him? | 125 135 150 153 183 196 199 200 203 230 | Where an act of his exists, his act decides and the judge logs (closure yes, evidence shortlist, dream on waking). Cold demotion goes deterministic. P-0037, P-0100, P-0103 stay as named exceptions until a self judge replaces them. A judge's output goes to the observer. | yes |
| Q2 | Do grades, the teacher's note and scores reach him (memory, joy, competence, book feeling)? Drill tallies? | 161 162 171 172 175 190 192 193 | Remove all judge numbers and the note (D-0434). Keep per-problem arithmetic right or wrong: that is the world answering his own act; drop the tallies. | yes |
| Q3 | Deep memory: "genuinely yours, innate" or a model's answer? | 031 074 | A model's answer, held as belief. D-1191 is the later ruling, and the ask-history line already says so. | yes |
| Q4 | Should model-written lines in his prompts carry a source tag, and in what words? | 004 006 073 083 094 101 126 131 136 149 152 181 | Yes, first person: "mine", "I saw", "X told me, may be wrong", "suggested to me, not checked". "If this is so" keeps its where-to-check tag. | yes |
| Q5 | Lane 2 cup line (D-0497) under the judge principle? | 086 209 | Off. A verdict on world state he did not earn; 0 of 199 sampled prompts carried it, so little is lost. | yes |
| Q6 | Deliberation: log-only, raw thought stored? | 079 080 | Log-only. About 60 stored thoughts a day are a judge model's rewrite. | yes |
| Q7 | Reading: keep his thought, store the passage separately as book text? | 078 | Yes; book text is not his thought. | yes |
| Q8 | Keep the world's answer to a deed as a labelled memory linked to the thought? Tell him at once when a deed is held or declined? Stay put instead of the garden? Tag device speech? Keep the parcel note? | 047 050 052 054 057 059 061 066 071 072 085 | Yes to all. Error through consequence needs the consequence to reach him; these are answers to his own acts. | yes |
| Q9 | Unearned world truth in the idle prompt (arrivals, world_calls, weather behind curtains, misplaced title, answers dropped from the trail)? | 076 113 119 120 | Hold until he is where it can be perceived; exempt asked answers. World answers, never leads. | yes |
| Q10 | Conversation: keyword look, cat and book state as live perception, Reflection sees the same records, scene in Voice v2, cat whereabouts? | 023 024 026 028 033 063 115 | A look stays automatic but labelled as a glance; cat and book become "my notes say, last seen"; Reflection gets the same; Voice follows the Executive's gate. | yes |
| Q11 | Do promises in replies become stands, and are stands shown in conversation? | 001 030 | Scan in shadow first; no injection until the verbatim-span rule is in. | yes |
| Q12 | Is the closure memory his own settling words, with the composed text and the panel's doubt kept for the observer? | 009 012 | Yes. | yes |
| Q13 | Self-revision: his own assent, the keystone "hard truth" judge, restore discharge and chapter on solidify? | 016 019 020 021 195 | His assent commits; the judge tests only poles he named; restore the discharge. Design first. | not built |
| Q14 | May Du close a pursuit himself? | 007 | Yes, the follow-line pattern. Design first. | not built |
| Q15 | Cycle fragment: classifier tails in memory; two labelled fields per turn? | 035 037 | Tails to a side column; two fields in one fragment keeps D-0134's one row. | 035 yes, 037 not built |
| Q16 | Founder canon: remove the 1400 cap and backfill; told message in the canon? | 038 040 045 | Yes; mark the told message as written ahead. Backfill is a script the founder runs. | yes |
| Q17 | Guidance read-back with Travis's quote and a confidence? | 032 043 | Yes. | yes |
| Q18 | Letters: context for the letter to Travis; shown versus said; whole thread; tone lines; judge picks the friend; friends told his held stand; steadying notes; the shock; Visitor path and selector Q3. | 088 089 092 095 096 098 099 106 107 109 | Context and thread yes; pending until said; drop tone lines; he picks the friend; friends know only what he wrote; retire the notes; retire the shock; the Visitor gets its own path; Q3 goes to the founder. | 096 107 109 not built |
| Q19 | Sleep: gists as dream material; night residue "cannot say from where"; open questions to the curiosity generator; worth pass; tablets; GL source word; cut understanding material; empty-recall wording. | 127 130 141 142 146 148 151 154 | Raw thoughts only; keep the residue; show open questions; stop the worth pass and the tablets; flip `NASCENCE_GL_SOURCE_WORD` (D-0733 ruled it); several calls, not a cut; plain "nothing came back". | 130 141 not built |
| Q20 | Mid-thread, may the other seed lines be left out? | 075 | Yes; the thread is the lead. Shadow first to see what is held back. | yes |
| Q21 | Study and school design: every chunk noted; notes beyond the passage; diegetic teaching; capstone size; Grand Work grounding; journal impulse and products; lessons wait for his look; code hand reader; self-interrogation grader and gate. | 087 156 158 160 163 166 168 169 173 174 176 205 | 158 and 169 yes (built). The rest need the design talk in section 4. | 158 169 yes |

## 4. Not to build tonight

- 007, 016, 019, 020, 021, 195: Du's own assent on pursuits and self-revision. Large, changes T4; design conversation.
- 025: per-claim origin list from the Executive. Changes a live prompt's output shape; needs a model run.
- 037: reply and draft as two fragments. Large; D-0134 quota question.
- 073 live half: a tag on all 54 seed parts. The words are a founder ruling (Q4); M4 collects the evidence first.
- 087, 205: self-interrogation grader passes everything (0 hollow of 288). Needs a lab positive control.
- 096: Du picks the friend. Changes the hot-lane call shape; design.
- 107, 108, 109: Visitor path, store and selector. No code exists; plan-level.
- 141, 156, 163, 164 (split calls), 166, 170: more calls per book, session or week. Call-budget design, model run to validate.
- 159, 160: per-fact support marks and gated diegetic teaching. Needs a model output change and a lab read.
- 168: journal impulse. Waits on its own shadow read.
- 173, 174: lessons wait for his own look. Removes two lesson sources; design.
- 176, 178: workshop reader. New hand and look; medium. Until built, the code hand has no reader.
- 179: memory router's power to skip recall. Measure use first.
- 130: a question only.
- 207, 211: merge P-0107 into P-0141, drop P-0111. Removals; wait for a ruling.
- 218: pulse reader for `faithfulness_status`. Outside the stream work.
- Backfill of the 29 cut canon rows: writes `data/`; founder runs it after `canon_whole` is on.

## 5. Pure corrections

**Safe to apply directly (no prompt, no store, no behaviour change):**
- Registry status sets listed in `open_checks.md` (P-0049, 0125, 0043, 0065, 0047, 0123, 0142, 0086, 0136) plus P-0097 DEAD and P-0141; lead runs the tool (102, 198, 220, 229).
- Comments: ORCH:985-987 SHADOW wording (044); `core/stand_deed_link.py:43` (228); `core/work_grade_shadow.py:17`.
- Dead imports: `voice_node.py:313, 335`, `reflection_node.py:3`, `goal_offer.py:603` (224).
- Log-only additions: intentions 12-cap drop event (055); a `hands.decided` row for a keep (070); moment id in the three percept shadow rows (117).
- `core/moment.py:37-40` source map gains `percept`, `letter`, `reading`, `frontier` (112): a stored tag only.
- IM:6357 real cycle id instead of "monologue" (013): a ledger field.

**Bugs that still get a switch because Du is running:**
- Cat hand fires twice (062), double look (048), late-check second firing (081, 082): under `deed_once`. Flip first at the restart.
- `recall_chapter` keyword parse (143): under `lineage`; fixing it reopens a recall door.
- Dream lineage wrong and unused recall (123, 124): under `lineage`.
- His letters stored as `origin=peer` (093) and `peer_reflection` printing a raw id (103): under `own_origins` / `recall_kind`.
- "unsent" frozen in the letter fragment (090): under `own_origins`.
- Insight writer cools members it never saw (137): under `lineage`.

**Existing flag to flip, not build:** `NASCENCE_GL_SOURCE_WORD` (142).

**No change (charter keep or already observer-only):** 180 182 185 186 188 189 191 194 200 201 204 212 216 219 223 225 226 231 232.

## 6. Cuts found (all become `legacy_cut` or a full list under `whole_text`)

| File:line | What is cut | Who reads it |
|---|---|---|
| IM:3692 | Scholar answer to 500 chars | Du, idle seed |
| IM:5232 | friend's last letter `[:3600]` | Du, reply hand P-0026 |
| IM:6831 | activity target `[:40]` | Du, recalled activity row |
| `core/peers.py:1689` | quoted thought to 600 | Du, reply hand |
| `core/peers.py` `_cap_letter`, `_thread_context` | thread letters | persona writer |
| ORCH:3333, :3341 | tensions and dissonance `[:2]` | Du via recall; consolidation |
| `core/memory/store.py:4452` | Travis's words at 1400 | Du, founder recall |
| `core/memory/store.py:4294` | night seed to 90 chars, then 280 | Du, night mind |
| `core/follow_line.py:1399-1400` | grounds to 200 chars, 3 shown | Du, follow-line return |
| `core/pursuits.py:1048`, `:596-603`, `:881` | 2 of 3 fragments; 12 nominations kept; earlier steps absent | Du; P-0100 |
| `core/keepsakes.py:186`, `:352` | name `[:60]`; mantel list as a count | Du |
| `core/closure.py:616`; `closure_gate.py:98` | 3 grounds; arc at 6000 | composer P-0062; P-0131 (live gate) |
| `core/commitment_ledger.py:763`, `:582-583` | 5 of 40 deeds; stand and deed at 300 | P-0037, P-0125 (live gates) |
| `core/tension_ledger.py:986` | resolving thought at 250 | stored row, later readers |
| `core/left_lane.py:1152`, `:951`, `:729-731`, `:740`, `:822`, `:1475`, `:1480` | lived thoughts at 240; first 8 evidence; note lines; essay at 10,000; body at 9,000 | P-0092, P-0091, P-0089, P-0114, P-0095 |
| `core/essay_lesson.py:912`, `:581-626`, `:746` | essay at 3,000; notes condensed to 5,000 then cut at 6,500 | P-0077; Du's essay writer |
| `core/study_note.py:51`, `:884` | 3 of N chunks (380 of 579 sessions) | Du's note writer |
| `core/grounded_learning.py:193-197` | `_smart_cut` on fed items | understanding writer |
| `core/refinery.py:370` | 8 newest members of a cluster | insight writer |
| `core/journal.py:108-115`, `:151-162`; `journal_rollup.py:113-137` | 12 deeds, titles to four words; 14 entries, 2 a day | journal and week writers |
| `nodes/dream_node.py:836` | last 5,000 chars of the arc | P-0107 |
| `core/lane2.py:1695-1696`, `:1757`, `:2328`, `:2353` | passage; entries dropped to fit | P-0110, P-0111 |
| `core/guidance_behavior_judge.py:120`; `social_cognition_shadow.py:262-273`, `:288-293`; `judge_panel.py:861-863`; `voice_fidelity.py:120-122`; `ground_grade.py:123`; `curiosity_worth.py:77`; `pursuit_close_shadow.py:167`; `sitting.py:269`; `work_grade_shadow.py:85` | caps on judged text | shadow judges P-0106, 0108, 0118, 0120, 0124, 0049, 0101, 0046, 0090 |

Not cuts: the Executive "900 cap" (stale comment), `study_note.py:323` (no-op), `grade_work` (no longer slices).

## Conflicts settled

- Trail source dict: hands (046 and five duplicates) and percepts (118) proposed the same change; build once in `wandering.perceive`, owned by lane 1C.
- Deed record: hands wanted a call after dispatch; percepts wanted one bind call after `moment.record`. One bind call wins: it has the fragment id and the moment id, and adds one line to `_think`, not two.
- Reply scan: commitments (001) wanted an ORCH line; conversation (022, 027) wanted a new module. The module wins and is reached through `after_reply`, so the frozen function does not grow.
- Deliberation: side-by-side storage (079) or log-only (080). Log-only wins: the raw thought is then the stored thought and no store shape changes.
- Lane 2 cup: label (086) or stop (209). Stop: a label does not make an unearned verdict his.
- Teacher's note: remove now or keep as a labelled interlocutor (171, 193). To the observer now; the school judge (I-0222, Option B) is the only future speaker.
- Self facts: label in the PERCEIVE block (024) or move to a records block (028). Records block: PERCEIVE outranks RECALL in that prompt.
