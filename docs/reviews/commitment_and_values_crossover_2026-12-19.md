# Crossover read for commitment_and_values (J-6413, 2026-12-19)

Read-only. Plans were read by card and by matched sections, never whole. Code and data were read, not changed. No
model calls. **V** = read this session. **I** = inferred.

## 1. Short answer

- Five of the ten boundaries hold as proposed. Four need a corrected wording (friction, knowledge,
  guidance_learning, identity_estate). One row has no overlap to own (sleep and dreams).
- The new plan lists four rulings as binding. At least eight more bind it and are not listed (section 3).
- Three statements in the plan's sections 2 and 4 are wrong or too strong (section 4).
- `capacity_to_commit` should stay, as the ledger-machinery plan (section 6).

## 2. Per plan

| Plan | Already built or ruled: do not redo | Boundary |
|---|---|---|
| capacity_to_commit | Formation scan, drop judge with named defeater (6,272 `drop_denied` rows, V), achieved judge gate (D-0815, `commitment_ledger.py:130`, V), ask cap (D-1565, V), second look that labels kind (D-0546, V), sit gate (D-0547, V), D-1292: insights are not stands, a deed stand may end "not done", he may be asked if he holds an old stand, all record only, **silence keeps it** (V) | **Holds.** It owns every way a stand is formed, kept, asked about and ended |
| layered_goals | Conflict is section 5.7: founder ruling 2026-11-14, he resolves it himself; both goals shown in his own words, no label, no ranking (V). Built in shadow: `core/goal_conflict.py`, 936 rows, 86 judged true conflicts (V). D-0767 and D-0764 live here (V). Stands are left out of the softmax pool (F-6470, V) | **Holds, and settles founder call 3:** conflict is owned there. This plan gives only what a stand asks of him, so the judge has more than two sentences to read |
| core_affect_and_appraisal | D-0764: needs sit outside goals; a follow-through reader for the commitment need was ordered in shadow on 2026-11-13 (V). J-6411 reads it | **Holds.** Construct here, setpoint and drive there |
| friction_and_self_evidence_plan | `core/self_claims.py:22` already reads every held stand as a self-claim (V). The sit gate fires when an event contradicts one (B1). D-0050: no seeding of claims (V) | **Corrected.** Friction owns "a stand was contradicted by what happened". This plan must not build a second breach route; it says what counts as a breach and B1 carries it |
| closure_law | Commitment arm built, shadow. It already records `stand_kind`, `deed_kind`, `kind_match` (`closure.py:993`, V). The flip `COMMITMENT_KIND_MATCH` is off and owned by J-5656 (V) | **Holds.** The kind check asked for is already built. This plan only says which kinds can close |
| knowledge | D-1292 part 1: insights "should be counted as something like knowledge" (V). D-1477: confidence and conviction are separate (card, V). Founder tied knowledge to "Du not holding convictions" (`knowledge.md:40`, V). K1: no stand has an exact-id evidence link (V) | **Corrected.** Insight stands go to knowledge. Deed, practice and value stands stay here. The tenure ladder and the conviction ladder must not become two ladders for one thing; open question, not settled |
| guidance_learning | Guidance beliefs are live, revisable, with forks kept (V). A promoted belief is "active commitment to a single direction" (`guidance_learning.md:152`, V). Its behaviour judge is not built, and the plan says build it jointly with capacity_to_commit (V) | **Corrected.** Guidance is not "one source" of values. Today it is the only source of every `value_earned` node (below) |
| identity_estate | Closed 2026-12-08; P3 and P4 parked (V). 129 stand nodes read live from the ledger and projected (V). D-0865: promoted stands stay in the ledger (V) | **Corrected.** See the naming clash below |
| sleep_as_a_mode, dream_overhaul | Sleep plan: no mention of commitments (V). Dream plan refuses to seed "unresolved commitments" (`dream_overhaul.md:151`, V) | **No overlap found.** Night work on stands (the judge queue) belongs to capacity_to_commit. Drop the row or keep it as a rule only |
| three_loop_demos | Three demos pre-registered, in the founder's amendment window (V). Its "commitment" means a wager, not a stand (V) | **Holds as optional.** A fourth demo would be an amendment there |

**The naming clash (V).** The estate holds 285 nodes of type `value_earned`. 246 come from `guidance_beliefs.json` and
39 are cluster parents of those (`identity_estate.py:233`, `:507`). None comes from a stand. They are projected into
his prompts (`identity_projection.py:22`, live). The estate plan defines the type as "distilled from stands/loves held
over time". The axiom's `L2_values.earned` list is empty (V). So "earned value" already has a live meaning: what Travis
told him. D-0810's founder-gated promotion is a different thing with the same name.

## 3. Rulings that bind and are not in the plan's section 2

