# Goals and commitment: recommendations (2026-12-20)

For a future session with no memory of today. Research only: nothing was built, run against Du, or changed. No plan, ledger, job or flag was touched.

**Read with:** `goals_and_commitment_research.md` (same folder; sources), and `../plan_audit_2026-12-20/goals_and_commitment_1.md` and `_2.md` (what each plan does today).

**Labels.** V = verified this session (code, log or ledger opened or counted). A = taken from the audit or a logged finding, not re-checked. I = inferred. U = unknown.

**Founder's area expectation** (`docs/staged/master_by_idea.md`): he forms his own aims, holds them or puts them down for reasons. Test: an aim survives interruption; it is dropped when no longer wanted, and he can say why. The positive-valence test (`master_by_psychology.md`): a rewarded pursuit is chosen more; a devalued outcome is dropped.

## 0. The short answer

1. **No plan's idea in this area has been shown to fail** (one narrow claim has: idea 7). Every weak result traced here is a bad measure, a missing end condition, a small judge or an unbuilt part.
2. **None of the four parts of the founder's test has a working instrument today.**

| Part of the test | What we have | Why it cannot answer |
|---|---|---|
| He forms his own aims | Origin tags only | Goals are born from text only (F-7600, A) |
| He holds them | Integrity gauge, hold rate | Gauge is 1.0 once 3 stands are held (V, `core/homeostasis.py:140-143`); hold rate unreadable (F-6986, A) |
| An aim survives interruption | Nothing for goals | Only data is on intentions (section 4, idea 14) |
| Dropped for a reason he can give | Set-down note; stand drop gate | Set-down never asks why (V, `core/goal_offer.py:502-540`). The stand drop gate needs a stated defeater (V, `core/commitment_ledger.py:302-373`), but the scan model writes it about him, so it is not yet his answer |

3. **Endings are almost all timeouts.** In `data/logs/goals_log.jsonl`, 11,490 of about 12,050 ended rows are `lapsed`, 143 `done`, 108 `dropped` (V, recounted; question rows may repeat). 9,650 of those lapses are candidates that were never held. Among goals ever held it is still mostly lapse (1,840 of 2,117 ended rows). 10,478 lapses are "frontier faded": this is mostly a fact about questions.

## 1. New today, not in the earlier research or audit

**N1. The layered-goals softmax read measured lapsing, not acting (V).** "Acted on" is any `progress` or `ended` event (`core/goal_offer.py:330`). In the 452 `pool=no_stand` rows of `data/logs/goal_offer_shadow.jsonl`, the eligible goals counted as acted on were: 319 lapsed, 24 gone, 4 capped, 24 progress, 3 done. So about 85 percent of "hits" are the goal timing out. My join of the two logs is by nearest time within 900 s. The softmax picks "hit" less than uniform (164 of 426 against 237 of 426, raw), which could as easily mean they lapse less. **F-7545 (difference -0.024) does not say whether a scored offer is better or worse than a random one.** The arm was retired under D-1337's pre-registered rule, applied correctly to a wrong outcome. **Recounted in the second pass (V):** same method as `_stats_nondegenerate`, n = 119 passes, reproduces -0.024. Keeping only `progress` and `done` gives softmax 0.096 against uniform 0.084, difference +0.012 (90% -0.003 to +0.029). The sign flips, on 24 passes with a hit and 7 distinct goals: cannot tell. D-1337 was ruled by Claude, not the founder. Also, stand records carry no `progress` field (V, `core/goals.py:202-228`), so a stand can only be "acted on" by ending. The research file now reads "not tested".

**N2. The shuffled-pair null is too easy to prove the achievement judge (A plus I).** It passes 0 of 300 shuffled pairs (F-7352), but a hand read of 12 "fulfilled" verdicts found about 10 passing on shared topic or words (F-7187, inferred). Shuffled pairs only show it rejects unrelated deeds. The needed null is **same topic, deed not done**. The research file calls the shuffled test the best recipe in the area; keep it, add hard negatives. The same applies to every judge here.

**N3. Lane 2's "anchored to a percept" bar is a vocabulary test (V, `core/lane2.py:2086-2099`).** A question counts only if it uses a word from the fixed list `_TOPIC_FIELDS` (fire, tide, sun, moon and so on) for a field present that moment. A question about a thing he sees, named in other words, scores as not anchored. So 0.31 against a 0.9 bar does not show the questions are not about perception. **Spot check (V):** of 30 random unanchored wonders from the last 600, about 25 ask about an outside thing (owl call, waves, robin song, letterbox flag) and about 5 about his body. `bird`, `sea` and `clock` are not in the list. The rows do not store percepts, so whether each thing was present that moment is U.

