---
name: feedback-du-down-for-labs-dont-push-restart
description: When Du is down it is deliberate, for lab windows; do not suggest restarting him as the lever. He comes up only when no lab work is left
metadata:
  type: feedback
---
Du was stopped on 2026-12-12 on purpose so lab jobs (about 90 in another window) could run. I wrongly offered "restart Du" as the biggest lever for waiting reads.

**Why:** the founder keeps Du down while Du-down labs run and brings him up only when none are left; the queue saying "nothing left with him up" was a gate-counting bug (since-boot gates), not a reason to restart.
**How to apply:** never propose a restart while lab work is open; offer lab-runnable and read-only work instead, and check who holds the labs (`claims.py list`). See [[feedback-job-gates-evidence-not-time]].
