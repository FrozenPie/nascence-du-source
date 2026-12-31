---
name: feedback-session-length-200k
description: Travis wants the long-session wrap suggestion only from 200k of live context, not earlier
metadata:
  type: feedback
---

Travis, 2026-12-19: the long-session rule should trigger at 200k and not before. The hook `C:\Users\USER\.claude\hooks\length_nudge.py` now fires its first note at an absolute 200k (firm warning at 300k).

**Why:** the earlier note fired at about 130k, in the middle of useful work.

**How to apply:** do not suggest `/session-wrap` on my own below 200k of context; above it, one short line at a natural break.
