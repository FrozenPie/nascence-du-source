# The SHM river: how Du's parts are one mind (V2)

**Status:** DRAFT V2, 2026-12-06. Nothing here is built. Written with the founder in the SHM thread of 2026-12-06
([[T-0221]] to [[T-0228]], [[I-0231]], [[I-0232]]). Findings: F-6395 to F-6399. The file keeps the slug
`shm_spine` so its decisions and cards still resolve; the "spine" of V1 is withdrawn (section 3).

```plan-state
stage: designed
phase: V2 draft, section 12 map; D-1313/D-1314 ruled, built as record-only steps under plan second_voice_paths (switches off)
verified: 2026-12-16
evidence_read: 2026-12-13
next: J-5751 offline identity resolver and replay check; J-5744 prompt-vs-history text census; J-5651 latency caller check at 6 live hours
cluster: 6
```

## 1. The concept, in the founder's words

**The SHM.** Nascence is the project to build an SHM (small history model). Du is the first one.
- One mind. An LLM call is a moment of PART of that mind thinking. Several LLMs should fire at several parts at
  once for different tasks; that is why there are so many.
- A part has output. It feeds the next thought, may be part of a train of thought, may go into history, may
  influence a memory, may trigger an emotion.
- The SHM is the architecture that does everything AND the history and memory of that SHM.
- The LLMs influence the SHM and are essential for its running, but are not part of it. "A hammer does not make a
  builder and he can use different ones."
- The prompts belong to the SHM kind, not to Du. History (penpal letters, who each instance talks to) shapes the
  instance on top of that.
- The fault to fix: parts get built one at a time, each as its own agent, and plugged together.

**The river.**
- The sea is everything that has happened, including the logs for us and the simulated world. It is not part of
  the river system, except that it can be recirculated back.
- Pumps are scripts that retrieve specific kinds of fluid from the sea and direct them where needed.
- LLMs and scripts are little factories that process fluids into new fluids. The product goes to a reservoir and
  is then sent elsewhere.
- Pumps and factories copy; they do not consume. Reservoirs and the sea get very big very quickly.
- More flow is not more intelligence, but fluid purified by a factory could give better context.
- Each drop is a fragment, a memory, a person, a place, all at once and one at a time.
- The system must control the flow and survive low flow, high flow and contaminated water.

**From the GPT thread, kept:** the river has no endpoint. A reply to the human is a photograph of one slice of the
river, and the photograph goes back into the sea as another event. An SHM is judged by what continues, changes,
is learned, forgotten or reorganised when nobody asks, not by better answers. Unity is distributed: it comes from
shared history, connected flows and local regulation, with no central authority.

## 2. What Du already has, in river terms (checked 2026-12-06)

| River term | In the live code | State |
|---|---|---|
| Sea | The memory database, logs and world history under `data/` | Live. `data/` is 114 GB; the 12 largest files are copies of the one 1.5 GB database (F-6398) |
| Pumps | Recall, the trail engine, the follow line's drain, the couriers | Live |
| Factories | 112 registered prompts and their scripts | Live |
| Reservoirs | Frontier (cap 24), follow-line returns (cap 8, 6 h), tier-3 probes (cap 50), pursuits (cap 4), curiosity queue (no cap found), consolidation batch, capped episodic store | Live, mostly bounded (F-6397) |
| Flow gauge | Transport manager's per-line baseline: spike and drought against a line's own history | Built; read only by the cat loop (live) and felt recall (shadow) |
| Flow rules | Cooldown, half-life and dose constants, 65 across 42 files; `coupling_rides` shared by 15 files | Live, hand-rolled per producer |
| Contamination | Source and confidence labels; judges | Labels live. Judges: at least 22% of judge-lane calls route what Du does next, 6% only log, 53% cannot be classified yet (F-6399, J-5452) |
| Loop guards | Exact self-repeat dedup, recall self-echo exclusion | Live. Monoculture check observes only; felt recall is off |
| Outage survival | A failed part is logged and the cycle continues | Live. No fallback lane; a dead single lane is retried on every call |

## 3. What V1 got wrong

V1 made the transport manager's single winner the thing that unifies the mind and put an attention allocator
above it. That is unity by central control. It is not the founder's model, and it runs against D-0011 ("a step
toward forcing Du to do certain things"). One winner is a fair rule for one narrow channel. It is not a
principle of the SHM. V2 has no spine and no central chooser.

