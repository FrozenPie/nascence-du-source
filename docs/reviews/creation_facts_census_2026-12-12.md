# Creation-time facts census, 2026-12-12 (J-5957 Part A, plan knowledge, D-1479)

Read-only. Source: code reading (Grep and Read, no model calls, no live-store writes) plus
`docs/reviews/knowledge_census_2026-12-11.md` (J-5954, F-6937). Line numbers are of HEAD e78e10fb.

## 1. What is already carried (search before proposing)

| Fact | Where it is kept today | Covers |
|---|---|---|
| time | `memory_fragments.timestamp` | every fragment |
| moment ts | `fragment_context.moment_ts` / `world_context.moment_ts`, `core/memory/store.py:282-330` (J-3246, D-0634) | fragments written with a context stamp while a moment was bound; old rows NULL |
| moment id (mid) | `data/moments.jsonl` row (`core/moment.py:195`, J-5345, D-1138); joined to a fragment by `moment_ts` only | not on the fragment |
| census ts | `fragment_context.census_ts` (`store.py:293`, J-5556) | geometry census rows |
| input type | `memory_fragments.input_type` (store.py:1211 signature) | only the per-cycle persist writes it |
| source class | `source_state.source_kind` (`core/source_record.py:51`, `on_write` :308); switch `source_record` ON since 12-10 | 792 fragments of 207,637 |
| made from | `memory_edges` `made_from` and `memory_links` `distilled_from`, `dreamt_from` | wisdoms, gists, dreams, some thoughts |
| writing model | table `written_by` (`source_record.py:46`, D-1467): model, server, site, fn, share | built, not yet created in the live DB |
| origin, kind, grounding, abstraction_level, source_type/id/offset/pass | columns of `memory_fragments` | all (source_type blank on 135,890) |
| cycle id | NOT on any fragment. Stands (`core/commitment_ledger.py:1427`), light events, shadow rows carry it | joins today are by time |

## 2. Writers, what is known at that moment and not stored

All fragment writers pass through `store_fragment` (`core/memory/store.py:1211`), which already calls `_srec.on_write`
at the INSERT (:1300s). At that choke point the process knows: the live cycle id (`core/schema.py:1024`
`CognitiveState.new_cycle`, set by `core/orchestrator.py:537`, held only on the state object, no process-level cell),
the bound moment (`core.moment.current()`, ts + mid), the calling code (the Python stack), the thread.

| Kind | Writer (file:line) | Known at creation, not stored | What storing takes |
|---|---|---|---|
| Idle thought | `nodes/inner_monologue_node.py:2457, 2526, 2619, 2649, 2720, 3117, 6298`; `nodes/idle_thought/after_thought_bind.py:270` | cycle id, mid, calling site; prompt key and model (model: `written_by`, prompt key: the registry id, known to the node, not to the store) | choke point stamp (below); prompt key needs an argument from the node, a later step |
| Reply / founder words | `inner_monologue_node.py:3121, 3125`; `core/memory/store.py:4613` `store_founder_utterance`; `core/cycle_fragment.py:209` / `store.py:2584` `store_from_cycle` | cycle id (the exact exchange), said_to_me vs his reply | choke point stamp |
| Percept | `core/thermal.py:530`, `smell.py:323`, `light.py:326`, `soundscape.py:2603`, `listening.py:222` | cycle id (ambient), sense | choke point stamp; basis `ambient` |
| Reading, study note | `core/reading.py:544`; `core/study_note.py:687` (`store_note` :602); `core/study.py:57`; `core/nature_study.py:155`; `core/grounded_learning.py:384` | book/sitting already stored; cycle id, calling site | choke point stamp |
| Dream | `nodes/dream_node.py:821`; `core/dream_probe.py`; `core/night_dormant.py:166` | scene ids (`dreamt_from` already), cycle id absent by nature (the dream node runs without a cycle; light events use the literal "dream") | choke point stamp records basis `none` rather than guessing |
| Wisdom / gist / understanding | `nodes/consolidation_node.py:453`; `core/memory_levels.py:323`; `core/refinery.py` (~565); `core/guidance_learning.py:1141` | sources (`distilled_from` stored); cycle id of the run; calling site | choke point stamp |
| Deed | `nodes/idle_thought/after_thought_bind.py:275`, `after_thought_marked_work.py:24`, `core/cat.py:3411`, `core/composition.py:413` | cycle id, outcome (outcome is not known at write time) | choke point stamp; outcome stays a later event |
| Letter | `core/letters.py:96`; `core/peers.py:915, 1035`; `core/peer_model.py:331`; `inner_monologue_node.py:5195, 5298, 5377` | sent vs received (known by the writer from the keywords/text, not stored) | cycle stamp now; sent/received flag needs a writer argument |
| Stand | `core/commitment_ledger.py:1427` (event `formed`) | has `cycle_id` already; no moment id, no tie to the thought (memory id) that formed it | side-table note by the writer (one line) |
| Hypothesis | `core/world_substrate.py:563` `record_du_inference` (called from `inner_monologue_node.py:7113`) | cycle id, mid, the memory id of the thought that proposed it | side-table note by the writer (one line) |
| Guidance belief | `core/guidance_learning.py:744` `_new_belief` | cycle id of the exchange, the fragment id of what Travis said | side-table note by the writer |
| Journal, essay, chapters, affections, self mirror, skill musings, teacher, closure, composition, web research | `journal.py:505,571`, `journal_rollup.py:275,475`, `essay_chapters.py:287,302`, `essay_lesson.py:1595`, `chapters.py:585`, `affections.py:92`, `self_mirror.py:155`, `skill_musings.py:37`, `teacher.py:118`, `closure.py:383`, `web_research.py:92,306` | same set | choke point stamp |

Summary: 55 call sites in 46 files all reach one INSERT. One stamp at that INSERT covers fragments of every kind
(memory, dream, wisdom, study note, deed, letter). Three non-fragment kinds (stand, hypothesis, guidance belief) need a
one-line call from their own writer; they already live in their own stores.

## 3. What the stamp can and cannot say (honesty about the cycle id)

The cycle id has no process-level home today. A background writer (dream node, consolidation, a reader thread) can run
while a cycle is in flight. So the stamp keeps the basis with it:
- `thread`: the writing thread is the thread that started the current cycle. The cycle id is certain.
- `ambient`: another thread wrote while a cycle was open. The id is the most recent cycle, a hint only, never a join key.
- `none`: no cycle has started in this process.

## 4. Build (Part B)

Side table `creation_facts` (kind, id, cycle_id, cycle_basis, moment_mid, moment_ts, site, thread, ts), new module
`core/creation_facts.py`, switch `creation_facts` (default OFF, `core/flow_switch.py`). Additive: no column on
`memory_fragments` (a 1.3 GB table), no change to recall. One line in `store_fragment` next to `_srec.on_write`, one line
in `core/orchestrator.py` after `new_cycle` to note the cycle. Left for a follow-up: the prompt key per thought
(needs the node to pass it), sent/received on letters, and the one-line writer calls for stand, hypothesis and guidance
belief.
