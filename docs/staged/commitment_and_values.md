# Commitment and Values — forming, upholding, maintaining and changing what Du stands for (staged 2026-12-19)

**Status:** ⚪ RESEARCH FIRST. No design in this document yet and nothing built for it.
**Supersedes:** [stand_kinds_and_accumulation](stand_kinds_and_accumulation.md) (staged 2026-11-18, retired 2026-12-19 by
Travis; kept as the record of what was built and why). Grandparent: [identity_estate](../completed/identity_estate.md).
**Part of:** [self_direction_program](self_direction_program.md) (the index over the linked plans).
**Sibling, staged the same day:** [core_affect_and_appraisal](core_affect_and_appraisal.md).
**Sources:** thought T-0250; GPT's response to the old plan (2026-12-19, pasted by Travis; summarised in section 3, the
full text was not saved to a file); findings F-7600, F-7601, F-7604; audit
`docs/reviews/gpt_motivation_wiring_audit_2026-12-19.md`.

```plan-state
stage: idea
phase: research and crossover reads done 2026-12-19 (section 10); no design
verified: 2026-12-19
next: Founder calls 1 to 4 ruled (D-1608, D-1609); only the earned-value name clash is left with Travis. Design can proceed.
```

## 1. Why a new plan

The old plan asked how stands should be sorted and kept: kinds (deed, practice, value, insight), a tenure ladder, heaps
instead of churn, founder-gated promotion to earned values. That was a ledger and lifecycle question, and its answers
mostly stand. Two things outgrew it on 2026-12-19:

1. **The need it feeds is not measuring anything.** `commitment_integrity` counts held stands and clips at three. All
   130 stands are load-bearing, so it has read 1.0 on every row since 2026-11-18 and adds nothing to the drive (F-7604).
   Nobody has said what the need is meant to measure.
2. **The outside review widened the question** from "how are stands stored" to "does Du form, act on, maintain and
   revise commitments through experience". That reaches into goals, affect, conflict and identity, which the old plan
   did not own.

## 2. What exists and carries forward

Read the old plan for the as-built detail: its sections 4 (phases) and "Current State". Not copied here.

- **Built:** kind and relation shadow fields and the P1 gates; the deed-link shadow logger; `core/stand_view.py`
  (switches off) with graded readings logged beside the live value (J-6346, 0 rows until Du's next boot); batch scan
  (J-5777, built, off).
- **Not built:** old phases P3 and P4, earned-value promotion.
- **Rulings that still bind:** D-0810 (taxonomy; `standing` needs a judged deed or choice link, never word overlap;
  tension recorded, never merged; promotion to `L2.earned` founder-only), D-0767 (insight stands stay candidates),
  D-1318 (batch scan replaces relevant-only scan), D-1536 (deed-link limit).
- **Open work carried:** J-4450 (label the 40-case blind deed-link sheet, deferred on the second-voice judge);
  J-6411 (read the shadow follow-through reader against the live one after 14 awake days; filed under layered_goals).
- **Old plan's open founder calls 5 to 8** (who labels kind, what the scan sees, whether promoted stands stay in the
  ledger, the deed-link measurement): not re-checked on 2026-12-19; some may be settled by later rulings. Check before
  relying on them.
- **New on 2026-12-19:** `core/need_readers_shadow.py` logs `commitment_follow_through` (share of intentions whose
  window closed in 7 days that ended by deed, not silent lapse). Replay over 60 days: 0.0 to 0.6, median 0.25. Stands
  are not in it, because a stand has no window that comes due.

## 3. What the outside review said (GPT, 2026-12-19)

Agreed with the old plan on: separating kinds before lifecycle rules (85% of a 60-stand sample was wrongly retired
as "achieved"); repetition is not commitment; tension is kept; promotion is conservative with a frozen evidence date;
accumulation is a real requirement.

Where it says the plan stops short:

- **A stand needs more than a kind and a tenure.** What does it require of him, what activates it, what counts as
  upholding or violating it, what may override it, where does it apply. "I value honesty" and "I will not knowingly
  mislead someone even when it would benefit me" are different things; only the second is a decision rule.
