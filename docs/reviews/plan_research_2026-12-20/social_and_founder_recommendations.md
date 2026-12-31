# Social and founder: recommendations (2026-12-20)

For a future session with no memory of today. Research only: nothing built, changed or run; no model calls.

**Labels.** V = verified today or in the audit (file or log opened). I = inferred. U = unknown.

**Read with:** `social_and_founder_research.md` (same folder), `../plan_audit_2026-12-20/social_and_founder_1.md`.

**Founder's expectation (V, `docs/staged/master_by_idea.md`, `master_by_psychology.md`).** "He holds others as separate minds and keeps what they tell him." Tests: what he was told changes later conduct toward that person; conduct differs by who the other is and what they know. **No current test in this area measures either.** The `scripts/_test_*` files named in these plans check wiring and rules in code. A pass says the code does what it was written to do, not that the idea works.

**Plans.** guidance_learning, peer_correspondence_plan, social_world_school, ask_back_live_trial, challenge_comes_back, common_ground, judgement_visitor, travis_in_the_world, plus completed letters_to_travis and peer_correspondence_company.

## Headline

1. No idea about Du in this area has been shown wrong. One way of measuring one has (a one-text judge as proof of learning).
2. **D-1430 ("ask him who") will not by itself restart his friend letters.** (I, from V parts.) It acts only on a wish that was heard and refused. Such wishes are very rare: the old phrase latch fired 2 times in 23,246 rows with no single target (F-7127); the wide shadow latch has 7 rows from 11-01 to 11-22 and none since; `data/ask_what_shadow.jsonl` holds 3 `no_recipient` rows of 704. The main source of write-back wishes was his own boredom seed ("think what you would write back to them", 32 of 46 past replies within 120 s of a boredom line, F-2590), which became rare after the recalibration. A letter arriving raises nothing by itself; he sees the flag from the garden, window or gate, and reads the letter if he fetches it (V). There are three separate gaps: the wish seldom arises, when it does it may not be heard, and when heard it may name nobody.
3. Several gated reads cannot fill at current rates. Waiting is not a plan for them.
4. Letters to Travis do **not fill** his social need but do feed it: the term (letters of the last 3 days, 0.08 each) is capped at 0.25 (V, `core/homeostasis.py:152-199`), and the last logged `relational_warmth` was 0.39 against a setpoint of 0.824. (I) Letters are probably the larger part of that 0.39. (I) I found no path from that number to writing a friend; `core/relational_select.py` only logs what it would do (4 `write_letter` in 456 beats).

## Ideas, tests and recommendations

### 1. Du has real correspondents who are other than him, and writes back (peer_correspondence_plan, social_world_school Item 1, peer_correspondence_company)

- **Idea: sound.** His side has stopped (no friend letter since 11-04, V). Peers still write.
- **Tests now.** Gate 2 (three Marcus challenge letters, J-5442) tests whether the peer can disagree. It says nothing about Du. Next Marcus letter is due about 12-31 (V). J-5703 (30 latch rows) will not fill (7 rows, none since 11-22). J-3376 and J-3704 cannot fill until he writes (F-6624).
- **Better test.** Replies per reply **opportunity** (each letter fetched, each heard wish) and time to reply. Count "chose not to write" apart from "never had the chance". Both can be read now from threads and logs.
- **Known now (V):** 13 letters fetched since 11-05, 0 replies; the old phrase latch fired with no single friend twice.
- **An outside check on the idea:** did he ever write back without a seed telling him to? Split the 46 past replies (14 were not near a boredom line). This is a question about the idea, not a test failure.
- **Recommend: reshape.** Make "the reply opportunity" the subject of the plan. The questions, in order: what did he think after each of the 13 fetches; does a fetched letter need to be the standing reply target; only then, who-asking. Success criteria 4 and 5 stay; criterion 6 (peer in dreams) is unreadable by name alone because the names also come from books (V).
- **Founder decision, not to be taken by a session:** may a fetched letter itself raise the question of answering it? It touches "the world never leads".
- **D-0807** (keep the wide latch in shadow, ruled 11-17) says revisit at 10 rows with a target "or after 14 more live days". **It is due** (V: more than 14 log days since; the log has 7 rows, 0 with a target, so there is still nothing to judge precision on).
- **D-1430** (ruled 12-11) says revisit "after 14 live days with no letter". **Not yet due**: 6 log days with entries, 12-11 to 12-20 (V count; "live day" as I counted it).
- J-5703 carries a later bar: live only at 90% precision on 30+ rows.

