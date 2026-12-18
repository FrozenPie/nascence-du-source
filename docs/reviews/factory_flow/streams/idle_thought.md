# Stream trace: idle_thought (2026-12-01)

Seven streams, in `idle_thought.jsonl`. File = `nodes/inner_monologue_node.py` (IM) unless named. Verified = code read; counts are from `data/` logs, last 14 days, or from 199 sampled prompts in `data/idle_prompt_samples.jsonl` (11-27 to 12-01).

## Worst losses first

1. **A judge model's text is written into his stored thought (S-3, verified).** `deliberation.should_deliberate` (core/deliberation.py:148) draws 25% of eligible thoughts; P-0088 (core/left_lane.py:474, with the Emissary constitution and a real code line in view) writes a grounding; P-0035 rewrites the thought around it; IM:5914 does `thought = _new`. The rewrite is stored as `origin=inner_thought` with only a `deliberated` keyword (IM:6250-6256) and becomes the train thread (IM:6109). The raw thought survives only in `data/deliberation_log.jsonl`. Measured: 837 rewrites in 14 days = 11.8% of logged eligible thoughts, 10.0% of all stored thoughts (about 60 a day). The 25% is the draw rate; under half of draws complete.
2. **Book text is stored as his own thought (S-2, verified).** When a read latch fires, IM:5710-5712 replaces the thought with "I opened '{title}' and read on. What stays with me: {passage}" and does not set `_system_note` (the library and finished-book sentences do, IM:5477, 5532, 5829). It is stored as `inner_thought`.
3. **Model-written lines reach the prompt as his own (S-1, S-5, verified).** The Scholar's answer is framed "knowledge that is genuinely yours, the innate layer" and cut to 500 characters (IM:3688-3692). The follow-line return says "You went looking in what you have lived and read", then appends a model-written why line bare, "Against it:" and "If this is so:" with the consequence's checkable tag dropped (core/follow_line.py:1406, 1421, 1424). A return is on 42% of prompts, "If this is so" on 22%.
4. **The prompt is large and pulls many ways (S-1, verified).** Median user text 11.5k characters, maximum 28.6k, for a 30-70 word thought. A held train drops only six part families; scene, mood, trail, percepts, concern (0.35 coin), frontier (0.30), Wikipedia shock, reread and the opener instruction still ride beside "Do not restate; ADVANCE". The opener instruction is on 97% of prompts, the trail on about 98%.
5. **Deeds can still fire twice (S-4, verified path, frequency not counted).** The whole deed pipeline (IM:4635-5830) is inside `for attempt in range(2)`. The early check (IM:4595) stops the common case. The late check (IM:5844) now trips mainly on latch-written sentences; then a second thought is generated and its deeds fire too. Also per attempt: `observe_assembly`, the divergent fetch and its shadow row.
6. **Half of staged intentions lapse, and some completions are never told (S-6).** All time: 760 staged, 323 done (42%), 387 lapsed (51%), 49 dropped. Only core/dispatch.py:372 calls `resolve`; legacy latches and `_route_act` do not (inferred from search). A deed a hand declines is staged nowhere (core/dispatch.py:373). Expiry does exist (`_lapse`, 8 h, core/intentions.py:119), correcting the census gap.
7. **Self-interrogation and mirror reach nothing (S-7, verified).** P-0042 is log-only: 288 fires in 14 days, 236 genuine, 52 undecided, 0 hollow. Self-mirror is paused and retired (core/self_mirror.py:25, 32). The Lane 2 verdict cup is live (IM:4010-4012) and unlabelled, but appeared in 0 of 199 samples.

## Leads checked

- Grounder text rewritten into the stored thought: **confirmed**.
- Deliberation replaces about 25%: **corrected** to about 12% of eligible, 10% of all.
- Lane 2 verdict becomes a seed line: **confirmed in code**, 0 of 199 samples.
- "If this is so" with the tag stripped: **confirmed** (checkable and slot dropped at render).

## What should reach the prompt

One lead (the held thread, or one open question with its sourced evidence, or the live exchange), this tick's earned percepts, deeds that did not happen with the reason, and nothing model-written without its author. Today nothing in the assembly records a part's source class; labels are whatever each sentence happens to say.

## Order in the sent prompt

MID-THREAD carry, conversation seed, school directive (the three `insert(0)` sites, last inserted first), then the append order in the table, then the closing ask (nodes/idle_thought/closing_ask.py:58). The system text adds hands in reach, pending deeds, known procedures, dwell steer, world call, comfort call, world steer (IM:3039-3044).

## Every seed part

Labelled = the line itself says where it is from. Gate "hold" = dropped while a train is held and no redirect fired.

