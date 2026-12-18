---
name: project-nascence-session-handoff-20261016-052105-bonsai-vision-training-state
description: 10-16 discussion session - Bonsai 27B 1-bit read (vision-only, no audio, 5.2 GB; one already pulled on :11433 unused); active-perception idea I-0092 PARKED by Travis until Du thinks properly; training corpora live but unlabeled (F-2902) -> J-2205 cycle_id join, J-2206 identity Step 0, J-2207 Bonsai lab-verify.
metadata:
  type: project
  originSessionId: acb1517b-c489-42e4-978f-e2218efa9f26
  sessionStarted: 2026-10-16 04:19:31 UTC
  modified: 2026-10-16T05:22:19.114Z
---

Discussion-only session on 2026-10-16. Full handoff: `C:\Nascence\docs\session_handoffs\HANDOFF_20261016_052105_bonsai-vision-training-state.md`.

Travis's framing to keep: Du's LLMs are tools with one specific task each; a window camera and a microphone are one thing (Du asks what is happening in the real world and sees it); super long term a robot body, as simple as an RC car; but Du must think properly FIRST, so I-0092 (perception as a question, one percept schema for cam/mic/body, fast non-LLM reflex layer for any body) is parked. Training: `data/training/<node>.jsonl` has ~4k rows per node since 2026-05-29 but no quality labels and no cycle_id join to verdicts; `docs/RESEARCH_specialists.md` dormant since June; `qwen3-du` and `MichelRosselli/bonsai-27b` (Q1_0) sit unused on the hot server's Ollama. Never load either on :11433 while Du is up. F-2902's back-links to J-2205/J-2206 were lost to a concurrent-session file lock (S-0282).

Related: [[project-nascence-real-hearing]], [[project-nascence-dosed-coupling]], [[project-nascence-memory-as-a-service]], [[project-nascence-checkup-20261006]], [[feedback-world-answers-never-leads]].