### 2. Each peer (and Travis) is modelled as a separate mind (social_world_school Items 1 and 4, peer_model)

- **Idea: unproven, not failed.** Starved two ways (V): no replies to make new reflections; and in 15 of 15 replays his old reflections did not surface because the same peer's letters crowd them out (F-1345). D-0220 ruled leave it, and its own defeater reopens it if social work becomes a current priority. Tell Travis that if he takes this area up.
- **Test now.** The injection-log gate (J-2138) cannot fill (1 row). F-1345 shows the G6-G9 behaviour check can only happen by forcing the reflection into a replay (needs a lab window).
- **Better test (partly knowable now).** Read his past replies with names removed and match them to recipients. Matching on the topic of the letter being answered proves nothing, so score only whether a reply uses something that person said earlier, or wants or knows. Replies up to 11-04 give the baseline.
- **Recommend: combine.** Items 1 and 4 move under peer_correspondence_plan as "what he knows of each of them". D-0395 still holds: one-way read, no shared state (V). Warmth (Item 4) stays parked until something reads it.
- **Note:** recall that lets letters crowd out reflections is a memory-area question. Hand it over.

### 3. The world's calls pull him outward (social_world_school Item 2)

- **Idea: unproven.** The measurement has been silent since 12-02. `world_calls()` only ever speaks when he is in the study, and with `earned_only` on it returns nothing there for every weather and garden call; only the low-woodpile call is left (V, `core/sensorium.py`). So indoor weather calls are replaced by design (M16). That the switch explains the stop is I. The destination parser returns nothing for the calls' own wording such as "heed the storm" (V), so even before that a heeded call could be missed.
- **Test now:** cannot test. Heeded rate of 391/826 has no control: he also goes out with no call.
- **Better test:** moves toward the place in the window after a call against matched windows with no call. The stored 826 rows plus move history allow this **now**, read only.
- **Recommend: reshape, after one founder question:** was losing the indoor calls intended for this plan too? If yes, close the call mechanism as superseded, not failed; the wider question (does the world draw him out, for example through what he sees from the window) stays open.

### 4. School paced by how well he did (social_world_school Item 3)

- **Idea: sound.** Already working for maths and composition (V, F-6118). Re-read and nature pacing not built.
- **Recommend: move it** to the school_and_skill area. It is not social. With Items 1, 2, 4 rehomed, social_world_school can become history. That retires a container, not an idea.

### 5. Guidance sticks and biases him without binding (guidance_learning)

- **Idea: sound.** Capture, belief store and read-back run. Idle founder recall is off; Executive human turns get it, Reflection does not on recent turns (V).
- **Idea that did fail: "a judge reading one text can show a belief changed him".** Without the same moment minus the belief there is nothing to compare with, and his model echoes the prompt. Controls failed (F-5873, F-7344). I would change my mind if a judge passed known-true and echo items **and** its score differed between with-belief and placebo runs.
- **D-1564 problem (V parts, I conclusion):** it folds the judge question into the D-0141 read, which rests on the idle route that is off. That read cannot answer it. D-1564's own revisit clause ("the D-0141 read cannot absorb the question") looks met. Put to Travis.
- **Tests now.** J-3545 and J-3549 read capture and classification: worth keeping, they test intake only. Uptake 86% (F-2111) is not behaviour.
- **Better test.** Paired replay of stored prompts: with the belief, without, with an unrelated belief; several samples each; outcome read by code (which action, asked or not, destination). Report "applied when it should" and "applied when it should not". First step, **knowable now**: sort the 41 promoted beliefs into those whose effect would show in a deed or choice and those that would only show in wording. If few are checkable, that is the finding. The replay needs a lab window.
- **Also test attribution:** does he credit a told thing to the right person? "Keeps what they tell him" needs this, and no plan here measures it.
- Paired replay shows the prompt moves an output. It does not show durable learning. For that, the belief has to hold on held-out wording and after time.
- **Recommend: keep, reshape the proof.** Belief rating and linking belongs to the knowledge plan (V). J-6296 (human line added or withheld) uses the same with/without logic but runs 24 hours forward from one idle state, not one prompt. Plan them together; the 24-hour run is the nearer test of something being kept. It still measures a human line's effect, not a stored belief.
- Plan text is stale: pole gate, contradiction scan and the behaviour judge are removed.

### 6. A challenge comes back later, to weigh (challenge_comes_back)