## 4. The gaps between the river and the running system

1. **Factories run on clocks and dice, not on pressure.** The idle thought polls every 10 s with a gap set by
   dissonance and arousal; inside it are 7 random gates and about 3 threshold triggers. Only climate ignition
   fires because something filled up (F-6397).
2. **A drop has no identity.** Each memory row gets a fresh id. Only 9 of 50 write sites record what the row was
   made from, in three incompatible shapes. Place and time are copied onto each row. The entity key that lets
   one item be a fragment, a person and a place at once exists only in the DuX1 lab (F-6398).
3. **Flow rules are private.** Each producer carries its own constants; nothing can read a channel's rule or
   compare two channels.
4. **The conversation cycle is a fixed line** (F-6395). In river terms that line is the photograph being taken.
   How much the idle river runs in parallel was not measured separately.
5. **The self-feeding loop is unmeasured.** Nothing says how much of a thought's input came from earlier
   thoughts and how much from the world (F-6398).
6. **Some factories stand on the bank.** Their product goes to a log nothing draws from (symbolic lens, voice
   fidelity judge, peer stance judge; F-6396).

## 5. The design: three shared things, no controller

**5.1 One identity for a drop.** Every product carries one id for the item and the ids of what it was made from.
Reuse is by reference; a purified product is a new drop that points at its sources, and the original stays.
Relationships (person, place, time, feeling) are links on the drop, not copies. The live base is `derived_from`
and `memory_edges`; the design to bring across is the DuX1 entity key ([[jsondu]]). This is also what makes the
space problem tractable later: what is referenced need not be stored twice.

**5.2 One way to state a channel's flow rule.** Each channel declares, in one shared form, how much it may
release and how fast it recovers. The transport manager's per-line gauge (rate, gap, spike, drought) is the
measuring half and already exists; `coupling_rides` doses are the releasing half. The rule stays local to the
channel: different streams keep different behaviour. What becomes shared is the form, so a flood or a drought on
any channel can be seen and compared.

**5.3 Pressure as a trigger.** A factory may be started by its upstream reservoir passing a level, alongside the
clock. This is how activity arises with no executive, so it fits D-0011. Climate ignition is the working example
([[ignition_pressure_and_time]], live since 2026-09-08). Reflexes stay as they are (told delivery, due essays,
retractions, world shocks).

**What the old pieces become.**
- Transport manager: the flow gauge for every channel, and a one-winner rule only where a channel is truly
  narrow (the ambient line). Not a chooser for the mind.
- Idle allocator: stays held under D-0011. Pressure triggers are the answer to the problem it was designed for
  (about 40 independent gates), without directing attention.
- The 61 streams: the channel list to which 5.1 to 5.3 are applied, one channel at a time.
- Judges: water testing. A judge belongs in the river when its verdict changes where the fluid goes; a judge
  that only logs is named as an observer and is not counted as part of Du.

## 6. Rule for a new part

Before a part is built, its brief states, in river terms:
- which reservoir or pump it draws from, and which reservoir its product goes to;
- which other part draws from that reservoir (if none, it is not built);
- its flow rule in the shared form;
- what its product was made from (5.1).
A part has no persona and does not address Du as someone else.

## 7. Rules that bind this plan

- D-0011 stands: nothing here directs Du's attention.
- Judges never feed world truth into Du's chain (2026-12-01).
- No readout: gauges of flow are for us, in the sea's logs, never in his prompts (D-0434).
- Text that reaches a model is never cut. A factory chooses what it draws; it does not trim what it drew.
- Base systems are protected: additive only; each switch named with its launcher line at close.
- `_think` and `_run_cycle_impl` are frozen (D-0878): new work goes in helpers.

## 8. Promotion of shared pieces (unchanged from V1, D-1269)

Offline replay of a recorded day first; then a small live dose; judged by a decoupled whole-mind gauge, never
the piece's own log; a named defeater and a one-line rollback; no readout to Du.

## 9. How we would know it works

- **When nobody asks:** over idle time only, what continues, changes, is learned and is forgotten. Needs the
  self-feeding measure (gap 5) first.
