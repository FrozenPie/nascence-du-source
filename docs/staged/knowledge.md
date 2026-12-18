# Knowledge: claims, their evidence, and two standings, as a system beside memory (draft 2026-12-11)

> **Status: DRAFT.** Nothing is built and no prompt is changed. From I-0240 and I-0241 (founder, chat 2026-12-11).
> Rulings: D-1476 (label only), D-1477 (confidence and conviction are separate, shown in words), D-1478 (ladder
> wording, Claude), D-1473 and D-1475 (his own models' readings are his thought; outside sources are fine when
> labelled; only unperceived world-simulation truth is barred). Stored in DuX1 N1: [jsondu](jsondu.md) section 11.
> Related: [capacity_to_commit](../plans/capacity_to_commit.md), [memory_knowledge](../plans/memory_knowledge.md),
> [record_built_prompts](record_built_prompts.md), [tuples_in_a_new_light](tuples_in_a_new_light.md).

> Scope note 2026-12-12 (plan review): the guidance belief store (244 beliefs) is this plan's first source store. The
> pipeline that makes and reads those beliefs, and its behaviour-delta judge, stay in
> [guidance_learning](../plans/guidance_learning.md); this plan owns how a belief is rated and linked. Revisit folding
> the judge in when K4 lands.

```plan-state
stage: staged
phase: draft plan; K1, K2, K3 built in the lab (J-5955, J-5956); owner of memory_knowledge improvements 1, 3, 4 (D-1503); nothing live, no prompt changed
verified: 2026-12-19
next: K4 waits on the live write door and a founder go; links stay log only (D-1499). Re-read scored 79.7 percent by Claude, weak pursuit_thought_text_equal and near-verbatim frontier copies remain
```

## Current State
- **2026-12-19** (F-7579): J-5987 hand read, labelled by Claude (D-1600), not the founder: links 44/60 accepted (31/47 without verbatim copies, just under two thirds); start level matches Claude on 20 of 40. D-1499 revisit is due (pack scored).

- **2026-12-16**: J-6156 built on branch jobrun/J-6156 (f50b3655, awaiting merge): run_cycle's finally closes the cycle and the open cycle is held in a ContextVar, so 'thread' means written inside that open cycle; other tasks and plain threads get 'ambient', writes with no cycle open get the new basis 'after'. CUTOFF for the DuX1 writer: read every 'thread' row with ts < 1797398419 (2026-12-16 18:20 NZ) as 'ambient'; if Du boots again before the merge, so is every 'thread' row up to the first boot that has the code. Old rows are not edited.
- **2026-12-14** (F-7179): J-5988 post-boot read done: switch creation_facts on, 1358 rows from the 2026-12-13 boot, inner_thought rows carry cycle_id with basis thread; but that basis is not true for most of them (F-7179, written after the cycle closed). Fix queued J-6156; until then read 'thread' as 'ambient'.

- **2026-12-12** (F-7090): J-6083: start/2 splits the flat start-low by stored signs; rung 1 now 60.0% of all claims (was 72.8%). Lab only; the hand read (J-5987) scores the start/1 pack.
- **2026-12-12** (F-6968): K2 and K3 built in the lab (J-5956, F-6968, F-6969): start rules, two confidence rules computed at read time, conviction from stored signals, boxes, cross-check report, and a 120-item hand-read pack. Starting levels put 83.4 percent of weighed claims on rung 1 (D-1499 asks the kill-line denominator). Hand read pending (J-5987). K4 and K5 unchanged.

- 2026-12-11 (J-5955): K1 built in the lab (`scripts/knowledge_lab/`, 24 tests). 13,134 claims mirrored as N1
  `CLAIM/1` records; 46,110 evidence links proposed by 11 script rules (class A 44,043, B 809, C 1,258), each with a
  reading whose rater is the rule. Memories tied to a claim: 0.49% before, 19.90% by class A, 20.42% with B and C;
  nearly all of the rise is lineage (distilled-from, derived-from, study sittings), not independent support. 2,680
  claims have no evidence; no stand, guidance belief, hypothesis, procedure or pursuit has an exact-id link. Volumes
  are 35.8 MB and are rebuilt by command, not stored. Report: `docs/lab/J-5955_knowledge_k1.md`. Nothing live changed.

## 0. What the founder said

