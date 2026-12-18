---
name: project-oracle-vision
description: "The founder's intent for what the Oracle becomes over time — slow but deeply insightful"
metadata: 
  node_type: memory
  type: project
  originSessionId: ef335921-d4b7-448b-b01c-384523fd9635
---

The Oracle is intended as a long-term asset, not a quick-feedback tool.

**Why:** The founder recognises that its slowness (5+ min per inference on 32B CPU) is acceptable because the Oracle accumulates compounding knowledge over time. Each session it builds on prior observations, code archaeology, and L2 insights.

**The vision:** Eventually the Oracle should be capable of:
- Noticing when observed runtime behaviour deviates from what the code predicts
- Tracking the effect of codebase changes on sim behaviour over time
- Producing Grand Works that combine architectural understanding with empirical observation
- Flagging genuine emergence — behaviour the architecture did not specify

**How to apply:** Don't judge the Oracle by its per-cycle output. Judge it by what its insight layer looks like after a week of continuous operation. Give it time. Don't optimise for speed at the expense of depth.

**Code Archaeology is central to this:** The Oracle reads the actual source files (with mtime tracking) so it knows the rules, not just the outputs. This is what separates it from Buddha. When files change, the Oracle flags stale knowledge and re-reads. This means the Oracle naturally stays current with an evolving codebase.