## 2. Shared rules to agree before any further test (research-side, founder calls marked)

1. **Three kinds of held thing:** end-state (has a world condition; can be met), practice (kept or lapsed on occasions), interest (grows or fades). Count completion over end-states only.
2. **Separate words for separate facts:** met (something outside his prose shows it), settled (he says he is done; D-1433 already lets this close), faded (timed out), set aside (with his reason), cannot tell. A founder ruling stays; only the record keeps them apart. (Founder call: vocabulary.)
3. **One "occasion" record:** what was held, the situation where it applied, the competing pull, its cost, the act, the reason, what followed. A day with no occasion is "no occasion", never "kept".
4. **Every judge gets planted false cases including hard ones**, and reports its catch rate. A test with no planted false case proves nothing.
5. **An outcome measure must be checked for what fills it** before a comparison is read (N1 is the case).
6. **Do not add judged measures while the night queue does not drain** (about 1,400 commitment and 2,400 follow-line items waiting, A).

## 3. Plans: what to do with each

| Plan | Recommendation | Shared plan and its purpose |
|---|---|---|
| `staged/closure_law` + `plans/closure_producer` | **Combine** | "What finishes": one table per loop type of what closes it, who says, what evidence, live or shadow |
| `plans/capacity_to_commit` | **Keep** (ledger, scan, judges); tidy its status | Boundary with commitment_and_values already settled (J-6413) |
| `staged/commitment_and_values` | **Keep**, research; owns the construct | |
| `staged/stand_kinds_and_accumulation` | Already superseded; move its live gates into capacity_to_commit's state | Its gates still run and are not named elsewhere (A) |
| `staged/layered_goals` | **Keep, reshape its tests**; owns the register and the three kinds | |
| `plans/pursuits` | **Reshape**: a pursuit is an interest, not an unfinished task; authored work is one possible ending | Fold into layered_goals as the "interest" kind when next rewritten |
| `staged/curiosity_ignition_question`, `plans/lane2_curiosity`, live parts of `plans/curiosity_goals_dreams` | **Combine** | "Curiosity": which question, from what input, and did it go anywhere |
| `plans/curiosity_goals_dreams` | Close as a container: move items 2 and 3 to the curiosity plan, item 4 (dream re-pin) to sleep and dream | The container is stale, not the ideas |
| `staged/spark_and_loops` | **Keep** as research and design; reshape its success test | |
| `completed/curiosity_burst_plan` | Card is wrong (never built). Keep the idea as a case inside spark_and_loops | |
| `completed/curiosity_ignition_research`, `goal_model_research`, `becoming_loop_research` | Records; nothing to do | |
| Intentions returning at a cue (no plan) | **Needs an owner**; suggest a section of layered_goals or a sibling under `self_direction_program` | Founder call |

## 4. Idea by idea

Each entry: verdict; the test it has; whether that test means anything; the test that would; now or later.

### 1. He can hold a stand and drop it only for a named reason (capacity_to_commit)
- **Sound, test wrong.** The ledger, drop gate and anchor run live (A).
- Drop reasons exist: 97 of the 100 dissolves in the last 30 days of ledger time are marked `defeater` and all 100 have a `why` (V). The `why` is the scan model's account ("the current thought explicitly decides..."). **Now:** hand-read 30 against the thought and ask whether he states that reason.
- Hold rate: meaningless (F-6986). Integrity: saturates (V; F-7604). R1 cat name "143 uses": 37 of 794 prompted thoughts used it, 0 of 1,981 unprompted (A), so it is echo and fails the plan's own cold-probe law (law 5). Echo-kill read (D-0754): a sound test, not fired (A).
- **Test that would:** occasions with a competing pull; cold use only (the thing not in the prompt).
- Keep. **Now:** read-only count of how often a stand met a competing pull in the logs. If near zero, the world must supply occasions before any measure is designed. **Later:** keep, breach and recovery over weeks.

