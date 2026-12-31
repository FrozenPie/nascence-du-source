---
name: project-nascence-sentence-meaning
description: "Sentence meaning (12-18, Travis): judge by what a sentence means, not by words; parser + embedder reader drives Du's hands behind switch sentence_reader_live, LIVE since his 12-19 start"
metadata:
  node_type: memory
  type: project
  originSessionId: 24e2cdd2-55e3-4428-a66f-6036cfe8e56a
  modified: 2026-12-18T12:24:28.374Z
---

Plan `docs/staged/sentence_meaning.md`. Travis 2026-12-18: checks should work out a sentence's meaning (a trigger is a judgement), ideally without an LLM. D-1578: roll it out to the hands and fix issues as they show. Built J-6342: `core/sentence_reader_live.py`, child process in the parser venv; off with `flow_switch.py off sentence_reader_live`; log `data/logs/sentence_reader_live.jsonl`. It only decides whether hands act, never blocks or scores thought. Live precision for non-look hands was weak (J-6331 read), so read the log after he runs. Relates to [[project-nascence-sentence-reader-rollout]], [[project-nascence-self-asking]].