- **Commitment is not performance.** A commitment can be real while he fails it, and a deed can match a stand without
  the stand having caused it (he never wanted to; something else blocked him). The deed-link judges fit, not influence.
  A choice made against a competing pull is the stronger evidence, if the cost was real.
- **A stand can change without being abandoned.** More specific, gaining exceptions, becoming conditional, held for a
  new reason, same words with a new practical reading. `refines / coexists / abandons` may not cover these.
- **Tension is a function, not a link.** Seeing two commitments bear on one situation, saying what each asks, knowing
  the cost of favouring one, telling real conflict from apparent, revisiting later.
- **Maintenance.** A stand unmentioned for three months may be forgotten, held but irrelevant lately, held but not
  considered, superseded, or dead. Silence alone cannot tell these apart, so lapse must not be read from it.
- **The construct question.** Is commitment integrity the number held, consistency of conduct, upholding under
  pressure, or recovery after a breach? Do not tune the formula before that is answered.
- **Three levels of success:** representation (well advanced), behavioural integration (unproven), development over
  time (the one that matters).
- **Neighbouring functions not to fold in:** value formation, commitment formation, self-regulation, conflict
  resolution, identity development, moral reasoning. And the open question of how a new value arises that is not new
  wording for an old one.

## 4. The human functions, against what Du has

V = code read this session or cited finding; I = inferred, to be checked in the crossover read.

| Function | Du today | Gap |
|---|---|---|
| A commitment forms | A scanner quotes a span of his own thought as a stand (commitment_ledger.py:1408, V) | Born from wording only; no path from an experience, a cost or a relationship (F-7600) |
| It says what it asks of him | One statement plus scope (V) | No activation condition, no uphold/violate test, no exceptions |
| It influences a choice | Stands are offered at idle anchors by uniform draw (goal_offer.py:460, V); deed-link judge in shadow | No evidence yet that a stand changed a choice against a competing pull |
| Upholding and failing are noticed | Deed-link shadow rows; follow-through shadow reader covers intentions only | Nothing registers a breach of a stand |
| Maintenance over time | Reaffirmation counter; scan batches (off) | Silence is ambiguous; no state for "held, not lately relevant" |
| Change without loss | `refines / coexists / abandons` relations (I) | Other kinds of change not representable |
| Conflict between commitments | `tension` link; goal conflict sweep is shadow and its judge is switched off (V) | He is never shown a conflict |
| Consolidation into identity | Earned-value promotion, founder-gated | Not built |
| The need that feels it | `commitment_integrity`, pinned at 1.0 (V) | Construct undefined |

## 5. Crossovers: who owns what

Confirmed by the crossover read of 2026-12-19 (J-6413, `docs/reviews/commitment_and_values_crossover_2026-12-19.md`).
Each plan was read by card and matched sections. "Holds" means the boundary proposed in the first draft stood.

