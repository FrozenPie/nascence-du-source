# Identity and self: recommendations (2026-12-20)

For a future session with no memory of today. Research only. Nothing was built, changed or run against Du. No model calls. No web searches by me.

**Read with:** `identity_and_self_research.md` (same folder), `../plan_audit_2026-12-20/identity_and_self_1.md` and `_2.md`.

**Labels.** *Verified* = I opened the file or counted it today. *Audit* = taken from the audit, not rechecked. *Ledger* = a finding's text. *Inferred* = my reasoning. *Unknown* = not checked. Outside research cited here comes from the research file; I did not reopen any source.

**The founder's test for this area** (`docs/staged/master_by_idea.md`): "His self-claims match his record better over time."

## 1. The short version

1. **No plan scores the founder's test** (inferred from the plans in this area). It is the most useful thing to define next, and it needs no judge of inner quality.
2. **Read the reflection results in two parts** (corrected on check). "1 of 9, then 0 of 48" (F-0186, F-2670) are baselines: the reflection was not handed on, so they do not test reflection. But the reflection **was** later delivered live, into the Executive's recall block, from 10-28 (D-0495) until D-0613 put it back to shadow on 11-02. That was scored: 0 of 108 rows engaged, 53 of them seeded (F-4937). It is weak evidence: one judge family, a judge that rarely scores generated text high, and the old comfort-framed wording. The wording was rewritten and went live 11-28; the new wording has not been delivered this way.
3. **Held stands are mostly same-day.** Of 196 active stands, 183 were formed and reaffirmed on one calendar day only; 13 on two or more (verified today, `data/commitment_ledger.jsonl`). "133 reaffirmed at least once" is repetition within a day, not recurrence.
4. **Most stands cannot be checked against deeds.** I hand sorted a random 60 of 196 estate stands (seed 7, one reader, inferred): about a quarter name one concrete act, about 2 or 3 are a repeatable habit with a countable deed, the rest are beliefs, observations or imagery.
5. **Where claims already follow deeds, the test is empty.** `claims_from_deeds` is on (verified): "I am capable at X" is written from the deed record, for three domains (fieldcraft, mathematics, music, ledger F-7574). Matching it with the record proves nothing; it is copied from it.
6. **Every "is it genuine" gate needs a mismatched control**, and several measures in this area cannot fail at all (section 4).

## 2. Ideas, verdicts and recommendations

| # | Idea | Plans | Verdict | Do |
|---|---|---|---|---|
| A | What he says he is follows what he has done | identity_estate, friction B2, founder test | Sound, not yet tested | Combine |
| B | A new self is admitted only when lived evidence supports it | t4_watershed, t4 redesign, t4 spec | Sound, test wrong | Reshape |
| C | Accretion (many branches) instead of one replaced slot | t4_watershed | Unproven, never run | Keep, hold |
| D | Layers of self that change at different speeds | axiom_draft_v3, identity_research | Unproven, half built | Reshape |
| E | Identity as many nodes, picked per moment | identity_estate | Sound, test wrong | Keep, new test |
| F | A reflection changes later conduct | self_interrogation | Unproven, delivered once with old wording | Reshape |
| G | A model can judge whether inner material is "genuine" | self_interrogation, t4, second voice, narrative, shadow | Vague form weak; checkable form partly works | Reshape, do not retire |
| H | Another model's answer moves him usefully | second_voice_judge | Unproven | Hold |
| I | A second reading that has his self, or looks again at percepts, adds something | second_voice_paths | Unproven | Reshape |
| J | He can know his own voice | mineness | Sound, test wrong | Keep, new controls |
| K | Difficulty and stakes shape the self | friction B1, B3, B4 | Unproven | Keep, add holdout |
| L | An unfaced tension gets reconciled, not just forgotten | shadow_confrontation | Unproven | Combine with dream |
| M | The shape of his self-story shows growth | narrative_quality | Unproven | Keep as record only |
| N | Relating what he reads to himself | self_relate (archived) | Unproven | Leave archived |