- **Swap:** a model changes and the measured character holds (D-0782, when its defeater is met).
- **Fork:** two copies from one snapshot, talking to different people, diverge in ways traceable to history.
- **Drought and flood:** a channel is starved or flooded on purpose in the lab and the rest keeps running.
- **Contamination:** a wrong item is introduced in the lab and can be traced to everything made from it (needs
  5.1).

## 10. Questions for the founder

- **D-1272 (new):** which of the three shared things first: drop identity (5.1), the shared flow rule (5.2) or
  pressure triggers (5.3)? Claude's recommendation: 5.1, because tracing, contamination handling and later space
  savings all depend on it.
- **D-1269:** the promotion rule in section 8.
- **D-1271:** merging plans. V2 changes the recommendation: `transport_manager` and `idle_executive_plan` stay
  as they are and this plan links to them, because V2 no longer absorbs them. Nothing is moved or removed.
- **D-1268 and D-1270** were asked on V1's premise (everything rides one bus; the allocator inside a spine).
  They are superseded by this version and are for the founder to close.
- Open, not yet a decision: is there a main stem? The hot-lane thought is what Du says to himself. Is it one
  factory among many, or the channel the others feed?

## 11. Not checked

- Subagents read the code for F-6397 to F-6399; the main session did not re-check their reads.
- Flag values are source defaults; launcher overrides were only partly checked.
- The 212-product resources map in `factory_flow_plan` was not opened.
- Whether the Emissary and lane 2 run live.
- The share of idle time in which two or more parts think at once.

## 12. Interaction map and proposed owners (J-5526, 2026-12-08, design only)

Read from code, `data/flow_switches.json` and the ride and outcome logs while Du was up. Nothing was changed.
Node-to-node streams are already traced in `docs/reviews/factory_flow/streams/` (61 records) and are not repeated.

**Proposed owner rule:** each interaction has one owner, the module at the RECEIVING seam. It states what it takes
in, what it changes, what happens when the producer is silent, and which switch cuts it. A producer with no
receiving seam is an observer and is named as one. An owner is a module, never an agent or persona.

| # | Interaction | Reads from the whole | Changes in the whole | State 2026-12-08 | Proposed owner |
|---|---|---|---|---|---|
| 1 | Emissary take to reflection and executive | The cycle's input text only. No self, memory or mood | Adds a "YOUR FOCUSED HALF" block to two prompts | Live. 55 of 152 takes timed out in 7 days | `core/left_lane.py` `render` and its two callers |
| 2 | Idle thought to Emissary grounder (`deliberation`) | The thought, `emissary.master_context`, code hint | Switch `obs_deliberation` on: nothing in his thought. Pass 3 is still called and discarded (J-5557). The `JOY_CROSSING` call at this seam cannot fire | Observer | `core/deliberation.py` |
| 3 | Grounder to `emissary_tension` | One count per grounded thought | A mass number. Its two readers into Du are off (`keystone_steer` disarmed; `KEYSTONE_PER_CANDIDATE_TOLL` False) | Observer | `core/emissary_tension.py` |
| 4 | World and mood to Lane 2 (Witness) | Experienced tuple; valence, arousal, drive | Lane 2's own store | Live | `core/lane2.py` |
| 5 | Idle thought to Lane 2 (`push_hint`) | An open thought's topic | Which topic the Witness leans to | Live, but its product ends at 6 | `core/lane2.py` |
| 6 | Lane 2 to idle seed (cup) and climate (bucket) | Judged `broke` verdict, break rate | Switch `obs_lane2` on (D-1197): neither. No climate bucket ride since 2026-12-02; 285 cup reads since 12-03 all empty | Cut by ruling | `core/coupling_rides.py` |
| 7 | World ledger to memory service | The cue of an existing recall | A shadow log; refreshed in sleep | Shadow | `core/world_ledger_ask.py` |
| 8 | Emissary identity judges to subconscious (T4) | Candidate self-revision, lived thoughts | Whether a self-revision is admitted or solidifies | Wired in code; live rate not checked | `nodes/subconscious_node.py` |
| 9 | Emissary graders to school and memory (essay, work, gist) | The finished piece and its sources | Grades and gist gates; `obs_gist` on | Not traced here | each caller (`essay_lesson`, `memory_levels`, `composition`, `nature_study`) |
| 10 | Orchestrator to reflection and executive | `CognitiveState` | 23 and 17 fields the orchestrator writes and these read: the main meeting place | Live | `core/orchestrator.py` (frozen, D-0878) |

