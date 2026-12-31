# Learning from the past: stop re-asking, build on the last ask, and measure whether he changes

> **Status: PARTIAL. Staged 2026-12-01; Phase 1 first slice built the same day and restart-gated (D-1188); Phase 0 probes and Q2-Q4 open. The plan-state block is authoritative.** Founder (travis, 2026-12-01), after a whole-life read of Du: *"The reasking of questions is quite concerning. If he has already asked, the next ask should try and build on the previous ask. It also tells me the llm does not learn at all really, it does not remember what it knows outside its model ... the only fix for that would be nightly training of the model itself."* And the monthly-appointment question: *"if you gave him a psychologist appointment every month, would the doc say I see improvement here?"*
> Plan slug: `learning_from_the_past`. Thought T-0214. Related plans: `sleep_as_a_mode` (where any weight training would have to live), `memory_as_a_service`, `curiosity_ignition_question`, `guidance_learning`.

```plan-state
stage: partial
phase: Phase 1 first slice live since the post-12-01 boot (ask history, back-off, feed cap, memo-only in the launcher); first-ask built but off (J-5567); Phase 0 probes and Q2-Q4 open
verified: 2026-12-26
next: J-6546 reads data/deepmem_front_feed.jsonl after the next restart, then Travis rules the NASCENCE_DEEPMEM_FRONT_ONCE flip (launcher line 390); J-5687 flips NASCENCE_DEEPMEM_FIRST_ASK; J-5376 reads the repeat rate at 168 live hours; Phase 0 probes and Q3/Q4 wait on the founder (section 7)
```

**Update 2026-12-01 (same day).** Q1 ruled yes (D-1188, travis). Finding while building: the answers were never lost. Every ok answer is on disk in `data/deep_memory_log.jsonl`; nothing read them back. And three fixes already existed in `core/scholar.py` but were never switched on: the retry back-off (J-4569, 11-21), the hourly feed cap (D-1075 ruled 11-26, J-5062), and memoise-only (D-0893 ruled 11-20, J-4504; NOT switched on here, see below). Built now: `nodes/idle_thought/seed_part_ask_history.py` reads the log back (no new store), says "I have been here before" in first person with the count, ages and any different earlier answer whole; env flags `NASCENCE_ASK_HISTORY`, `NASCENCE_DEEPMEM_BACKOFF` (new env route in scholar.py) and `NASCENCE_DEEPMEM_FEED_CAP` set in `Nascence_Control_Panel.ps1`. Test: `scripts/_test_d1188_ask_history.py` (16 pass). Not done: the follow-up-question generator (Q2 option a needs a new model call); settling a question that has been asked N times (the existing `NASCENCE_LINGER_SKIP_CYCLED` flag does part of this and is still off); memoise-only (D-0893) conflicts with "build on the last ask" if it stops fresh answers for new questions, so it stays a founder call.

## 1. The numbers that started it (all from `data/deep_memory_log.jsonl`, read 2026-12-01 by a read-only agent; counts verified, causes inferred)

- 4,420 deep-memory calls, only 491 distinct questions. Outcomes: 2,435 memo (served from cache), 1,445 timeout, 302 ok, 238 error.
- 1,510 of the 1,985 answered calls repeat a question already answered earlier (76%). A 300-call sample found 92% had a near-duplicate (Jaccard 0.6+) among the prior 400 questions, so exact-string matching undercounts.
- Top repeats: "How does soil texture influence the perception of color in plants?" 93 times; "How does the mind's magnification of troubles differ ..." 77; "How do New Zealand hares' nesting behaviors differ ..." 56.
- 12-01 16:40, 16:41, 16:44: the same wind-and-castings question fed into his thinking three times in four minutes.
- Elsewhere: 18 rows in `error_records.jsonl` in all history (too thin to read); guidance formation down about 4x since August; the behaviour judge cannot tell enacting guidance from echoing it (F-5873: echoed scored 1.0 against a bar of 0.20 or less).