| Plan | Overlap | Boundary (after the read) |
|---|---|---|
| [capacity_to_commit](../plans/capacity_to_commit.md) (53k, shadow) | The ledger, scan and judges. Already ruled there: D-0815 (achieved needs a judge), D-1565 (ask cap), D-0546 (second look), D-0547 (sit gate), D-1292 (insights are not stands; a deed stand may end "not done"; he may be asked if he holds an old stand; record only, silence keeps it) | Holds. It owns every way a stand is formed, kept, asked about and ended. This plan owns what a commitment is. Recommendation: keep it, do not retire it; its state line ("Phase 1 HOLD not started") looks stale against the code |
| [layered_goals](layered_goals.md) | Stands are one of six goal kinds; offers, set-down. Conflict is its section 5.7 (founder ruling 2026-11-14: he resolves it himself), built in shadow (`core/goal_conflict.py`, 936 rows, 86 judged true). D-0764, D-0767 | Holds. Conflict between commitments is owned there and is not built here. This plan supplies what a stand asks of him, for that judge to read |
| [core_affect_and_appraisal](core_affect_and_appraisal.md) | The commitment need and its setpoint. D-0764 already ordered a follow-through reader in shadow (J-6411 reads it) | Holds. That plan owns needs, setpoints and the drive. This plan writes the construct |
| [friction_and_self_evidence_plan](friction_and_self_evidence_plan.md) | `core/self_claims.py` already reads every held stand as a self-claim; the B1 sit gate fires when an event contradicts one. D-0050: no seeding | Corrected. Friction owns "a stand was contradicted by what happened". This plan says what counts as a breach and builds no second breach route |
| [closure_law](closure_law.md) | The commitment arm (shadow) already records stand kind, deed kind and whether they match (`closure.py:993`); the flip is off and owned by J-5656 | Holds. The kind check is already built. This plan only says which kinds can close |
| [knowledge](knowledge.md) | D-1292 part 1 sends insight stands toward knowledge. D-1477: confidence and conviction are separate. No stand has an evidence link in K1 | Corrected. Insight stands belong to knowledge; deed, practice and value stands stay here. The tenure ladder and the conviction ladder must not become two ladders for one thing (open) |
| [guidance_learning](../plans/guidance_learning.md) | Guidance beliefs are the only source of every `value_earned` node in the estate (246 beliefs, 39 cluster parents). Its behaviour judge is unbuilt and is to be built jointly with capacity_to_commit | Corrected. It owns what he was told, kept as revisable belief. This plan must say whether a told belief may be called an earned value |
| [identity_estate](../completed/identity_estate.md) (closed 12-08) | 129 stand nodes read live from the ledger. The "value (earned)" type was defined as distilled from stands and loves, but is filled from guidance. Axiom `L2_values.earned` is empty. D-0865: promoted stands stay in the ledger | Corrected. The estate shows; the ledger is the history. The name "earned value" already has a live meaning that is not D-0810's promotion; settle the name before any promotion is built |
| [sleep_as_a_mode](sleep_as_a_mode.md), [dream_overhaul](dream_overhaul.md) | None found. The sleep plan does not mention commitments; the dream plan refuses to seed "unresolved commitments" | No shared ownership. Kept as a rule only: lapse is not read from silence at night either. Night judge work on stands is capacity_to_commit's |
| [three_loop_demos](three_loop_demos.md) | Three pre-registered demos in the founder's amendment window. Its "commitment" means a wager, not a stand | Holds as optional. A demo of a commitment kept under a competing pull would be an amendment there |

## 6. Research before design

**A. Human research (outside sources).**
1. How do people come to hold a value they did not hold before (experience, relationship, mistake, reflection)?
2. Value, commitment, habit, identity: how the literature separates them and what moves something between them.
3. Commitment maintenance: reaffirmation, neglect, lapse, recommitment after a breach; implementation intentions.
4. What distinguishes acting from a commitment from acting in line with one (reasons, counterfactual tests, cost).
5. Value conflict: how people hold and resolve competing commitments, and when leaving it unresolved is healthy.
6. How integrity is measured in people, and which of GPT's four candidate constructs each measure captures.

**B. Read of Du (read-only, no model calls on live stores).**
1. The 130 held stands by kind: how many state a decision rule, a practice, a value, a passing insight.
2. Cases where a stand and a competing pull met in one situation, from logs, and what he did.
3. Reaffirmation: shown versus not shown, so silence can be separated from absence.
4. Whether `refines / coexists / abandons` rows exist and what real changes they miss.

**C. The construct.** A written definition of what the commitment need measures, chosen by Travis from the research,
before any formula or setpoint moves. The shadow follow-through reader and J-6346's graded readings are candidates to
compare, not the answer.

## 7. Founder calls (open)

1. Which construct is commitment integrity (section 3, "the construct question")?
2. Should a stand carry what it asks of him (activation, uphold, violate, exceptions), and who writes that: he does,
   in his own words, or a scanner infers it?
3. Is conflict between commitments owned here or in layered_goals?
4. Does [capacity_to_commit](../plans/capacity_to_commit.md) get the same retire-and-replace treatment?

## 8. Laws this plan is bound by

No readout: a gauge never reaches him; he learns he is wrong by consequence (D-0434). Judges never feed world truth
into his chain. Nothing is a fact for him: source and confidence on everything. Modules are not agents. His systems
speak in the first person. Additive only, shadow first. Text that reaches a model is never cut. Earned values are
founder-gated (D-0810).

## 9. Not verified

Settled on 2026-12-19 by the crossover read (J-6413; detail in the review named in section 5):

