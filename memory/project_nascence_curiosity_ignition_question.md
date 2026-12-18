---
name: project-nascence-curiosity-ignition-question
description: "Curiosity flow plan (built 11-26): curiosity prompt rebuilt to hold the flow of Du's own thinking; core/curiosity_flow.py live on the hot lane, 22 live rows by 11-27; interests not agreed, not built"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:47:08.893Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\staged\curiosity_ignition_question.md` (idea I-0211, thought T-0192). Parent: `docs/plans/curiosity_goals_dreams.md` ([memory](project_nascence_curiosity_goals_dreams.md)). Session handoffs: [plan staged](project_nascence_session_handoff_20261126_080851_curiosity-flow-plan-prompt-fix-read.md), [built and live](project_nascence_session_handoff_20261126_094918_curiosity-flow-built-live-hot-lane.md).

**What it is:** the curiosity prompt's job is restated as holding the flow of Du's own thinking, with boredom as the loop-break. Each input must be valid for that job. The flow prompt carries the last cycle's lived record whole, then every idle thought, self-asked question, deed and sense since, plus the newest reading, study note and look-up per title; first person throughout; 2 to 3 questions.

**Founder rulings (each with a revisit condition):** D-1050 last cycle only, D-1051 boredom is told, D-1052 2 to 3 questions, D-1053 essays judge interest and never fact, D-1054 his own essays out of follow-line grounds, D-1055 self-relate paused.

**State (checked 2026-11-27, J-5026):** built and live. `core/curiosity_flow.py` has `FLOW_LIVE = True` and `FLOW_URLS` = hot lane :11433, called from `nodes/curiosity_node.py`; the old prompt is the fallback. `data/logs/curiosity_flow.jsonl` holds 22 rows from 2026-11-26 22:51 to 2026-11-27 06:56, so J-5016 (first live read, gate 20 rows) can run. The plan's own header still says "nothing has run live yet"; the plan-state block (stage live) is the state. Offline replay before the flip: repeats 36% to 0%, near-duplicates 49% to 0% (`docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md`).

**Not built:** interests (plan section 4, proposed and NOT agreed; J-5019), the write-ahead CPU seat (J-5017), the lingering-line helper (J-5018). Founder blind labels owed: J-5020.

**How to apply:** revert is `FLOW_LIVE = False` plus a restart. Open with the founder: what "what has happened since" should carry if not every idle thought (a Lane 2 fed version was tried offline and not chosen, I-0212; Lane 2 text carries gauge numbers, a D-0434 risk). Du's prompts stay first person and uncut.
