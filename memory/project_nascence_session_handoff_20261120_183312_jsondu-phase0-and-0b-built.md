---
name: project-nascence-session-handoff-20261120-183312-jsondu-phase0-and-0b-built
description: 11-21 .jsondu Phase 0 and 0b BUILT in the lab (scripts/jsondu/, docs/lab/jsondu_phase0/), 61/61 tests, inside the 250 ms budget; lab only, uncommitted; founder questions J-4554 and lab-only status open
metadata:
  type: project
  originSessionId: e5533673-a57b-4b2a-8597-47faec1ecad5
  sessionStarted: 2026-11-20 09:02:18 UTC
  modified: 2026-11-20T18:34:00.145Z
---

Second handoff of the 2026-11-20 `.jsondu` session. Full detail:
`C:\Nascence\docs\session_handoffs\HANDOFF_20261120_183312_jsondu-phase0-and-0b-built.md`.

Phase 0 (J-4544) and Phase 0b (J-4553, J-4558) were built by agents and the tests re-run by the main session:
`python scripts/jsondu/run_phase0_tests.py` gives 61/61. Findings F-5304, F-5305, F-5306, F-5362, F-5363. Small
reads go through the index (1-6 ms), bulk reads through the column file. Design additions from four more GPT
pastes are in `docs/reviews/jsondu_engineering_amendments_2026-11-20.md` sec 5b-5f. Open: J-4554 (object
sections for Du-side reads), whether new kinds stay lab-only, J-4592 (`snow` weather), J-4559 (recoverability
map), Phase 1 design.

Related: [[project-nascence-jsondu]].