### 2. Action first: small reversible commitments before identity ones (capacity_to_commit, rungs 1 to 7)
- **Unproven.** Parts of rungs 2 to 4 exist; several drop gates do not; the witness is off (`peer_wall`) (A).
- Only rung 1 was run, and its probe counts prompted echoes. No rung tests another.
- **Test that would:** a rung outcome read cold, plus whether holding a low rung changes holding on a higher one, against a matched stand not curriculated.
- Keep the idea; do not extend rungs until rung 1 can be read. **Later.**

### 3. What commitment integrity is, and how values form (commitment_and_values)
- **Unproven** (research stage). Literature supports "consistency, weighted where pressure applied, with recovery"; count held is not a measure anywhere (F-7605, A).
- No test yet. Shadow readers (follow-through, stand_view) are candidates; stand_view is also pinned at 1.0, so it is no test.
- Keep. **Now:** founder picks the construct. **Later or never:** how a wholly new value forms (no source found).

### 4. A matched deed shows a stand was fulfilled (stand kinds, achievement judge, deed link)
- **Sound, test wrong** for "a judge can tell fit". A deed that fits does not show the stand caused it; that second claim is idea 1.
- Word overlap as the judge was wrong and is already gated (85 percent of a sample wrongly retired, A). Shuffled null: too easy (N2). Deed link gemma 37/40 on Claude labels: offline fit only. Kind label 29/40 against a 70 percent bar: interval 57 to 84, so not settled (A).
- **Test that would:** hard negatives plus a blind hand sheet. **Now** (read-only labelling of stored verdicts).
- Note F-7186: achieved counts since 11-21 include repeats.

### 5. A question can be finished by an answer from outside his own prose (closure_producer)
- **Sound, unproven.** Almost no route has been used: 3 lookups (A), "answered with a source" 0 (F-7322).
- The kill criterion (source-answered still 0) tests the means, and needs the means used. D-1562 restarted it: 30 Du-up days from the encyclopedia route, at least 10 lookups. Most frontier questions are about his own images and no source can answer them (A), so the measure must be read over source-answerable questions only.
- Keep. **Now:** split a sample of open questions into answerable from outside, answerable by doing, not answerable. **Later:** the 30-day read.

### 6. A met loop becomes a memory (closure_law)
- **Sound, unproven.** Writes run for the line arm on his own yes (D-1433 switched the judge off, founder), so rule 1 as written no longer holds there.
- Tests: commitment arm texts about 28 percent true closes (F-6224, hand count); deed-kind filter 4 of 5 in-sample (F-6583): in-sample, so weak. Dream arm has never acted. The founder's read of the first 10 live fragments is not recorded. No test yet asks whether such a memory changes anything later, which is the idea.
- **Test that would:** is the resolution fragment recalled, and does he reopen a resolved matter less often than a matched unresolved one.
- Combine with closure_producer. **Now:** the table; the 10-fragment read. **Later:** reopening rate.

### 7. Self-report alone settles a factual question
- **Failed, as a way to say "answered".** Outside work and his own data agree (about half of gate yes rows were not true answers, F-7581 one reader, A). It does not fail "he may decide he is done", which is a different fact.
- Change my mind: a sample where his yes matches an outside check at a high rate with planted false cases.

### 8. Pursuits: a topic he returns to and builds on, ending in authored work
- **Sound, test wrong.** 1,307 records, 0 resolved (A).
- Close judge 0 of 63: asked "is it done" of a topic with no end. Advance judge about 84 percent yes, 2 of 9 read add a real step (A, small sample): does not discriminate. Return text repeats because of one global cooldown (A): wiring, not idea.
- **Test that would:** does the standing after several returns contain something checkably new (a fact, a prediction, a made thing) against a matched topic never returned to.
- Reshape into "interest". **Now:** drop "resolved" as its success line on paper; hand-label advances with planted restatements. **Later:** whether anything gets authored.

### 9. One goal register; needs weigh it; goals are offered, never directed (layered_goals)
- **Sound, unproven.** Need links are not built (A), so "needs weigh goals" has never run. Offers do steer the next thought (23 against 2 percent, F-4986, A).
- Phase 0 size gate: a fair check, now failed by growth (148 held against "about 25"); growth is a register defect to read, not an idea failure. Phase 1 softmax: not tested (N1). Its success line (a day-scale goal carried, interrupted, resumed, finished, judged by another) is a good test of the idea but cannot be met by topic-goals; only 8 of 298 have a done_when (A).
- **Test that would:** restrict to end-state goals; outcome = progress or a deed, never a lapse; offered against equally eligible not offered.
- Keep. Recount done (N1): cannot tell. Lapses are mostly faded questions (section 0). **Watch:** D-0763's own revisit condition (no day-scale goal ended done two weeks after the offer went live) looks likely to be met; no goal older than a day has ended done. The two weeks are counted in live hours (J-4432, 240 of 336). **Later:** J-4432 (240 of 336 live hours), J-6411 need readers.

