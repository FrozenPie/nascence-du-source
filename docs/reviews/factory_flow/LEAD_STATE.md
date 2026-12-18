# Lead session state (for recovery after context summarisation)

Session id: a37a06b6-2896-4eea-8463-286b55e68a40. Founder asleep; free rein overnight 2026-12-01 to 12-02. Du is RUNNING.
Founder's brief: action the factory flow plan as far as possible; decide open founder questions myself and log them
(OVERNIGHT_LOG.md sec A); assume labs good (sec B) and awaited evidence good (sec C); deliver switches default off, ready to flip;
if tokens allow, same for the DuX1 plan. Be careful with tokens (50% weekly left). Do not commit unless asked (offer in the morning).

Scope correction from founder: the unit is the DATA STREAM, not the prompt. Start from each destination: what would make its outcome
best, what arrives, what is lost per hop, what each factory must do.

## Phase 1 (launched 12 agents, read-only except the DuX1 lab agent)
Outputs under docs/reviews/factory_flow/:
- streams/{conversation,idle_thought,commitments,hands,study_writing,letters_peers,sleep_memory,percepts}.jsonl + .md, percepts_lines.jsonl
- charters/charters_A.jsonl, charters_B.jsonl, self_and_school_judge.md
- open_checks.jsonl + .md
- DuX1 lab: scripts/dux1 + tests + docs/lab/dux1_crossvol_REPORT.md (job J-5384)

## Phase 2 (lead)
1. Merge all stream `changes` and charter `change` rows into one list: docs/reviews/factory_flow/CHANGES.jsonl, dedupe by factory/file.
2. For each needs_founder question: decide, log in OVERNIGHT_LOG sec A, later open a /decide entry (leave OPEN, say what I assumed).
3. Group changes into build waves by disjoint file sets. Frozen functions: helpers in own module + one-line call
   (function_size_ratchet accept --why). Every switch default OFF in code, never added to data/life_flags.json.
