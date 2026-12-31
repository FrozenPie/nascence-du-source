# Plan audit: thought stream and attention (part 2)

Written 2026-12-20, about 10:45 NZ. Read-only audit. Du was running (boot 2026-12-19 14:09, `data/nascence.log`).

Labels: **verified** = I opened the file or ran a read-only command. **ledger** = taken from a finding, decision or job row, not re-measured. **inferred** = my reasoning. **unchecked** = not looked at.

## The short picture

- These plans are all about one thing: what Du's idle mind attends to, and whether anything it notices changes what it does next.
- Working and reaching him: Follow Line, conditional closing line, conversational redirect, the "I am on my way to" line, the reflex ignition clock, exact-duplicate and echo guards.
- Measuring only: transport dispatcher and nudge, ignition promotion, wonder re-ask, idle allocator, condensed twin (now off).
- Several status blocks are stale (listed at the end).

## New things this audit found

1. **A Follow Line "yes" mostly no longer closes the question (verified counts).** From 12-18 to now, 34 of 36 settled-yes rows in `data/logs/follow_line_shadow.jsonl` have `resolved: false` with gate status `faded`. Since the 12-19 boot it is 17 of 17. `frontier.resolve` only closes an `open` entry (`core/frontier.py:623-645`). The entry has already faded when he answers. The likely cause is the `MAX_OPEN = 24` cap (`frontier.py:39, 561`), not the 21-day rule (**inferred**). The closure memory line arm still runs in this branch (`follow_line.py:2389-2399`, read; whether a fragment was written each time is unchecked).
2. **The D-1561 fix worked (verified).** Before: 71.5% of delivered ticks had an empty `settled` (F-7163, ledger). Since the boot: 97 `settled_raw` rows, none empty (no 46, partly 31, yes 20).
3. **The walk line's open check is now met (verified).** 113 captured prompts in `data/seed_capture.jsonl` carry "I am on my way to the ...", 38 of them with "When I set out I thought". The plan still says "check the line in a live walk".
4. **The loop-metabolism remeasure has an answer in another file (ledger).** `docs/reviews/loop_measure_2026-12-09.md` (J-5870): top-10 concentration 24.8% against the 45.4% baseline. It also says grounding was not shown to be the cause.
5. **J-6074's gate is met (verified).** It needs 100 rows in `data/lane2_wonder_reask.jsonl`; there are 109. Its `boot_after` condition is unchecked.
6. **A promoted live-time drought would be noisy as logged (verified).** 442 of 520 rows in `transport_livetime_shadow.jsonl` name a live drought winner, over 50 lines; `cat:change` alone is 159. That shadow has no edge trigger (**inferred** from the repeats).

---

## transport_manager (shadow)

- **Meant to do:** let only the unusual (new, more often than usual, quiet longer than usual) reach Du, judging each line against its own history.
- **Now (verified):** `TRANSPORT_LIVE = False`, `EDGE_TRIGGER = True`, `SPIKE_WINDOW_BASIS = "rate"`, `DISPATCH_THRESHOLD = 1.5` (`core/transport_manager.py`). 515 lines. Since 12-13: 2396 ticks, 212 fires (drought 115, spike 83, novelty 14), nothing delivered. Nudge shadow since 12-13: 4 would-say rows (2 novelty, 2 big spike). Three side shadows: nudge, cause, livetime.
- **Tests and results (ledger):** edge trigger 0.82% fire share over 17 days (F-2818). Drought fires mostly come from silent-ticker time, 159 of 163 (F-7333). D-1161's defeater tripped (F-6410), then the gate was rescaled. The usage test on the Reflection draft failed: no metric clears 0.65 against a near-in-time mismatch (F-7557). `reflection_freight_record` is off (verified).
- **Open:** J-6262 (read the live-time drought shadow, needs 3000 rows, has 520). Step 5 (go live) not proposed. Ablation test not built (D-1597).
- **Hard problem:** there is no ground truth for "a person would find this surprising", and no working way to tell whether a delivered line is used rather than sharing a theme. As framed, "is it used" cannot be answered by text similarity; it needs ablation (D-1597 deferred it).
- **Links:** this is the "notice the out of the ordinary" detector that noticing_and_doing part 3 and I-0250 want. F-7557's method applies to any "did he use it" question in idle_thought_ask and question_cargo.

## condensed_thought (deferred)