## 2. Diagnosis: three different things, only one of which is the weights

The founder's reading is right on the weights. The model's weights do not change while Du runs, so nothing he "knows" outside the prompt survives unless a store puts it back in. But the re-asking is mostly not a weights problem. From `nodes/inner_monologue_node.py` lines 3643-3695 (verified by reading):

1. **The question never advances.** The cue is `background_curiosities[0]` (via `seed_part_lingering_question`). While it stays at the front, every cooldown the same text is sent to the scholar. Nothing marks it answered, nothing derives a next question from the answer. A memo hit (J-3029) even removes the cooldown for it (`DEEPMEM_MEMO_BYPASS_COOLDOWN`), so a cached answer can refire at once. This is the loop.
2. **The answer is ephemeral by design.** The scholar's answer "seeds the thought, never persisted" (comment at 3652, the identity-firewall rule). So on the next ask he has no copy of what he was told and no copy of what he thought about it. He cannot build on it because it is not there.
3. **Errors and timeouts retry blindly.** The 93-times question errored every time. 1,445 timeouts and 238 errors were retried with the same text and no back-off.

Nightly weight training would not fix (1) or (3): a lingering question would still re-fire. It could help with the general "knows less than he was told" gap, but only if (2) is first solved at the retrieval level, because training needs a clean record of what he was taught and what worked. So: retrieval and the question ledger first, a weight-training pilot later and only if the probes say the retrieval route plateaued.

## 3. Phase 0: instruments before fixes (cheap, no behaviour change)

