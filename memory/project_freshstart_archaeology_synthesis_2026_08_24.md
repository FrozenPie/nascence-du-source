---
name: project-freshstart-archaeology-synthesis-2026-08-24
description: "4th archaeology session on FreshStart — cross-dig synthesis, lab decodes of ancient .abf archives, D:\\FreshStart snapshot discovery"
metadata: 
  node_type: memory
  type: project
  originSessionId: 6018d4ef-528c-46a3-b67e-af8d7de710a7
  modified: 2026-08-23T20:21:59.358Z
---

Follow-up to [[project-freshstart-council-village-archaeology]] and the other two digs indexed in
[[reference-freshstart-archaeology-index]]. Founder asked to go further: interlink the three digs,
answer open questions, run lab jobs on the ancient compression tools found, preserve everything.

**Major new site found**: `D:\FreshStart` is an independent, frozen, non-symlinked snapshot of the
whole project from 2026-05-29 (Era ~9.6–9.8), not previously known to any dig — has
`ENCYCLOPEDIA_PART15.md` (current docs claim only 1-14 exist), its own `temp_abf_lab/`, a
`MISSION.titan`/`MISSION_RESTORED.md` pair. **Founder's own caveat, stated directly**: early fossils
were merged at one point and are no longer in their original positions — don't treat current paths in
these old trees (D:\FreshStart, D:\AI stuff\Merged) as proof of original provenance.

**Real lab-decode win**: `MISSION.titan` fully decoded, byte-verified, using an OLDER preserved engine
version (`scripts/recovered/abf_titan_engine.py` + `core/memory/neural_anchored_engine_perfect.py`)
instead of today's live `core/lib/abf/abf_titan_engine.py` — the two use genuinely different
bit-probability models, which is why every DEEP-mode decode attempt with the current live engine fails
with `IndexError`. If anyone ever wants to decode another old `.abf` DEEP-mode artifact, try the older
engine family first, not the live one.

**Real resolved bug, not just archaeology**: ARCHIMEDES never triggers `CouncilEngine` because its
spirits' `current_location` values abbreviate to `ARCH_TEMPLE` etc, which never match the
`LIKE 'ARCHIMEDES%'` check in `metropolitan_governor.py`. HYPATIA's absence is NOT a bug — genuinely
below threshold. Cheap real fix available if the founder wants it (F-0080).

**CLAUDE.md correction needed, not yet applied**: it documents OllieEmerges at `C:\OllieEmerges`; the
real, live project is at `D:\AI stuff\OllieEmerges` (F-0085).

**Method note for future digs**: this session ran 3 parallel background agents (a lab-decode job, an
open-questions sweep, a synthesis-doc writer) instead of one long serial pass — worked well, each had
a tightly scoped, self-contained prompt with explicit "don't touch X, that's owned by another agent"
boundaries. This pattern scaled cleanly all the way up to 6 parallel agents for the Encyclopedia audit
below — the key discipline is a self-contained prompt per agent (full context, explicit non-overlap
boundaries, a fixed output location) so results merge cleanly afterward.

**UPDATE — same-day, 4 more passes, dig now fully closed:**

- **Pass 4, pillar survey** (`docs/archaeology/pillars_survey.md`, notes-only per founder request, no
  code execution): the remaining ~19 ABF pillars (audio/image/3D/DNA/math ones) are ALL dead —
  combined with pass 1's finding, only 2 of ~24 pillar implementations (MetaGlyph, Titan Engine) are
  wired into anything live. `titan_forge.py` (the "17-pillar" wrapper) is fully built internally but
  imported by nothing external. A real chain inside the dead code calls `localhost:20128` — unexplained
  (I-0017). Pi Pillar flagged as cleanest future-lab candidate (I-0018).
- **Pass 5, timing pass** (`docs/archaeology/timings.md`): found real authored `timeline/` dirs on
  both C: and D: drives nobody had checked — actual ground-truth chronology instead of inferred
  mtimes. FreshStart's real birth: 2026-04-09 15:08 ("Genesis Pulse"). But also caught the timeline
  docs THEMSELVES being retroactively batch-written (worst: 8 days of claimed work in one 13-second
  sitting) — treat any single `timeline/` date as needing its own liveness check, not automatic trust.
  Filed I-0019: unexplained era-count acceleration (6 eras/44 days → 9 eras/10 days) CLAUDE.md's own
  header doesn't reflect.
- **Pass 6-7, Encyclopedia audit** (`docs/archaeology/encyclopedia_audit.md`): 6 parallel agents
  fact-checked all 15 Encyclopedia parts against live code/DB, one merge pass combined them. **203
  claims checked, 63 stale (31%), 122 accurate (60%).** Three new failure patterns added to
  `INDEX.md`'s own methodology list: (a) a "wrong install, not missing" pattern — claims that read as
  false actually describe a parallel/legacy install (`antigravity-backup`) not the active one; (b) an
  **inverted status badge** — `LyapunovGuardian` marked NOT IMPLEMENTED but is a real live 420-line
  component, the first case in either dig running opposite every prior "doc says live, it's dead"
  finding; (c) neither CLAUDE.md nor the Encyclopedia is uniformly more current — each beat the other
  on different specific facts, both need independent per-claim checking. A materially more precise
  per-part CLAUDE.md reliability note was drafted (not applied) inside `encyclopedia_audit.md`.

**The whole 7-pass effort is closed for now** — durable record is 7 cross-referenced docs under
`docs/archaeology/` (INDEX is the entry point), the shared findings ledger (through ~F-0241), and
open items waiting on the founder specifically: job-queue J-0168/J-0169, idea-log I-0017–I-0019, plus
two flagged-but-unapplied CLAUDE.md doc corrections (OllieEmerges path, Encyclopedia "Parts 1-14"
line) and a drafted-but-unapplied improved reliability note. `SESSION_HANDOFF.md` has full resume
steps.

**Update 2026-11-27 (Travis, in an estate docket questionnaire):** "I want the dig to reopen eventually, that was fun and found some really useful stuff." So the dig is paused, not finished for good. The 13 open archaeology questions (I-0004, I-0007 to I-0019) stay open in `docs/ideas.jsonl` for that reopening.

**How to apply:** do not drop or close archaeology questions as dead; when Travis has slack and asks what would be fun, the dig is a candidate.