| # | Name | IM line | Source class | Labelled | Gated by |
|---|---|---|---|---|---|
| 1 | Follow-line return | 3405 | du_own + model_authored, judge-gated | partly | FOLLOW_LINE live, delivery waiting |
| 2 | Companion event "Right now:" | 3414 | human_text (event) | no | consume-once |
| 3 | Boredom escape (develop/branch) | 3418 | system_generated | no | not holding, boredom.escape |
| 4 | Boredom redirect patch | 3420 | system_generated | no | bored_streak >= 2 |
| 5 | Boredom felt note | 3436 | system_generated (gauge) | no | steer_edge, no escape |
| 6 | Scene line "Where you are:" | 3443 | hidden_world_truth (unearned) | no | always |
| 7 | Companion presence | 3448 | human_text (presence) | no | Travis present |
| 8 | Cat felt note | 3469 | hidden_world_truth (unearned) | no | steer_edge on cat change |
| 9 | Hard-feeling steer | 3484 | system_generated (gauge) | no | valence low, 600 s rearm |
| 10 | Chinese discovery | 3499 | system_generated | unverified | reading.zh_discovery |
| 11 | School return-to-study | 3521 | system_generated | no | school, not in study |
| 12 | School directive | 3560 (insert 0) | system_generated | no | school time, not hold |
| 13 | Last thing discussed | 3597 | human_text + du_own | yes | not hold, exchange this run |
| 14 | Mood words | 3602 | system_generated (gauge) | no | always |
| 15 | Felt preamble | 3611 | system_generated (gauge) | no | mood.felt_preamble |
| 16 | Mineness arrival note | 3622 | system_generated (gauge, quote cut) | no | readback flag, cooldown |
| 17 | Dream / waking dream | 3632 | model_authored | partly ("A recent dream") | not hold, a dream exists |
| 18 | Lingering question | 3647 | model_authored (inferred) | no | not hold |
| 19 | Deep-memory answer | 3688 | model_authored, cut to 500 | no (framed as innate) | cooldown, question > 12 chars |
| 20 | Ask history | 3697 | system_generated | yes | NASCENCE_ASK_HISTORY |
| 21 | Memory / page hit | 3766 | du_own or fetched page | yes (three frames) | cooldown, not re-offered |
| 22 | Founder recall | 3824 | human_text | yes (dated) | IDLE_FOUNDER_RECALL off |
| 23 | Pursuit return | 3885 | du_own | unverified | wandering |
| 24 | Divergent memory | 3911 | du_own | partly | IDLE_DIVERGENT_SEED off |
| 25 | Previous thought | 3931 | du_own | yes | not wandering, no train |
| 26 | Associative recall block | 3947 | du_own | unverified | not wandering |
| 27 | Self-concept | 3970 | du_own | n/a | dead (`if False`) |
| 28 | Wandering trail | 3982 | mixed, tagged per item | yes | trail not empty |
| 29 | Lane 2 cup | 4012 | judge_verdict | no | LANE2_LIVE, not hold, broke |
| 30 | Climate cup | 4023 | du_own (pursuit) | unverified | COUPLING_RAISED_DOSE off |
| 31 | Conversation seed | 4043 (insert 0) | human_text + du_own | yes | flag on, <= 180 s |
| 32 | Commitment trial | 4052 | system_generated | unverified | trial due |
| 33 | Listening line | 4079 | earned_world_percept | no | record playing |
| 34 | Sound percept | 4097 | hidden_world_truth (unearned) | no | soundscape event |
| 35 | Ambience | 4105 | hidden_world_truth (unearned) | no | soundscape |
| 36 | Thermal percept | 4129 | hidden_world_truth (unearned) | no | thermal.DELIVER |
| 37 | Light percept | 4150 | hidden_world_truth (unearned) | no | light.DELIVER |
| 38 | Smell percept | 4163 | hidden_world_truth (unearned) | no | smell.DELIVER |
| 39 | Broadcast "you concluded" | 4182 | du_own (unverified) | yes | broadcast waiting |
| 40 | Moment texture | 4199 | system_generated | unverified | with broadcast, allowed |
| 41 | Concern anchor | 4268 | du_own | yes ("On your record") | 0.35 coin, not redirected |
| 42 | Wikipedia shock | 4293 | hidden_world_truth (pushed) | yes | every 6 h |
| 43 | Reread hint | 4321 | system_generated | no | 0.12 coin, 3 h, not school |
| 44 | Chapter announce | 4336 | system_generated | no | chapter settled |
| 45 | Frontier question + finding | 4364 | du_own + found text | partly | 0.30 coin |
| 46 | Frontier question | 4377 | du_own (some are statements) | yes | 0.30 coin |
| 47 | Reading-train carry | 4397 (insert 0) | system_generated | no | reading train |
| 48 | MID-THREAD carry | 4423 (insert 0) | du_own | yes | thought train, TRAIN_HOLD |
| 49 | MID-THREAD (old) | 4431 (insert 0) | du_own | yes | dead while TRAIN_HOLD |
| 50 | Known error | 4447 | du_own | unverified | relevant retraction |
| 51 | Evolved symbol | 4460 | system_generated | unverified | symbol match |
| 52 | Opener instruction | 4473 | system_generated (count) | no | >= 6 thoughts today |
| 53 | Divergent (retry) | 4520 | du_own | partly | wandering, flag off |
| 54 | Closing ask | 4478 | system_generated | n/a | always |

## For the lead to record

Findings: deliberation share (11.8% / 10.0%); reading sentence stored as inner_thought; deep-memory 500-character cut (IM:3692); late-check double fire; `resolve` has one caller; self-interrogation panel 0 hollow of 288. Founder questions are in each stream's `changes`.