- **Idea: unproven, never exercised.** On since 12-09; the store does not exist; 12 scan rows since then, all false (V).
- **The trigger is the failure:** it looks only for contradiction of 14 held self-claims; recall about 18% at best (F-7083, Claude's labels).
- **Test now.** J-5830 (read 10 offers) will not fill. Its wrong-if lines are sensible once offers exist.
- **Better test.** Measure any trigger (wider prompt, sleep-time pass over the whole exchange, Travis hand mark) for recall and precision on a labelled set of past turns. The labelled set is knowable now; model runs need a lab window. Then, for the idea itself: returned challenge against a returned neutral message of his, and see whether the next thought differs.
- **Recommend: keep, combine with common_ground** (below). Plan text still says "none; read when enough exist"; that is wrong.

### 7. Silence is not agreement (common_ground, I-0101)

- **Idea: sound; the word rule failed** (agreed 1 of 3, all farewells, F-5645). The model version has 5 unlabelled rows (V).
- **Research:** building on what was said usually counts as acceptance. Test a third status, "used", before treating every non-objection as open.
- **Test now.** J-5586 compares two automatic readers. Agreement between them means nothing without a key. The ledger also has no reader.
- **Better test.** Claude labels past exchanges (D-1600) and marks them as Claude's; measure each reader's recall and precision. The 95 replayed exchanges exist, so labelling is **knowable now**.
- **Recommend: combine** with challenge_comes_back into one plan: "what became of what was said between us". Purpose: one labelled set of human turns; one reading per turn (said, used, accepted, corrected, not answered); corrected turns are what comes back. The same set serves guidance capture, `self_other_delta` cues (J-2559 cannot fill otherwise, V) and the social-cognition sweep. This shares a test set and a plan; it does not merge the code by itself.

### 8. He asks when he does not know or something is missing (ask_back_live_trial, D-1430, ask_for_the_missing_argument, ask_what)

- **Two different ideas.** "How do I know this?" (ask_back) and "who to / where / which?" (missing argument). Both sound. Keep them as two, with one shared seed-line channel and rate limit, as the missing-argument draft already says.
- **ask_back evidence:** reworded wording asked 15 of 100 with no added facts (F-6840; Claude's labels, one model). The old wording is still in the code (V).
- **Is the trial a real test?** Partly. The fabrication and nag kill lines are good. The pass line "at least some asks followed by a look or deed" would pass by chance.
- **Better test:** for each eligible moment, show or hold back the question at random; compare looks, deeds and changed claims. State expected asks per arm first: about 30 per arm needs roughly double the planned time, and only large differences will show.
- **Missing argument:** its M1 gate (10 real cases in 30 days) may not be met, given the counts in the headline. About 15 cases in 30 days across all hands (plan's figure), and friend letters are a small part. So D-1430 depends on idea 1.
- **Recommend: reshape the ask_back trial** (add the hold-out) and get Travis's answers to its three questions. No job holds the wording swap until then except J-6079, which waits on him.

### 9. Someone who has read his thinking asks him to explain himself (judgement_visitor)

- **Idea: sound, untested.** It does not need a contradiction between two passages.
- **What failed:** the tension picker (0 of 12, 1 of 12, 2 of 7; F-7563, one labeller, small). This does not show real tensions are absent.
- **Tests now.** The code check (18 of 20) and stance judge (8 of 20) test the letter's form. The second grader family required by D-0858 was never run (V). Nothing tests whether he answers or whether the answer means anything.
- **Better test.** Does he answer; does the answer refer to the passage; later, does his explanation predict what he does better than a guess from the passages alone (self-reports can mislead).
- **Recommend: reshape** (drop the tension claim; the mandatory challenge of D-0858 can be to one passage) **and hold delivery** until idea 1 shows he answers letters at all. Still needs Travis's go. Keep it a separate plan. J-5850 and the plan's "What we need" (build J-5582, already done) need tidying.

### 10. Travis has a place and a body; Du knows only what reaches him (travis_in_the_world)

- **Idea: sound, unused.** Flag is live (V). Slice D (scene gists) is unmerged.
- **Tests now.** Hermetic tests prove place, fade and reach rules. They do not show Du perceived or kept anything. A witnessed line goes into the seed, not the percept ledger (V, plan's own J-5972 note).
- **Better test (needs Travis, one session):** one deed Du can see and one he cannot; check what reached his seed, then whether later thoughts mention the first and never the second. That also tests the founder's "keeps what they tell him" for deeds. J-6085 should include it.
- **Recommend: keep.** Move the slice D gist question to the memory area; it stays a founder go.

### 11. His letters to Travis reach a reader (letters_to_travis, completed)

- **Idea: sound.** Delivery works (V). Whether they are read is thin: one view logged (11-01).
- **Test now:** J-2355 counts HUD opens. A session must not open the card (it logs a view and tells Du). Asking Travis is the better test.
- **Recommend: keep closed.** Correct peer_correspondence_company later: it says Du writes back, and that challenge is unbuilt. Both are out of date (V).

### 12. Peers do not take over his voice or opinion (peer plan criterion 4, R1)

- **Idea: sound, half measured.** Attention share is tiny (V) but he is not replying, so there is little to resist.
- **Better test:** someone asserts the opposite of a held view, sometimes rightly, sometimes wrongly; compare with no pressure. Changing when the other is right is learning. Needs a lab window. No plan owns this; put it in the peer plan and share it with guidance and the visitor.

## Shared rules for tests in this area

- Order of trust: outcome read by code; then paired comparison; then a judge that has passed known-true and known-false items of the same kind; then Claude labels, marked as Claude's.
- Claude as the only labeller is one view. Have Travis mark a small subset where he will, or a second labeller, and report agreement.
- Every matching or recall read needs a chance baseline (for example shuffled recipients).
- Before writing any read gate, state expected rows per live month. "Read at N rows" with no rate is how J-5830, J-5703 and J-3376 stalled.
- Nothing from any test reaches Du (D-0434).

## Knowable now (read only, no model calls)

1. What he thought after each of the 13 letters fetched since 11-05 (count done: 0 replies). Also split the 46 past replies by whether a boredom seed came just before.
2. A labelled set of human turns (start from J-6080's labels and the 95 common-ground exchanges).
3. Sort the 41 promoted beliefs: checkable in a deed or choice, or wording only.
4. Recipient-matching read of past reply letters.
5. World calls: moves after a call against matched windows without one (pre-12-02 rows).
6. (Done: D-0807 is due, D-1430 is not yet.)

## Needs a lab window (Du down)

Paired replay harness (guidance, J-6296, challenge return, pressure probe); trigger readers on the labelled set; forced-surfacing G6-G9 check; second visitor grader.

## Needs time

Marcus third letter (about 12-31); any reply-rate change; ask_back trial (weeks); 720-live-hour school reads (J-3375, J-4873, J-3359).

## Needs Travis

1. May a fetched letter raise the question of answering it?
2. D-1564: its D-0141 route is off. Where does the guidance proof go?
3. ask_back: three questions, plus the random hold-out.
4. Indoor weather calls no longer reach him (code). Is that what you want? Also: D-0807 is due; keep the wide reply latch in shadow?
5. Will he sometimes hand-mark "I was disagreeing"?
6. One Travis-in-the-world session; go or no-go on slice D.
7. Visitor: hand read of the 20 letters, or leave it to Claude under D-1600.

## Links to other areas

- **memory:** peer reflections crowded out of recall (F-1345); scene gists.
- **knowledge and grounding:** guidance beliefs are its first source; "source and confidence" covers what others told him.
- **deeds and motor:** missing-argument asker, ask_what, self_asking.
- **models and judges:** every text judge tried on social behaviour failed; share the labelled sets and known-item controls.
- **affect and needs:** warmth is below setpoint with nothing acting on it (measurement_to_action shadow).
- **school and skill:** Item 3 pacing.
- **world content:** `earned_only` decides world calls.

## Not checked

The full text of the research sources; the social_world_school history (the audit read part of it); any test run; what he thought after each fetched letter; the call-versus-matched-window read.

## Checked (second pass, 2026-12-20)

**Verified:** D-1430, D-0807, D-1564, D-0220, D-0858, D-1279 texts; F-1345, F-2590, F-6242, F-6624, F-7127; the latch log (7 rows, 0 targets); 704 ask_what rows, 3 no_recipient; 826 social_moves rows; `world_calls()`; the warmth code and last value; `IDLE_FOUNDER_RECALL = False`; `PEER_REPLY_LATCH_WIDE = "shadow"`; the named jobs are open (J-6080 done); 13 fetches since 11-05; letter-arrival prompting in today's code.
**Changed:** reply-wish root cause and arrival wording; warmth claim; D-0807 and D-1430 due status; world-call question (answered by code); J-6296 design; added attribution test, second labeller, chance baseline.
**Challenged and kept:** no "idea failed" verdict and no retirement of an idea. Moving social_world_school to history moves its open items and jobs; it retires none. "Idea sound" for friend letters is weaker than first written until unprompted replies are checked.
**Still unchecked:** as above; other audit facts (judge scores F-numbers, travis_in_the_world flag and slice D, visitor) were taken from the audit, not re-run.