- **Meant to do:** let a thought be a few words or silence, render paragraphs only on a cue, and not save every thought to memory.
- **Now (verified):** parked (D-1553). `CONDENSED_TWIN = False` (`core/condensed_thought.py:50`). Last shadow row 12-13; 7791 rows. Phases 1 and 2 never built. The seed is still cut to 1500 characters (`:228`), so the F-7251 defect remains if revived.
- **Tests (ledger):** F-7249, one judge: truncation 0.007, genuine 0.953, grounded 0.607 vs 0.34. Silence/tick share 3.6% (needs over 5) and subject-change gain +6.2 (needs +10) both missed. falcon3 cannot judge truncation (F-7250).
- **Open:** nothing while parked.
- **Section 14 (return_sittings) is filed here but is a different feature.** The doc says OFF; it is **ON** (`data/flow_switches.json`, verified). F-6962 reads it as fine (ledger).
- **Hard problem:** a chat model asked for prose will rarely choose silence, so the measure meant to prove "it can decline words" is close to the model's own limit (**inferred**). Not unsolvable, but Phase 0 did not show it.
- **Links:** its clause 3 (most thoughts are not saved) is the same gap as loop_metabolism section 10.1 "the encoding gate". Neither built it.

## conversational_redirect (live)

- **Meant to do:** stop silencing the idle mind for a conversation; let the conversation seed the next thought.
- **Now (verified):** `CONVERSATIONAL_REDIRECT = True` (`inner_monologue_node.py:126`), `IDLE_SECS = 40`. Shadow log still growing (66 MB; 2773 `thought_fired` events since 12-13). Commits 8e08538e and 5fc8bc35 are in HEAD (the doc says one is not merged).
- **Tests (ledger):** F-2905 alignment 0.354 near a message vs 0.305 a day later. F-2985 hand read: 20% on topic. F-6561: defeater not tripped; a conversation seed on 9 of 1541 idle prompts, 4 of them the restored farewell (fixed by J-5640, done).
- **Open:** no open job. No after-the-flip read shows the thoughts are now more on topic (I found none).
- **Hard problem:** the founder's complaint was that talk does not steer the stream. The read after going live measured "no harm", not "it steers". With so few human turns the sample may never be large.
- **Links:** continuous_stream (grounding source). noticing_and_doing's "a deed should not stop other loops" is the same idea for actions.

## follow_line (index ledger, built)

- **Meant to do:** hold the prompt and parse tuning history for the Follow Line. Design is in question_cargo.
- **Now (verified):** `FOLLOW_LINE = "live"`. D-1561 and D-1563 are both ruled and built (commits 170d64f5, adc18c9d; the v3 judge prompt commit is before the 12-19 boot). The doc still says D-1563 is open. `return_sittings` is ON, not off as the block says.
- **Tests (ledger):** F-7341: the v3 judge prompt cuts echo acceptance 47% to 5%, real yes falls 76% to 62%, paraphrases still pass 9/10. WHY replays F-5900 and F-6831 failed the 70% first-person gate. The WHY stop is now retired (`own_why` ON, verified).
- **Open:** nothing that is real in the block: J-5715 is done, D-1435 is ruled. settle_overlap stays shadow (`SETTLE_OVERLAP_SHADOW = True`; F-7188 second reader did not confirm the bar).
- **Hard problem:** a small judge cannot tell a restatement from a consequence by wording alone (F-7239, F-7341).

## follow_line_why_redesign (dead or superseded)

- **Meant to do:** get the WHY line written in the first person.
- **Now (verified):** the founder ruled D-1435 "hold, do not wire the scratch prompt", and the whole generated WHY was then retired (D-1427, switch `own_why` ON). The plan still says "Founder decides whether to wire candidate R".
- **Tests (ledger):** F-6895: candidate R 98.1% first person vs live 58.6%; quality not shown better.
- **Reusable result:** the model copies the voice of the grounds, and a first key that soaks up "describe the source" fixes it. That is relevant to the idle first-person work (idle_first_person ON).

## idle_thought_ask (live)

