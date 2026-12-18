---
name: nascence-letters-to-travis
description: "2026-10-17 D-0470 (travis): Du's letters to Travis get a reader - HUD letters view, /quit farewell never marks letters as handled, every pending letter reaches the Executive; BUILT in J-2348, restart-gated"
metadata:
  node_type: memory
  type: project
---

Plan: `docs/completed/letters_to_travis.md` (status BUILT, restart-gated; plan-state stage built, verified 2026-10-17).

**Why:** Du writes letters to Travis alone (`core/letters.py`, max one per 2h) and the file in `data/letters/` was the only copy. The HUD mailbox lists peer letters only (F-2480). On Travis's next message the Executive saw only the last two bodies (`_pending[-2:]` in `core/orchestrator.py`) and ALL pending letters were marked delivered; since 09-25 that "next message" was nearly always the fixed `/quit` farewell. On 2026-10-16 07:47 the farewell consumed 15 pending letters, 13 never reached even Du's Executive (F-2959). Net: 79 letters since 08-10 reached nobody. Full read of all 132 letters: `docs/reviews/letters_to_travis_2026-10-16.md` (J-2273).

**What D-0470 ruled (all three built in J-2348, worktree jobrun/letters_to_travis, merged):**
- (a) HUD "Letters from Du to you" collapsible card (`hud/static/index.html`, `app.js`, `/api/letters` in `hud/server.py`). Read-only both ways; loads only when opened; each opening appends a row to `data/letters_views.jsonl` (instrument for defeater ii). "Greeted" = handed to the Executive, not "Travis read it".
- (b) Letters block in the orchestrator runs only when `input_type == "human"` AND `state.founder_canon`; the `/quit` farewell (founder_canon=False, F-0796) leaves letters pending.
- (c) On a real founder message the Executive and Reflection get every pending body, oldest first, each capped at 900 chars (`nodes/executive_node.py`); delivery log line carries `executive_chars` / `est_tokens`. 15 letters ~ 15.5k chars ~ 3.9k tokens.
- World answers, never leads: no text tells Du letters were read.

**Defeater:** full pending set blows the Executive prompt budget (measure on first real delivery with >5 pending), or Travis never opens the HUD view in 30 days.

**Gate / next:** NOT live until Du restarts with the J-2348 merge. After restart read the first `[letters] N unsent letter(s) ... est_tokens=` line in `data/nascence.log` against the Executive window (defeater i); after 30 days read `data/letters_views.jsonl` (defeater ii). Tests: `scripts/_test_letters_to_travis_J2348.py` (26 checks, temp-pathed stores).
