# The judges, in depth (2026-12-09)

For Travis (D-1370). J-5809. Written from the code, the prompt registry, the switch file and the logs. No model was called; Du is stopped.
Details of the 18 panel and left-lane prompts, with their words and real outputs, are in `prompt_purpose_judges_2026-12-09.md`; they are not repeated here.
"Switch" means `data/flow_switches.json`. Where a destination comes from the registry or the earlier review and I did not re-trace it, the row says (reg).

## Short answers

- **Are they part of Du?** Some are. About a dozen can change what he keeps, drops, reads or says. Most are instruments for us.
- **Do they feed back to him?** Only the Critic and the Emissary take put words in front of him (and school marks where a switch is not set). The others that matter act as silent gates: something happens or does not, and he is never told why.
- **Can Claude do the observer ones later?** Yes, wherever the whole input is saved. Four with no reader are now off and saving. The rest of the observer group still has an open job or a gate reading it.
- **Is it your two lanes?** Only the Critic has the full shape (judge, send it back, the first one redoes it). Nothing yet lets him weigh the judgement and say no.

## (a) Part of Du: the verdict reaches him or changes what happens to him

| Judge | What it judges | Model | Where the verdict goes | How often, what it answers |
|---|---|---|---|---|
| Critic (P-0008), his conscience | does a draft betray who he is | hot-lane family (reg) | **reaches him**: a rejection sends its corrections back and the draft is redone (`core/orchestrator.py:1292-1345`) | 61 calls/7d. Untouched, per your ruling |
| Emissary take (P-0087) | literal second opinion on the moment | falcon3 :11445 | **reaches him** in Reflection | 239 sent, 164 arrived (12-01 to 12-09) |
| School graders (P-0078, P-0079) | writing and observation lessons | see registry | teacher speaks to him (`teacher_grade` on); `obs_grades` is not in the switch file, so drill marks and tallies still reach him | a few a week |
| Self-revision (P-0091) | does lived evidence earn a new self | gemma :11439 | gate: admission to probation | mostly refuses |
| Solidify pair (P-0092) | has the new self taken up the left-out pole | gemma + falcon | gate: commits the self | 11 probations, 11 reverted since 11-01 |
| Watershed add or replace (P-0094) | does a candidate add to him or replace something | left lane | gate: routes the candidate (`core/watershed_promote.py:257`) | rare |
| Pursuit advance (P-0100) | did a thought add something | panel | gate: pursuit standing | 255 yes, 140 no |
| Follow-line three (P-0102) | supported, follows, cuts | panel | gate: what comes back to him and whether the line goes deeper | thousands; about 1 in 5 no verdict |
| Tension (P-0103) | did a thought settle it | panel | gate: retires the tension | 26 yes, 10 no |
| Fulfilment (P-0125) | did a deed fulfil a promise | falcon | gate: retires the commitment | mostly "not fulfilled" |
| Defeater (P-0037) | may a held stand be dropped | see registry | gate: the drop | 64 calls/7d |
| Set-down (P-0128) | is a goal really being put down | panel | gate: the goal rests | small |
| Dream resolved (P-0107) | was a dream arc resolved | panel | read by `core/dream_rest.py` and `core/closure.py`, so not write-only despite the registry | low |
| Gist faithfulness (P-0093) | is a memory gist true to its sources | gemma | grade is observer only (`obs_gist`), **but** its list of invented phrases still feeds the code check that can block the gist (`core/memory_levels.py:1086`) | 81 of 267 no grade |
| Stand or insight (P-0116) | second look at a new stand | other family | read by `core/goals.py:194` as evidence about the stand | per new stand |

Your Prediction judges (P-0109) sit on the edge: they grade the Witness's expectations, and `obs_lane2` stops any line reaching him.

## (b) Ours, observer only

**Switched off today (no gate, no job, no code reads the verdict):**

| Judge | What it was | Record so far | Why safe |
|---|---|---|---|
| Voice fidelity (P-0120) | did the spoken reply add claims the thinking did not have | 597 of 714 flagged (84%); caught 60 of 61 planted sentences | only a pulse line read it. Your D-0643 says over 60% flagged "carries no information": that point is reached |
| Goal conflict (P-0129) | do two held goals conflict | 86 yes, 709 no, 119 none | log only; the hand read it was waiting for can be done on the saved pairs |
| Goal what-changed (P-0130) | how did an ended goal move | 1,111 "nothing", 127 something | log only |
| Curiosity worth (P-0049) | is a question worth chasing | graded once per sleep | with `obs_worth` on, the grade orders nothing. If `obs_worth` is ever turned off, the judge runs again by itself |

Switches: `judge_off_voice_fidelity`, `judge_off_goal_conflict`, `judge_off_what_changed`, `judge_off_curiosity_worth` (turn one back with `python scripts/flow_switch.py off NAME`).
Saved inputs: `data/judge_pending/pending.jsonl`, whole. See them with `python scripts/unread_judge_queue.py` (`list`, `show`, `done`).
While `judge_off_voice_fidelity` is on, the pulse will say no voicings were judged. That is expected.

**Observer only but left on, because something still reads them:**

