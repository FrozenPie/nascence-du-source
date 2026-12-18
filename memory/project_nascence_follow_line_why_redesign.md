---
name: project-nascence-follow_line_why_redesign
description: 🔵 STAGED: two candidate WHY prompts for Follow Line (D-1416, J-5859); lab replay done, candidate R passes the 70% I-share gate, live prompt untouched
metadata:
  type: project
---

Plan doc: `docs/staged/follow_line_why_redesign.md` (parent follow_line, see project_nascence_follow_line.md).

- Problem: live `_WHY_SYS` in `core/follow_line.py` gives 53.0% first-person share (58.6% with a reask) against a 70% gate (F-6831).
- Candidates: S stem (key is the words after I) and R scratch (grounds_say field before why). Replay data in `docs/lab/J-5859_data/`, script `docs/lab/J-5859_why_redesign_replay.py`.
- Result F-6895: R gets 95.1% arm A / 98.1% arm C on 411 inputs, but the gate is weak evidence of quality; the founder dropped S (100% by construction).
- Live wiring (switch in follow_line.py, default off) is a founder step, not done.