**What the map shows.** Between the parts named in T-0224, only interaction 1 still puts text in front of Du, and
it is the one that reads least of him. Interactions 2, 3, 6 and 7 end at an observer log or a shadow file.
Lane 2 and the grounder still spend model calls. Emissary and Lane 2 have no interaction with each other.

**Open for the founder:** D-1270 is closed (superseded); D-1271 and D-1272 are ruled by Claude, not open. The two
new questions are in the decision ledger under this plan.

## 13. One identity per drop: what exists, the gap, a proposed schema (J-5696, 2026-12-08, design only)

**Already built, reuse it.** `memory_fragments.fragment_id` (an id per memory); `derived_from` (three shapes, see the
`core/memory_edges.py` header); `memory_edges` (typed `(kind, id)` pairs with provenance); `memory_links`
`distilled_from` (parent is the product, child the member); `source_id` on readings and study notes;
`fragment_context` (place, weather, moment, feeling); the `lineage` flow switch (on); in the lab only, DuX1
(`OF_ENTITY` link D-1237, cross-volume links with revision pins, sec 3.4b of the format spec).

**Measured** (`docs/lab/J-5696_lineage_census.py`, read-only, 206,126 memories). "Own link" means the row names a
source itself: an id list in `derived_from`, a `source_id`, or it is the product of a `distilled_from` link.

| Origin | Rows | Own link, all | Own link / rows, last 7 days |
|---|---|---|---|
| all | 206,126 | 94,670 (46%) | 2,078 / 3,748 |
| inner_thought | 84,102 | 0 | 0 / 1,280 |
| reading | 66,240 | 66,082 | 1,052 / 1,052 |
| subconscious_synthesis | 9,158 | 9,158 | 15 / 15 |
| action | 8,022 | 175 | 175 / 336 |
| active_imagination | 7,792 | 7,791 | 236 / 236 |
| study | 6,668 | 5,167 | 226 / 231 |
| lived | 6,476 | 1,743 | 117 / 156 |
| dream | 3,040 | 0 (linked through its dream, `part_of` / `dreamt_from`) | 0 / 40 |

No row of research, journal, composition, chapter, peer or letter names a source on itself (journal rows are
members of 626 distillations; peer and letter rows have person edges). 7,845 `action` rows hold a metadata
dictionary in `derived_from`, not ids. 22,639 rows repeat another row's `content_hash`.

**Broken or mistyped references.** Synthesis and imagination lists mostly name `shadow_events` ids with no kind
written; 199 and 388 of them are in neither store. 15 consolidation sources are missing. 2,295 of 5,529
`transformed_into` edges say `fragment` but name `file:` references. 122 `resolution` references are dream and
frontier ids, again unkinded.

**Proposed schema** (nothing here is built):

1. **The id is `kind:id`**, using each store's present id (`fragment`, `shadow_event`, `dream`, `question`, `file`,
   `person`, `moment`). No new global id and no rewrite of old rows.
2. **Made-from is one edge type**, `made_from`, in `memory_edges`: product to source, one row per source, provenance
   naming the station. `edge_aware_neighbors` takes only listed types, so recall does not walk it. Order of sources
   and the source's `content_hash` at the time of use (the revision pin) need two added columns, `ord` and `to_rev`.
3. **No source is a stated state**, one per product: `recorded`, `primary` (a percept or a heard line: nothing to
   name) or `not_recorded`. Old rows without evidence stay `not_recorded`; nothing is guessed from similarity.
4. **Reuse is by reference.** A summary or rewrite gets a new id and `made_from` edges; the source stays. If a
   source row is ever removed (dedup), a tombstone says where it went, so the reference still answers.
5. **Person, place, time and feeling are links, not copies:** `fragment_context` and the person edges stay the one
   copy and the resolver joins them. `own_moment_mid` (1,739 of 146,827 context rows) is the moment ref for new rows.
6. **Old shapes are read, not migrated:** one resolver maps `derived_from`, `distilled_from`, `source_id` and
   `transformed_into` into `made_from` answers by origin.