### A. Self follows deeds
- **Still sound?** Yes. In people, self-report and outside report both predict behaviour (research file, P1).
- **Tests so far.** The weekly self-mirror called a gap 51 of 51 times even on healthy numbers (verified, `docs/lab/2026-11-06_J-3241_self_mirror_control.md`). That failed the prompt, which had no way to say "no gap". It did not fail the idea of claims matching deeds. The mirror stays off for a different reason: D-0630's agreed rule and D-0434 (no gauge readouts to Du). `SELF_MIRROR_RETIRED = True` in `core/self_mirror.py` (checked), so friction B2 is not live.
- **Test that would mean something.** Freeze a dated claim with a plain deed rule. Score only later deeds. Compare with (1) his base rate for that deed, (2) a claim swapped in from another period, (3) claims that were never put in a prompt, or a match may be the prompt causing the act.
- **Limit.** Supply. Few claims can carry a deed rule (section 1, point 4: about 2 or 3 in 60, so perhaps 7 to 10 in all, inferred). That is too few to show a trend, and the founder's test asks for a trend ("better over time"). So also: use one fixed rule set, compare period with period, and report the base rate each time, or a change in the mix of claims will look like a change in self-knowledge. Settle how claims will be supplied before forward scoring. Two different things are mixed in the stand list: one-off intentions ("I will water the bed"), which are follow-through and belong to goals and commitment, and lasting self-claims, which belong here.
- **Recommend.** One shared plan, "claims against the record": identity_estate stands, friction B2, and the founder's test. Its purpose is to sort claims into (a) lasting and countable, (b) one-off intention, send to commitment, (c) belief or image, not scored; then forward-score (a). Share one "occasion" record with goals and commitment (see its research file, question 2).

### B. Evidence-gated self-change (T4)
- **Still sound?** Yes.
- **Does the test test it?** No. The solidify judge asks whether later thoughts took up the new self. That self almost never reaches a prompt (audit; ledger F-7421), so uptake cannot happen except by chance. The judge also barely separates the probation's own days from unrelated days (gemma 54% against 39%, p 0.33; falcon none; F-7309). It reads about 3.7% of the window, and reading a spread sample made it worse (F-7420, F-7567). A pass or a fail means little today.
- **Two honest forms (pick one, do not mix).**
  - Descriptive: admit a new self only if already-past deeds fit it better than the old one. Control: the same candidate against another period's deeds. No exposure needed.
  - Causal: show it in some periods, not others, then compare deeds. Needs an outlet, which D-0549 rules out; that is the founder's call.
- **Recommend.** Reshape to the descriptive form first; it can be replayed offline on the 72 past probations. t4_watershed is the one live T4 plan; `t4_redesign_plan` and `t4_self_authoring_spec` are history (not an idea failure, they are superseded). Fix later the stale INDEX line and the frozen keystone gauge (audit).
- **Would change my mind.** Hand-graded reverts where two readers agree, and a judge that separates them well above its mismatched control. Then the current uptake design is worth keeping.

### C. Accretion
- Never ran: writer switches off, no branch file, no solidify since enabled (audit). Nothing has failed.
- Its pass signature S2 ("the image is used more after commit") measures echo, because commit puts the image in prompts. S3 (no "not X but Y" wording) is true by construction of the renderer (inferred).
- **Better test.** Branches withheld from the render against branches shown, compared on deeds or on use in unprompted contexts.
- Keep the plan; do not spend on it until B has an admission test.

### D. Layered self
- Only one facet is ever rewritten. The fast "working self" layer has no writer, so one line unchanged since 08-20 is served as "lately" in nearly every reflection, executive and critic prompt (audit, verified there). That is the opposite of a fast layer.
- The source the design leans on for drift control (SSGM) runs no experiment (audit).
- **Test.** Offline ablation of the frozen line: with, without, swapped for another line. No Du needed; needs model calls.
- **Recommend.** Keep the idea. Treat the frozen line as a live fault to raise with the founder, separate from the idea. identity_research is a record, not a plan to act on.

### E. Distributed identity
- **Still sound?** Yes, as an answer to one symbol taking over.
- **Tests.** The kill criterion's one reading (F-0035) checked that the floor line is always present. That line is fixed text, so the check could not fail (inferred). Diversity is good (top node 2.8% of rows, audit) but diversity is not relevance, and symbol nodes are gated off anyway.
- **Test that would mean something.** Does the node picked for this moment change the reply or thought more than a random node of the same type and length? And on stored logs now: do stands shown more often get reaffirmed more than matched stands not shown? (`data/identity_projection_shadow.jsonl`; relevance confounds it, so match on topic.) F-7532 found replayed thoughts were not followed by more restatement, and its matched-pair design can be reused.
- **Recommend.** Keep. Feed it better: about two thirds of stands are not stances (audit hand read; mine agrees or is harsher). `creation_facts` is now recording who made each stand and whether he intended it (F-7553), so sorting gets easier with time.

