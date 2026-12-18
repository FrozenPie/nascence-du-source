# J-6318: test 2 harness, first pass (2026-12-19, Claude)

Built tonight: the key drafter, the world-copy list, this inventory. Not built: the four arms, the grader, stage 0. No model or embedder was run.

## 1. Channels by which history reaches the answering prompt (code read, not traced at run time)

| Channel | Set at | Read by |
|---|---|---|
| Memory fragments: store.retrieve, deep-recall balance, associative trail, introspective rebind, deep recall | orchestrator memory stage | Recall, Reflection, Executive ("Memory context") |
| Recall node reconstruction, tensions, self-model | recall_node | Executive |
| This session's turns (conversation_history) | orchestrator | Executive, Recall, Reflection, Episodic buffer, Voice |
| Previous session's turns (prior_session_exchanges) | load at start | Executive "WHERE WE LEFT OFF" |
| Travis's earlier words (founder_recall) | orchestrator founder-memory route | Executive |
| Self facts (self_facts) | orchestrator | Executive |
| Unsent letters | orchestrator | Executive |
| Library note / deep-memory line (library_note) | orchestrator | Executive |
| Left-lane take (left_take) | orchestrator | Executive |
| Recurring subconscious patterns | orchestrator | Executive |
| Doubt seed | orchestrator | Executive |
| Conversation records scene | core/conversation_records | Executive, Voice |
| Active goal note, active procedure, mood preamble, climate hint | various | Executive (history-derived; decide whether R empties them) |

INFERRED: R, S and P need one hook that rewrites these state fields just before Reflection and again before Executive, plus one for conversation_records. Not checked: the Voice node's own recent replies, prompts inside Perception, Emotion or Salience that read the store, and the identity text (held the same in all arms by the spec).

## 2. Existing harness

scripts/lab_J-2676_capture.py already drives the whole pipeline one question at a time (Orchestrator.run_cycle with input_type="human", throwaway profile, lab_env.isolate, rebase_human_cycle_paths, every model post recorded). It uses isolate(db="empty"); test 2 needs the copied database instead. So no single-call substitute is needed. SEEN in the code, not run tonight.

## 3. Key draft

scripts/lab_J-6318_key.py, output data/lab/J-6318/key_draft.jsonl (ignored by git: it holds Travis's words).
96 items, not 120, sha256 ce78700fbe869a82edd56270da6702b887b41e5f6fe4dee1659a0838d906a485 (--now 1797597655.15, seed 6318).
Short cells: told 1-7 days 4 of 8; read 1-7 days 1 and 8-30 days 3; world answers over 30 days 0 (the log holds none that old with this shape).
NOT FROZEN. The spec wants a second reader first: questions are template-built from masked or first-words cues, and some may be unanswerable or ambiguous. "read" questions carry the date, because many sittings share a subject.

## 4. World copy

scripts/lab_J-6318_world.py (dry run by default): 8,675 files, 1.66 GB, plus the 1.68 GB database by sqlite backup. The list is by folder and size rule; whether the answering path needs anything else is not known until a dry run of the pipeline. Restoring state per item and arm is not built.

## Left

Second reader on the key and top-up of the short cells; arm hooks (A, S, R, P, O); state restore per item; grader; stage 0 (needs the lab lease for the CPU embedder; it was held by window NIGHT-LB).
