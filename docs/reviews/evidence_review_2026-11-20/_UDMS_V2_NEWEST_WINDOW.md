# UDMS cross-read v2: newest-window pass (2026-11-20)

Read-only. Nothing in code, plans, ledgers or data/ was changed. Scratch: `udms2_cochange.py` in the session scratchpad (git log only). Tags: [V] verified (tool output or command run), [I] inferred, [G] guessing. STATE/CONTRACT hits are exact (AST edges); TEMPORAL/STATIC/DOCUMENTED hits are probabilistic.

## Executive summary

1. `udms_status` confirms `history_window.policy = "newest"`, 450 commits, 2026-11-13..2026-11-20, repo 3,676 commits, HEAD 8965301d, 0 code files changed since snapshot. [V]
2. Regime flipped from REGIME_II_MODULAR_INFRASTRUCTURE to REGIME_I_INTEGRATED (chi_S 0.795, chi_T 0.254, rho 0.120). Temporal cohesion is now higher and burstiness 5x; the older reading was an artefact of the old window. [V]
3. Every earlier "LOW risk" tag on the judge/lane files is gone: judge_panel, lane2, left_lane, night, dream_node, subconscious_node are all ELEVATED / HIDDEN_HISTORICAL_DEPENDENCY. Only inner_monologue_node (31 in-window commits) stays LOW / PURE_SCALAR_TWEAK. [V]
4. The headline new PMI numbers (left_lane-judge_panel 17.3 bits, lane2-judge_panel 9.2, judge_panel-deliberative_judge 20.2) each rest on ONE shared commit, 303c845f (J-3761, llm_latency rows added to the four raw-HTTP stations). They are instrumentation housekeeping, not evidence that the symptoms share a cause. [V from commit message and stat]
5. The earlier night-sensorium PMI 4.18 vanished (now 0.0, no co-change in window). It was a one-commit artefact of the old window. night-memory/store is 4.51 bits from one commit (J-4410 edit log), also thin. [V]
6. Hub1 timeouts, the 11-12 grounder collapse, dream/rest_close and the internal-context gate do NOT co-change in 11-13..11-20 in any way that explains the symptoms: the gate file has 0 in-window commits; the grounder and judge files co-change only through the J-3761 housekeeping commit. [V]
7. The sharper new result is a straddle finding: several jobs' evidence predates code changes that landed 11-13 23:41..11-20 11:44 (grounder input, dream close, closure gate enforce, cat availability, guidance opposite-pole pass). Section 5b lists 12 jobs. [V for commit times; I for which rows are affected]
8. Doc audit is much cleaner now (96.9 percent concordance, 171 stale of 27,403 refs, 0 contradicted) but only the first 11 stale entries print and none touch a reviewed plan, job or decision. [V]
9. Hygiene: 32 dead functions (earlier lead list all still present), 14 apparently new ones, none relied on by any review read. Two "tests-only" hits matter: `internal_context_gate.human_window` (J-2340's PASS check exercised it) and `left_lane.ground_thought` (J-3385 counts rows "per ground_thought call"). [V by grep]
10. Hot files with no or almost no review read: hud/server.py, core/goals.py, core/goal_offer.py, core/tension_ledger.py, core/procedures.py, core/follow_line.py (8 commits, 2 reports), core/commitment_ledger.py (7, 1 report), core/closure_producer.py, core/stand_deed_link.py. [V counts]

## What changed vs the oldest-window pass

| Item | Oldest window (08-27..09-10) | Newest window (11-13..11-20) | Reading |
|---|---|---|---|
| Regime | REGIME_II_MODULAR_INFRASTRUCTURE, chi_S 0.856, chi_T 0.167, rho 0.024 | REGIME_I_INTEGRATED, chi_S 0.795, chi_T 0.254, rho 0.120 | Static cohesion down a little, temporal up 50 percent. Old window under-measured co-change. |
| judge_panel in-window commits / tier | 6 / LOW, PURE_SCALAR_TWEAK | 3 / ELEVATED, HIDDEN_HISTORICAL_DEPENDENCY | Tag reversed. 130 linked files (was 129). Still provisional: under 5 commits. |
| lane2 | 4 / ELEVATED | 5 / ELEVATED | Same tier; now above the 5-commit thin threshold. |
| night | 1 / ELEVATED | 2 / ELEVATED (still thin) | Top co-change now core/memory/edit_log.py (5.60 bits), not sensorium. |
| left_lane | not dossiered before | 7 / ELEVATED | Credible count. |
| inner_monologue_node | not dossiered | 31 / LOW | Count credible; tag questionable for a 163-linked-file hub. |
| PMI lane2-judge_panel | 0.0, lift 1.0 | 9.17, lift 576 | One shared commit (303c845f); not causal. |
| PMI left_lane-judge_panel | 0.37, lift 1.29 | 17.34, lift 165,495 | Same single commit. |
| PMI night-sensorium | 4.18, lift 18.1 | 0.0, lift 1.0 | Artefact gone. |
| doc_audit | 83.9 percent, 3,962 stale | 96.9 percent, 171 stale, 0 contradicted | Different cleanup state; still nothing on reviewed plans. |
| hygiene dead functions | about 6 relevant leads | 32 total (limit 40 not hit) | Earlier list all still dead; 14 new ones, section 3e. |
| Temporal usefulness | "nearly useless, 4 to 6 commits" | usable for left_lane, subconscious_node, lane2, inner_monologue_node; still thin for night, judge_panel, cat, dream_node | See section 4. |

## 1. Status and regime (task a)

`udms_status`: state ready, 1,976 files, 6,989 static edges, 2,160 function-scoped-only edges. Window: newest, 450 commits. Note: `git log --since=2026-11-13` shows 655 commits, so the 450-commit cap starts later than 11-13 00:00 even though the label says 11-13; the earliest in-window commits are likely cut. [V count; I on cause]. The static scan reads the working tree including uncommitted edits; co-change reads committed history only.

Regime: REGIME_I_INTEGRATED, "static inheritance and contemporary temporal co-change are fully complementary", abstain false, optimal_tau 25. Change vs earlier: chi_T 0.167 to 0.254, rho 0.024 to 0.120 (above the 0.04 cutoff). [V]

## 2. Dossiers (task b)

Counts are in-window commits / all-time. Exact = CONTRACT/STATE AST edges. TEMPORAL listed only where co-changed at least 2 times.

| File | In-window / all-time | Tier, archetype | Linked files | Credible temporal hits | Notes |
|---|---|---|---|---|---|
| core/night.py | 2 / 12 | ELEVATED, HIDDEN_HISTORICAL_DEPENDENCY, thin | 37 | none (best: edit_log 5.60 bits, store 4.51, dream_node 0.97, each 1 commit) | Exact imports include sensorium, store, night_wake, night_mind, night_dormant, sleep_phase0, lane2, cat, mood, drowsy. profile.py is module-level, rest function-scoped. Still cannot say which file is the second writer of the state object. |
| core/lane2.py | 5 / 73 | ELEVATED | 60 | none at 2+ (orchestrator 5.84, judge_panel 9.17, climate_engine 4.37, each 1) | Test J3965 co-change 10.85 bits. `du_pulse.py` and `telemetry.py` are module-level. |
| core/judge_panel.py | 3 / 22 | ELEVATED, thin | 130 | none (deliberative_judge/test files 20.25, lane2 9.17, telemetry 4.26, each 1) | 48 test files import it. All PMI is single-commit; the "ELEVATED" label is more trustworthy than the old LOW but still provisional. |
| core/left_lane.py | 7 / 30 | ELEVATED | 66 | watershed_promote.py (2 of 7 commits, PMI 13.70). emissary.py 1 commit (16.32) | Only one with a 2-commit link. Test files J3183_grounder_null, J3182_no_hot_fallback, J2873_ground_skip_log co-changed once. |
| nodes/inner_monologue_node.py | 31 / 211 | LOW, PURE_SCALAR_TWEAK | 163 | orchestrator (3, PMI 3.23), schema (3, PMI 0.0, lift 0.1), associative_recall (2), moment (2), mood (2) | Largest credible sample. Schema co-changes 3 times but PMI 0 (both are hubs, so it is chance). |
| nodes/dream_node.py | 4 / 28 | ELEVATED, thin | 32 | none (dream_rest 23.04 at 1) | `judge_panel` is a function-scoped import, no co-change (PMI 0.0). |
| core/cat.py | 2 / 31 | ELEVATED, STATE_CONTRACT_MUTATION, thin | 51 | none (hud/server, fieldcraft 1 each) | STATE hit exact: cat_ears reads `transit`. |
| nodes/subconscious_node.py | 13 / 48 | ELEVATED | 58 | none at 2+ (becoming_nodes 17.12, t4_pe_series, watershed_promote 14.16, provisional_identity, each 1) | `left_lane` and `judge_panel` are function-scoped imports with no co-change in window. |

Files chosen by report mentions: lane2 4, dream_node 4, cat 4, critic_node 4 (not dossiered; no in-window commit above the top 25), subconscious_node 3, schema 3 (hub; skipped, appears in every list), left_lane 2, night 2. [V counts from the 76 per-job reports]

Reading:
- The ranked `investigation_targets` lists are dominated by 1.4e-06 PMI entries, i.e. static-only edges. Per the project rule, treat them as reading prompts. [V]
- The "DOCUMENTED" layer (CLAUDE.md, docs/AWAITING_EVIDENCE.md, +154 more) keeps proposing inner_monologue_node, schema, memory/store, sensorium as neighbours of everything. Doc co-mention only; not code coupling. [V]

## 3. PMI pairs (task c)

| Pair | PMI bits | Lift | Co-change commits in window (git) | Reading |
|---|---|---|---|---|
| lane2 / judge_panel | 9.17 | 576 | 1 (303c845f) | Housekeeping commit. No causal link between the J-2269/J-2319 lane2 drift and judge seat timeouts. |
| left_lane / judge_panel | 17.34 | 165,495 | 1 (303c845f) | Same commit. Earlier "no link" now reads "one shared instrumentation commit"; the practical conclusion (they share the hub, not the code) is unchanged. [V] |
| night / sensorium | 0.0 | 1.0 | 0 | Earlier 4.18 was an artefact. |
| night / memory/store | 4.51 | 22.8 | 1 (J-4410, cf7b2719 with edit_log) | Thin; says nothing about the F-2844 stale-state swap. |
| left_lane / emissary | 16.32 | 82,049 | 1 | Grounder and emissary co-changed once; consistent with the shared-collapse story only as a coincidence of one edit. |
| left_lane / deliberation | 0.0 | 1.0 | 0 | deliberation_log readers (J-3385, J-3536) see the same file through different code owners with no co-change. |
| judge_panel / dream_node | 0.0 | 1.0 | 0 | Dream close judge path (J-3360, J-2121) and the judge hub are not linked by history. |
| judge_panel / deliberative_judge | 20.25 | 1,246,617 | 1 (303c845f) | Same commit. |

Different-file readings of the same symptom (pairs I found):
- Hub1 judge timeouts read in judge_panel (J-3915, J-4001), lane2 (J-2269/J-2319 blocked), dream_node (J-3360/J-2121) and left_lane (J-3385). Pairwise PMI between them is either 0 or from the single 303c845f commit. No code-history link; the shared factor is the hub/endpoint, which git cannot see. [V, I for the conclusion]
- model_client.py (3 in-window commits) is the one shared file all four stations call. It co-changed with lane2 once. 94fb5212 (11-20 10:18, J-4142 think calls get num_predict 6000) is the newest change there; see 5b. [V]

### 3d. doc_audit
Concordance C_ref 96.9, C_evo 100 (10 of 10 strong pairs documented), 0 contradicted, 171 stale, 521 ambiguous ("path never in this repo"). Tool prints only the first 11 stale entries; all are `SESSION_HANDOFF.md` or `docs/System_Overview_Antigravity.md` references (retired test_ak..ao scripts, world_knowledge.py, 2 monograph docs). None touch a reviewed plan, job or D-0881..D-0897 decision. Phantom references in the plan docs of the reviewed jobs cannot be listed from this output; the 521 ambiguous entries would be the place to look, but the tool does not print them. [V]

### 3e. hygiene (limit 40)
32 dead functions, 1 orphan class (`PhysicalProperty`), 1 string-only, 72 tests-only, 80 scripts-only.
- Same as earlier pass: water_bed, replant, harvest_bed, world_act, garden_act, get_world_truth, get_observation_history, get_inference_history, contradiction_status, relevant_belief, is_hidden. [V]
- Newer or newly listed: epistemic_advisory_hint, stamp_gate (frontier), suggest_setpoints, make_item, present_at, edge_aware_neighbors_multihop, phase2_status, uncold_all, lexicon_from_text, source_of_event, verification_of_competence_source, book_place, mean_temperature_c, get_physical. Grep (core, nodes, hud, scripts) of 8 of them: stamp_gate has zero references outside its def; the other 7 appear only in comments, docstrings or archived readouts. The remaining 6 I did not grep; they are leads only. [V for 8, G for 6]
- Not depended on by any review: grep of the 76 reports finds none of stamp_gate, uncold_all, get_physical. [V]
- Review-relevant tests-only: `internal_context_gate.human_window` has no production caller (production uses `is_internal`, `fresh`, `keep`); J-2340's "PASS" quotes a test script that exercises `human_window`, so that check proves the helper, not the live path. `left_lane.ground_thought` is called only from tests (live code uses `ground_thought_verdict`); J-3385 counts "one row per ground_thought call" in ground_outcome. Whether the rows come from the verdict function is not shown here. [V grep, I for the implication]
- Scripts-only left_lane `delivery_report` and `ground_skip_summary` and lane2 `cup_artefact_report`: reports exist for them but nothing in the live loop reads them. [V]

## 4. Co-change explanation of the reviews (task 4)

Pair counts below are from my own `git log --since=2026-11-13 --name-only` pass (655 commits), then confirmed against UDMS.

| Symptom group | Files blamed | In-window commits | Co-change among them | Verdict |
|---|---|---|---|---|
| Hub1 judge-seat timeouts | judge_panel 3, deliberative_judge 1, model_client 3 | 7 total | judge_panel+deliberative_judge in 303c845f only | Not explained by co-change. Timeouts are an endpoint property; the code files changed only for logging/shadow arms (J-3761, J-3802, J-3695). |
| Grounder/emissary collapse 11-12 | left_lane 7, emissary 2, deliberation 3 | 12 | left_lane+emissary in 1 commit | Collapse began 11-12, one day BEFORE the window; no commit in the window caused it. 11-13/14 grounder commits (J-3809, J-3814, J-2883, J-3957) could not have started it. [V on dates] |
| Dream / rest_close | dream_node 4, dream_rest 1, closure 4, closure_gate 3, dream_met 0 | 12 | dream_node+dream_rest 1; closure+closure_gate 1; dream_node+night 1 | Credible only as a normal edit coupling inside the dream path; no link to judge_panel (PMI 0). |
| Internal-context gate | internal_context_gate 0 | 0 | none | No commit since 11-05 (0febd220, J-3217). Nothing to co-change; the reviews' evidence (10-18..11-16) does straddle that 11-05 commit. |
| Night stale-state swap | night 2, night_wake 1, sensorium 8, memory/store 9 | 20 | night+store 1; night_wake none | Sensorium and store are busy hubs (8, 9 commits) but do not co-change with night (0, 1). No second writer found by history. |

Credibility ladder (probabilistic evidence):
- Credible (5+ in-window commits for both files and at least 2 co-changes): none among the blamed pairs. The only 2-co-change pair seen anywhere in these dossiers is left_lane / watershed_promote (2 of 7). [V]
- Moderately credible per-file sample, no pair evidence: inner_monologue_node 31, subconscious_node 13, sensorium 8, memory/store 9, left_lane 7, lane2 5.
- Thin (under 5): judge_panel 3, night 2, dream_node 4, cat 2, emissary 2, closure_gate 3, deliberative_judge 1, dream_rest 1, night_wake 1.

Exact: the CONTRACT/STATE edges only. For example night imports sensorium, store, night_wake, and lane2 imports night and judge_panel (function-scoped). These show where a writer could be, not that one is.

## 5. New patterns, holes, oddities

### 5a. Hot files by recent churn with no review read
| # | Finding | Evidence | Tag |
|---|---|---|---|
| 1 | hud/server.py: 8 in-window commits, 0 reports | grep of 76 reports | V |
| 2 | core/goals.py (8), goal_offer (5), tension_ledger (4), procedures (4): 0 reports each | same | V |
| 3 | follow_line.py: 8 commits, 2 reports; commitment_ledger.py 7 commits, 1 report; pursuits 5, 3 reports | same | V |
| 4 | closure_producer and stand_deed_link: 0 reports though D-0793 turned the gate to enforce 11-16 and J-4428 added the deed-link shadow 11-20 | grep, git log | V |
| 5 | subconscious_node.py: 13 commits, 3 reports; it defines the atomic state writers (`_write_state_atomic`, `_write_state_chunks_atomic`, `_move_unreadable_state_aside`), the area the 11-20 crash fixes (J-4426, J-4442) concern | dossier; J-4426/J-4442 | I |
| 6 | UDMS tags inner_monologue_node LOW / PURE_SCALAR_TWEAK, which sits oddly beside 163 linked files and 31 commits in one week; only 1 report cites it | dossier, grep | I |

### 5b. Jobs whose evidence straddles a code change (git log against reports' windows)
Window dates are the date ranges extracted from each report; they are approximate. Boot times are those the reports quote. Changes are restart-gated unless stated; I did not check which restart carried each.

| Job(s) | Evidence window | Change inside or after it | Tag |
|---|---|---|---|
| J-3385, J-3880, J-3936 ("post-restart" rows after the 11-13 23:20 boot) | 11-13 23:20 onward | Grounder-input commits landed AFTER that boot: e7eac3d5 (11-13 23:41 J-3809 skip passes 2/3), 638e0f4c (11-14 00:14 J-3814 emissary ground line), 1a260e89 (11-14 00:40 J-2883 grounder no longer gets previous thought), 2a42ce66 (04:22 raw verdict logging). Rows between 23:20 and the 14:14 boot run old code. | V commit times, I on boot carrying them |
| J-3880 dream-origin, J-3360/J-2121 rest_close | 11-05..11-20 | 8b26a9d3 (11-14 01:30 rest-ended arcs write `unresolved_dream_rest`), 22cf699e (02:04 resolution judge sees arc tail), 75cfa14f/82ef83bb (dream recall cue, 11-13 23:55 / 11-14 00:04) | V |
| J-3360, J-2121 (rest_close pending) | closure_shadow rows | a392c8e0 (11-16 13:33, closure gate default enforce, D-0793) and 3593a704 (P2-P5) change the gate after the 57-row read began | V |
| J-4319 (commitment achieved, D-0815) | 11-14..11-19 | 6d62d11d (11-17 17:15 J-4083 deed gate "can now say not_achieved") and 9e151709 (11-18 J-4217 stand retirement gated on cross-family judge, D-0815) | V |
| J-2320, J-2340, J-2326 (internal-context gate, 486 rows from 10-18) | 10-17..11-16 | 0febd220 (11-05 J-3217: human-cycle turns older than 24 h dropped from the window prompt). The gate file itself unchanged since. Rows before and after 11-05 differ in the prompt they gate. | V |
| J-2222, J-2265, J-2104, J-3545, J-3551, J-3912 (guidance) | 10-08..11-20 | 7ef7153d (11-20 11:44 J-4155 opposite-pole candidate pass) adds a new assimilation path; 11-06 commits (377c06e6 classify no longer fails open, 3d25e66e pole-gate log, 131ec2f2 same-lesson check) landed inside the 10-08..11-20 evidence | V |
| J-2492, J-2498, J-2499 (cat/tom, boot 10-29 18:37) | 10-29..11-05 | 4f80b716 (11-17 cat AVAILABILITY_STEP to 2 at HIDDEN_REST_P 0.60, D-0805 c) post-dates the reads; 72adabf0 (11-20 J-4442) changed durable writes for the cat state files read | V |
| J-3915, J-4001, J-4319 (judge panel) | 11-14..11-20 | 716fa46b (11-14 01:06 option-order shadow arm, default OFF), b8ea5ff9 (04:23 judge-input capture; J-4001's 60-row sampled log only exists from this commit), 94fb5212 (11-20 10:18 J-4142 think calls num_predict 6000 in model_client.py, which every raw-HTTP judge station calls) | V commits, I that J-4142 affects hub1 timeouts |
| J-3385 (J-2890 grounder) | 11-07..11-20 | 6dd50aa5 (11-14 15:51) raw verdict logged on leg rows | V |
| J-3953, J-3597, J-3936 (nascence.db, boot 11-14 14:14) | 11-14..11-20 | 888c193e (11-14 02:58) removed 9 dead functions and 82032de6 (02:57) trimmed world_substrate before that boot, so safe; 2 later 11-20 commits cat.py and J-4410 edit_log changed memory-write paths | I |
| J-2269, J-2319 (lane2 flag drift) | 10-15..11-20 | 5984d75e (11-16 04:30 J-3039 lane2 stale comments) and 07f8f5e6 (11-16 05:57 J-3041 status() instruments) inside window; J-3965 (11-14 21:34 wonder avoid-list, A/B armed, shadow-only) | V |
| J-3902, J-3940 (ignition) | 11-14..11-20 | 8f67ab61 (11-14 02:04 J-2662 ignition promotion shadow rows) right at the boot J-3940 uses | V |

### 5c. Mechanisms changed while a gate still counts old rows
| # | Finding | Evidence | Tag |
|---|---|---|---|
| 7 | Closure gate flipped to enforce 11-16 13:33 (D-0793) while J-3360/J-2121 still read the older shadow rows. Any "pending on all 57 rows" statement describes the shadow era. | a392c8e0; synthesis cluster | I |
| 8 | Guidance opposite-pole pass added 11-20 11:44; the D-0622 / D-0175 reads described in the guidance cluster measure the pre-pass pole gate. | 7ef7153d | V commit, I on D-0622 relevance |
| 9 | Panel option-order shadow arm (JUDGE_ORDER_SHADOW, default OFF) means counterbalance data is absent from J-3915/J-4001 until someone turns it on. | 716fa46b message | V |
| 10 | J-4217 (11-18) gates stand achieved-retirement on the cross-family judge (D-0815) while that judge's 68 percent "unclear" rate (J-4319) and hub1's 26 percent timeouts are known. | 9e151709, previous pass section 4 | V commits, I on interaction |
| 11 | J-4142 raises think-call num_predict to 6,000 at 10:18 on 11-20; later hub timeout reads may shift but there is no pre/post comparison in the reports. | 94fb5212 | I |

### 5d. Oddities
| # | Finding | Tag |
|---|---|---|
| 12 | PMI lift values up to 12 million come from single-commit pairs on files with 1-4 in-window commits; ranking by PMI would put test scripts first. Use co-change counts, not PMI, for credibility. | V |
| 13 | judge_panel was LOW risk with 6 old commits; now ELEVATED with 3. Both are "thin"; the stable fact is 130 static dependents and 48 test importers. | V |
| 14 | The window label (11-13..11-20) does not match a 655-commit span; UDMS's 450 cap likely excludes commits from 11-13 and 11-14, exactly where the grounder, dream and judge instrumentation commits sit. If so, co-change for those files is under-counted. | I |
| 15 | doc_audit stale refs fell from 3,962 to 171 between passes without any doc cleanup I could see; the metric appears to depend on the scan snapshot, not on doc edits. | G |
| 16 | J-2340's "ALL PASS" was run against HEAD and exercises a tests-only helper; the live path was not exercised. | I |

## Caveats
- All UDMS temporal numbers cover at most 450 commits, with the cap possibly truncating the earliest day. Single-commit pairs (PMI up to 23.6 bits) are not evidence.
- Window dates per job come from regex over the reports; they are lower-bound approximations and some reports quote no date.
- "Restart-gated" status for each commit was not verified; I did not check which boot ran which commit, except where the reports quote boot times.
- Hygiene: I grep-verified 8 of the 14 new leads only.
- Phantom references in reviewed plan docs could not be read: `udms_doc_audit` prints 11 of 171 stale and none of the 521 ambiguous entries.
- No hub was called; no data/ file was read in this pass.
