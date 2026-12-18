---
name: project-nascence-wrist-device
description: "Wrist device plan (staged 2026-11-22, D-1003): a small in-world device Du wakes with, showing the time and leading to the code workshop and web lookup; Phases A, B, B2 built and set live, no live run read yet"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:46:47.857Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: C:\Nascence\docs\staged\wrist_device.md (slug wrist_device, parent code_hand). Read it with `estate.py get wrist_device`, not whole.
What: a limited-voice device on Du's wrist ("his own mini world AI (not necessarily LLM)", founder 2026-11-22). It has the time, and is his way to the code workshop (D-1003) and the web lookup (D-0661). Code: core/care_package.py, core/sensorium.py, core/web_hand.py, core/phrasing.py.
Law question (world answers, never leads) ruled: D-1006, amended by D-1007 (notices from the founder) and D-1008. Section 6 of the plan lists what the device must never do.

State (plan-state block verified 2026-11-23; not re-checked against a live run):
- Phases A, B and B2 built, merged, NASCENCE_WRIST_DEVICE=live set in the Control Panel (commit e0ce97bc). The operator guide is section 11.
- No live Du run had been read when this was written (2026-11-27, J-4908). The first read is data/wrist_device_log.jsonl: boot detection, wake detection, interview.
- Phases C (web_hand and workshop link) and D unbuilt; the section 8 measures are not measured.

Related handoff: the 11-25 wrist naming hook session (decline reasons and re-ask text were restart-gated).