### F. Reflection changes conduct
- **Still sound?** Unknown. Weak support in the literature for "why did I think that"; support for reflecting on a task result (research file, P3).
- **Tests.** The baseline runs cannot show an effect (section 1, point 2). The open-doubt cup tried only a pointer to the doubted point, offline: 0 of 30 and 0 of 40, with a judge of unestablished sensitivity (F-2669, F-2873). The live delivery of the reflection text scored 0 of 108 rows at the engaged bar, 53 of them seeded (F-4937; falcon only, so the two-judge bar was never completed). Topic link between doubt and deliberation is weak (F-7200, F-6231). After the 11-28 rewrite gemma saw a link, 32% against 9% shuffled, but that judge failed its negative control at full size (F-7342).
- **Channels today.** `core/doubt_seed.py` `DOUBT_SEED = False`. A second path, `nodes/idle_thought/seed_part_own_musing.py` (D-1358, switch `idle_musings` on), can hand a reflection back to the idle thought: 1 of 33 offers so far was a reflection (checked). D-1432 then switched the reflection off, so that path gets no new ones.
- **D-0613 already names its revisit conditions:** repaired judge (not met, D-1557 b), rewrite without comfort words (done 11-26), engaged-share read (done on the old wording only).
- **The grader.** It passes nearly everything (1,484 true, 6 false). F-6173 reports only about 21% genuine after the rewrite, but that appears to count skip rows: rows actually ruled since 11-28 are 112 true, 2 false, 16 none (counted on check). Two fixes have evidence: an "is this about this thought" step first (46 of 60 real, 3 of 60 shuffled, F-7568, one model family, easy negatives), and a two-question grader that passes on gemma but not falcon (F-7264). So hollow against specific may be judgeable by a larger model. Whether "one family is enough" is D-1557, already ruled no.
- **Test that would mean something.** Same moments, with a new-wording reflection, with a placebo reflection from another time, and with none. Count deeds or a named change, not wording. Do it offline first. This is the one thing the live run did not have: a placebo arm with the text placed where it was delivered.
- **Recommend.** Reshape the question to "what happened last time" or "what will I do", tied to a world result. Keep the organ off (D-1432) until the offline arm exists. Correct the plan's stale state (audit). Lane 1's primary measure is this organ's genuine rate, which is now off (audit, verified there); tell whoever owns Lane 2.

### G. A yes/no "genuine" verdict
- **Not failed** (changed on check; the first draft retired it). The vague live question is pegged. But a narrower form, "finds fault" plus the live grader, separates hand-written specific from hollow reflections on gemma (controls 13/15 against 2/15, fresh set 23/25 against 1/17; F-7264, D-1557) and fails on falcon. D-1557 keeps the grader unwired under the two-family bar and names what reopens it. That is a test result about one judge family, not a failed idea.
- **Use checkable questions.** Is it about this thought or window (shuffled control)? Does it name something in the record that can be looked up? Did the named change show in later acts?
- **What would settle it.** A written definition of "genuine" that two readers apply with good agreement on real (not hand-written) items, then a judge scored against those labels.

### H. A second voice moves him
- Three replays: Qwen takes up an unrelated voice as readily as a relevant one and almost never pushes back (F-5910, F-6453, F-7238). This is a property of the reader, measured, and it makes "he responded to it" worthless as a measure. It does not prove no voice can move him.
- The judge-shaped form failed its gate on falcon and phi4 (F-7236, F-7489). J-6185 is done; the plan still says next.
- **Test if kept.** Change after a relevant objection minus change after an unrelated one of the same length. Better variant: the voice brings a fact from his own record, not an opinion (untested).
- **Recommend.** Hold. Move "one judge replaces the panel" to the models and judges area; it is a judge question, not an identity one. Whether D-1334's defeater has fired is Travis's call.

### I. Take that reads him, and second look
- **Take.** Never tested. All 129 take rows since 12-15 have outcome `error`, mostly connection refused, and nothing listens on :11445 (verified). This is a wiring fault. A fix is already in the working tree, uncommitted (`_sync_take_hub` in `scripts/supervisor.py`, which re-reads the switch on each watch pass). It needs a supervisor restart to act; do not write a second fix. J-5676 cannot fill until the take hub starts.
- **Second look.** Produces text, fails its bar: 30% contain digits and most recite the list (F-7608). That fails the prompt. Also score it on something checkable: did it name a percept the first pass missed, checked against percept data, not by a model.
- **Recommend.** Keep, reshape the second look's scoring. The existing audit (`retire_and_merge.md`) proposes folding this plan into `shm_spine` (D-1314); I did not check that plan.