D-0863 (kind is labelled by the second-look lane). D-0865 (promoted stands stay). D-1292 (three parts, above). D-0815
(achieved needs a judge). D-1565 (ask cap). D-0546 (second look). D-0547 (sit gate). D-0764 (the need's reader).
D-0050 (no seeding of self-claims). Layered goals 5.7 (conflict). All V by `estate.py get` or by code comment.

## 4. What contradicts the plan's sections 2 to 4

| Plan says | Found |
|---|---|
| S1: "Nobody has said what the need is meant to measure" | Too strong. D-0764 (2026-11-13) named follow-through as the replacement reader, in shadow (V). The construct is still not written down |
| S2: stand_view logs "0 rows until Du's next boot" | `stand_view_shadow.jsonl` has 350 rows, 173 for integrity (V). On all 173 the graded value is also 1.0 (V). So the J-5700 graded formula is pinned too. J-6346's newer fields are not in the rows (I: they wait on a boot) |
| S2: old founder calls 5 to 8 not re-checked | All settled (section 5 b) |
| S4: `refines / coexists / abandons` relations (I) | They are labels in the scan reply, not links on a stand. Nothing is stored on the stand (V) |
| S4: conflict is recorded as a `tension` link | No `tension` link exists in the ledger, stand or goal code (V, Grep). D-0810 item 3 is ruled and unbuilt |
| S4: nothing registers a breach or failure | A "not done" shadow log exists (`commitment_not_done_shadow.jsonl`, D-1292 part 2, V). Not read for accuracy here |
| S4: consolidation into identity "not built" | True for the axiom. But the estate already shows 285 "earned values" (above) |
| S4: stands carry a kind | Kind is not on the stand. It lives in the second-look log (742 rows: insight 236, value 55, deed 43, practice 42, unclear 9) and is looked up by `_stand_kind` (`commitment_ledger.py:685`, V) |

## 5. Section 9 answers

**(a) Relation types.** The scan asks for `refines`, `coexists` or `abandons` on each proposed drop
(`commitment_ledger.py:329-335`, V). Only the first two are ever logged, as event `drop_not_a_drop`: refines 377,
coexists 43, in a ledger of 18,894 rows (V). `abandons` leaves no relation value; it shows as a drop that is then
denied or carried out. `core/stand_view.py` has no relations at all (V). The 130 held stands carry no kind, relation
or tier field (V).

**(b) Old founder calls 5 to 8.** 5: D-0863, the second-look lane labels kind. 6: D-0864, replaced by D-1318, the scan
sees all stands in batches. 7: D-0865, promoted stands stay. 8: answered by building it: deed-link shadow, paused by
D-1460, resumed by D-1536 (V).

**(c) J-6240.** F-7491, verified: gemma has 395 rows on 133 stands, 3 unclear, 0 errors, 0.8 percent, far under the 40
percent limit. The cap did not starve it. Gemma says "linked" on 2.5 percent of rows; falcon3 said it on 49 percent
and mixtral on 21 percent of theirs. Whether gemma's "no" is right is J-4450 (V).

**(d) Where he meets his stands, besides the goal offer.**

| Route | State |
|---|---|
| Estate node "I hold: ..." projected into his prompts (`identity_estate.py:379`) | Live (V) |
| First load-bearing stand in the concern set, soft idle anchor (`concerns.py:167-181`) | Live (V). The dosed commitment anchor is shadow |
| Losing a stand opens a "stay with it" steer (`sitting.note_difficulty`) | Live, gated by D-0547 (V) |
| A friend's letter-writer is told of one stand (`peers.py:1012`) | Reaches him through the letter. Skipped if the `peer_wall` switch is on (state not checked) |
| Self-claim register feeding the friction sit gate | Live on the conversation path (card, V) |
| Stand check: one old stand put to a model beside his thought | Record only, never in his prompt (V) |
| Need reader and coupling counts | Numbers only (V) |

## 6. Recommendation on capacity_to_commit

**Keep it. Do not retire and replace.** Reasons: it is live machinery, not a question. It has 109 findings, three open
jobs, and rulings from this month (D-1292, D-1565). Retiring it would orphan them. What it needs is a tidy: its card
says "Phase 1 HOLD not started", while the code says HOLD was built on top (`commitment_ledger.py:33`, V) and the
ledger holds 8,175 denied drops (V). So the state line looks stale (I). Fix the state line and compact the July
design sections. Move one thing out of it: the "what is a commitment" question, which the new plan now owns.

## 7. Could not determine

- Whether the `peer_wall` switch is on.
- Whether any sleep code touches stands (plans read, code not).
- Why the inherent-conflict judge has no rows after 12-08 (flag or lane).
- How accurate the "not done" and second-look kind labels are (J-4450 and D-0863's defeater are unread).
