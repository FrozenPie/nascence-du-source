# Provenance on everything (who and what wrote it)

Status: phases 1 and 2 BUILT 2026-12-11 (J-5944), not yet run live (Du down). Ruling D-1467 (Travis, 2026-12-11).

```plan-state
stage: built
phase: phases 1 and 2 built 2026-12-11, not yet run live; phase 3 not built
verified: 2026-12-29
evidence_read: 2026-12-26
next: J-6640 renames the 1,601 blob-path model names (lab); J-6641 checks whether assessment_events can fire and which writers written_by misses; phases 3 read paths, 4, 5 not built (F-7904)
```


Founder: "All data should have everything that is/can be useful to it. Teachers and penpals should also be labeled with
this and Du should know so he can weight confidence for what they tell him also. This is why we must keep in mind dux1."
The knowledge inside his models is part of him; it is labelled, not removed. Nothing is a fact for him.

## 1. What already existed (extended, not replaced)
- `core/source_record.py` (switch `source_record`, ON): `source_state` rows and `made_from` edges: writing code, source
  kind, ordered source ids with their content hash, confidence in the RECORD, partial flag. Nothing reads it.
- `core/provenance.py`: the one wording table for labels (`label_seed`, `label_recall`, `label_sleep`, ON).
- `memory_fragments.origin` / `source_type` / `source_id` / `derived_from`.
- `data/llm_latency.jsonl`: model per call, with no link to what was written.
- DuX1 (not live): records carry `by` (role), `via`, `tier`, status, claim confidence; model name only on embeddings.

## 2. What is recorded per item
| Field | Where | State |
|---|---|---|
| model that ACTUALLY answered (after failover and the dreamer / judge1 switches), server | `written_by` table in the memory db | built |
| calling site and function (prompt id: join `site`/`fn` to `docs/prompt_registry.jsonl`) | `written_by.site`, `.fn` | built |
| share of the item that is word for word in the reply; other models that contributed | `written_by.share`, `.others` | built |
| when | `written_by.ts`, `source_state.ts` | built |
| what it was given (source ids) | `source_state.sources`, `made_from` edges | existed |
| author of outside text (person, teacher, friend, book, page) | `source_state.sources` | existed, uneven |
| prior confidence in the content | not recorded (see section 5) | phase 3 |

No row = unknown. Old rows are not rewritten or back-filled.

**How attribution works.** The senders (`core/model_client.py` all three paths, `core/dreamer_engine.chat_reply` for
raw posts, `core/scholar.py`) hold the last 300 replies in memory with their prompts. At the write boundary
(`source_record.record`, called for every `store_fragment`) the item's words are looked for in those replies; words
that were also in that call's prompt do not count. So a new writer gets it by default, and a repeated input is not
claimed as the model's. Percepts, books and lookups are never attributed. Failure to record never blocks a write.

Covered: memory fragments (gists, reflections, letters, teacher marks included), standing insights, follow-line
returns, findings, dreams (`dream_log.jsonl` `written_by` + a row), friend and own letters (`thread.jsonl`), teacher
pieces (`teacher_state.json`), training rows (`data/training/*.jsonl`).

