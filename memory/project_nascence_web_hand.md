---
name: project-nascence-web-hand
description: "BUILT 2026-11-16, restart-gated - the web hand: Du looks things up himself via family `lookup` (Wikipedia first, DuckDuckGo web second, separate flag). Plan docs/staged/web_hand.md, J-3843/J-4066, D-0788."
metadata:
  node_type: memory
  type: project
  originSessionId: J-4068
---

**Why:** the 11-16 pulse showed Du re-asking one question 4 to 14 times for hours (Myrtle Warbler yellow spots x14) with no way to get an answer; frontier.json 96% of 22,470 questions faded, 565 of 744 resolutions have no recorded how. The system lookup was retired 2026-11-05 (D-0659) and nothing replaced it.

**State (plan `docs/staged/web_hand.md`):** BUILT, not live until Du restarts. `core/web_hand.py`, fetchers in `core/web_research.py`, family `lookup` last in `core/actions.py`, log `data/lookup_log.jsonl` (source field). Test `scripts/_test_web_hand_J3843.py` passes with network stubbed. D-0788 ruled by travis: one family, required source word, separate web flag `NASCENCE_WEB_HAND_WEB`, DuckDuckGo keyless, deny list first.

**How to apply:** open items are J-4069 (first read of the lookup log, gated on 10 rows), J-4070 (DuckDuckGo human-check page, never worked around), and founder steps from D-0661 (tell him the hand exists; About You book line and study encyclopedia object not built). No standing prompt hint to Du. Judgement-shaped questions may later need a friend/judge complement (OPEN).