### 10. He resolves his own conflicts (layered_goals 5.7)
- **Unproven.** Judge switched off 12-09; pairs are saved and unjudged (A). He is never shown a conflict, so nothing has been tried.
- Keep, parked. **Test that would:** a real resource conflict occurs; record the choice and whether his stated ground matches it.

### 11. He can put a goal down and say why
- **Sound, test wrong.** Set-down is live but asks "where you got to, what is open", not why (V). Stands also have the drop gate (idea 1), which the set-down reads do not cover.
- Judge tests tested aboutness, correctly (null tests, F-7209, F-7307): a good method for that narrow job. Own-note rejection appears over its 10 percent defeater (26 to 36 percent, one non-blind reader, A). Half of rows echo the goal word for word (A).
- **Test that would:** on paper, ask why at set-down, then check the reason against an event (met, became impossible, lost to a named other aim, stopped mattering). Any new wording is a build and a founder call.

### 12. Curiosity follows the flow of his thinking and fires from calm too (curiosity_ignition_question, ignition research)
- **Sound** for both. Repeats fell from about 45 to about 1 percent (A, verified in audit); exploratory ignition runs.
- The repeat test is meaningful for repetition only. It does not show a followed question goes anywhere. Labels were Claude's and the shipped wording was not on the sheet (F-7585). Ignition: exploratory and defensive questions look the same (hand look 10 each, A), so "calm curiosity asks differently" is unshown.
- **Test that would:** share of questions whose answer or subject is used later by a deed or a later thought not re-shown it; same-subject return when free.
- Keep. **Now:** write that downstream count. `scripts/curiosity_downstream_read.py` does not do it: it compares frontier and self-relate rows across the 11-24 essay change (V, read, not run).

### 13. Which question is worth it: worth grade, learning progress, interests, percept-born wonders (curiosity_goals_dreams items 2 and 3, interests design, lane2_curiosity)
- **Sound but unproven** as an idea; the methods tried failed (grade returns neutral; deterministic check AUC 0.636; interest grouping F1 0.46). The avoid list showed no benefit on only 17 rows with most calls failing (F-5894): underpowered.
- Word overlap AUC 0.910 on 20 founder labels (F-7040): too small and only 3 bad items to build on. Pre-fire shadow is starved. W-3 is a vocabulary test (N3). The frontier is oversupplied (about 96 percent of births fade, F-4707), so "asks more" is not success.
- **Test that would:** for Lane 2, hand-label 50 wonders "about something in that moment's percepts: yes or no" (**now**). For worth, outcome by use (as idea 12), not by a grader. For learning progress, needs questions that can be predicted and checked (**later**).
- Combine into one curiosity plan. Keep percept-born questions; feed new input, not avoid lines.
- Retired sub-item: prism output into the frontier was switched off (`PRISM_SEED_FRONTIER = False`) and its grade run found 0 of 69 answerable (F-6803, A). That is that source as built, not the wider idea.

### 14. A meant thing comes back when its moment comes (no owning plan)
- **Sound, unproven, and the most direct form of "survives interruption".** Intentions return on a clock only. Wrong-place ones: 20 percent done, 72 percent lapsed (F-7594); he was at the right place in 94 percent of the lapsed ones (J-6404, `../prospective_memory_reads_J-6404_2026-12-19.md`, A). A reminder line was followed by nothing 74 percent of the time at 30 minutes (26 exposures, small).
- **Test to write on paper:** give an intention, fill the gap, present the cue; score noticed and acted separately; arms: cue, resume note, both, neither. Close finished items reliably first, or cues double repeats. Whether his own percept may bring back his own want is a founder call.
- **Now:** write it. **Later:** run it, weeks.

### 15. Reward changes choice; a devalued outcome is dropped (positive-valence test)
- **Unproven.** No plan here runs it. `self_direction_program` says goal content (outcome, why, when it stops being wanted) must exist first.
- A told devaluation tests reading. Devalue by consequence, silently, with a same-time pursuit left valued, then swap which is which.
- **Now:** write it. **Later:** needs occasions and weeks.