"We, or I am at least, focusing a lot more on what I think of as knowledge and what is a memory and think we need to
make this more formal and actually start thinking of them as their own system and plan." "I think this in a way links
to our capacity to commit and Du not holding convictions." "I think this should link into his thought streams a lot.
A memory is not useful if the belief behind the idea has low confidence now. Knowledge should seep into every prompt
and it potentially can do it mainly as scripts. We should have as many tuples and boxes and sub boxes with indexes
and whatever we need to have against as much of the data as we can. Confidences should be able to be established
pretty easy on creation of the data that is being used so moving forward, new links and boxes need to be created and
managed." "His knowledge boxes and sub boxes should all have confidence levels of their own and therefore, memories
especially, can cross link in funny ways. This is good and bad." "Confidence and conviction should probably be
separate things. He could be not too confident about one of his convictions. Later, as we have two levels of things,
we can cross check them against each other for patterns and holes and spikes and troughs."

## 1. What already exists (census J-5954, F-6937; report `docs/reviews/knowledge_census_2026-12-11.md`)

| Claim-like store | Rows | Source | Confidence | Evidence link | Conviction-like signal |
|---|---|---|---|---|---|
| Object hypotheses | 11 | no | number | observation ids only | outcome (all unobserved) |
| Stands | 205 | cycle id only | none | none | reaffirmed, drop denied, held since |
| Guidance beliefs (what the founder told him) | 244 | yes | 0.8 to 0.95 | quotes | entrenchment, corroboration |
| Identity estate | 677 | yes | none (a weight) | 139 name a memory | weight only |
| Wisdoms / gists / understandings | 1,524 / 2,273 / 630 | origin | none | distilled-from | none |
| Study notes | 5,265 | book and sitting | none | yes | re-read pass |
| Procedures | 19 | no | rung number | yes | rung, durability |
| Capability beliefs | 17 | no | number | counts | stability |
| Frontier findings | 437 | yes | none | edges | encounters |
| Pursuits | 1,274 | partial | none | none | advances |
| Theme stances | 46 | no | none | epochs | none |

- **Memories tied to any claim: 1,019 of 207,637 (0.49%)**, nearly all ties to questions. No stand, guidance belief or
  hypothesis names a memory. This is the gap the plan exists to close.
- Guidance is the only store that already holds two separate readings.
- **Scales already in use:** live label words in `core/provenance.py:48-53` (fairly sure / somewhat sure / unsure /
  very unsure), which overlap the D-1478 rungs; the epistemic grade NO_BASIS to KNOW (`core/epistemic_state.py:252`);
  observation none / low / moderate / high; procedure rungs 0.40 to 0.90; source-record 0.8 / 0.95, which is how sure
  the record is, not the content.
- **Built and off** (this plan starts from these, it does not rebuild them): hypothesis read-back
  (`core/buses.py:155`); the stand tier ladder (`core/stand_view.py:65`); estate ask (`core/identity_estate_ask.py:48`);
  the skill line arm (`core/procedures.py:534`); the wisdom support judge (shadow only). `source_record` is on and
  read by nothing.
- **Hardest in the code:** claims sit in about ten JSON files with separate id systems and no memory ids, and
  `memory_fragments` has no cycle id, so a join is by time or text; source records cover 792 fragments and 135,890
  fragments have no source type; no grouping (1,983 chapters, 799 epochs, 46 themes) stores a confidence, and the
  median chapter has one member.
- Not checked by the census: plan bodies, peer models, tensions, teacher grades, the recall wager, and the prompt
  paths for themes, garden and Lane 2.

## 2. The model

| | Memory | Knowledge |
|---|---|---|
| What | something that happened to him, at a time and place | a claim he holds |
| Changes | never; it can be re-read | by evidence and by what comes of acting on it |
| Source | himself | himself, one of his own models, or a labelled outside source with a trust level |
| Carries | where and when | confidence and conviction, separately |

1. **A claim is a record.** Each claim-like row of section 1 is mirrored as a DuX1 claim record that points back at
   its home store. Nothing is moved (D-1468).
2. **Evidence is a link** from a memory to a claim, with its own verdict words (for, against, bears-on-neither).
   Evidence links are proposed by script (same ids, same moment, quotes) and, where a script cannot tell, read by one
   of his own models at night ([record_built_prompts](record_built_prompts.md)).