4. DuX1 stream writer (rewrite of J-5383): streams/*.jsonl -> DuX1 records (FACTORY, PRODUCT, DESTINATION, STREAM, HOP relations,
   NEED records, ASSESS for breaches), lab only; door questions: where is info lost on a path; what a destination needs that nothing makes.

## Phase 3 (agents, waves, disjoint files)
Build flag-gated fixes. Each agent: UDMS dossier is not available to subagents unless lead called udms this session (done: pmi call).
After each wave: py_compile every touched file, scripts/life_smoke.py in a throwaway worktree if needed, and
python scripts/cut_census.py --check ; python scripts/function_size_ratchet.py check ;
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py check

## Phase 4 (wrap)
- Update factory_flow_plan.md (plan-state, workstream results), jsondu.md (3.4b built), cat plan untouched.
- Record findings (findings_log, --session), decisions (decide open), jobs for what is left; estate cards; estate.py map --write; estate.py check GREEN.
- Morning report: docs/reviews/factory_flow/MORNING_REPORT.md + chat summary: sec A questions, B labs assumed, C evidence assumed, D switches.
- jsondu.md is 45 KB, over the 36 KB cap: fold history (plan-compact skill) if time.

## Ledger so far this session
T-0216 -> I-0224, I-0225 -> plan cat_dux1_subject; F-6301, F-6302; D-1192 ruled (travis); J-5383 (W2, briefing is too narrow, to be superseded), J-5384.

## Progress log
- Phase 1 done: 61 streams, 54 charters, open_checks (47), CHANGES.jsonl (232), BUILD_PLAN.md (19 mechanisms M0-M18, waves 0-3, 21 questions).
- DuX1: J-5384 done (F-6303). Stream writer agent launched (native_streams.py, door questions, rule 4 gap).
- Wave 0 launched (foundation: flow_switch, observer_sink, provenance, percept_ledger, stubs). BUILD_RULES.md is the build agents' rulebook.
- NEXT: on wave0 report -> launch Wave 1 lanes 1A-1F (BUILD_PLAN sec 2), then Wave 2 lanes 2A-2G, then Wave 3 + verification agent
  (py_compile all touched, run tests/test_flow_*.py, cut_census --check, function_size_ratchet check/accept, prompt_registry check + set stale, registry status sets from open_checks.md).
- Ledger still to record: findings from streams (each agent listed candidates), /decide open entries for Q1-Q21 + A1-A3, jobs for section 4 items, plan-state updates, estate cards/map/check, MORNING_REPORT.md.
- 2026-12-02: the 5-hour usage limit hit during Wave 1; all six lanes stopped before editing any existing file, were resumed by SendMessage after the reset
  (agent ids: 1A ab5d62da569f417ed, 1B a934fcedbc106e465, 1C a407c42300df041b7, 1D aba6705c827dd6707, 1E a96bc05bf4e837017, 1F a6d2d9d7fbd65a468).
  A window holds roughly 3.5M agent tokens: run Wave 2 in two halves (2A 2B 2C 2D first, then 2E 2F 2G) and expect another stop.
- DuX1 stream writer done: F-6304; J-5383 closed as superseded; J-5385 queued for the format gaps.
- Wave 1 DONE (1A-1F reports in builds/). 163 tests pass together (wave0 + 1A-1F), py_compile clean, cut_census green, ratchet RED: _think +4 (accept at the end with a reason).
- Wave 2 LAUNCHED, all seven lanes: 2A a0640bc118be6706a, 2B a056aafb4cd034100, 2C aeeb08f4e7d9fe39d, 2D aeec7bcd45fa65d31, 2E a2b036ad327e77612, 2F a1840f5028bef9880, 2G a190bc3bf7e238a03.
  If the usage limit stops them: after the reset, SendMessage each id "limit reset, continue".
- Wave 3 to-do (one agent, after Wave 2): (a) shadow-judge cuts in judge_panel.py, voice_fidelity.py, social_cognition_shadow.py, guidance_behavior_judge.py, sitting.py, pursuit_close_shadow.py, work_grade_shadow.py;
  (b) reconcile the two reply scans: core/reply_commitment_scan.scan_drained (1B) should call commitment_ledger.scan_reply_shadow (1F) so there is ONE prompt site;
  (c) adversarial review that every switch's OFF path is identical (sensorium decorators from 1D, cat.react wrapper from 1E are the risky ones);
  (d) launcher comment block listing every switch; (e) SWITCHES.md: every switch, what it does, flip order, risk.
- Lead after Wave 3: function_size_ratchet accept --why; prompt_registry check + add new sites (reply_commitment_scan.py:139 SHADOW, scan_reply_shadow) + set stale for ids named in build reports + the nine status sets in open_checks.md; cut_census --check; full pytest of tests/test_flow_*.py and DuX1 suite.
- Wave 2 DONE (2A-2G reports in builds/). After Wave 2: 324 flow tests pass, 2 fail (tests/test_flow_1A.py, out of date, W3 fixes); all changed .py compile;
  cut_census green; ratchet RED _think +1; no file created under data/. 87 files changed, +4014 -451.
- Running now: reviewers R1 a74d1dae321a69490 and R2 a542786c26b1b94c0 (read-only, write builds/REVIEW_R1.md, REVIEW_R2.md), W3 build ad7b229e06a81c3df (leftovers + SWITCHES.md).
- NEXT: when both reviews are in, launch ONE fix agent per review (disjoint file lists) to apply S1/S2 fixes (S3 if small); rerun tests/compile/checks;
  then ratchet accept, prompt_registry (check, add new sites, set stale: P-0032 0026 0027 0028 0009 0007 0010 0014 0117 0063 0051 0023 0066 0011 0012 0139 0107 0110 0111 0049 0083 0086 0072 0069 0068 0137 0092 0089 0114 0091 0095 0124 0077; status sets from open_checks.md),
  ledger (findings, decide open Q1-Q21 + A1-A3, jobs for BUILD_PLAN sec 4), plan docs, estate, MORNING_REPORT.md.
