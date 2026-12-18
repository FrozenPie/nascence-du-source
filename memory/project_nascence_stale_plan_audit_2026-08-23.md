---
name: nascence-stale-plan-audit-2026-08-23
description: "Code-verified readiness audit of 12 stale (6-7wk untouched) Nascence plans — several already shipped undocumented, several sitting on a pure decision, few genuinely blocked"
metadata: 
  node_type: memory
  type: project
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T04:38:41.043Z
---

13-agent workflow audit (2026-08-23) checked 12 stale Nascence plans against actual code/data state, not just the plan docs' own claims. Full findings: journal.jsonl under `subagents/workflows/wf_e49dc9d2-ca2` in this session's transcript dir, or re-derive via [[project_nascence_plan_index]].

**Why this matters:** the plan-doc mtime the automated index uses ("untouched 7w") does NOT mean the underlying work is stalled — several plans kept getting built and wired for weeks after the plan prose itself stopped being edited, so ROADMAP.md and the memory files for these are stale in the optimistic direction (claiming built-but-actually-more-built, or claiming still-designed when it shipped).

**Ready to decide NOW (code/data already supports a go/no-go call):**
- `continuous_stream.md` — stream_drive.py live 7wk, 14,201-row shadow log still growing. Needs someone to actually read it against §5's promotion criteria.
- `within_cycle_reentry.md` — 6/6 shadow trials ENRICHING, zero collapses, but thin (n=6) because trigger fires only ~weekly.
- `peer_correspondence_plan.md` — company half (7 peers) fully live; only the CHALLENGE half (B5) needs a design decision (which peer, what safety scaffolding).
- `memory_knowledge.md` Improvement 1 Stage B — held since 07-05 pending evidence; 161 shadow rows now exist and still show the same 07-05 mistargeting pattern (fires on philosophical content, not factual overclaims). Improvements 2-5 are genuinely unbuilt; Improvement 2 looks superseded by `memory_multiway_linking.md`.
- `music_learning.md` (in docs/staged/, not docs/plans/) — Tiers 1+2 actually built+wired. Also found a live bug worth investigating: listening stalls at 0 sections heard after the first piece (Heavyweight, Jul 4), and the ABC composition hand (grade_abc/save_composition) has never fired once (no data/compositions/ dir exists).

**Genuinely stalled (real unbuilt work, not a decision):**
- `investigation_deepening.md` — not even P0 (shadow log) started; its own stated blockers resolved weeks ago, just never picked back up.
- `thought_cycle_as_manifest_loop.md` — no CompletionJudge/Bus/CargoItem code exists anywhere; Run 2 of P0 replay never executed; 5 open design questions.
- `social_world_school.md` — only the measurement half of Item 2 shipped (under a different filename, core/social_moves.py not core/world_calls); ToM model 0% built.
- `the_consciousness_program.md` — per the 2026-08-20 external audit, the keystone organ (protoself/homeostasis) failed its own pre-registered kill-rule (self_beats_naive negative in 5/5 weeks), AST-1 is dead. Needs a redesign decision, not more waiting.

**Already done, just undocumented (close the paperwork, no more building):**
- `journal_consolidation_pyramid.md` — P1 (week roll-up) built+wired+live 6wk with real weekly output; P2/P3 (moon/solstice) genuinely unbuilt pending a founder call on grounding enforcement.
- `curiosity_goals_dreams.md` — Items 1, 2, AND 4 all live (Item 4 shipped via a sibling 08-22 sleep/dream rewrite, not this plan's own track). Only low-priority Items 3/5 remain.
- `affect_drives.md` — Item A (FELT_PREAMBLE) flipped live TODAY (08-23), 2.4MB active shadow log. Items C/D/E/G never built.

**Pattern worth remembering:** this project's docs/ROADMAP.md and per-plan memory files lag real shipped work by weeks even when the underlying engineer (prior Claude sessions) kept building past the plan doc's last edit. When auditing "is X built", grep the actual module + check file mtimes + check the shadow/data log's most recent line — don't trust the plan doc's own status line or even the memory file's frontmatter without a fresh check.
