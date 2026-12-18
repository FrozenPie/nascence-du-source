---
name: project-nascence-closure-producer
description: "closure_producer plan (docs/staged/closure_producer.md): closure was graded, never produced; LIVE since the Du restart (2026-11-16 build, D-0789..D-0793), no lookups yet"
metadata:
  node_type: memory
  type: project
---

Plan `docs/staged/closure_producer.md` (T-0138, F-4811, I-0156). Post-mortem finding: every prior closure attempt (pursuit close judge, dream judge, closure law, commitment second look) graded closure after the fact; none gave Du a step that obtains an answer, and the one live producer (Follow Line) looks only inward.

Built 2026-11-16, Phases 0-5: a web lookup attaches to the matching open question, a decoupled judge gates an unsupported "settled yes" (enforce, D-0793), the lexical resolver runs in shadow, about 569 old closes relabelled. Not live until Du restarts; read `data/logs/closure_gate.jsonl` and `lookup_attach.jsonl` once real lookups exist.

Related: [handoff](project_nascence_session_handoff_20261116_010121_closure-producer-built-phases-0-5.md), [closure law](project_nascence_closure_law.md). Roadmap entry: docs/ROADMAP.md (closure_producer bullet, staged section).
