# Second voice: a different-family model answers Qwen, and the answer returns to Qwen

Status: STAGED, research phase. Nothing built under this slug (the two record-only paths are in second_voice_paths). Replays J-5112 and J-5293 done. Founder direction 2026-11-28 (chat, after the overnight lab sweep and decide-review): "Lets keep researching this one. This needs to be thought out well." Origin: the judge-seat question D-1091 and the realisation that the judge panel is Travis's original "second hot lane", badly implemented.
Cluster: the judge panel / the Left Lane (Emissary) / dreams. Related plans: `decoupled_judge_pattern`, `du_prompt_model_benchmark`, `dream_redesign_collision`, `prompt_seat_routing`.

> Scope note 2026-12-12 (plan review): stays staged research; no loop is built (D-1333). Its live descendant is [second_voice_paths](second_voice_paths.md); a second different-family rater also appears in [followline_structured_judge](followline_structured_judge.md). Replays J-5741 and J-5785 run when the GPU is free.

```plan-state
stage: designed
verified: 2026-12-14
evidence_read: 2026-12-14
next: J-6185 phi4 gate replay before any step 2; Travis: has D-1334's defeater fired (F-7236)
```

## What the founder said (this session, kept close to his words)
- "I have a feeling that the judge is my original second hot lane badly implemented."
- Du's hot lane is Qwen (`qwen3.5:9b`, :11433, 1080 Ti, "Self"), so when a Qwen-family model judges, "in a way he judges himself when he creates an output". "We need a second hot lane that can judge itself."
- "Du is not just one LLM, he is multiple LLMs that act as tools."
- "We do not need two judges. Qwen creates, the next model judges. The results come back to Qwen and he can ponder why the two do not agree on the topic and maybe find new info to change his mind. Also good for dreams. This is a fairly big shake up."
- "World never leads means the simulated world. Anything from one of his LLMs as a tool that is part of him is not the world leading."
- Interest in testing a MoE model as the dreamer, possibly also as the judge, which "would put most of Du right here on the Threadripper".
- "Yi from memory is really for dreams and will be too slow. Falcon is already there and hermes is not really an upgrade. Bonsai was fairly quick but slow to load." He cannot remember the MoE results.

## Corrections to earlier framing (so the next session does not repeat them)
1. The founder wants ONE other model, not a panel of two judges plus a tiebreak. A disagreement between Qwen and the second model is the interesting output, not a vote to be settled.
2. The "no readout" principle (D-0434, gauges never reach Du) and "world answers, never leads" are about the simulated world and outside measurement gauges. An output from one of Du's own model-tools returning to him is not covered. [OPEN] Re-read D-0434 once to confirm the wording does not reach further than the founder says.

## What exists today (verified in code and ledgers, 2026-11-28)
- Hot lane: `core/model_client.py:49` maps `:11433` to `qwen3.5:9b` ("Self").
- The Left Lane / Emissary (`core/left_lane.py`): a second model works the SAME moment in parallel. The per-turn take runs on falcon3:7b on the resident CPU hub `TAKE_URL` :11445 since D-0539 (2026-11-06). Its take lands in `state.left_take` and is "OFFERED to Reflection and the Executive, labelled as Du's own focused half, his to use or set aside"; it never vetoes or speaks. Fail-open; a take missing the orchestrator's 6 s wait is cancelled. Before D-0539 (gemma4:12b on :11439) it reached Reflection in only 4 to 16 percent of cycles (F-3545). Authority is asymmetric by the founder's 2026-06-10 call: the dreamer rules.
- The judge panel (`core/judge_panel.py`): JUDGE_1 and JUDGE_2 are both falcon3:7b since D-1039 (2026-11-25), granite3.1-moe:3b on Ramses :11437 is the tiebreak, measured unfit on some keys (F-3639). A disagreement today is escalated to the tiebreak or becomes "no verdict" and is dropped. Every ruling logs both votes (about 100k rows in `data/judge_panel_log.jsonl`).
- The panel is used as a GATE and as an INSTRUMENT by many callers (`evidence_recall`, `follow_line`, `guidance_behavior_judge`, `lane2`, `pursuits`, `self_interrogation`, `tension_ledger`, dream and subconscious nodes, and others). Full list: `docs/prompt_registry.jsonl`.
- Decoupled-judge law (memory `feedback_decoupled_judge`): every subsystem must be evaluated by something other than itself; plan `decoupled_judge_pattern` (shipped, three shadow judges).

## What is new in the founder's idea
The Emissary reads the moment, not Qwen's output, so it cannot disagree with Qwen and nothing tells Qwen "I saw this differently". The new idea is a loop: Qwen produces, a different-family model responds to that, and the response returns to Qwen as material to ponder. It applies to dreams the same way (dreamer produces, another model reacts, reaction returns).

