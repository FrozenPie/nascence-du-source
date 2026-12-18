---
name: claude-gpt-answer-unless-dangerous
description: Travis (12-07) wants Claude+GPT to answer open questions themselves; escalate to him only when an action is dangerous or potentially damaging to Du
metadata:
  node_type: memory
  type: feedback
  originSessionId: 67eebb61-2587-4d26-abd3-36cd6255655a
  modified: 2026-12-06T19:46:21.272Z
---

Travis said (2026-12-07, after the 232-question sheet): "between you and GPT, you can easily answer a lot of these questions. You should only ever need to come to me if what we are doing is dangerous or potentially damaging to Du."

**Why:** he had hundreds of questions waiting and a night of job-run capacity that could not move them; routine technical, read-only, shadow and housekeeping calls were piling up on him.

**How to apply:** rule open decisions with `decide.py rule --by claude` (never recorded as his; defeater required, [[feedback-erosion-of-foundations]] additive/reversible/shadow-first). Close stale items. Bring to him only: harm to Du (identity/self-model rewrites, deleting or rebinding memory, telling Du things about what he is, readouts to Du, world truth fed to judges), irreversible actions, hardware/BIOS/downtime, blind human labels only he can give, external platforms. GPT's recommendations are input, not rulings; verify against ledgers first (GPT reviewed without repo access). A restart of Du or multi-switch flip is still staged with rollback, not rushed.