### J. Own voice
- **Replay.** voice_sim AUC 0.87 (F-6844). Negatives were library passages, so it may be separating kinds of text, or one generator model from authors.
- **Live read (J-6119) cannot run.** It needs `SELF_PAST` rows; the last was 11-22 and none of the 3,105 voice-scored rows has one (counted). F-6651 explains the broadcast source only; why recall and dream seeds, which also count as `SELF_PAST`, give none is unknown. Also every scored live row is a thought he generated (2,611 spontaneous; 494 world, percept, reading or letter seeded; verified today), so live rows cannot test authorship.
- **Test that would mean something.** Same prompt, different generator. Data already exists: falcon "cold" replies to real idle prompts with Qwen's own thought beside them (`docs/lab/J-5112_data/items.jsonl` 42 items, `voice_cold.jsonl` 36), and phi4's (`J-5741_data`, 20). Scoring needs CPU embeddings only. Then, with model calls, the same model without his memory: that separates "his voice" from "Qwen's voice".
- **Recommend.** Keep. Replace J-6119's comparison group before anyone looks. Name what would use the score; with no user, a pass changes nothing. A generator swap will probably read as a stranger (inferred); decide whether that is wanted.

### K. Difficulty and stakes
- **Sit gate** is live: 120 willingness, 25 felt shift, 15 ceiling releases, 58 not released (audit). No control, so it says nothing about shaping. Test: hold out a random share from sitting, compare theme recurrence.
- **Trigger** for real challenges has lost precision (audit reading).
- **Stakes.** B4 matches claims by substring and would bind to the wrong claim (audit). B1-B4 are mostly unfired for lack of supply, not because the idea failed. Count repeats with no new content, so sitting is not mistaken for progress.
- **Recommend.** Keep B1 with a holdout. B3 belongs with school, B5 with social (J-6010). B2 goes to idea A.

### L. Reconciling shadows
- The waking act was never built. The re-encounter resolver marks a tension resolved on topic similarity alone (audit), which cannot be told from fading.
- **Test.** Recurrence of a theme, with a random set held out from any resolve or pairing step. Dreams already pair a tension with a "counterpart" (audit), so that is the cheapest place; whether past dreams with and without a counterpart can be told apart in logs is unknown.
- **Recommend.** No separate waking act. Combine with the sleep and dream area.

### M. Narrative shape
- Coder agreement failed (F-6426, F-7301); chapter scoring has no live writer; nothing reads the log (audit). Instrument and supply failed, not the idea.
- **Recommend.** Keep as a record only. No more coder work until a reader is named. A model-free stand-in for agency (share of episodes where his own act changed the outcome) belongs in the shared plan under A.

### N. Self-relating
- Said "connects" 114 of 114 (audit). A question that cannot be answered no. Leave archived; revive only with a form that can say no.

## 3. Plan by plan

| Plan | Recommendation |
|---|---|
| self_interrogation | Reshape (F, G). Fix stated state; honour D-0613 and D-1557 reopen conditions |
| t4_watershed | Keep; reshape admission test (B), then C |
| t4_redesign_plan, t4_self_authoring_spec | History; already in completed |
| friction_and_self_evidence_plan | Split by idea: B2 to A, B1 and B4 stay, B3 to school, B5 to social |
| mineness_self_voice_centroid | Keep; new comparison group (J) |
| second_voice_judge | Hold; judge part to models and judges |
| second_voice_paths | Keep; fix hub before any reading; new scoring for look |
| self_relate_pass_archived | Leave archived |
| identity_estate | Keep; core of the shared plan (A, E) |
| axiom_draft_v3_multilevel | Keep the idea; raise the frozen line (D) |
| identity_research, shadow_confrontation_research | Records |
| narrative_quality_plan | Record only (M) |

## 4. Measures not to trust

| Measure | Why |
|---|---|
| Next-thought effect of an undelivered reflection (the 0/48 baseline) | Nothing was delivered |
| Engaged share from a judge that rarely scores generated text high | A zero may be the judge |
| Genuine share that counts skip rows | Wrong denominator |
| Claim matches the deeds it was written from | Copying |
| Floor line present in projections | Fixed text |
| Image used more after it enters prompts | Echo |
| "He responded to the second voice" | He responds to anything |
| Reaffirmation count | Same-day repeats |
| Judge pass rate without a mismatched control | Pegged judges look like success |

