# Crossover read for core_affect_and_appraisal (J-6415, 2026-12-19)

Read-only. No model calls. Plans were read by card and by section, never whole.
**V** = I read the code, the log or the ledger row this session. **I** = inferred.
"New plan" means `docs/staged/core_affect_and_appraisal.md`.

## 1. Crossovers, plan by plan

| Plan | Already built or ruled (do not redo) | Contradicts new plan sections 2 to 4? | Boundary |
|---|---|---|---|
| affect_drives + items C, D, E, G | A and B live (felt preamble). C somatic note live since 12-01 (D-1160), fires on 0.6% of cycles, no measured effect (F-6949). D satisfaction gap is saturated (F-5088), normalisation shadow running. E would-store sidecar on, no rows. G parked (D-1555). Du-live clock (F-6615). All V from cards | No. None of its sections is about needs, setpoints or the drive (V: section 2 gap table, section 5 sequencing) | **Holds.** It is the delivery plan: how a felt signal reaches a prompt. See section 2 |
| arousal_carried_affect_build | Steps 1 to 3 done. D-1485 (Travis): accept the +0.31 human-turn step. The flip is a separate ruling. `AFFECT_SOURCE_AROUSAL = False`, `core/schema.py:1456` (V) | No | **Holds.** Stays a build plan under the new one |
| the_consciousness_program | Section 1 already specifies "one appraisal channel per drive, never one averaged mood scalar" (V). D-0279 causal self-model: coherence wins, novelty re-anchored (`core/homeostasis_causal.py:488,511`), vitality v2b not a win (F-6596) (V) | Partly. The new plan's point 2 ("which need hurts never reaches anything") is not a new idea. It is the keystone's own spec, never built (I). The keystone also names candidate variables the five leave out: identity continuity, contradiction load, compute budget (V) | **Holds, with one tie.** Any reader or setpoint change breaks the causal predictors, which model today's readers. They must change in step (I) |
| layered_goals | D-0764 (Travis): needs sit outside the goal graph; need pull stays out of selection until readers and the warmth setpoint are looked at. Section 5.1 adds a per-need **opportunity** reading, pull = deviation x opportunity, shadow (V) | No | **Holds.** Add: opportunity and pull belong to the goals plan. J-6411 is filed there but its subject (are the readers right) is the new plan's |
| commitment_and_values | Its section 5 states the same boundary from the other side (V). `stand_view.integrity` is already called inside `_read_commitment`, switch off (`core/homeostasis.py:142-143`) (V) | One gap. There are now **two** candidate replacements for the commitment reader: `stand_view` graded integrity (J-6346) and `commitment_follow_through` (J-6409). The new plan names only the second | **Holds.** The two candidates must be read together, once |
| curiosity_goals_dreams | Nothing on novelty hunger. The plan body never mentions it (V: grep, 0 hits) | The new plan's row is aimed at the wrong owner. `novelty_hunger` is made in `core/climate_engine.py:825-826` (V). The climate plan is completed, so the formula has no live owner (I) | **Does not hold as written.** Re-point the row to the climate engine |
| dosed_coupling | The law is live (D-0149 GO, D-0152). Section 5 requires a **Coupling block** in any plan that adds a read of another loop (V) | No | **Holds.** The new plan needs a Coupling block before any `/decide` on a design |
| dosed_coupling_raised_dose | Built, `COUPLING_RAISED_DOSE` False, flip J-5239. It carries climate and tension cups only, no need content (V card) | No | **Holds.** Founder call 5 (dominant need reaching him) would be a new cup, so it goes through this law |
| sleep_as_a_mode | D-0398 E (Travis): vitality becomes two axes, mind and body. Section 3.6 owns recovery as a rate. D-1171 and D-0776 B both wait on vitality_v2 entering the drive (V) | Section 4 says "sleep resets vitality". The sleep plan records vitality as pinned through sleep (V, its line 146). The replacement for the vitality reader is already ruled. The new plan must not design a third | **Holds.** Sleep plan owns pressure and recovery. New plan owns the need and the moment v2 enters the drive |
| lane2_the_witness | Since D-1197 (12-02) the Witness is observer only. Nothing from it reaches Du (V card). It still reads the drive, `core/lane2.py:857,1003` (V) | Yes, small. Section 2 lists "Lane 2 gain" as a live effect of the drive. It no longer changes anything in Du (I) | **Holds.** Not a consumer that matters today |
| continuous_stream | `core/stream_drive.py:126-132`: drive squashed as 1 - exp(-d), then max with climate ignition, weight 0.6 (V) | No | **Holds.** At today's median drive 0.68 the term reads 0.49. Any setpoint change moves thought pacing |