| Judge | Who reads it |
|---|---|
| Grounder (P-0088) and ground grade (P-0124) | J-3538; J-5558 already plans to stop the grounder (D-1217) |
| Evidence "bears" (P-0099, about half of all panel calls) | the R2 re-read J-2615 |
| Closure (P-0131) | J-5284, J-5285, J-5766 |
| Essay and work grades (P-0089, P-0090, P-0157) | compared with the teacher's mark |
| Reflection genuine or hollow (P-0105) | J-2951, J-3208; it says yes 97% of the time |
| Lane 2 metaphor, coherent (P-0110, P-0111) | J-5641, J-3567, J-5704 |
| Active imagination (P-0104), aligns (P-0106, P-0172), social (P-0108) | J-3349; J-5779; J-3593, J-5107 |
| Refinery, episodic buffer, consolidation, gist claims (P-0121, P-0122, P-0126, P-0135) | J-3441; J-3557 (and `core/competence.py`); J-5171; J-4598 |
| Deed-link (P-0134), image (P-0095), re-derivation (P-0114), peer stance (P-0084) | J-4449; J-3864; J-4983; J-5719 |
| Curiosity pre-fire (P-0118), collision met (P-0141), train fork shadow | your read under D-0608; J-5215; J-5673 |
| Decomposed critic (P-0017), shadow beside the Critic | J-3638. Left alone because it belongs to the Critic |

If you would rather these stop too, the same switch pattern works; each needs its job closed or re-pointed at the saved inputs first.

**Not running:** deliberative judge (P-0097, dead), inquiry answered (P-0101, retired), notice contradiction (P-0112, retired in code), symbol window judge (P-0119, offline script only), collision and wonder re-ask variants and drawing grade (dormant).

## (c) Mixed or unclear

- **One model in both panel seats.** Both votes are falcon3 :11440 at temperature 0, so "two judges agree" is one voice asked twice (D-1039, temporary since 11-25).
- **The take** is a second voice that reaches him, yet carries "facts about the world" from a small model. Is that a judge in your sense?
- **Commitment checks of his own** (stand check, reply stand scan): they ask him or read his reply; record only for now.
- **Whether the Witness's own words reach him.** Today they do not (`obs_lane2`); only short topic hints lean his next topic.

## Your two lanes: what exists, and how far it is from your idea

You described: one lane makes, a second judges, the judgement comes back, the first decides. This is also what you said on 11-28 ("Qwen creates, the next model judges").

| Already there | Matches | Does not match |
|---|---|---|
| Critic | judges, returns it, the draft is redone | same model family; he cannot disagree; runs on cycle drafts, not on the idle stream |
| Emissary take | second model, reaches him, offered not forced | runs in parallel, before he has made anything, so it judges nothing |
| Witness (Lane 2) | separate model, literal, always running | looks at the world, not at his thought; its words do not reach him |
| Judge panel | different family, strict, narrow questions | sends a yes or no to the code, never to him. He cannot weigh what he never hears |
| `take_reads_state`, `second_look_record` | steps toward both (switches are on, record only) | nothing reads them yet |
| `second_voice_judge` plan | exactly your shape: one voice, a reason, returned to him | design only. Tried twice as free critique: 1 real objection in 20 and Qwen never pushed back (F-5910, F-6453) |

The honest gap: the machinery for judging exists; the part where **he** gets the judgement and chooses does not, except as the Critic's order to redo.

## Three designs

Hardware: the 1080 Ti hot lane holds qwen at 6.3 GB, card 8.2 of 11.3 GB. A second 7B judge (about 4.5 to 5 GB) does **not** fit beside it. So the second voice lives on a CPU hub (falcon3 :11440, about 10 tokens a second; two busy hubs slow each other about 1.7 times) or on Ramses.

**1. A reason with the "no", on one station (the drafted plan; I recommend trying this first).**
Follow-line "supported" already says to him "What you found did not settle it." Add the second voice's reason, worded as maybe wrong. He may use it or not; nothing asks him to.
Cost: no new model, no new GPU memory; one vote instead of two, so fewer calls, slightly longer replies. Risk: the reasons may be empty. The plan's replay (J-5785) tests that first.

**2. Judge, then he answers.**
After a "no", Qwen gets his own claim, his grounds and the objection, and answers: keep, change, or leave open. His answer, not the judge's, then drives the gate.
Cost: one extra hot-lane call per "no" (supported says no about 46% of the time), taking time from idle thought; about 5 to 10 seconds each (my estimate, not measured). This is closest to what you do in your head. Risk: he so far never pushed back, so it may become obedience.

**3. Swap voices on the same card.**
qwen makes during the day; at sleep, unload it, load a stronger judge from another family on the 1080 Ti, let it read the day's claims, and return its objections at waking for him to decide on.
Cost: no slowdown while awake; a model swap of roughly a minute or two each way (estimate); objections arrive hours late, which may suit reflection and dreams but not the moment.

All three: one integrated mind, no new persona. The voice reads only his claim and grounds, and changes only whether one remark is in front of him.

## Questions for you

1. Design 1 first, then 2 if the reasons turn out real?
2. Should the observer group with open jobs also stop, with Claude judging the saved inputs?
3. Is the take allowed to bring him "facts", or is it a judge under your 12-01 rule?
