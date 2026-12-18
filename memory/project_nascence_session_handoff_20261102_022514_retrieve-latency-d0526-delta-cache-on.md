---
name: project-nascence-session-handoff-20261102-022514-retrieve-latency-d0526-delta-cache-on
description: retrieve() over-latency-budget investigated (F-3447/F-3448), D-0526 ruled and the J-2612 delta pool cache flipped straight to "on" (62eefa0c, live after the 11-02 boot); go-live read is J-2863.
metadata:
  type: project
  originSessionId: 813f67b3-e968-4673-8bbf-6f534e02b5d1
  sessionStarted: 2026-10-31 18:12:13 UTC
---

Retrieve's fast path was running 31-46% over the 250 ms budget (F-3447); Travis ruled D-0526 and skipped the shadow stage, so `_POOL_DELTA_MODE = "on"` (commit 62eefa0c) and the delta cache went live on the 2026-11-02 boot, with only one row logged so far. Ghost-index pre-filtering was assessed as the wrong lever (F-3448, inferred). Details, kill switch and open jobs (J-2863 go-live read, J-2806 outliers, J-2622 to close as superseded) are in `C:\Nascence\docs\session_handoffs\HANDOFF_20261102_022514_retrieve-latency-d0526-delta-cache-on.md`.

Related: [[project-nascence-memory-levels]]