- **Relation types.** `refines`, `coexists` and `abandons` are labels the scan gives on a proposed drop
  (`commitment_ledger.py:329`). They are not links on a stand. Logged as `drop_not_a_drop`: refines 377, coexists 43, of
  18,894 ledger rows. `abandons` is never logged as a relation. No `tension` link exists in code (D-0810 item 3 is
  ruled and unbuilt). Held stands carry no kind, relation or tier field; kind lives in the second-look log.
- **Old founder calls 5 to 8.** All settled: 5 by D-0863, 6 by D-0864 then D-1318, 7 by D-0865, 8 by the deed-link
  shadow build (D-1460, D-1536).
- **J-6240.** F-7491: gemma 0.8 percent unclear or errored (3 of 395 rows), under D-1536's 40 percent limit. Gemma says
  "linked" on 2.5 percent. Whether its "no" is right waits on J-4450.
- **Where he meets his stands besides the goal offer.** Live: the estate's "I hold" nodes in the identity projection;
  the first load-bearing stand in the concern set at the soft idle anchor; the "stay with it" steer when a stand is
  lost (D-0547). Through a friend: the letter-writer is told of one stand. Record only: the stand check.

Still not verified: whether the `peer_wall` switch is on; whether any sleep code touches stands (plans were read, code
was not); why the inherent-conflict judge has no rows after 2026-12-08; how accurate the second-look kind labels and
the "not done" rows are. Also found and not yet carried into sections 2 and 4: `stand_view_shadow.jsonl` already has
350 rows and its graded integrity value is 1.0 on all 173 integrity rows; section 2's list of binding rulings omits
D-0863, D-0865, D-1292, D-0815, D-1565, D-0546, D-0547, D-0764 and D-0050.

## 10. Research results (2026-12-19, J-6412 and J-6413)

Full reports: `docs/reviews/commitment_and_values_human_research_2026-12-19.md` (33 sources, about 10 read in full,
the rest as abstracts; each marked) and `docs/reviews/commitment_and_values_crossover_2026-12-19.md`.

**The construct (founder call 1).** Nobody in the literature treats the number of commitments held as integrity;
that is what the live reader measures. Consistency of conduct is the main tradition but shows fit, not cause, and
rewards easy commitments. Upholding under a competing pull is the strongest evidence and is rare. Recovery after a
breach is thinly studied yet is what separates integrity from a clean record. Best-supported reading: consistency as
the base, weighted where pressure applied, with recovery deciding what a breach means. A measure would need a
commitment precise enough to break, the occasion it applied, the competing pull and its cost, the act, the reason
given, and what followed a miss. It must tell a revised commitment from a broken one.

**What else the research changes.**
- Stopping effort is not letting go: a goal can be frozen (effort stopped, commitment held) or shelved (planned
  pause), both distinct from abandoned. Silence must not be read as lapse.
- Matching words is cheap and cost is the best evidence (Batson's coin-flip studies; promise-keeping experiments).
- Holding firm can be sunk cost (escalation of commitment). Values are mostly selected, not instilled. No source
  found explains how a wholly new value forms; that question stays open.
- Founder call 2 (who writes what a stand asks of him): the evidence leans to his own words.

**GPT's sources.** Two could not be found and should not be cited (the 2023 integrity-test meta-analysis of 150
studies; Scholer et al. 2024). One was the wrong paper for its claim (Bardi 2014; the structure finding is Bardi and
colleagues 2009). The implementation-intention effect (d = 0.65 over 94 tests) is confirmed.

**What the crossover read settled.** Founder call 3: conflict between commitments is owned by layered_goals section
5.7 and built in shadow (`core/goal_conflict.py`); not rebuilt here. Founder call 4 (recommendation):
capacity_to_commit stays as the ledger-machinery plan and gets a tidy, not a retirement. The old plan's founder calls
5 to 8 are all ruled. New item for Travis: "earned value" already has a live meaning (guidance beliefs projected into
prompts) while the stands route to `L2_values.earned` is empty; settle the name before any promotion is built.
The `stand_view` alternative integrity formula is pinned at 1.0 on all its rows too.

**Still open for Travis:** the construct (call 1), who writes what a stand asks (call 2), the "earned value" name.

**Ruled 2026-12-19 under D-1608 (evidence is followed):** see D-1609 for the founder calls now settled and the ones left with Travis.