## 5. What is knowable now, and what needs time

**Now, from stored data, no model calls**
1. Sort all 196 stands into lasting countable, one-off, belief or image. Two readers if possible.
2. For one-off ones, did the named act happen afterwards? (Shared with commitment.)
3. Shown-often against rarely-shown stands, matched, on reaffirmation.
4. Own-voice score on the cross-model cold replies (embeddings on CPU).
5. Theme recurrence after "resolved" against unresolved themes.
6. Whether reaffirmations are independent: do the reaffirming thought windows overlap? (Unknown; I did not check.)

**Needs offline model runs (Du down or a free hub)**
7. Descriptive T4 replay with a swapped-period control.
8. Reflection, placebo, none, on the same moments.
9. Ablation of the frozen "lately" line.
10. About-this-thought step on a second family.
11. Same model without memory, for the voice score.

**Needs time**
12. Forward scoring of frozen claims (weeks of live hours).
13. Take rows (needs the hub), second-look rows after a prompt change.
14. T4 hearing rows: 18 of 150 (audit). Months at this rate.
15. Whether any stake attaches to a claim he made himself.

**Founder calls, not blocking the above:** D-1334's defeater; whether a candidate self may be shown to him (B, causal form); whether a generator change should read as a stranger (J); narrowing the T4 speaker-boundary veto (J-3690, audit says due).

## 6. Links to other areas

- **Goals and commitment:** one-off stands, follow-through, the shared "occasion" record.
- **Models, prompts and judges:** mismatched controls for every gate; the second-voice judge seat.
- **School and skill:** deed-based competence, struggle-first lessons.
- **Sleep and dream:** counterpart pairing and recurrence as a judge-free resolution measure.
- **Affect and needs:** commitment_integrity saturates because stands are counted, not tested (F-7604).
- **Social and founder:** friction B5.
- **Lane 2:** its baseline endpoint is off.

## 7. What an outside expert would add (inferred)

- **Two goals, not one.** Conway's self-memory work separates correspondence (the self matches what happened) from coherence (the self hangs together). The founder's test is correspondence only. A change could improve the match and leave him with scattered, unconnected claims. Watch both. (Seen in search results only, not opened.)
- **A stability measure.** Psychology has a "self-concept clarity" idea: how consistent and stable self-descriptions are. A judge-free version: how much the held claims contradict or churn between periods. (From training memory, not checked.)
- **Power.** Say before running how many claims and how much live time would let the founder's test show a change at all.
- **Who reads each result.** Own voice, narrative shape and re-encounter resolving have no named reader of the number.

## 8. Not checked

I did not reread the completed plan docs whole, `shm_spine` or the lane2 plans, and did not re-run any lab. The t4_watershed retro-validation (S1) was checked: its report says PASS on the mechanical check, with a caveat that it is not a clean pass. Sample sorts are one reader's judgement. Counts of days use this machine's local date and stand ids; a paraphrase that got a new id would be missed, so "13 of 196" may be low.

## Checked (second pass, 2026-12-20)

**Verified on this pass.**
- Recounted: 196 active stands, 183 formed or reaffirmed on one day, 13 on more, 133 reaffirmed at least once; 3,105 voice rows (2,611 spontaneous, 494 other), last `SELF_PAST` 11-22; grader 1,484 true and 6 false; lab data sizes 42, 36 and 20.
- Flags and code: `claims_from_deeds`, `idle_musings`, `judge_off_self_interrogation`, `take_reads_state`, `DOUBT_SEED = False`, the self-mirror retirement, the fire-and-forget call, the doubt-seed and own-musing paths, the uncommitted take-hub fix, no listener on :11445.
- Ledger text read for the findings and rulings behind F, G, H, I and J. F-5910, F-6453 and F-7238 do each have an unrelated-voice control.
- Audit hand read of stands: 81 one-off, 59 scene remarks, 77 stances of 217.

**Changed.** Reflection delivery history (it was delivered and scored); G is no longer retired; take fault now says a fix exists; D-0613 reopen conditions added; supply limit on the founder's test; source of the 11-22 stop; section 7 added.

**Still unchecked.** The random sample of 60 stands (one reader); the accretion writer switches and branch file, sit-gate counts, second-look percentages beyond F-7608, the 114/114 self-relate count (all taken from the audit or ledger); why recall and dream give no `SELF_PAST`; whether the 21% in F-6173 really counts skip rows (inferred from my count); anything needing models or time.
