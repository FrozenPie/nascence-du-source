---
name: project-nascence-code-hand
description: "Code hand plan (staged 2026-11-22): Du writes real code files into a confined workshop folder; Phase 1 built and set live in the Control Panel, no live run read yet, Phase 2 execution unbuilt"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:46:42.963Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: C:\Nascence\docs\staged\code_hand.md (slug code_hand; idea I-0201, thought T-0181). Read it with `estate.py get code_hand`, not whole.
What: a hand (sibling of web_hand and drawing_hand) that lets Du write code files into data/Workshop, where an interpreter, not his own account, judges the result. Code: core/code_hand.py, core/actions.py.

State (plan-state block verified 2026-11-23; not re-checked against a live run):
- Phase 1 built and merged; NASCENCE_CODE_HAND=live set in the Control Panel (commit e0ce97bc). No live Du run had been read when this was written (2026-11-27, J-4907).
- F-5706 (verified, 2026-11-26): the path gate refuses a directory junction escape; file symlink escape was not exercised (needs privilege).
- Phase 2 (execution) unbuilt: needs the J-4926 symlink test and the ruled subprocess isolation. The code seat and CPU budget wait on the MoE seat benchmark (J-4919).

Companion: wrist_device is how Du finds the workshop (D-1003). Open job J-4927.
The plan doc has no dated Current State section; its state lives in the plan-state block.