3. **Two standings, as readings.** Confidence: how sure I am that it is so. Conviction: how firmly I stand by it.
   Each is a reading with a named rater (a script rule, one of his models, himself), never averaged. Ladders, D-1478:
   - confidence (D-1481, replacing D-1478's rungs so no word is shared with `core/provenance.py`): I doubt this /
     This may be so / I think this is so / I believe this is so / I hold this to be so, though I could be wrong;
   - conviction: I only note this / I lean on this / I stand by this / I would not give this up lightly;
   - outside both: I have not weighed this yet / I no longer hold this.
4. **Starting confidence is set by script at creation,** from where the data came from (his own perception, his own
   inference, told by the founder, read in a book, dreamt, proposed by one of his models) and how it was formed (seen
   once, seen repeatedly, inferred from other claims, taken on trust). The rule and its version are the rater.
5. **Confidence moves by events only:** confirmed or contradicted by a percept, acted on with a result, left unused.
   **Conviction moves by what he does:** reaffirmed, a drop refused, a deed done on it, a challenge met and held.
   No judge tells him a level (D-0434).
6. **Boxes and sub-boxes are made by script as data is made** (same subject, same place and session, same question,
   same source). Membership is a link naming the rule that made it. A box has its own two readings, stored, not
   derived by averaging its members.
7. **The label (D-1476).** Beside each recalled memory, one script-rendered line: the standing of the belief behind
   it now. Recall ranking is not changed.
8. **The cross-check.** Confidence against conviction per claim and per box: holes, spikes, troughs, and claims where
   the two disagree. A lab report, for purposes not yet named.

## 3. Phases

| | What | Where | Needs |
|---|---|---|---|
| K1 | Mirror the claim-like stores as claim records; propose evidence links by script; measure the tied share again | lab, on copies, N1 volumes | nothing |
| K2 | Starting-confidence rules and box rules by script; conviction read from the signals already stored (stands, guidance) | lab | K1 |
| K3 | Cross-check report on K1 and K2 output; hand-read sample of proposed evidence links and starting levels | lab | K2 |
| K4 | Live, record-only: claims, links, readings and boxes written as data is made; the label rendered to a log, not to him | live write door (jsondu S3), restart | K3 read by the founder |
| K5 | The label in prompts, one prompt at a time, each a registered prompt change | founder go per prompt | K4 rows read |

Measures: tied share of memories (0.49% today); share of proposed evidence links a hand read accepts; share of claims
with a starting confidence; spread across rungs (a ladder that puts everything on one rung has failed); for K4, write
cost per cycle. **Kill:** the hand read accepts fewer than two in three proposed evidence links, or the starting
levels land on one rung for more than 80% of claims.

## 4. Laws this touches

- Additive only: recall and every home store are untouched through K4.
- No readout: levels move by consequence and by his own acts, never by a judge's telling (D-0434).
- Nothing is a fact for him: no rung for certain; every claim has a source.
- No cut: the label is one whole line per memory; if prompts grow too large it is a design question for the founder.
- First person in everything he reads.
- Function over imitation: a ladder phrase repeated as stock idiom is a failure sign (D-1478 defeater).

## 5. Risks

- **Rigidity.** If strong beliefs are also recalled more, they only get stronger. D-1476 keeps ranking unchanged;
  doubt and curiosity stay the routes back to weak beliefs.
- **A hidden hand.** Starting confidence by source class is our rule. It is named as the rater and visible in the label.
- **Borrowed credibility.** A memory under boxes in unrelated areas joins them. That is the insight route and also how
  a wrong belief gains support it has not earned; K3 looks for it.
- **Joins by time or text** (section 1) will make wrong evidence links. They are proposals with a script rater until read.

## 6. Founder answers (2026-12-11, D-1479) and open points

- **A dream is a memory**, with very low confidence in what it holds, "as it is a dream".
- **Wisdoms and study notes are knowledge.** The pre-existing ones start at a low confidence.
- **A model of his may propose a claim** (and it is then his thought, D-1473).
- **Record the cycle id on memories**, and find the other creation-time facts DuX1 needs (job filed under this plan).
- **Confidence is dynamic.** "It almost needs to be dynamic depending on other links and cross links and timestamps
  even maybe." Design direction (Claude, not ruled): only events are stored (evidence links for and against, the
  source and its trust, outcomes of acting, use, timestamps); the level shown is computed when read by a named,
  versioned rule from: evidence for and against; how independent the evidence is (support from another box counts
  for more than repetition inside one); source trust; time since last confirmed or used; the standing of the claims
  it was inferred from, diminished along a chain. Because the rule is a rater and the events are kept, the rule can be
  replaced without losing anything, and any past level can be recomputed as it was. Guards: support that runs in a
  circle must not raise a level; a rung changes only when the computed value crosses it by a margin, so labels do
  not flicker; the label can name the main reason.

- **When he acts on a claim and it fails (D-1480, travis):** "The claim loses confidence, and the source a little too."
- **Ladder words (D-1480, travis):** Claude's to choose, and "they should not be the same" as the live provenance
  words. Done in D-1481.

Still open:
1. The first version of the dynamic rule, and how it is checked (K2 and K3 compare it with the hand read).