Not covered: replies from `lane2*`, `deliberative_judge`, `second_look`, `take_reads_state` (they post their own
way); text rebuilt or reworded by code (share low or no row); items written after a restart or more than 300 replies
after the call; stores that are not memory rows and not listed above (self stands, concerns, affections, tensions,
conversation records, journals' own files).

Cost, measured on a backup-API copy of the live db (207,637 fragments): table created on first write (no boot
migration, no ALTER); about 2 ms more per write that has a writer; about 100-200 bytes a row; `quick_check` ok.
A write with no match scans the held replies once (about 10 ms with 300 held).

## 3. Phase 2: what Du now reads (built)
Label words live in `core/provenance.py`. A model name is a name, not a score.

| Route | Before | After |
|---|---|---|
| Teacher's word and term report (stream and memory) | `(my teacher told me; may be wrong; <how sure>) ...` | `(my teacher told me, through the model falcon3:7b; may be wrong; <how sure>) ...` |
| Letter taken from the garden box (`sensorium._peer_letter_text`) | `(John Keats told me; may be wrong) ...` | `(John Keats told me, through the model X; may be wrong) ...` |
| Letter stored as memory (`peers.remember_inbound`) | `(a letter from John Keats) (John Keats told me; may be wrong) ...` | `(a letter from John Keats) (John Keats told me, through the model X; may be wrong) ...` |
| Thread in view while writing (`attempt_letter_context`) | `John Keats wrote to me:` then `(John Keats told me; may be wrong) ...` | same, with `through the model X` |
| Reply prompt P-0026 | `John Keats's letter to you:` | `John Keats's letter to you (written through the model X; John Keats may be wrong):` |
| Write-first prompt P-0027 (`_thread_context`) | `John Keats: ...` | `John Keats (written through the model X; John Keats may be wrong): ...` |
| Reflection on a friend P-0086 | `John Keats's letter:` | `John Keats's letter (written through the model X; John Keats may be wrong):` |

Letters and marks written before this say `through a model that was not recorded`. Memories already stored keep their
old wording. A person's answer to a teacher challenge is unchanged (`(Travis told me; may be wrong; ...)`). The
friend's own composing prompt is unchanged. The two letter-writing prompts address him as "you" as before.

## 4. DuX1
Mapping: `source_state` item `kind:id` = DuX1 record id; `made_from` edges = relations; teacher / friend / person
sources = the claim's author. What DuX1 gains: every claim and link can be traced to the model that voiced it, so
"his falcon-voiced teacher said", "his own hot model wrote" and "he read" are different grounds; agreement between two
records from the same model is not independent support.

To extend in DuX1: an envelope field `writer {model, server, site, share}` (absent = unknown) beside `by` and `via`;
`by` stays the role. An author entity for teacher and each friend, with the model as a property of each utterance (a
friend's model changes with the switches), not of the friend. Owner of the carry-over: the DuX1 converter
(`scripts/dux1/carriers.py`) reads `written_by` when it next converts memory.

## 5. How confidence rises or falls (phase 3, design ruled D-1493, not built)
Confidence in content is separate from confidence in the record. No fixed prior per model is proposed. It should move
only by what happens to him: a claim meeting a consequence or a percept, a retraction, a challenge answered, an
independent source (another model family or the world) saying the same or the opposite. Per-source standing can then
be derived from those events and offered to him in words, never as a number.

Ruled 2026-12-12 (D-1493, Claude under Travis delegation, not a Travis ruling; defeater: revisit if the event history
outgrows what a read path can fold without a per-record Python loop, or if Travis prefers a single score):

- **Records are immutable.** A stored item is never rewritten when his view of it changes.
- **A change in assessment is a new event** appended beside the record: kind (consequence, percept, retraction,
  challenge answered, independent source agreeing, independent source disagreeing), the item it concerns, what
  originating source it came from, when, and a short reason in words.
- **Same-source repetition is not corroboration.** Repeated information from one originating source (the same model,
  or text copied from one origin) counts once. Only a different model family or the world counts as independent.
- **Confidence can rise, fall or stay unresolved.** Unresolved is a real state (conflicting independent events with
  nothing to settle them), not a default to a middle value. It is never 1.0 and never 0.
- **What he reads is a fold of the events,** given in words ("two independent models agree, one was later retracted"),
  never a number, and never labelled as ground truth (see "nothing is a fact for Du").
- **Per-source standing is derived,** from how that source's items fared across events, and offered in words. It is
  not stored as a prior.

Open for the build, not for the founder: the event store layout (a sidecar jsonl keyed by item id is the smallest fit),
and a fold that is a single pass per read. Nothing here is built; phase 3 stays unbuilt until a build job is raised.

## 6. What cannot be known
Which words in a reply came from a model's training and which from what it was given. The record says which model
voiced them and what it was handed, no more. A verbatim match shows where the words came from, not that they are the
model's own idea. A reworded copy has no writer.

## Phases
1. Record the writing model. Built.
2. Label teacher and friend routes. Built.
3. Prior and moving confidence; read paths. Not built.
4. DuX1 carry-over (section 4). Not built.
5. Cover the remaining senders and stores (section 2). Not built.

## Current State — verified 2026-12-29
- **2026-12-29** (F-8047): J-6758: each essay chapter's writer is taken when the chapter is written, kept in the chapter state and put on its row at store() (branch jobrun/J-6758, merge pending; test with fake model OK, not run live). The contents-list row is assembled by code and stays unnamed. Old rows not backfilled. Switches essay_chapters and source_record are already on in data/flow_switches.json.

- **2026-12-28** (F-8046): J-6641: assessment_events can fire but had nothing to record since 12-13 (0 retractions, 0 teacher challenges; F-8046). written_by gaps in action and lived rows are code or human words; the real gap is essay chapters (F-8047, successor job queued for it).
- **2026-12-13** (F-7117): J-6117: assessment_events switched on (record only); undo: python scripts/flow_switch.py off assessment_events.

- **2026-12-12** (F-7091): J-6084: phase 3 built record-only on branch jobrun/w7-memory-builds (switch assessment_events off, flip J-6117); emitters are fragment retraction and answered teacher challenge.