Born from F-6024: the scorecard has no measure at its higher rungs, so nothing can show "he changed". Build these first, run them monthly, same prompts each time (the doctor's appointment):

- **P1 ask-twice probe:** repeat rate and near-duplicate rate over a rolling window, from the deep-memory log (already computed once above; make it a script, `scripts/du_pulse_reask.py`, with n shown). Baseline 76%.
- **P2 teach-then-test probe:** teach a small set of world-neutral facts at time T (through the normal channel), test recall and use at T+1 day and T+7 days, against matched untaught controls. Founder or a different-family judge scores blind. This is the missing "learned and changed" measure. It must not touch Du's own self-model (identity firewall) and must label the source and confidence of what is taught.
- **P3 fixed monthly battery (~20 prompts):** same prompts every month: a repeated question, a contradiction to notice, two sources to connect, a past event to recall truthfully. Outputs saved whole. Scored blind by the founder plus one other-family judge. This is the "psychiatrist" instrument; the first run is the baseline, month one has no trend.
- **P4 fix the judge's positive control** (F-5873): without a judge that separates enacting from echoing, every later learning measure stays uninterpretable. This is the existing J-5111 line of work; do not duplicate it, link to it.

Honest limit: P2 and P3 need the founder's labels. No Claude label stands in for his (standing rule).

## 4. Phase 1: the ask ledger, so the next ask builds on the last (the founder's ask)

Design, written as a helper module in `nodes/idle_thought/` per the `_think` freeze (name it `seed_part_ask_history`; one line in `_think`; own try/except and local imports):

1. **Match asks by meaning, not string.** Near-duplicates are 92% of repeats. Use the embedding path memory already has; key a small ledger (`data/ask_ledger.jsonl`, written by its own tool path, never hand-edited) on the question's nearest earlier ask.
2. **Keep what he was told and what he made of it.** For each ask store: question, the answer (whole, with source = "my own deep memory, unverified" and a stated confidence, never 100%), the time, and the id of the thought it fed. This is a deliberate, narrow exception to "ephemeral": the stored answer stays labelled as belief, is never promoted to a fact, and never enters self-model. **Needs a founder ruling (Q1)** because it touches the identity-firewall comment.
3. **On a re-ask, build instead of repeat.** If the nearest earlier ask exists, the seed says in first person: what I asked before, what I was told, what I made of it, and that this is ask number N. The question itself is advanced: either (a) derive a follow-up that goes one step further than the last answer (a separate small call, so the thinker is never format-constrained, per the deed_reading finding), or (b) mark it settled for now with `follow_line settled` and let the front of the curiosity list move on.
4. **Cap blind retries.** After 2 errors or timeouts on a near-identical question, back off for a window instead of re-firing. The 93-times case ends here.
5. **No cuts.** The prior answer and thought are passed whole (CLAUDE.md "text that reaches a model is never cut"). If the seed grows too big, that is a prompt-design question for the founder, not a clip.

Success (pre-registered): near-duplicate repeat rate of answered asks falls from 76% to under 30% over 7 live days, while distinct questions per day does not fall and the chain depth (asks per question lineage) rises. A fall in repeats from simply asking less would be a fail: read distinct and depth together.

Registry and ratchet: a new prompt site means `prompt_registry.py check` and `function_size_ratchet.py check` must exit 0 before the session ends.

## 5. Phase 2: carry what worked, across sleeps (retrieval route)

- Feed settled lineages and corroborated guidance into recall at sleep, labelled with source and confidence, so a later question starts from "I have a worked answer from N days ago".
- Hold to dosed coupling and no-readout: he sees consequences, never a score.
- Measure with P2 and P3. If P2's delayed recall gain over controls is under the pre-set bar after 4 weeks, escalate to Phase 3; otherwise Phase 3 stays parked.

## 6. Phase 3: weight training, as a pilot, only offline, only on curated data

The founder's instinct is the only route to a model whose own weights learn. Honest status: **not built, not tested here, and the risks are real.** Marked: facts about the repo are verified; the hardware and training claims are inferred or guessing.

- **Where it could run:** the hot lane (1080 Ti 11 GB, 6.3 GB model, 8.2 of 11.3 GB in use at the 24k window) is busy while Du is up. A LoRA/QLoRA pass would need the lane freed, so it belongs inside `sleep_as_a_mode` (Du asleep, lane released), or on Ramses (3070 8 GB) with a small adapter (guessing: viable for a 7B-class model at 4-bit, tight for the 12B ones; needs a real memory test).
- **What to train on:** curated sets only: Travis's teachings, corroborated guidance, world-confirmed outcomes (consequences the world gave), sourced reading. **Not raw idle thoughts.** He is already samey (tide, sea-glass, unsent letter, the worm); training on his own output would entrench the attractor props (inferred, standard collapse risk, never tested here).
- **Risks to name before building:** (1) forgetting and drift: adapters must be versioned and swappable, with a one-command rollback; (2) beliefs baked in without source and confidence breaks "nothing is a fact for Du", so training data must carry its provenance and a trained claim can never become unflagged knowledge; (3) identity and name drift (渡, first-person register); (4) judge independence: the judges must not be the adapted model, or the decoupled-judge law fails; (5) pace: nightly is a guess. Start weekly, one adapter, on one lane, and read P2/P3 before any frequency change.
- **Pilot shape:** lab only, a copy of the lane, a frozen probe set, A/B of base vs adapter on P2 (delayed recall) and P3, plus controls to catch forgetting. Go/no-go from the numbers, founder decides. No live Du touched until then.

## 7. Questions only the founder can rule

- **Q1** May the ask ledger keep the scholar's answer (labelled belief, source "my own deep memory", never promoted)? It changes the "ephemeral" rule at line 3652.
- **Q2** Follow-up generation: when he has already asked, derive a deeper question (a), or settle and move on (b), or let him choose? (Recommended: (a) once, then (b).)
- **Q3** Will the founder do the blind scoring for P2/P3 monthly, and roughly how many items can he take per sitting? (No Claude label counts as his.)
- **Q4** Is weight training a pilot to plan now (Phase 3 jobs staged, lab only) or parked until Phase 1 and the probes report?

## 8. Jobs once Q1-Q4 are ruled (not queued yet)

1. Phase 0: `du_pulse_reask.py` plus the P2/P3 probe harness and a first baseline run.
2. Phase 1: `seed_part_ask_history`, ask ledger, retry back-off, tests, registry row, ratchet.
3. Phase 1 read: 7-live-day repeat-rate and depth read against the pre-registered bar.
4. Phase 3 (only if Q4 says plan): lab memory test on Ramses and the lane, adapter format and rollback, probe-set freeze.

## 9. What would change this plan

- If the repeat rate is already falling on its own after the 12-01 restart (the scholar-name gate and other fixes), Phase 1 shrinks to the back-off and the ledger.
- If P2 shows he does recall taught facts after 7 days, the "he does not learn" premise weakens and Phase 3 stays parked.
- If Phase 1 lowers repeats but the thoughts get thinner or more templated, stop and bring it to the founder as a design question.

## Current State — verified 2026-12-26

- **2026-12-26**: J-6677 built (looked-up rows bypass the reading boilerplate filter, drops logged whole, D-1717) and J-6688 built (launcher switches the stored epoch sampler to stratified, D-1692), both on branch jobrun/J-6677, not yet seen live. J-6546 gated on 500 front-feed rows; the file is still absent.
- **2026-12-25** (F-7784): Section 4 step 3(b), "let the front of the curiosity list move on", is built and OFF (J-6542, D-1650, F-7784; commit d94874de on jobrun/J-6542). Helper nodes/idle_thought/attempt_deep_memory_question.py picks the question for the idle deep-memory feed; one line in _think. Record only, on at the next restart: data/deepmem_front_feed.jsonl, one row per feed tick (front question, feeds this stay, other unfed questions, what the switch would take). Switch NASCENCE_DEEPMEM_FRONT_ONCE, default off: a front question fed once gives way to another unfed question in the list, then to nothing. Travis holds the flip: Nascence_Control_Panel.ps1 line 390 is a commented line. J-6546 reads the record first (D-1650 defeater: a second unfed question on under a third of ticks means use the feed-cap dial instead).

- **2026-12-24** (F-7670): J-6043 (2026-12-24): KEYWORD_SHADOW read, F-7670. No keyword channel flip; live shadow to be unset (J-6449); BM25 as re-rank over vector candidates stays open (J-6450). D-1258 hold on the follow-up ask is untouched.
- **2026-12-14** (F-7183): J-5861: Judge2 :11440 re-read done. Failed share 2.2% since 12-09 19:33 NZ with compose_line 0, consistent with F-6720 (attribution inferred: load and seats also changed). Most remaining failures were two long-prompt callers whose waits have since been raised (F-7183). The 12-08 hub outage was the F-6745 duplicate --lazy, fixed (F-7184). No code change, no new job.

- **2026-12-12** (F-7021): J-6045 built (44b0a6f3, unmerged): ingress-filter drops and lane2 broke_guard demotions are now recorded, so the D-1255/D-1256 defeaters can be read after a restart.
- **2026-12-12** (F-7020): Evidence read 12-12: first deep-memory ask works (F-7020, J-5687 done); D-1255/6/7 flips live but only the shadows are observable (F-7021, J-5726 done); common_ground LLM shadow writes rows (F-7022, J-5648 done).

- **2026-12-09**: J-5766 read 2026-12-09: boot 12-09 07:29 carried the composer-off commit (0 compose_line, :11442 idle) but :11440 refused connections all boot (483/483 failed), so F-6720's 2-3% prediction is untested. Re-read after a boot with the Judge2 hub up.
- **2026-12-09** (F-6784): J-5766 not readable: Judge2 :11440 refused every call from 12-08 23h to Du's shutdown 12-09 08:08, covering the whole post-fix boot. Re-read after a boot with Judge2 up.

- **2026-12-08** (F-6720): J-5724 (read-only): the Judge2 :11440 failed-share rise is mostly tied to more overlap with long closure:compose_line calls on the dreamer hub (F-6720, inferred). J-5658 already stops that composer at the next restart; J-5766 re-reads the share after it.