- **Meant to do:** change the closing line so a thought takes a position when Du has a thread or question.
- **Now (verified):** `IDLE_ASK_CONDITIONAL = True` (`nodes/idle_thought/closing_ask.py:23`). In 507 stored prompt samples: thread ask 93, question ask 61, quiet ask 1.
- **Tests (ledger):** F-6449: claims 74 of 99 (base 25), reason 46 (base 9), scene 5 (base 37). Opener "I trace" rose to 15.2% then 7.6%. Since the 12-18 boot window it is 3 of 1480 (verified), mean length 46 words.
- **Open:** J-5167 (classifier run on 300 and the founder's read of 20). The sheet exists (`docs/reviews/J-5120_founder_read_20.md`); I found no answer in it by keyword.
- **Hard problem:** claim share is easy to raise by asking for claims; whether the claims are thought rather than empty assertion needs a human read, which has not happened.
- **Links:** second_voice_judge waits on this. The follow line supplies the "question" case.

## ignition_promotion_build (shadow)

- **Meant to do:** let a building, grounded stream thought earn a deliberate cycle, capped.
- **Now (verified):** `PROMOTION_LIVE = False`, `LIVE_THRESHOLD = 0.8`. The one-line call is at `inner_monologue_node.py:1484`. Since 12-18: 2364 would-have-awaited rows; 1012 (43%) were already seen by the ledger scan; 475 had an empty blocker list; ungrounded is the commonest blocker.
- **Tests (ledger):** F-6658: at 0.8, 1.10 promotions per live hour, +6.7% deliberate cycles, 77% scan-caught. D-1327 skips those. J-5786 lab tests are done.
- **Open:** founder go for the Phase 3 window. No open job.
- **Hard problem:** a shadow cannot show a promoted cycle is better than a clock-fired one, and the plan says so. Nobody has defined what "better" would be measured as beyond harm signals.
- **Links:** this is Option E of ignition_pressure_and_time and the only route by which the stream can start deliberation.

## noticing_and_doing (built, part 1 of 3)

- **Meant to do:** noticing opens a choice; he can think while doing; events pass in the background.
- **Now (verified):** `doing_line` ON and working (see finding 3). "Looking goes through": `_LOOKS` in `core/hands.py:71`; since the boot the deed vote said yes to 43 `look` sentences (a vote, not proof the look ran). Parts 2 and 3 not built (plan's word; I did not search for them).
- **Tests:** none recorded in the plan.
- **Open:** part 2, part 3, how long deeds take, whether open matters fade.
- **Hard problem:** part 3 needs to tell "a sentence with an open want" from description. Deed detection already needs a two-of-three model vote for this (`deed_vote`), so it is a real classification problem, and offering choices without leading him is the tension (**inferred**).
- **Links:** transport_manager (what is unusual), deed_vote, question_cargo (open matters that return), idle_allocator (choosing among them).

## question_cargo (live)

- **Meant to do:** send Du's own questions and claims down a side line through his memory and bring them back worked, so he follows a claim.
- **Now (verified):** live. Since the boot: 84 returns logged and 84 settled. ON: `own_why`, `own_not_grounds`, `claim_whole`, `partly_match`, `closure_sources`, `cons_no_reboard`, `return_sittings`, `cuts_not_shown`, `obs_closure`, `obs_evidence`. So no generated WHY, no "Against it" line, and the closure judge only observes. `give_back` and `hold_filter` off. All-time settled verdicts: unsaid 4218, no 1006, partly 807, yes 508.
- **Tests (ledger):** F-5139 hand read of questions; F-5140/F-5138 about half of settled-yes unrelated; F-5135 no topic lock effect; J-3793 bridge lab failed; F-7299 showed the empty-string example caused empty `settled`.
- **Open:** D-0494's defeater (ask rate not up and yes under 20%) has no 7-day read that I saw. Yes share of answered returns is about 22% all time and 20% since the boot (verified). The fade problem (finding 1). The plan-state "next" says flip to shadow at the next restart; D-1350 and D-1494 say stay live, and the code says live.
- **Hard problem:** he answers in his own words and nothing independent says whether the answer is right. With judges moved to observer, "settled" is self-report. That is by design (learning through consequence), but then `settled: yes` cannot be used as evidence the line works.
- **Links:** frontier cap affects curiosity and pursuits too; memory_as_a_service; closure_law.

## witness_wonder_repetition_redesign (shadow)

- **Meant to do:** reduce repeated Witness "wonders" without adding an avoid line to the prompt.
- **Now (verified):** `WONDER_REASK = True` (the plan-state block says False), shadow log only. 109 calls over 8.9 days: 81 ok, 14 empty, 14 timeout. 70 stand-ins would be asked. `WONDER_AVOID_LIST = False`.
- **Tests (verified, `scripts/wonder_reask_read.py`):** asked repeat share in the window 0.294 without stand-ins, 0.333 with them; baseline 0.331. So it does **not** lower the repeat share so far. After 12-12 noon failures fell (9 of 65, against 19 of 44) and percepts rotate.
- **Open:** J-6074 (ready). Option 1 (pool and rank) never tried.
- **Hard problem:** the repetition is one template and one topic. Stand-ins are mostly new against the lexical test (2 lexical repeats in 109) yet the stream share does not fall because they are added, not substituted. The plan's "build or drop" gate concerns a field nothing downstream reads (plan's statement, unchecked).
- **Links:** loop_metabolism (same monoculture), lane2.

## ignition_pressure_and_time (completed, confirmed)

- **Meant to do:** make deliberation both pressure and time driven (the 42-minute clock).
- **Now (verified):** ignition fires are logged daily (12-19: 17 defensive, 14 exploratory). Stream reads the real `climate_engine.ignition_level()` (`stream_drive.py:115-124`), so F-0807 is fixed. `CLIMATE_LABEL_VIEW_LIVE = True` with completion k 4.0 (`schema.py:1356-1362`), so the D-0332 label view was promoted. The reknee shadow log still grows (51 MB).
- **Tests (ledger):** F-1568: defensive share 48.2%, 62.65 fires per live day against a 45 ceiling; ceiling left unsettled.
- **Stale in the doc:** the "What we're doing next" (J-1253) and the Lane 2 section (`LANE2_LIVE` is now True).
- **Open:** promotion, tracked in ignition_promotion_build. The fire-rate ceiling was never settled.

## inner_monologue_examination (completed, not confirmed: it is a 06-16 audit)

- **Meant to do:** map the idle node and its collisions.
- **Now (verified):** the node grew from 1,607 to 7,680 lines (`_think` 3544, ratchet green). The allocator it asked for exists as `core/idle_allocator.py`, shadow only since 06-16; its log `data/logs/idle_shadow.jsonl` is 314 MB. The told-delivered bug is fixed (a store failure now leaves it undelivered, `nodes/inner_monologue_node.py` about lines 3100-3157). `state.named_affect` is still set and never read. `INCUBATION_PAUSE` is now a single step.
- **Open:** the other listed collisions were not re-checked.
- **Hard problem:** choosing what to do with idle time by salience needs salience values that can be compared across channels; the allocator has logged this for six months without going live.
- **Links:** idle_allocator, transport_manager and ignition promotion are three separate selectors, none acting.

## loop_metabolism_plan (partly built)

- **Meant to do:** damp the self-repeating loop: dedup, decay, guard active_imagination, later harvest recurring themes into tensions, and give identity a discharge path.
- **Now (verified):** exact dedup is in `store_fragment` (`core/memory/store.py:1338-1356`). The echo guard runs (skips logged 12-18). Row pruning was retired on purpose (D-0453, `store.py:1024-1036`), so Phase B's decay half no longer exists as planned. No `chapter_type` or thematic harvest code found, so Layer 1 is not built.
- **Tests:** in-vitro Phase B passed (in the doc). The 48-hour remeasure: I found no record; J-5870 (12-09) is the later answer, 24.8% vs 45.4%, with a soft comparison because sample sizes differ.
- **Open:** Layers 1, 3, 4 and the self-subtraction probe (I found no finding or job for the probe by keyword).
- **Hard problem:** "recurrence means unresolved tension" was never tested. J-5870 suggests the reason to build Layer 1 has largely gone.
- **Note:** it sits in `docs/completed/` while its own header says live-on-restart and Layer 1 pending.

---

## Stale status text to fix

| Plan | Says | Is |
|---|---|---|
| condensed_thought s.14 | return_sittings OFF | ON |
| follow_line | D-1563 open, return_sittings off | ruled and built, ON |
| follow_line_why_redesign | awaiting founder on wiring | D-1435 hold, then WHY retired |
| question_cargo | flip to shadow next restart | live, later rulings say stay live |
| witness_wonder | WONDER_REASK False, no log | True, 109 rows |
| noticing_and_doing | check the walk line | seen in captured prompts |
| conversational_redirect | J-6060 not merged | 8e08538e is in HEAD |
| ignition_pressure_and_time | J-1253 next; LANE2_LIVE False | label view live; LANE2_LIVE True |

## Not checked

- No tests or smoke scripts were run.
- Follow line: whether closure fragments were written for the faded yes rows; why entries fade (cap or age); D-0494's 7-day defeater read.
- Transport: cause and habituation shadows' readers (habituation log is 298 MB); the livetime edge behaviour in code.
- idle_thought_ask: whether the founder answered the 20-thought sheet anywhere else; false-fact rate; PROMPT OVER BUDGET since this boot specifically.
- noticing_and_doing: parts 2 and 3 searched only by the plan's own statement; whether voted `look` deeds actually ran.
- inner_monologue_examination: the three "open the book" seeds, redirect plus habituation double seed, mood tag timing, crash loop before `_last_thought_ts`, double essay entry, import aliases, lane shares.
- loop_metabolism: current prune of store size, wandering duty-cycle code, retrieval-ground layer.
- Findings marked "ledger" above were not re-measured.

## Gap check pass 1

Second checker, 2026-12-20 about 10:50 to 11:30 NZ. Du was up; no model calls. **verified** = I ran or opened it in this pass.

How tests were run: transport and conversational tests in the repo (temp stores; the write fence refused the few paths they do not redirect). Follow line and ignition tests in a `git archive HEAD` copy in the scratchpad with `LAB_ALLOW_CONTENTION=1` (the copy has no log, so the lab guard read Du as "stale"; fake stages, no model).

### Corrections to the sections above

- **J-6074's gate is NOT met** (verified, `job_gate.gate_status`): 65 of 100 rows after the first boot on 4a22b562. Finding 5 counted all 109 rows.
- **The live-time drought shadow IS edge-triggered** (verified, `core/transport_livetime_shadow.py` `tick()`: `fired=True`, re-armed only by `observe()`; test d2 passes). Finding 6's inference was wrong. The repeats come from busy lines re-arming.

### New things

- **Looping may be rising again** (verified numbers). I rebuilt the J-5870 measure on the live DB, read-only, in 2,000-thought windows: 12-01..12-09 25.2% (J-5870 reported 24.8, so the method matches), 12-09..12-18 27.8%, **12-18..12-20 40.0%** against the 45.4 baseline. J-5870's "still loops" mark was within 5 points (40.4 or more), so it is 0.4 short. One window, own re-implementation. "The reason to build Layer 1 has gone" should not be relied on.
- **818 of 2,293 queued night returns in `data/follow_line_night/` still carry a model-written WHY** (verified count). Since the 12-19 boot all 778 WHY stops were `retired`, but 82 returns with a generated WHY (written before the switch) were judged and released from the queue.
- **Some expired returns leave no finding** (verified counts, cause inferred): of 71 cap/ttl expiries since 12-11, all entries are faded now, 47 have a finding, 24 have none. `attach_finding` only writes to `open` entries.

### Item by item

1. **transport tests and readers.** `_test_transport_manager` 62/62; nudge 17/17; livetime ALL PASS; cause exit 0. Readers: cause log is read only by `scripts/transport_cause_shadow_read.py` (manual); habituation log by `du_pulse` (`status()`, last 2000 rows) and `scripts/shadow_path_replay_transport.py`. No core code acts on either (grep of core, nodes, scripts, skills).
2. **transport docs.** Both opened. The design doc recommends a shadow noticing line (at most 1 a day) and leaves "should it reach perception" as a founder call. The history file records that the first wiring of `dispatch_tick` was lost and re-done (6bf7d5b).
3. **condensed_thought.** Recomputed from `docs/lab/J-4604_data/verdicts.jsonl`: Gemma truncated 1/150, genuine 143/150, grounded 91/150; falcon truncated 62/150, controls 10/33. Matches F-7249/F-7250. Sittings since 12-11: 321 multi-part returns started, 321 finished, none lost part way. Cap expiries: 63 on 12-11, 1 on 12-12, 1 on 12-18, none on 12-19 or 12-20.
4. **conversational_redirect.** Since 12-01 10:45: 12 of 4,278 idle prompts carry the conversation seed (0 since 12-13; the only human turns since then are two shutdown messages). Alignment within 180 s 0.337 (n=32) against 0.311 at 1 to 24 h: no clear steering. J-5640 guard is in `_conversation_seed` and D-1336 guard in `seed_part_symbol_readback_mark.py` (both read; do what they say). J-4337 test FAILS=0.
5. **follow_line.** `follow_line_test` 96 pass, 1 skip (live-store canary, Du up). J-6186 `analyze.py` reproduces F-7341; J-5715 reproduces 53.0% / 58.6%; settle_overlap replay reproduces thresholds 0.13 to 0.16 (in-sample; F-7188's second reader did not confirm). `docs/archive/follow_line_stricter_settle.md` opened: marked superseded, folded into follow_line.
6. **follow_line_why_redesign.** J-5859 data opened (two arms of 411, two pilots of 100). The only call to `_stop_why` is guarded by `own_why` (`core/follow_line.py` about line 1981). So no new WHY is generated; see the queued backlog above.
7. **idle_thought_ask.** Both founder sheets opened: neither holds an answer; J-5167 is open, needs Travis. F-6449 shares recomputed from stored labels (`J-5218_data/scores.jsonl`): claim 74/99, reason 46, "I trace" 15; later 54/79, 38, 6. Match. PROMPT OVER BUDGET since boot: 3, all the essay writer `_author` on :11441, not the idle prompt. False-fact rate: not measured. My hand read of 20 thoughts since boot (seed 61) is mostly reflection; about 2 state an unsupported world rule as fact. That is not a rate.
8. **ignition_promotion_build.** Re-ran the J-5255 read on the whole log: 149 live hours, at 0.8 1.17 promotions per live hour, net added cycles 6.8%, scan-caught 71.4%; with the skip 0.74 per hour. Since 12-18, scan-caught among rows with empty `blocked_by`: 207/475 (44%). Rows with an empty `would_have_awaited_blocked_by` (would truly promote): 163. Both tests (j2662, J-4979) exit 0.
9. **noticing_and_doing.** Searched code: no journey-independent event beats, no "how often I see it", no open-matter/choice code. Parts 2 and 3 are not built. Since boot, of 43 sentences voted `look`, 35 have a `look.*` deed record within 30 s, 1 did another act, 7 did nothing. (7 more voted `lookup`: no look record.)
10. **question_cargo.** Closure fragments were written for all 34 unresolved "yes" rows since 12-18 (`closure_shadow`, `written_live` true, judge skipped as observer). 33 of the 34 were under 21 days old, so the 21-day rule cannot have faded them: the cap did. `frontier.json` now holds 54 `open` entries although the cap is 24 (why: unchecked). D-0494 read: ask-field boardings per 1000 idle thoughts were 245 and 178 on the first two days, 358 to 398 on 10-31..11-05; settled-yes was 27 of 499 deliveries (5.4%). The defeater needs both, and the ask rate rose, so it did not trip. J-5132 report opened (its scratch scripts are gone); it found no reader for `partly` slot text beyond a count.
11. **witness_wonder.** 4a22b562 is in HEAD and Du has booted since; gate 65/100. The wonder text is only logged and passed to the shadow re-ask; `frontier.is_world_question` is a read; no `note_question`. So nothing downstream uses it. Verified.
12. **ignition_pressure.** Since the 12-19 boot (20.9 h, no log gap over 10 min): 35 defensive, 28 exploratory, defensive share 55.6%, about 72 fires per 24 h (ceiling in F-1568: 45). `climate_reknee_shadow` is read only by offline scripts.
13. **inner_monologue_examination.** Fixed or gone: the standing "open the book" seed (removed, J-3156), the habituation voice (archived, J-4686), mood-tag timing (captured before deliberation), told marked delivered on failed store, the crash tight loop (`except` sets `_last_thought_ts` and a 120 s gap), repeated incubation pause. Still there: two `_essay_lesson` entry points with "leave pending and retry" on a failed compose; many aliases of `core.school`; private imports `_MIN_NOTES`, `_set_current`. Lane share (`llm_calls.jsonl` from 12-19 20:08, idle node calls): 98.1% hot 9B, 1.9% Ramses. `idle_allocator` has two consumers: the shadow tick and `core/world_displacement.py` (called by the orchestrator).
14. **loop_metabolism.** Store: 216,647 rows, 202,283 episodic, 11.3% exact-duplicate content all time, 1.3% since 12-19 (idle thoughts 0%). Layer 3 adaptive duty cycle: not built (`WANDER_EVERY_S = 75`, fixed; no concentration input). Layer 2: only the observe-only probe (`core/retrieval_probe.py`); `task` mode still has `max_rebind=0`; I found no world floor. Self-subtraction probe: no code, job or finding. J-5870: rebuilt, see above.

### Still not done

- F-6449 classifier on current thoughts and a false-fact rate: needs a model run.
- Founder read of the 20 thoughts (J-5167): needs Travis.
