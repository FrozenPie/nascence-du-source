# Curiosity flow prompt built, replayed and started live on the hot lane; what feeds "since" is open

## Session timing
- **Session started:** 2026-11-26 08:20:25 UTC
- **Last message before wrap:** 2026-11-26 09:49:17 UTC
- **Wrapped:** 2026-11-26 09:49:18 UTC

## Continue with
Goal: decide what the Curiosity flow prompt's "what has happened to me since" block should carry, then rebuild it. Travis started Du on the night of 11-26 with `core/curiosity_flow.py` `FLOW_LIVE = True` as built (idle thoughts included) and said "we will revisit in the morning". First action: read the first live rows in `data/logs/curiosity_flow.jsonl` and `data/curiosity_log.jsonl` (job J-5016) and bring him the questions Du actually ran on, beside the replay finding that they get longer and more inward (F-5729). Do NOT re-run the replay arms that are already scored (`docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md`). Do NOT build the Lane 2 feed: he said "we are not chosing lane 2 now" (idea I-0212 holds what was learned). This session's work is committed as `30167849` (20 files, by explicit path; other sessions' edits in the tree were left unstaged).

## Summary
Travis asked for the whole Curiosity flow plan done in one night. The interests research was written (subagent), the flow composition was replayed over 67 past ignitions on four seats, the prompt was built as a helper behind a flag and rewritten in the first person on his instruction, and two side rulings were built (essays out of follow-line grounds, self-relate paused). He chose the hot lane as the seat and a live flip without the shadow gate. Late on he questioned feeding Curiosity from idle thoughts at all; a Lane 2 variant was tried offline and set aside.

## Decisions
- D-1050 (travis): last cycle only. Revisit if a thread left open one cycle earlier is dropped in over a third of runs.
- D-1051 (travis): boredom is told to the prompt. Revisit if it turns away in over 80% of bored runs or the repeat rate does not fall.
- D-1052 (travis): 2-3 questions per ignition, all to the frontier. Revisit if questions 2-3 near-duplicate question 1 in over half of runs.
- D-1053 (travis): own essays judge interest, never fact.
- D-1054 (travis): own essays out of follow-line grounds. Revisit if the grounds-found rate drops.
- D-1055 (travis): self-relate paused. Revisit when something is designed to read its output.
- D-1056 (travis): hot lane is the seat for now. Revisit when the CPU write-ahead build (J-5017) is ready, or if idle-thought latency rises.
- D-1057 (travis): flip live without the 150-row shadow gate. Revert conditions are in the ruling.
- Standing instruction (saved to memory `feedback_du_systems_first_person`): "All of Du's systems are part of him so they all should refer to him in 1st person not 3rd really."

## Builds
- `core/curiosity_flow.py` (new): the flow prompt. `FLOW_LIVE = True`, `FLOW_URLS` = hot lane :11433. Last cycle's lived record whole, then every idle thought, self-asked question, deed and sense since, newest reading / study note / look-up per title, boredom line at the first felt tier. First person. Observe-only log `data/logs/curiosity_flow.jsonl`.
- `nodes/curiosity_node.py`: three call lines (`__init__` seat, `_build_prompt`, `_write_output`) and `system_prompt` returns the flow system when the run used it. The old prompt is the fallback on any error or with the flag off.
- `core/evidence_recall.py` + `core/follow_line.py`: `GROUNDS_EXCLUDE_OWN_WORKS = True` (D-1054).
- `nodes/subconscious_node.py`: `SELF_RELATE_PAUSED = True` (D-1055).
- `scripts/curiosity_flow_replay.py` (build / time / run / judge / score; arms live, cur, flow, flowb, me, meb, mec, l2, l2q) and `scripts/_test_curiosity_flow_J5014.py` (passes). `scripts/_test_theme_dose_j2186.py` and `scripts/curiosity_twig_test.py` now pin `FLOW_LIVE = False` because they test the old prompt.
- Prompt registry: P-0011 stale with the new lane; P-0052 DORMANT.
- `docs/exports/du_dream_history_last30_2026-11-26.md`: the last 30 dreams whole, for Travis to give GPT.
- Plan `docs/staged/curiosity_ignition_question.md`: header, section 4 (proposed interests design, NOT agreed), section 6, Current state.

## Findings
- F-5719: the uncut flow prompt is median 15k chars, p90 47k, max 68k; only the hot lane's window holds all of them.
- F-5720: command-r7b returns HTTP 500 on an over-size prompt (56 of 124 calls).
- F-5721: seat timing; CPU 50-89 s for a median prompt, hot lane about 7 s.
- F-5722: the essays-out switch verified on the real store.
- F-5723 [INFERRED]: interests research summary (subagent numbers not re-run).
- F-5724: the first live collision dream (21:26-21:36 NZDT 11-26) had 2 scenes, not 4, and its log row says engine `legacy` (hard-coded at `nodes/dream_node.py:1255`). For J-4981.
- F-5728: flow prompt on the hot lane: repeats 36% -> 0%, near-duplicates 49% -> 0%. The old prompt rebuilt on the hot lane is also 0%, so part of this is the seat.
- F-5729: the questions get longer and more inward (33 words against 17; I/my/me in 24 of 67 first questions against 1); 22% follow the last cycle, 49% an idle thought.
- F-5730: the boredom line does not turn the flow; the shipped wording keeps the tiredness out of the questions (1 of 166, was 21 of 169).
- Fixed on the way: the helper's "since" query took 3.7-5.4 s on the live store (wrong index); `+origin` makes it 0.013 s.

## Open
1. What "since" should carry if not every idle thought. Travis: idle thoughts are already the self-reflective feed. Blocked on his call in the morning. Lane 2 was tried offline and set aside (I-0212: 35 of 67 gaps had no Lane 2 notice; its text carries gauge numbers; its wonders would bypass `LANE2_ASK`).
2. First live read of the flow prompt. Next: J-5016 (gate 20 rows).
3. Founder blind labels on the replay sheet. Next: J-5020, `docs/reviews/curiosity_flow_replay_blind_sheet_J-5014_2026-11-26.md`.
4. Interests design, nine founder questions. Next: J-5019.
5. CPU write-ahead seat. Next: J-5017 (CPU replay arms stopped after 3 rows).
6. Lingering idle line. Next: J-5018.
7. Three side findings from the interests research, unverified. Next: J-5021.
8. Committed as `30167849` after the wrap text was first written; not pushed. Later edits to this handoff and any plan-maintain output are uncommitted.
9. `/plan-maintain` skipped at two wraps running. Next: run it first thing in the next session.

## Warnings
- [INFERRED] `scripts/follow_line_test.py` fails one assertion (`_first_sentence: first sentence, floor 20, cap 220`). This session did not edit that function; whether it failed before tonight was not checked.
- The first build of the flow prompt after a boot has no "since" items and follows from the last lived record, which on 11-26 is Travis's farewell conversation.
- The flow path produces no `research_directions` and at most 3 questions; the dream fallback and other readers of `background_curiosities` get fewer items.
- The judge used in the replay (falcon3:7b) is weak; do not quote its follows / elsewhere numbers as more than a rough guide.
- No Claude label on the blind sheet counts as Travis's.
- Revert for the flow prompt: `FLOW_LIVE = False` and a restart.

## Pointers
- `docs/staged/curiosity_ignition_question.md`
- `docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md`
- `docs/reviews/curiosity_interests_research_J-5013_2026-11-26.md`
- `core/curiosity_flow.py`, `nodes/curiosity_node.py`, `scripts/curiosity_flow_replay.py`
- `scratch/curiosity_flow_replay/` (cases, outputs, judged, score table, blind key)
