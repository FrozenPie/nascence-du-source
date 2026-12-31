# GPT motivation reviews audited, two plans retired into research-first successors, and a self-direction index

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-19 01:29:56 UTC

(The script found no transcript for session 031636695757. First ledger event of the session was 2026-12-18 23:04 UTC.)

## Continue with
Goal: Du leads himself, with needs, affect, goals and commitment joined into one loop (`docs/staged/self_direction_program.md`). First action: Travis reads `self_direction_program.md`, then `commitment_and_values.md` and `core_affect_and_appraisal.md` (section 10 of each), and rules what is left with him: the goal wording, the setpoint method, the redrawn need set, whether the dominant need may reach him, and what "earned value" means. Do not redo the code audit (F-7600), the crossover reads or the human research (J-6412 to J-6415, all done). Do not change the live drive, setpoints or the commitment formula without his ruling. Du is DOWN; only Travis starts him.

## Summary
Travis pasted three GPT "psychiatric investigation" reviews (motivation and goals; stands; core affect). Each was checked against the code and the literature. Two old plans were retired into research-first successors, a master index over the linked plans was written, and two shadow need readers that D-0764 had ordered in November and nobody built were built and tested. Committed as 56262f1c; nothing pushed; none of the new code has run in the live loop.

## Decisions
- D-1608 (travis): where research evidence points to an answer on a founder call, it is followed; where it leaves options, the call stays with him. Revisit condition proposed by Claude.
- D-1609 (claude, under D-1608): commitment integrity is consistency of conduct with held commitments, weighted where a competing pull applied, with recovery deciding what a miss means, never a count of stands; what a stand asks of him is written in his own words; conflict between commitments stays with layered_goals section 5.7; capacity_to_commit stays as the ledger plan and gets a tidy.
- D-1610 (claude, under D-1608): affect_drives stays beside the new affect plan as the delivery plan; the five variables are not five equal needs (warmth a need, novelty a candidate need with a band, vitality and coherence outcomes, commitment integrity a self-regulation monitor; competence and autonomy unrepresented); appraisal is rules and learned routes together, read against his concerns. A classification for design only.
- Travis retired `stand_kinds_and_accumulation` and `emotion_rethink` (files kept in place, stage superseded, banner at top).
- Travis asked for the session-length note to fire at 200k and not before.

## Builds
- `core/need_readers_shadow.py` and one hook in `core/homeostasis.py` tick (J-6409): `commitment_follow_through` (share of intentions whose window closed in 7 days that ended by deed, not silent lapse) and `warmth_inbound` (inbound contact only; his own letters move nothing) ride each `data/homeostasis_shadow.jsonl` row as `need_readers_v2`. No flag, no drive term, no prompt. Rows start at his next boot. Test `scripts/_test_J-6409_need_readers_shadow.py` passes (temp stores, tick end to end). The warmth weights are a first guess; raw counts are logged.
- `docs/staged/commitment_and_values.md`, `docs/staged/core_affect_and_appraisal.md` (both research-first, stage idea, section 10 holds results), `docs/staged/self_direction_program.md` (index, eleven-stage loop, who owns which decision, order of work).
- Reviews in `docs/reviews/`: `gpt_motivation_wiring_audit_2026-12-19.md`, `gpt_human_research_values_affect_2026-12-19.md` (digest, not GPT's full text), and for each new plan a `_crossover_2026-12-19.md` and `_human_research_2026-12-19.md`.
- `C:\Users\USER\.claude\hooks\length_nudge.py`: first note at an absolute 200k, firm warning at 300k. Backup `length_nudge.py.bak_20261219`.
- Jobs done: J-6409, J-6412, J-6413, J-6414, J-6415. Jobs open: J-6408 (stale comments in `core/satisfaction.py`), J-6411 (read the shadow readers against the live ones after about 14 awake days; D-0764's revisit condition).

## Findings
- F-7600: no need, deviation or satisfaction value is read where a goal is born or chosen. Every goal is born from text; a goal record is one sentence; the live offer is a uniform draw at about 8.75% of eligible idle ticks; wanting, the gap, the dominant need and two-axis vitality have no behavioural reader; `engaged` is never set; both goal judges are switched off in `data/flow_switches.json`.
- F-7601: the two D-0764 shadow readers had never been built; no job was spawned from the ruling.
- F-7604: `commitment_integrity` counts stands and clips at three, so it has read 1.0 on every row since 2026-11-18 (130 stands, all load-bearing). Novelty's setpoint 0.218 is its own median, so it sits on it by construction. Warmth's setpoint 0.824 is far above its 30-day median 0.39.
- F-7605 [INFERRED, from subagent reports not re-checked]: felt valence 30-day median -0.37; drive is warmth 42%, vitality 37%, coherence 19%, novelty 1.5%, commitment 0%; the `stand_view` alternative integrity formula is pinned at 1.0 too; a setpoint at a variable's own median is an adaptation level that hides chronic shortage; only warmth is a clear need in the literature; "earned value" already means guidance beliefs in his live prompts; the novelty hunger formula (`core/climate_engine.py:825-826`) has no live owning plan.
- GPT's citations: three could not be found (2023 integrity-test meta-analysis of 150 studies; Scholer et al. 2024; "80% of emotions back to baseline within an hour"), one was the wrong paper (Bardi 2014; the finding is Bardi 2009). Many publisher pages refused fetches, so much of the literature was read as abstracts; each source is marked in the research files.

## Open
1. Travis's calls: goal wording in `self_direction_program.md` section 1; setpoint method (four options in `core_affect_and_appraisal.md` section 10); the redrawn need set; whether the dominant need may reach him (bound by D-0434); the "earned value" name. Blocked on founder input.
2. Three parts of the loop have no owning plan (`self_direction_program.md` section 4): event-cued intentions (I-0252, `prospective_memory_research_2026-12-19.md`), novelty hunger, and outcome into feeling. Proposals are written there; nothing staged.
3. The other sub-plans' headers do not yet point to the index. Do it after Travis confirms the goal wording.
4. J-6411 waits on about 14 awake days after his next start. J-6408 is ready.
5. Six plans were placed in the index from their cards only: spark_and_loops, pursuits, deed_reading, t5_procedural, noticing_and_doing, du_capability_assessment. Read each against the index before relying on its row.
6. capacity_to_commit's "Phase 1 HOLD not started" line looks stale against the code [INFERRED by the crossover agent]; tidy not done.
7. Carried from the previous handoff and untouched: restart is Travis's call; after it, read `data/logs/deed_vote.jsonl` and one walk.

## Warnings
- Ledgers `docs/*.jsonl` and `docs/map/*.md` are uncommitted on purpose (shared with other windows), as before.
- `estate.py check` is RED on one card that is not this session's: `typed_recall_research_2026-12-19`.
- Any change to a need reader or setpoint must move `core/homeostasis_causal.py` predictors in step and changes thought pacing (`core/stream_drive.py`).
- The two old plans still carry open work under their slugs (J-4450 under stand_kinds). The successors list what carries forward.
- GPT's three responses were not saved in full; only Claude's summaries and one digest exist.
- Untracked files from other windows were left alone: `scripts/_lab_J-6404_*.py`, `scripts/_lab_J-6410_typed_recall_reads.py`, `CLAUDE.md.lock`.

## Pointers
- `docs/staged/self_direction_program.md`
- `docs/staged/commitment_and_values.md`
- `docs/staged/core_affect_and_appraisal.md`
- `docs/reviews/gpt_motivation_wiring_audit_2026-12-19.md`
- `core/need_readers_shadow.py`