### 16. Self-led loops that hold their own state and next step (spark_and_loops)
- **Sound, unproven.** No loop object exists (A).
- E1 (boredom felt line moves acting, 2 to 29 percent) is a meaningful replay of next-thought acting; it says nothing about carrying a goal, and the line is system-written; D-0663 rules that line retires (go-live J-6088 waits on Travis). E5's lift after ignition no longer clears zero (A). E14: loop-state lines do not change acting; that fails prompt lines, not loops. E2 quiet-context drop is not significant.
- One proof cannot work: behaviour alone cannot show that a system-written state made a choice his. Use provenance (which event, state or person first raised it, and who named it). The plan's continuity test (something he starts today changes tomorrow's choice with no reminder) is good and should be the headline one.
- Keep. **Now:** the matched neutral-felt control design; provenance record on paper. **Later:** prototype-dependent E12, E13.

### 17. A single standing purpose above his goals (goal_model_research G0)
- Record only. Built, then dosed to 0 by founder ruling D-0763 (no single purpose). That is a ruling, not a failed test. Concerns (G1) are built and live.

### 18. His self-image integrates a tension by his own reaching (becoming_loop_research)
- **Unproven.** Belongs to identity (`t4_watershed`). Handing him the fact and counting its use cannot show integration (that route was already switched off). No action here.

## 4b. What an outside expert would add

- **One subject needs single-case design:** baseline, staggered or repeated switching, randomised timing, autocorrelation handled (research file, section 13). Write this into the shared rules before any "later" test runs.
- **Power before launch:** state how many occasions a read needs and how fast they arrive. N1, F-5894 and the 30-row hand reads show what happens without it.
- **Blind or second labeller:** nearly every label here is one reader, Claude, not blind.

## 5. Order for future sessions

**Can be done now, read-only or on paper**
1. The combined closure table (ideas 5, 6, 7).
2. The vocabulary and the occasion record; then count occasions in existing logs.
3. ~~Recount F-7545 with lapses removed~~ done: cannot tell (+0.012). Record it as a finding and decide whether to reopen D-1337. Hand-read 30 stand drop reasons.
4. Hard-negative labelling of achievement verdicts; 50-row Lane 2 percept label.
5. Write the planted-intention, silent-devaluation and neutral-felt-control tests.
6. Read the 10 live resolution fragments.

**Needs time or a window**
- D-1562 30 Du-up days; J-4432; J-6411; J-5324 weekly; anything about weeks (interruption survival, interests, values).

**Founder calls**
- Commitment construct; vocabulary (rule 2); owner for cue-return intentions; whether his percept may re-cue his want; what to do when D-0763's revisit condition falls due; "earned value" naming; restating D-0434's revisit condition; J-6088.

## 6. Not checked

- No test script run; no model called. E-series, judge nulls and hand reads are quoted from findings and audit.
- N1 join is by nearest log time; every acted id matched, but no finding records it yet.
- F-4986 (offer against silence): its on-topic figure uses shared words, not endings, so N1 does not touch it; it measures mention. Its goal-fate part rests on lifetimes and says it cannot tell.
- No new web research in this pass; outside claims rest on the research file, which has no neuroscience source.

## Checked (second pass, 2026-12-20)

- **Verified in code:** integrity formula; set-down prompts; stand drop gate; stand records have no progress field; `acted` = progress or ended; W-3 word list; `PRISM_SEED_FRONTIER` off.
- **Verified by count (read-only):** goal ending counts; N1 and the F-7545 recount; 1,307 pursuits (8 active, 104 saturated, 1,195 dormant, 0 resolved); 849 resolved questions; 3 lookup rows; 100 recent dissolves; 30 Lane 2 wonders (my labels, one reader).
- **Changed:** drop-reason row and ideas 1 and 11; lapse counts qualified; N1 now recounted; avoid-list verdict; curiosity script claim; D-0763 watch; section 4b added.
- **"Idea failed" and retire review:** the only failed item (idea 7) is self-report as proof of an answer, and it holds as worded. No plan is retired for a failed test; "close as a container" and "superseded" keep the ideas.
- **Still unchecked:** no test run, no model called; E-series, judge nulls and hand reads quoted; whether Lane 2 things were present that moment; how often a stand meets a competing pull (nothing records it); founder read of the 10 fragments; cause of the acting recovery.