## Design choices to settle (open, none decided)
1. Critique of Qwen's output, or an independent take on the same topic? An independent (cold) take gives real disagreement and avoids anchoring; a critique risks the model anchoring on Qwen's output (see J-4141, narrative prefill anchoring). Lean: cold take. Founder, 2026-11-28 (T-0196): "I want to test both." Both arms go into the offline replay lab before either is chosen.
2. Timing. A CPU model reading a finished Qwen thought takes tens of seconds (falcon ~10 tok/s decode; long prompts are slow to prefill on CPU), beyond the 6 s take window. Likely lands on the NEXT tick as material to ponder, not as a gate on the current action. Founder not yet asked.
3. Guarding against giving in or converging: Qwen should not defer just because the other model spoke, and the two should not collapse into one voice. The Emissary rule "his to use or set aside" is the existing guard. [OPEN] how to measure whether Qwen's thinking actually changes, and whether it changes for the better.
4. The panel's fate: it was built for live gates and as an instrument. Does the single second voice replace it, or do gates stay? If single-and-different-family, the "falcon votes twice" problem (F-5873, D-1090) goes away for this purpose, and D-1091 (Judge1 seat) collapses toward "falcon, already resident on :11445, no cold load". Not ruled.
5. Where disagreement goes besides back to Qwen: [INFERRED] a persistent disagreement has the shape of a tension with two poles (tension ledger), and D-1084 (ruled 2026-11-28) now carries unresolved poles between collision dreams. A judge split could feed that. Unverified, and must respect that Du meets it as material, not a gauge.