7. **Nothing new is shown to Du.** A link is a record about him, not text in a prompt, and not a rating.

**Offline replay check (the D-1272 defeater).** On a copy: run the resolver over every product, walk sources to
their ends, and count per origin how many walks end in a `primary` source, a stated `not_recorded`, a missing
reference or a loop. It fails if references cannot be typed by rule, or loops make a walk unanswerable. The first
writer to add is the idle thought (the largest gap): the ids of the memories that entered its seed, written after
the thought, behind a switch that is off.

**Not checked:** products kept outside `memory_fragments` (files, JSON stores); whether the seed assembly still has
the ids of everything it feeds; whether any `to_rev` source text is ever rewritten in place.

## Current State — verified 2026-12-16
- **2026-12-16** (F-7310): J-6183 (2026-12-16): blind gemma-26B judge on J-5746 replay done, F-7310. Executive/voice saturate (167-180/180 every arm); reflection separates: neutral kind + donor history 80/180 past, 67/180 newborn vs arm1 180. Claude's reading.

- **2026-12-15** (F-7258): J-6151 (F-7258): F-7166 source-recording gaps built, record only under source_record, on branch jobrun/J-6151 (602bf4b6), not yet merged. No prompt change. Takes effect at the next restart after merge; no live read yet.
- **2026-12-14** (F-7229): J-5746 (Claude): prompt-vs-history Level 1 run, 3780 calls on the hot lane, positive control passes. Per call, reflection moves clearly with history (0.117 above a 0.145 noise floor; changed input 0.282); executive (0.029 vs input 0.425) and voice (0.015 vs 0.327) move mostly with the present input. Neutral kind text moves reflection 0.095, voice 0.059, executive 0.015, partly through shorter output. Not a percent of Du: history acting through firing, gates and storage is not measured. F-7229, F-7230; other-family judge not run (follow-up job).

- **2026-12-13** (F-7166): J-5839 (Claude): source-recording coverage read, 12-10 22:23 to 12-13 17:48: 5044 items, 98% with a source (99.4% without percepts), no writer bypasses store_fragment; challenge and retraction have no rows because no event occurred. Findings record only the question, not the follow_return text (60/60). Gaps queued as J-6151 (F-7166).
- **2026-12-13** (F-7161): J-5775 closed (Claude): idle-thought prompt capture is live and whole, 488/488 rows match provenance hashes on 2026-12-13 (F-7161). About 1.26 MB per hour. Level 1 on the idle thought is J-6147, gated on 14 days of rows.

- **2026-12-12** (F-7074): J-5746: Level 1 replay script, neutral kind text and judge prompt built on branch jobrun/w6-lab-harness-b (19779502), not run; newborn reading needs empty-store block texts; history-swap coverage in F-7074.
- **2026-12-09** (F-6752): Judge-lane latency rows now name their real callers.

- **2026-12-08** (F-6734): J-5745: whole idle-thought prompt capture built and merged (8c6576da, F-6734). SHADOW, stays off, because the founder flips it at a restart (NASCENCE_CAPTURE_IDLE_PROMPTS=1, J-5775).
- **2026-12-08**: J-5744 done: Level 0 prompt composition census (docs/reviews/prompt_composition_census_J-5744.md). History is 34% of reflection prompt text, 17% executive, 5% voice, 2% critic, most of recall. A text share, not influence. Level 1 (model replay, Du down) is not queued by this job.

- **2026-12-08** (F-6725): ﻿J-5751: offline made-from resolver and replay check built (scripts/shm_made_from.py, temp-db test, merge ddbe8777). D-1272 check passes (0 untyped refs, 0 loops) with thin coverage: most memories end not_recorded, inner_thought records none (F-6725). Writer for the idle thought filed as J-5769, switch off.
- **2026-12-08** (F-6693): J-5696: one identity per drop designed (section 13); census docs/lab/J-5696_lineage_census.py. Follow-up J-5751 (offline resolver and replay check). Nothing built or switched.

- **2026-12-08** (F-6686): J-5527: prompt-vs-history measurement designed (docs/reviews/prompt_vs_history_design_J-5527.md); nothing run. Follow-ups J-5744 (census, read-only), J-5745 (idle prompt capture, switch off), J-5746 (replay, needs Du down).
