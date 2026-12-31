# Prompt registry (staged 2026-11-20; pointer doc for the plan slug `prompt_registry`)

**Status:** 🟢 BUILT / MAINTAINED. The registry exists and is kept by a check; this file exists so that jobs filed under the plan slug `prompt_registry` (for example J-3597) have a plan doc to carry their notes. It is not a new design and is not in ROADMAP.md.
**Origin:** founder ruling T-0115 (2026-10-31); rule text lives in CLAUDE.md under "Every LLM prompt is registered".

```plan-state
stage: live
phase: Registry maintained by check; green 2026-12-08 (168 sites, 164 live rows)
verified: 2026-12-31
next: Work the open jobs under this slug; J-5468 can run now, most others wait on row/live-hour gates or Du down
```


## Current State — verified 2026-12-31
- **2026-12-31** (F-8114): J-6773: internal Critic wording V3 passed the J-6698 replay bar; CRITIC_INTERNAL_NAMES_ON = True (commits 7df6110e, bca4031c). It rejects fewer than the old wording (59/93 vs 72/93); live read is J-6801.

- **2026-12-31** (F-8097): J-6770 (F-8097): off-message approvals trace to the human Critic prompt having no 'does this answer this message' check outside the TASK rider; by hand only 18 of the 39 approved swapped drafts miss their message. No prompt change; candidate replay is J-6791 (needs GPU).
- **2026-12-29** (F-8090): J-6698: Critic internal wording V2 failed its stored-row replay; CRITIC_INTERNAL_NAMES_ON stays OFF; successor job holds a third wording.

- **2026-12-29** (F-8082): J-6460 replay done (F-8082). Proposal: leave both the TASK rider on conversational turns and the whole-message GOAL ANCHOR as they are; neither loosened the Critic in the replay, and removing either lost catches on swapped drafts. Nothing shipped to the prompt. Axiom-violation drafts were not tested. Open follow-up: the Critic approves most off-topic drafts.
- **2026-12-24** (F-7687): J-6420: P-0008 Critic re-investigated (verdict fix). Internal cycles: 25/709 rejected, LITERALIST label used on the inverse case (F-7687), some corrections supply answers that reach Du's retry (F-7688). Human: 1/47 rejected, task rider on 17/47 (F-7689). Jobs J-6459, J-6460.

- **2026-12-24** (F-7652): J-5814 / D-1361 read (F-7652): gists reach prompts (111 of 249 served rows in 7 days). Whether a thought takes anything from one is not logged. Ruling 'sit beside' stands unchanged.
- **2026-12-17** (F-7347): J-6188: removing the Critic VOICE STYLE sentence did not lift role-fault catch (qwen 1->0, gemma 0->1 of 10; rule +3). Line not implicated; no prompt change (F-7347).

- **2026-12-16**: J-6180 (Claude): the two stale consolidation-area tests are fixed, commit bfa0d84e on jobrun/J-6180, awaiting merge; tests only, no prompt or code change.
- **2026-12-15** (F-7284): J-6207 (D-1516, travis): directness and retreat_in_draft dropped from the self-claim scan P-0015 (prompt, log row, conv_status, du_pulse, conv_status_verdict, three tests). Commit f882638b on jobrun/J-6207, awaiting the run's merge step. Offline tests only, no model call. The draft reply is still sent though nothing asks about it (F-7284).

- **2026-12-15** (F-7254): J-6149 done (F-7254): the pending-restart manifest reads ruled (RULED_OFF) and audit (AUDITED_OFF) dispositions, 23 flags listed, 0 ORPHANED. On branch jobrun/J-6149 (bb861924, a8885894), awaiting merge.
- **2026-12-15** (F-7246): J-6133 (lab, Claude-labelled): on subtle one-sentence faults both Critic seats miss most (qwen 6/40, gemma 10/40 caught; false veto 2/80 and 0/80). Seat rule not met, no seat change proposed. Role faults 0/10 on both; J-6188 tests the voice-style line as the cause.

- **2026-12-14** (F-7224): J-2829 (F-7224): ConsolidationNode's persona Axiom block is dropped on branch jobrun/J-2829 (commit 548ff6fe, waiting for the merge step, then live at next restart) after a 100-batch replay found it no worse on every measure; temperature stays 0.2. Expect each wisdom to cover more cycles, so fewer wisdoms per day. Registry row P-0012 marked stale. Follow-up J-6180 (two tests already failing on master).
- **2026-12-13** (F-7164): J-5904: pending-restart manifest regenerated 2026-12-13; 23 flags, 10 ORPHANED, all accounted for (F-7164: 8 from F-6870, 2 off by D-1505 and D-1460). Follow-up J-6149 stops the manifest counting them. estate check left RED on two map-size budgets (J-6150).

- **2026-12-12** (F-6960): J-3597 read (F-6960): first 20 /quit epochs after J-3073 have 0 uses of the three old mood strings (was 16% pre-merge) and 14 distinct moods; exact duplicates remain (reflective/contemplative x8). Night epochs are all 'unsettled' and dominate themes. Embed-text decision spawned as a follow-up.
- **2026-12-11**: J-5926: decomposed critic D-0699 revisit fired; D-1458 open (pause, retire, keep or label).

- **2026-12-09** (F-6834): J-4135 gemma and yi arms on G done (F-6834): none reaches TPR-FPR 0.4; no local judge usable as Critic ground truth.
- **2026-12-08** (F-6699): J-5468: dedup line replay (F-6699): 0.82/0.80 would block 16/26 more of 210, about a third distinct; DEDUP_EMBED_COSINE stays 0.85, no code change.

- **2026-11-30** (F-6004): J-5012 live re-read of study-note openers after J-4160 wording: I-verb opener 0/60 (was 52%), strict thoughts frame 15%, not-merely 12%, both below A/B-predicted ~30%/27%, so no founder design question raised; body first person fell to 13% (was 78%). See F-6004.
- **2026-11-26** (F-5718): J-4160: P-0072 _NOTE_SYS opener wording changed (subject-first, I in body); A/B opener family 20/30 -> 2/30, not-merely and thoughts frame unmoved; branch jobrun/J-4160, restart-gated

- **2026-11-21**: J-4140: recall-text logging question analysed (F-5411); sampling covers about 9 percent, recall-only log would cost about 190 KB/day; founder call D-0930.
- **2026-11-21**: J-3605 first read of the Scholar non-answer filter (D-0538): 0 dropped, 1 kept consult since 2026-11-06; no data yet, re-read deferred to 2027-02-04.

- **2026-11-20**: Plan doc created 2026-11-20 as a pointer doc for J-3597 (founder answers 3); no design change.
- **2026-11-20**: `docs/prompt_registry.jsonl` is the single list of every prompt Du sends to a model (112 rows covering 118 prompt sites on 2026-10-31), found by `scripts/prompt_site_census.py`. A change that adds, removes, renames or moves a prompt site registers it in the same change, and `python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py check` must exit 0 before a session ends. Do not hand-edit the jsonl; use the tool (`add`, `set`, `retire`). Full how-to and per-prompt investigation protocol: `docs/guidelines/prompt_registry.md`. First inventory: `docs/reviews/du_prompt_inventory_2026-10-31.md`.

## Pointers
- Guideline: `docs/guidelines/prompt_registry.md`
- Store: `docs/prompt_registry.jsonl`
- Jobs on this plan: J-3597 (epoch mood diversity after J-3073, waits on 20 /quit epochs after a restart).
