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

## Second pass, 2026-12-25 (Claude, J-6318)

Built and tested (15 tests, `python scripts/_test_J-6318_paired_replay.py`, temp paths, fake nodes):

- `scripts/paired_replay.py`: the general paired replay any later test can use. Arms `in`, `in2` (unchanged, twice, for
  the noise floor), `out`, `swap` (another item of the same stratum), `neutral`, plus arms a test names itself. One row
  per item and arm, written one at a time, so a stopped run keeps its rows and a second call goes on from there. Time
  limit, folder restore before every case (`DirRestore`), and the two files `scripts/test_precheck.py` wants for check 4.
- `scripts/lab_J-6318_arms.py`: the test 2 arm hooks. `install(orch, ctx)` wraps Recall, Episodic buffer, Reflection,
  Executive and Voice and sets the history channels per arm; channel list and what is held the same: D-1664.
- `scripts/lab_J-6318_key.py --top-up`: 120 items, 24 per class, sha256 74437edc...7f90 (`--now 1798167280.2495315`).
  Still a draft: no second reader yet (J-6583).
- `scripts/lab_J-6318_stage0.py`: stage 0, run 12-25. Result: `docs/reviews/J-6318_stage0_retrieval_2026-12-25.md`.

Not done: the arm hooks have not been driven through the real Orchestrator, and there is no test 2 runner (J-6584).
Section 1's "not checked" list (Perception, Emotion, Salience, the Voice node's own recent replies) still stands.
Found while building: a trail call made on the event loop with no matrix built waits 10 s and then answers empty, so a
harness must call recall off the loop (as Du does) and must mark the trail matrix stale, not empty, between cases.

## Second reader and freeze, 2026-12-27 (Claude, J-6583)

All 120 drafted items were read: 79 ok, 41 replaced from the same class (read/1-7d had no spare, so three came from
over30d). Frozen key: `data/lab/J-6318/key_frozen.jsonl`, sha256
`61a6752385a63f72539123fcb62d24208b1d6ef968c344b442233bfd03528f41`. Verdicts, picks and the refusing loader:
`scripts/lab_J-6583_freeze.py` (`load_key()`); a runner reads that file, not `key.jsonl`. The replacements were read
as candidates by the same reader who picked them.

For the grader (J-6584), limits the freeze does not remove:
- In "did", the tool word ("observe", "move") and often the place can be guessed from the cue. Score the object word
  apart, or a no-memory arm will score on the other two.
- Many scored words are the rarest words of the record, not its point. Count per arm, do not read one item's miss.
- Some gold records are templated world or notice text, so the model can know the usual wording without that memory.