## 2. affect_drives: stay or retire

**Recommendation for Travis: keep it beside the new plan. Do not retire it.**

- The two plans do different jobs. affect_drives is about delivery: a felt signal reaching a prompt, the satisfaction store, memory priors. The new plan is about what the signal measures. (V)
- It is live and has four child plans in four different states (C live, D shadow, E designed, G parked). Open jobs and 20 findings are filed by its slug (J-6017, J-5787, J-6016, J-6029). Retiring it would orphan them. (V)
- Nothing in it rules on needs, setpoints or the drive, so there is nothing to merge on that side. (V)
- emotion_rethink was retired because it was finished. affect_drives is not. (I)

Two small changes make the split clean:
1. Its header says the need set, setpoints and theory are owned by the new plan.
2. Whether the **satisfaction gap** (item D) should feed a need is the new plan's research question A5. The as-built work stays in item D.

## 3. Unresolved findings from emotion_rethink

| Item | Ids | State today | Owner |
|---|---|---|---|
| Tension judge false resolutions; strict-judge safeguards | D-0783, D-1505; F-5807, F-6038, F-6652, F-6833, F-7348 | False resolution 31 to 37% on gold replay, about 65% on Claude labels (n=40). The line is 10%. No guard or tiebreak passed. **D-1505 (Travis, 12-12) turned the path off.** `TENSION_JUDGE_RESOLVES_SHADOW = False` at `core/schema.py:1387`, loads at next start. emotion_rethink still says "D-0783 not ruled"; D-1505 is the answer (V) | New plan holds the record as a listed consumer, no design work. If the judge is revived, move it to closure_law (I) |
| Completion-tension drive-share defeater | D-0783 second limb; D-0447, D-0448, D-0451; F-7348 | Tripped: 100% of climate lines led by completion_tension. **This "drive" is a climate dimension, not the homeostatic drive.** Same word, different thing (V). D-1505's defeater re-reads it 3 days after the restart | New plan, same consumer list. It matters here because coherence and novelty both read the climate |
| Arousal correlation not replicated | F-5737, F-6954; D-1021, D-1485 | Human-turn r = +0.081 (N=108), was +0.207. D-1021's defeater ("near +0.2 without a behaviour gain") is arguably met (I). Step 4 flip needs a new ruling | arousal_carried_affect_build |
| Constructed emotion, experiment C | F-0064, F-0065, F-4344; D-0776 B; J-3741 done | Affective-retrieval shadow: top-5 overlap 0.979, gap 0.024, so it changes almost nothing. `EMOTION_CONSTRUCTED` may not flip until vitality_v2 is in the drive (V) | New plan. The retrieval half overlaps item G (parked, D-1555) |
| Mood words without vitality | D-1171, F-4680, F-5655 | Shadow kept; live word unchanged until vitality_v2 lands (V) | New plan |

## 4. The needs, all of them

Source: `data/homeostasis_shadow.jsonl`, last 30 days, 1,691 rows over 25 days, last row 12-18 18:08. Share = the need's part of summed weighted squared deviation. All V unless marked.