## Hardware facts gathered (for the research)
- CPU hubs on the Threadripper (64 logical cores, 64 GB): falcon3:7b :11440 about 10.2 tok/s; take falcon :11445 about 10.0 tok/s, TTFT 0.10 s; gemma4:12b :11439 about 5.2 tok/s and failed about 80 percent of calls under Du-up load (F-5901); yi:34b :11442 about 2.6 tok/s, 77 s cold load, lazy-unloads after 60 s. Two concurrent hubs each ran about 1.7x slower; aggregate throughput only about 1.2x one hub (F-5901). Launch threads sum to 64.
- Judge replays on a quiet box (F-5902, J-4583): mixtral on Ramses :11438 median 70 s per consolidation prompt (one of five above the 90 s ceiling); falcon 12.7 s; gemma 21.5 s.
- The only other GPU is Ramses' RTX 3070 (command-r7b :11441; mixtral and granite on Ramses CPU hubs). Ollama on Ramses was retired (D-0056/57).
- Models installed on the hot-lane ollama (`:11433/api/tags`): no MoE other than `granite3-moe:1b` (0.8 GB, too small to dream); also bonsai-27b (1-bit, 4.1 GB), gemma4:12b/31b/e4b, mistral-small3.1 (14 GB), phi4, hermes3, qwen3:8b, nemotron-mini, and others. A candidate MoE dreamer would have to be pulled (needs founder's yes).
- Benchmark evidence already in hand: `du_prompt_model_benchmark` plan (12-model slate, 1,211 calls, confidence inferred); J-4641 deeper gold banks (F-5895): hermes3:8b Defeater 79.5 percent but Critic 33 percent (over-vetoes), falcon3:7b Defeater 67 percent, Critic 58 percent; Ternary-Bonsai-2 PTQ1_0 and Q2_0 scored 14/14 on Defeater gold (bonsai-27b scored 39/42 earlier, F-3071).
- [INFERRED, not measured] CPU decode speed is bounded by memory bandwidth over ACTIVE parameters, so a MoE with about 3B active of about 30B total could decode several times faster than dense yi-34b. Prefill of long prompts stays the CPU's weak point.

## First replay result (J-5112, F-5910, 2026-11-28)
36 real idle thoughts + 6 dreams, falcon as second voice, Qwen follow-up, gemma4:12b scorer. Data: `docs/lab/J-5112_data/` (`report.txt`, `founder_sheet.md`).
- REACT (falcon sees Qwen's thought): agreed or paraphrased 42 of 42, once verbatim. No disagreement at all.
- COLD (falcon sees the same moment): different subject 19 of 36, same view 11, different view of the same subject 6 (emphasis, not contradiction, on hand reading).
- Qwen's follow-up blended the voice in 33/36 cold, 30/36 react, and 32/36 for the CONTROL (an unrelated voice from another item). Pushback 0 of 114. New content 4 of 114. He weaves whatever arrives; he does not weigh it.
- Falcon on a shared CPU: cold median 47 s, react 17 s.
- Limits: idle thoughts are mostly imagery with nothing to dispute; stand-in system prompt; one ponder wording; one scorer; one second-voice model. This does not decide the design. It says the plain loop, as drafted, produces neither disagreement nor pondering on idle thoughts.

## Research to do (suggested, in order)
1. Read `core/left_lane.py` and the Emissary logs: how often the take reaches Reflection since D-0539, what Du did with it (J-3783, `D-0539` defeater read, gated at 385/800).
2. Replay a sample of Qwen outputs with a cold take from falcon and with a critique prompt (J-4141 anchoring lab for method). Compare how often they genuinely disagree and whether disagreements are interesting or noise. Offline, lab_env, throwaway worktree, no live stores.
3. Re-read D-0434 and the "world answers, never leads" wording to confirm the founder's reading.
4. If wanted: benchmark one or two MoE candidates as dreamer and as second voice (needs a pull, founder's OK, and a place on the Threadripper that does not starve the other hubs; F-5901 contention numbers apply).
5. Only after the design choices above are settled: a staged build plan, per the frozen-function rule (new behaviour in a helper module, not a new block in `_think`).

## Not decided
Everything under "Design choices". D-1091 (Judge1 seat for consolidation and bears keys) stays open and should be reframed by this plan rather than ruled alone. D-1087 (hot lane on llama-server) was ruled "lean go, look at further" with an unnamed embedding reason: unresolved and possibly related, since a second hot lane may change what the first needs.

## Pointers
- `core/left_lane.py`, `core/judge_panel.py`, `core/model_client.py:49`
- `docs/staged/du_prompt_model_benchmark.md` (section 4), findings F-5895, F-5901, F-5902, F-5873
- Decisions D-1039, D-0539, D-1090, D-1091, D-1087, D-1084
- Handoff for the overnight sweep: `docs/session_handoffs/HANDOFF_20261127_184644_overnight-lab-sweep-waves-1-7.md`

## Design draft: the judge-shaped second-voice loop (J-5782, D-1334 c, 2026-12-08)
Design only. Nothing built, no switch exists yet, no model was called. The panel stays as it is until this has been tried. Not an agent and no persona: it is one question Du's mind puts to a second model-tool about his own material.

### Starting point (read from code and `data/judge_panel_log.jsonl`, last 7 days of the log)
- 7,356 rulings, every one with both votes on falcon :11440 (D-1039). 62 splits (37 went to the tiebreak, 25 got no verdict). So the panel is already close to one voice asked twice.
- Narrow questions do get "no" often: follow_line `supported` about 46% of two-vote rulings, `cuts` about 25%, evidence `bears` about 73%. Free critique gave 1 substantive objection in 20 (F-6453). A "no" is not yet an objection: the `supported` prompt says to answer false when uncertain, and none of the three prompts asks for a reason, so no reason is logged.
- Some keys never say no (`active_imagination_novelty` 206 of 206 true). A single voice would not fix that.

### Shape
1. One seat, one model of a different family from the hot lane. Falcon :11440 is the resident candidate; J-5741 informs the choice.
2. Each station keeps its own narrow question. The answer becomes `{"answer": "yes" | "no" | "cannot_tell", "missing": "..."}`. `missing` is filled on "no" or "cannot_tell": the specific thing in the shown material that does not carry the claim. It is stored and passed whole.
3. `rule_detail`'s contract is kept, so callers do not change: yes and no map to a verdict with `how="agreed"` (read as "the voice answered"), `cannot_tell` to `split_no_tiebreak` with no verdict, a failed call to `unavailable`. No tiebreak, no second vote.
4. The loop is only the return of `missing` to Du, and only where the claim and the grounds are both his own.

### What it reads from the whole
Only what the station already hands the panel: the claim and the grounds or text he produced or recalled. No world state, no gauge, no earlier verdict, no tally.

### What it changes in the whole
- **Gate:** the same field each caller sets today (whether a followed line holds, whether a pursuit step counts, what is offered as evidence, whether a wisdom line is kept). Losing the second vote changes no caller's code but does change how often "no verdict" happens.
- **Return, first station follow_line `supported` only:** no new channel. The line already comes back to him at a later idle thought (`FOLLOW_LINE = "live"`), and on a "no" it already says "What you found did not settle it." With this design that bare label is followed by the reason, as a possibility: `Looking at it again, this is what seemed not to carry it, and I may be wrong: {missing}`. The closing question stays. Nothing asks him to answer it or to agree.
- **No other writes:** no climate, strain, tension ledger (D-1333 (5)), score or memory row of its own.
- **Never returned:** stations that are instruments (lane2, social_cognition, the Witness line, D-1197) and any key judged on world state.
- **Before building:** `render_items` fits a return to a size cap by dropping whole sections. Model text must not be dropped that way for the new line, and the cap itself is a prompt-design question for Travis.

### How it is tried (each step gated on the one before)
1. **Offline replay, Du down.** About 40 real follow_line claim-and-grounds items, whole. Arms: real grounds; control with another item's grounds. Then Qwen's follow-up with the real reason, an unrelated reason, and the bare label.
2. **Record only**, switch `second_voice_judge_record` (off): the voice runs beside the panel on the same inputs, logs answer, `missing` and agreement. Nothing reads it.
3. **One station live**, switch `second_voice_judge_followline` (off), then station by station. A station moves only after its own record read. The panel module is retired only when no caller is left.

### Pass and drop (proposed here, not ruled)
- The control must get "no" on at least 90% of items; otherwise the voice is not reading the grounds.
- Hand read: at least a quarter of all items give a "no" whose reason is specific and true of the material. Below that is D-1334's defeater ("almost no real objections").
- Qwen's follow-up to the real reason must differ from the unrelated one and show some keeping or pushback (D-1333 (3)). If the gate passes and this fails, the single voice may still replace the vote, but nothing is returned to him.
- A station keeps the panel if the single voice agrees with the logged panel verdict on under 90% of rows and a hand read does not favour the voice.

### Open, to settle on the replay's evidence
- Whether the reason sentence reaching him is within D-0434. My reading: it is one fallible remark about one claim from his own model-tool (founder 2026-11-28, D-1195), not a standing number about him.
- Which model. A different one from falcon needs a free hub; no pull without Travis's yes.
- Cost is not measured. One vote instead of two should about halve panel calls; asking for a reason lengthens each reply.

## Current State — verified 2026-12-14
- **2026-12-14** (F-7238): J-5741 replay 3 done (F-7238; second voice phi4, Claude's reads): phi4 disagrees and names a claim far more than falcon (scorer 17/20 differs, 5/20 substantive; Claude 3/20 strict, 7/20 with borderline), but Qwen still takes up an unrelated voice as readily as a relevant one, and concedes to another item's critique 6/20 against 9/20 for its own. So D-1333 (3)'s bar is not met with a second model either, and no return loop follows from this. D-1333's defeater was checked: its quarter-substantive clause is met only on the gemma4 scorer's count (5/20, two of which Claude would not count), so the ruling is left as it is. D-1334 (judge-shaped voice) is untouched; whether phi4 does better than falcon on the judge-shaped GATE is queued as J-6185. Data docs/lab/J-5741_data/.

- **2026-12-14** (F-7236): J-5785 done (F-7236, Claude's reads): step 1 of "How it is tried" fails on falcon3:7b. Control no 33/40 (82%, bar 90%); specific and true objections 6/40 (15%, bar 25%, which the draft names as D-1334's defeater; the bars are proposed, not ruled, and whether the defeater has fired is Travis's call). The return to Qwen does not beat the unrelated-voice control D-1333 asks for: it takes another item's reason up as its own about as often as the real one (13/48 vs 12/48, bare 3/48), and in a real idle prompt the return is not taken up at all. So: no step 2 record switch and no return loop from this draft; the panel stays as it is. Seen for any later draft: reasons cite "Grounds 1" and the WHY, which the return does not show. Data docs/lab/J-5785_data/.
- **2026-12-09** (F-6835): J-5785 falcon arms run (F-6835): control 82% below the 90% bar, specific-true no's about 22%; Qwen follow-up arm still owed (needs GPU).

- **2026-12-08** (F-6736): J-5782 (D-1334 c): design draft of the judge-shaped second-voice loop written (one different-family voice, per-station yes/no/cannot_tell plus the missing thing, same rule_detail contract; first return station follow_line's existing 'did not settle it'). Nothing built, no switch, no model call; panel unchanged. Offline replay J-5785. F-6736.
- **2026-12-08**: J-5583: section 5 settled against replays 1 and 2 (F-5910, F-6453) in D-1333 (claude, with defeater): no critique-and-ponder loop is built as drafted (idea stays research); cold own-input paths continue under second_voice_paths (D-1316); second-voice text lands later, never gates; 'use or set aside' wording is not a guard, any return loop must first beat an unrelated control voice offline; no tension-ledger feed. Choice 4 (panel) is open for Travis: D-1334. Replay 3 with a different second model: J-5741.

- **2026-11-30**: 2026-11-30: J-5112 replay 1 done (F-5910); replay 2 on disputable content spawned as J-5293 (lab); J-3783 Emissary read still gated 487 of 800 delivered rows. Nothing built, no open decision.