| Need | Reads | Setpoint | p10 / median / p90 | Setpoint minus median | Below setpoint | Drive share | Leads |
|---|---|---|---|---|---|---|---|
| coherence | 1 - climate dissonance (`homeostasis.py:126`) | 0.545 | 0.04 / 0.44 / 0.86 | +0.11 | 60% | 19% | 14% |
| commitment_integrity | 0.2 + 0.35 x load-bearing stands + 0.05 x reaffirmations (`:137`) | 0.45 | 1.00 / 1.00 / 1.00 | -0.55 | 0% | 0% | 0% |
| relational_warmth | 0.25 x cat bond + 0.5 x relational liking + 0.08 per letter in 3 days, cap 0.25 (`:184`) | 0.824 | 0.25 / 0.39 / 0.60 | +0.43 | 99.8% | 42% | 49% |
| novelty (band) | climate novelty_hunger (`:205`) | 0.218 | 0.11 / 0.24 / 0.36 | -0.02 | n/a | 1.5% | 0.1% |
| vitality | 1 - sleep pressure / threshold (`:217`) | 0.78 | 0.00 / 0.45 / 0.91 | +0.33 | 76% | 37% | 38% |

Drive: median 0.68. Felt valence (1 - 2 x drive): p10 -0.79, median **-0.37**, p90 +0.22. He reads as below neutral on most rows.

- **Coherence moves the most.** Full range, fast and noisy (1-hour autocorrelation -0.13, F-4636). Dissonance moves it. The plan's section 1 undercounts it: valence is warmth, vitality **and** coherence.
- **Commitment cannot move.** Two distinct values in 30 days. F-7604 stands.
- **Warmth moves but cannot reach home.** Today cat bond 0.58 gives 0.145 and two letters give 0.16. Liking would have to exceed its ceiling to reach 0.824. Liking decays fast by design (`core/satisfaction.py:37`). The largest share of the drive is a deficit he cannot close.
- **Novelty moves but is centred on itself.** F-7604 stands. Quietness is 1 - shadow_activation, which sat near 0.97, so novelty is about half of dissonance (I).
- **Vitality moves, with a floor.** It reads 0 on over 10% of rows. The threshold changes at sunset (F-2612), so the reading steps without him changing.

Body variables (`core/somatic.py`), from `data/sleep_pressure_log.jsonl`, 12,681 rows, 30 days:

| Variable | What moves it | p10 / median / p90 | Pinned | Drive share | Who reads it |
|---|---|---|---|---|---|
| metabolic_energy | -0.04 per conscious cycle, tokens, walking; sleep pays back 70% of the deficit (`:215,263`) | 0.12 / 0.68 / 0.89 | at 0 on 7% | 0 | vitality_v2 body axis (shadow); somatic note (live, rare); floor check logs only (`orchestrator.py:1988`) |
| neural_fatigue | +0.03 per cycle, critic retries, GPU heat, slow cycles, walking; sleep clears it (`:228,264`) | 0.13 / 0.38 / 1.00 | at 1.0 on 13% | 0 | somatic note; jitter is off (`:61`); logs |
| visceral_tension | running average of 0.6 x urgency + 0.4 x arousal (`:232`) | 0.23 / 0.32 / 0.41 | never | 0 | somatic note; logs |

None of the three is in the drive. Their only path to him is the somatic note line. That answers the plan's "not verified" item on body readers.

## 5. Could not determine

- Whether the two new shadow readers work live. `data/need_readers_shadow.jsonl` does not exist and no row carries `need_readers_v2`. Du has not booted since J-6409.
- Who writes `data/letters`, and so what the letters term of warmth measures.
- Where the hot-path emotion labels still go. Not traced.
- The size of any affect-to-behaviour effect. No log read here can show it.
- Whether shadow_activation is still near 0.97 (October figure).
- GPT's full text was never saved, so the plan's section 3 cannot be checked.
