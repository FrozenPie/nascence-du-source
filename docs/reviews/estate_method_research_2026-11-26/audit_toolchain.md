# Planning-toolchain audit (read-only), 2026-11-26

Scope: the 24 skills under `C:\Users\USER\.claude\skills\` named in the brief, their stores under `C:\Nascence\docs\`,
`docs/skill_index.md`, `docs/guidelines/`. Nothing was edited; only `list`/`show`-class reads and source reads were used.
Paths below are relative to `C:\Users\USER\.claude\skills\` unless they start with `docs/`.
"Not found" means I looked and it is not there. Counts were measured on the live files today.

Shared plumbing: `_plan_tools_common/common.py` — `ROOT` (honours `NASCENCE_ROOT`, :27), `atomic_write_text` (:172),
`locked` (:212, creates `<path>.lock`), `log_event` (:317), `load_events` (:351), `file_or_refresh_job` (:395), edge store helpers (:250-311).

---

## 1. Stores

Every JSONL ledger except `session_events.jsonl` is rewritten whole on each change (`load()` -> mutate -> `atomic_write_text`).
No ledger tool has an archive, rotate, prune or move-out operation (grep for `archiv|rotat|prune|retention|shutil.move|os.rename`
across all 24 skills' `.py` files: no hits in any ledger tool; only `lab_env.py` and `plan_files_audit.py` comments).

| Store | Rows / size today | Owner (writes) | Id |
|---|---|---|---|
| `docs/job_queue.jsonl` | 5,037 rows, 12.0 MB (4,584 done / 398 open / 55 in_progress) | `job-queue/job_queue.py`; also `nurse_rounds.py` (:112-121), `findings_log.py spawn-job` (:171-183), `common.file_or_refresh_job` (plan-index, plan-maintain, plan-schema-audit, skill-manager) | `J-%04d` (`job_queue.py:179-181`) |
| `docs/decisions.jsonl` | 1,064 rows, 2.1 MB (12 open) | `decide/decide.py` | `D-%04d` (:71-73) |
| `docs/findings.jsonl` | 5,759 rows, 20.0 MB (5,166 verified / 585 inferred / 8 guessing; 0 retracted; 1,506 with no plan) | `findings-log/findings_log.py` | `F-%04d` (:114-116) |
| `docs/ideas.jsonl` | 212 rows (167 open / 39 promoted / 6 dropped) | `idea-log/idea_log.py` | `I-%04d` |
| `docs/thoughts.jsonl` | 194 rows (138 open / 44 promoted / 12 dropped) | `thought-log/thought_log.py` | `T-%04d` |
| `docs/skill_suggestions.jsonl` | 338 rows (2 open / 285 applied / 51 declined) | `skill-manager/skill_manager.py` | `S-%04d` (:83-85) |
| `docs/plan_snapshots.jsonl` | 6,636 rows, 1.7 MB | `plan-snapshot/plan_snapshot.py` | key = (`date`, `slug`), no id |
| `docs/session_events.jsonl` | 3,859 parseable rows, 1.0 MB | every tool via `common.log_event` (true append, :345) | none |
| `docs/gauge_checks.jsonl` | 88 rows | `gauge-check/gauge_check.py` | `G-%04d` (:72) |
| `docs/nurse_rounds.jsonl` | 63 rows | `nurse-rounds/nurse_rounds.py` | `N-%04d` (:69) |
| `~/.claude/projects/C--Nascence/memory/_memory_edges.jsonl` | 3.0 MB | `memory-links/build_edges.py` (rebuild), `decide.sync_edges`, `idea_log`/`thought_log promote`, `plan_liveness`, `plan_shadow_read` | key = 5-tuple |

### 1.1 job_queue.jsonl
- **Schema** (`_make_record`, `job_queue.py:201-211`): `id, title, briefing, source, spawned_from{type,id}, plan, urgency(1-5), autonomy, lab_mode, isolation, category, status, created, started, done_at, session, not_before, gate`. Added later by commands: `done_note` (:480), `updated_at` (:515), `released_from_started` (:549), `release_why`, `released_at`.
- **Vocabulary, exactly**: `status` = `open | in_progress | done` (:649, :366). `autonomy` = `ready | needs_input | needs_hands` (:619). `category` = `build, analysis, backfill, test, lab_experiment, doc` (:94). `isolation` = `none | required` (:621; default `required` for test/lab_experiment, :95). `spawned_from.type` = `decision|plan|job|plan-schema-audit|finding|idea|thought` (:197).
- **Close**: `done ID [--note]` (:470-484; re-closing is a no-op). `release` returns in_progress to open (:537). There is **no cancelled / dropped / wontfix / superseded status**: a job that should not be done can only be marked `done` with a note, or left open.
- **Archive**: none. Done rows stay in the same file forever (91% of the 12 MB is done rows).
- **Reads**: `list` = one table row per job, title cut to 80 chars (:368); hides done unless `--all` or `--status done` (:387-390); filters `--ready --needs-input --needs-hands --lab --plan --category --isolation --status --in-progress`; **no `--limit`, no `--since`, no text search**. `next [--lab] [--category]` = full briefing of the single top job (:411-444). `show ID` = raw JSON of the whole row (:447-448). Median briefing 1,395 chars, max 37,895. No middle tier (title + first lines of briefing + closing note).
- `job-run/job_run.py plan [--json] [--tier1-limit N --tier2-limit N --tier3-limit N] [--stale-days D]` (:864-883) and `show-tier N` (:892) give a slim per-job dict (`_slim`, :635-642: id, title, plan, urgency, category, source, flags) grouped by tier.

### 1.2 decisions.jsonl
- **Schema** (`cmd_open`, `decide.py:150-153`): `id, plan, question, ruling, defeater, opened, opened_session, ruled, by, ruled_session, source, history[]`; optional `withdrawn: true` (:206), `superseded_by` (:204).
- **There is no `status` field.** Open means `ruling is None` (:287). Withdrawn / superseded decisions are closed by writing `ruling = "WITHDRAWN: ..."` / `"SUPERSEDED: by D-…"` (:208). `by` = `travis | claude` (:327).
- **Close**: `rule` (defeater required, :172-174), `withdraw`, `supersede`; `reopen` pushes the old ruling into `history`.
- **Archive**: none.
- **Reads**: `list [--open] [--plan]` — question, ruling and defeater each cut to 90 chars (:303); without `--open` it prints all 1,064 rows; no `--limit`/`--since`. `show ID` = raw JSON.
- Plan slug validated against `docs/plans`, `docs/staged`, `docs/completed` (:57) plus reserved `toolchain` (:83).

### 1.3 findings.jsonl
- **Schema** (`cmd_record`, `findings_log.py:149-157`): `id, claim, evidence, confidence, plan, session, recorded, by, linked_decision, spawned_jobs[]`, optional `linked_decisions[]`, `tags[]`, `amended[]` (:230), `status: "retracted"` + `retracted{at,why,session}` (:247-248). Live rows also carry `reconstructed`, `renumbered_from` (from the 10-31 wipe recovery).
- **Vocabulary**: `confidence` = `verified | inferred | guessing` (:68). The only `status` value is `retracted`; a normal finding has no status key.
- **Close**: findings are never closed. `amend` and `retract` exist; nothing marks a finding superseded by a later finding or "no longer current".
- **Archive**: none, and `save()` **refuses to write fewer rows than it loaded** (:107-110, "A findings ledger only grows"). Any archive-by-moving-rows design must change this guard.
- **Reads**: `list [--plan] [--confidence]` — claim cut to 100 chars (:269), all matching rows, **no `--limit`, `--since`, `--tag`** (tags are stored but not filterable). `show ID` = raw JSON. Median claim is 1,080 chars and median evidence 793 chars, so the "claim" is itself a paragraph; there is no headline field.

### 1.4 ideas.jsonl / thoughts.jsonl
- **Schema** (identical; `idea_log.py:82-85`, `thought_log.py:94-97`): `id, text, tags[], status, raised, session, source, promoted_to, promoted_at, dropped_why, dropped_at, history[]`.
- **Vocabulary**: `status` = `open | promoted | dropped`. No reopen. `idea_log note` appends to `history` (:152-161); thought-log has no `note`.
- `promoted_to` differs in shape: ideas store a bare plan slug (:104); thoughts store `"idea:I-0004"` or `"plan:slug"` (:129).
- **Archive**: none. 59 open ideas are older than 60 days; nothing flags that.
- **Reads**: `list [--open] [--tag]` (text cut to 100 chars), `show ID` (raw JSON).

### 1.5 skill_suggestions.jsonl
- **Schema** (`skill_manager.py:98-100`): `id, skill, text, source, session, raised, status, resolved_why, resolved_at`. `status` = `open | applied | declined` (:397).
- `suggest` / `resolve` do load-modify-save **without `ct.locked`** (:95-102, :108-115), unlike every other ledger.
- **Reads**: `suggestions [--skill] [--open]` (text cut to 100), and the Suggestions section of `docs/skill_index.md` (open ones only, full text).

### 1.6 plan_snapshots.jsonl
- **Schema** (`plan_snapshot.py:317-323`): `date, slug, stage_word, stage_full, open_decisions, worst_liveness, snapshot_at, backfilled, source, verified`.
- Same-day rows are replaced; all backfilled rows are rebuilt each run. "The store has no retention limit" (plan-snapshot SKILL.md:82). Despite "append-only" in the SKILL text, it is rewritten whole (`save_snapshots`, :289).
- **Reads**: `report` (one row per plan, ~170 rows), `report --plan SLUG` (full dated history), `stalled --days N --limit K` (compact, :462-491).

### 1.7 session_events.jsonl
- **Schema** (`common.py:341-342`): `ts, tool, kind, ref, detail, session`. Append-only.
- **Reads**: only `session_handoff.py rollup --session-id ID` (:379). No general query command.
- Two facts worth knowing: the earliest row in the live file is dated 2026-11-20 although the log began 2026-08-23 (older rows are not in this file; I did not establish where they went — copies exist in the git-ignored `docs/ledger_backups_20261117/`); and line 1254 is a torn half-record (starts mid-string). `load_events` skips bad lines (:361-364).

### 1.8 gauge_checks.jsonl / nurse_rounds.jsonl
- gauge: `id, ts, session, plan, stage, gauges[], severity, note, spawned_jobs[], linked_decision` (`gauge_check.py:171-175`); `severity` = `critical | urgent | watch | new | stable` (:56). Reads: `triage` (live), `board` (latest per plan, note cut to 80), `history --plan`.
- nurse: `id, ts, session, job, plan, category, urgency, tier, action, note` (`nurse_rounds.py:127-131`); `action` = `treated | referred`. Reads: `rounds` (live), `board --limit N`.

### 1.9 Handoffs — `docs/session_handoffs/HANDOFF_<YYYYmmdd_HHMMSS>_<slug>.md`
- 182 files, 2.2 MB. Written by hand with `Write` at the path `session_handoff.py new-path` prints (:160-166). One companion memory file per handoff plus a `MEMORY.md` line (session-wrap SKILL.md:61-65).
- Fixed section names: `Session timing`, `Continue with`, `Summary`, `Decisions`, `Builds`, `Fixes`, `Findings`, `Open`, `Warnings`, `Pointers`.
- **Reads (the only genuinely tiered reader in the estate)**: `list [--n] [--today] [--sort]` (one line each: title 50 chars + summary 90 chars, :279-280); `resume` = brief sections only (`BRIEF_SECTIONS`, :301) + missing-path check + one line for each of 4 earlier handoffs; `resume --sections X,Y`; `resume --full`; `resume --slug`; `latest --n` (full text).
- **Archive**: none. The 182 files sit in one folder; a "spine archive index" exists only as a hand-kept memory file (`reference_nascence_spine_archive_index.md`), not a tool.

### 1.10 Generated reports — `docs/reviews/`
Overwritten each run, no history: `plan_liveness_audit.md` (310 KB), `plan_files_evidence_audit.md` (393 KB), `plan_schema_audit.md` (12 KB), `plan_shadow_read.md` (2 KB), `plan_maintain_run.md` (15 KB); plus `memory/project_nascence_plan_index.md` (88 KB). The folder also holds 180-odd hand-written dated reviews (15 MB total), which no tool indexes except `plan_overlap_audit_*.md` (`plan_maintain.py:168-177` lists the rest as "unharvested" on every run).

---

## 2. Plan-doc conventions the tools expect

**Where a plan lives.** Different tools scan different folder sets:

| Tool | Folders |
|---|---|
| plan-index `collect_plans` (`plan_index.py:105-115`) — reused by liveness, snapshot, files-audit, schema-audit, gauge-check, maintain lint | `plans`, `staged` |
| plan-state / plan-compact (`plan_state.py:70`) | `plans`, `staged`, `shelf` |
| decide (`decide.py:57`) | `plans`, `staged`, `completed` |
| idea-log, thought-log (`idea_log.py:47`, `thought_log.py:53`) | `plans`, `staged` |
| plan-maintain lint valid slugs (`plan_maintain.py:117-125,157`) | `plans`, `staged`, `shelf`, `archive`, `completed`, plus `docs/memory_levels_plan.md` |
| plan-sync check (`plan_sync_check.py:34-44`) | `plans`, `staged` |

`DEFERRED_PLANS.md` is excluded by name. A file is skipped by plan-schema-audit if its first 25 lines carry `not-a-plan` or a `Provenance:` line saying design of record / verbatim / source document (`plan_schema_audit.py:146-148`).

**Header.**
- H1 title (`plan_title`, `plan_index.py:85`).
- A Status line in the header (before the first `## `): `Status:` or `Status —`, optionally bold / blockquoted (`plan_status_line`, `plan_index.py:90-98`; `STATUS_LINE_RE`, `plan_state.py:105`). plan-sync's suggested form: `> **Status: <emoji> <WORD> — <one-line reality>**`.
- The plan-state block directly under the Status paragraph (`write_block`, `plan_state.py:157-171`).

**The plan-state block, exactly** (`plan_state.py:71-78`, `render_block` :145-154): a fence opened with ```` ```plan-state ````, then `key: value` lines, no YAML; `#` starts a comment; empty values are not written.
```
stage: shadow            # idea|designed|built|shadow|live|partial|stuck|deferred|shipped|superseded|retired
phase: <free text>
verified: YYYY-MM-DD     # doc checked against reality; stamped by `set --touch` and `note`
evidence_read: YYYY-MM-DD  # evidence logs actually read; plan-liveness UNREAD keys on this (plan_liveness.py:286)
gate: <file> >= N rows   # parsed by plan_liveness.parse_gate (:296-314)
next: <one line>
open_decisions: D-0280, D-0281   # derived by `sync`; `set` refuses it (plan_state.py:437-438)
history: docs/plan_history/<slug>.md   # set by plan-compact (plan_compact.py:389-392)
cluster: 0-10            # ROADMAP cluster number
```
Field order is fixed by `FIELD_ORDER` (:77); unknown keys are kept and written after the known ones (:146), so a new key such as `summary:` survives every tool.

**Stage vocabulary and emoji.** Two vocabularies exist:
- Block: 11 lowercase words (`STAGES`, `plan_state.py:71-72`).
- Index / ROADMAP: 8 emoji (`plan_index.py:48-52`): 🟢 LIVE, 🟡 SHADOW, 🔵 DESIGNED, ⚪ PARTIAL, 🔴 STUCK, 💤 DEFERRED, ✅ SHIPPED, ⛔ SUPERSEDED.
- Mapping `BLOCK_STAGE_TO_EMOJI` (:308-312): idea, designed -> 🔵; built, shadow -> 🟡; live -> 🟢; partial -> ⚪; stuck -> 🔴; deferred -> 💤; shipped -> ✅; superseded, retired -> ⛔. Acceptable ROADMAP renderings per block stage: `BLOCK_COMPAT` (:346-350).
- Markers added by the index: `⚠` (sources disagree), `🕸` (stale), `❓ UNKNOWN`. plan-snapshot verdict emoji: ❓ 🟢 🐢 🕸 🪨. plan-liveness: 🔔 ⚠ 🕸 ·. gauge-check: 🔴 🟠 🟡 ❔ 🟢. (🕸, 🟢, 🔴, 🟡 and ⚠ each mean different things in different tools.)
- Live data: 143 blocks in plans/staged/shelf; 8 staged plans carry an off-vocabulary stage (`staged` x7, `draft` x1 — e.g. `docs/staged/spark_and_loops.md`, `prompt_seat_routing.md`, `living_substrate.md`), which `lint` reports as `STAGE_VOCAB`. 10 of 86 staged docs have no block.

**Current State section.** Exactly one `## Current State — verified YYYY-MM-DD` heading (`CS_RE`/`VERIFIED_RE`, `plan_state.py:102-104`; `updated` is also accepted; plan-sync additionally accepts a bare date, a bold-paragraph form and the legacy `## ▶ STATUS / PROGRESS TRACKER`, `plan_sync_check.py:64-67`; plan-maintain's lint accepts only the em-dash `verified` form, `plan_maintain.py:133`). Suggested subsections `### What we have / What we need / What we're doing next`. Updates go in as one dated bullet `- **YYYY-MM-DD** (F-XXXX): text`, inserted newest-first directly under the heading by `plan_state.py note` (:546-558), which also re-stamps the heading date and `verified:`.

**Where history goes.** `docs/plan_history/<slug>.md` (37 files, 2.5 MB), verbatim, append-only, each fold under a banner `# History folded on <date> from <path>` (`plan_compact.py:381-387`). The live doc gets a `> **History folded**` pointer line. The derived timeline is `plan_ledger.py <slug>` (reads the five ledgers by `plan` / `promoted_to`).

**plan-compact** (`plan_compact.py:307-397`). Manual only; dry-run by default. Keeps the newest `--keep` (default 1) Current State sections by heading date, moves the rest to plan_history, optionally also dated `###` sub-entries (`--fold-h3`) and dated `- **DATE**` bullets (`--fold-bullets`). Checks cited J-/F-/D- ids against the ledgers (`--strict` aborts on unknown). Refuses if the plan or its history file has uncommitted git changes (:364-380). **Nothing triggers it automatically**: `plan_state.py lint` (`ONE_CURRENT_STATE`, `SIZE_CAP` 40,000 bytes, :303-312) and `plan_compact.py --scan` (:400-412) only report; `plan_touch.py` runs a compact dry-run when a plan is over cap or regrown and prints the command. Per-plan cap exemptions are hardcoded in `SIZE_CAP_EXCEPTIONS` (`plan_state.py:87-99`, three plans). It cannot fold dated paragraphs above the first `## ` heading, and it never touches design sections. Today 20 of 153 docs in plans/staged/shelf are over 40 KB (largest 163 KB).

**`.lock` files.** Created by `ct.locked(path)` as `<path>.lock` next to the target (`common.py:219-225`), held with `msvcrt.locking`, 30 s timeout, **never deleted** after release. plan-state `init/set/note/sync` lock the plan file (:421, :514), which is why 144 `*.md.lock` files sit in plans/staged/shelf, plus `*.jsonl.lock` in docs. They are git-ignored (`.gitignore:29-30`). They are empty marker files, not a sign of a stuck process.

**Other in-doc conventions.** ```` ```shadow-promotion ```` block (`id, log, window, min_rows, green`; plan-shadow-read); a Coupling block for loop-touching plans (plan-schema-audit `coupling_block`, recommended); `[[slug]]` wikilinks (memory-links); ROADMAP must link `plans/<slug>.md` with a stage emoji within 80 chars (`plan_index.py:118-135`); a `project_nascence_<slug>.md` memory file with `name`, `description`, `metadata.type: project`.

**Guidelines.** `docs/guidelines/` holds `cognitive_substrate_agent_guide.md`, `du_hands_manual.md`, `prompt_registry.md`. **There is no guideline for plan docs or indexing.** The nearest thing to one is `docs/completed/planning_process_redesign.md` (the 2026-09-27 design that created plan-state / plan-ledger / plan-compact; it records the founder declining to merge the plan folders: "`plans/`, `staged/`, `shelf/`, `completed/`, `archive/` stay", line 25).

---

## 3. Staleness detection today

| Tool | Signal | What it does |
|---|---|---|
| plan-index (`plan_index.py:634-636`) | file mtime > 21 days, or the words stalled / parked / stuck in the evidence line; SHIPPED and SUPERSEDED exempt | adds 🕸 to the Modified cell. mtime is reset by any touch, including `note` stamps |
| plan-index `resolve_stage` (:371-402) | ROADMAP badge not compatible with block stage (or, with no block, any disagreement between ROADMAP, Status line, memory) | `⚠`; one aggregate job `plan-index:stage-mismatches` (never auto-closed) |
| plan-state lint (`plan_state.py:297-359`) | >1 Current State heading; >40 KB; no block; stage off-vocabulary; bad `verified`; Status line vs block; `next:` naming a ruled decision; `next:` asking the founder with no open decision | prints problems and warnings; exit 1 on problems. No job, no fix |
| plan-snapshot (`plan_snapshot.py:57-58, 363-397`) | days since stage word, open-decision count or `verified:` last changed: >14 slow, >30 stalled; terminal stages = steady | `report` / `stalled`; `session_handoff.py resume` prints the top 3 (:360-368) |
| plan-liveness (`plan_liveness.py:86, 429-445`) | evidence file with no write in >14 days = STALE; missing/empty = NEVER-FIRED; rows after `evidence_read:` = +UNREAD; rows >= gate = GATE-MET | report (310 KB) + `evidence_for` edges. Deliberately files no jobs |
| gauge-check | liveness readings -> severity band | `triage` read-only; `check` is a manual chart entry |
| job-run (`job_run.py:425, 517-545`) | `in_progress` job started >7 days ago (`--stale-days`), with closure hints | listed in `plan` output only |
| job-queue | `not_before` / `gate` not yet met | flagged DEFERRED / GATED in `list`; skipped by `next` |
| decide `list --open` (`decide.py:300-302`) | days open | a column; oldest first |
| idea-log / thought-log `list` | age in days | a column only |
| session-handoff `resume` (:355-359) | cited paths that no longer exist | prints MISSING |
| plan-files-audit | claimed files missing / ambiguous | report (393 KB) |
| plan-schema-audit | required field missing | one `backfill` job per plan |
| plan-maintain lint (`plan_maintain.py:105-195`) | no Status line, no Current State, ROADMAP orphan links, bad decision slugs | report; jobs only for the last two |

**Not detected anywhere:** open jobs that have simply aged (17 of 398 open jobs are >30 days old; 193 carry a gate or not_before); open ideas / thoughts past any age (59 ideas >60 days); findings contradicted or superseded by later findings; a `verified:` date older than N days (no threshold exists — plan-snapshot only notices that it has not *changed*); defeaters that have fired (decide SKILL.md:56 says so); handoffs that are obsolete; plan_history or `completed/` content drifting from the code; a plan whose stage is `shipped`/`superseded`/`retired` still sitting in `plans/` or `staged/` (today 15 shipped + 4 superseded + 1 retired blocks are in the live folders).

---

## 4. Levels of detail today, and the gaps

| Object | One line | Brief (about 10 lines) | Full | One section only |
|---|---|---|---|---|
| Plan | A row in `project_nascence_plan_index.md` (88 KB for all plans; evidence text cut to 160 chars, `plan_index.py:646`). The text is the memory-file description, else the Status line, else the ROADMAP bullet (:471) — not a purpose-written summary | `plan_state.py show <slug>` = the block + bytes, lines, heading count, status line, open decisions (:363-374). It gives state, not what the plan *is* | Read the `.md` (up to 163 KB) | **No command.** `job-run/digest.py` prints headings with line numbers and the first sentence under each (:38-44) so a caller can `Read offset/limit`; it is not wired into any plan tool |
| Plan history | `plan_ledger.py --list --top N` (counts per slug) | `plan_ledger.py <slug> --limit 20` / `--since` / `--open` / `--kinds` (text cut to 140 chars, :111) | `--full`; `docs/plan_history/<slug>.md` | no |
| Job | `list` row (title 80 chars) | **gap** — nothing between the row and the full record | `show` (raw JSON), `next` (full briefing) | no |
| Decision | `list` row (question / ruling / defeater 90 chars each) | **gap** | `show` (raw JSON incl. history) | no |
| Finding | `list` row (claim 100 chars) | **gap**; and the claim is itself ~1,000 chars with no headline | `show` (raw JSON) | no |
| Idea / thought | `list` row (text 100 chars) | — | `show` | no |
| Handoff | `list`, and the "other recent handoffs" lines in `resume` | `resume` (5 brief sections) | `resume --full`, `latest` | `resume --sections X,Y` |
| Session | — | `rollup --session-id` (events grouped by tool) | — | — |
| Skill | `skill_manager.py list` | `show NAME` | SKILL.md | no |
| Whole estate | **gap** — no single "state of everything in one screen" command; `job_queue list`, `decide list`, `plan_index` are separate and each prints its full set | | | |

Gaps that matter most for an organising method:
1. **No stored short summary on any record.** Every one-line view is a truncation of a long field (`[:80]`, `[:90]`, `[:100]`, `[:140]`, `[:160]`), so it shows the opening words, not the point.
2. **No `--limit` / `--since` / paging on `job_queue list`, `decide list`, `findings_log list`, `idea_log list`, `thought_log list`.** `findings_log.py list` with no filter prints 5,759 rows.
3. **No section-level read for plans** and no brief that says what a plan is for, where it stands and what is open in ten lines (the pieces exist separately: block, ledger header counts, memory description).
4. **No per-plan brief that joins sources.** `plan_ledger.py` header (counts, open jobs, open decisions, :188-194) and `plan_state.py show` are two calls and neither includes the other.
5. **Generated reports are whole-estate and large** (liveness 310 KB, files-audit 393 KB, index 88 KB) with no per-plan slice command.
6. **`show` prints raw JSON**, including multi-KB briefing / evidence / history fields, with no field selection.

---

## 5. Archive locations and their rules

| Location | Contents today | Rule |
|---|---|---|
| `docs/plan_history/` | 37 files, 2.5 MB | **Has a rule, enforced by a tool**: only `plan_compact.py --write` writes it; verbatim, append-only; harvested by memory-links as `history:<slug>` nodes |
| `docs/completed/` | 77 `.md`, 1.0 MB, `INDEX.md` | **Has a written rule, not enforced**: `completed/INDEX.md` (2026-07-03) — a plan may enter only if its organ is wired and has verifiably fired (cite evidence), or it is tagged RESEARCH / SPEC-ONLY; reconcile the index on every move. No tool moves a plan here or checks the rule; the index is hand-kept. decide and plan-maintain accept slugs here; plan-state, plan-index, plan-ledger readers of the doc, idea-log do not. 14 of 77 have a plan-state block |
| `docs/archive/` | 43 entries, 24 MB (old plans, dated `awaiting_evidence_*` splits, old HTML overviews, a `findings_wipe_2026-10-31` recovery folder, a recovered events file) | `archive/README.md` (2026-06-24): "shipped & reference plans… Nothing here is pending". It lists 9 files; the folder now holds many more kinds of thing. **No current rule** distinguishing it from `completed/` (both say "shipped"). No tool writes it |
| `docs/shelf/` | 6 plans (+ 6 lock files) | **No written rule found.** By usage: deliberately parked plans (e.g. `idle_executive_plan`, DEFERRED by D-0011). plan-state can edit them; plan-index does not list them, so they have no index row, no snapshot and no liveness reading |
| `docs/staged/DEFERRED_PLANS.md` | a registry doc | excluded from every scan by name; overlaps the purpose of `shelf/` and of `stage: deferred` |
| `docs/reports/` | 31 files | `docs/REORGANIZATION_2026-08-18.md`: "measurements and findings about Du". A one-time sort, not a standing rule |
| `docs/reviews/` | 189 files, 15 MB | Mixed generated tool output (overwritten) and hand-written dated reviews. No rule; no index except plan-maintain's "unharvested" list |
| `docs/session_handoffs/` | 182 files | never archived; no rule |
| `docs/ledger_backups_20261117/` | 116 MB of `.HEAD` / `.post_wipe` / `.replayed` ledger copies | one-off incident recovery; git-ignored; no rule |
| `docs/audits/`, `docs/chronicles/`, `docs/exports/`, `docs/lab/` (198 MB) | — | not read by any of the 24 skills; no rule found |
| Backups beside files | `*.bak_closeout_20261121`, `ROADMAP.md.bak-2026-08-23`, `common.py.bak_*` | ad hoc; no rule |
| JSONL ledgers | — | **No archive of any kind.** Closed records stay in the live file |
| Memory dir | 535 files; `reference_nascence_spine_archive_index.md` | hand-maintained "moved to archive index" pointers in `MEMORY.md`; no tool |

Moving a plan between folders is always a manual `git mv`. Nothing updates ROADMAP links, the block's `history:` path, `decisions.plan`, job/finding `plan` slugs or memory edges afterwards (slugs are bare names, so ledger links survive a move, but `plan_index`/`plan_ledger` readers stop seeing the doc once it leaves `plans/`/`staged/`).

---

## 6. Overlaps, contradictions and rough edges

1. **Folder sets disagree** (table in §2). A shelved plan can be edited by plan-state but is invisible to plan-index, snapshot, liveness and schema-audit; a completed plan can hold decisions but cannot be `show`n by plan-state; idea-log cannot promote to a plan in `completed/`.
2. **Two stage vocabularies** (11 block words vs 8 emoji words) with a lossy map: `built` and `shadow` both read 🟡, `idea` reads 🔵 DESIGNED, `retired` reads ⛔ SUPERSEDED. plan-snapshot's `STEADY_STAGES` (`plan_snapshot.py:343`) lists DEAD and RETIRED, which the index can never emit.
3. **Stage vs folder is not reconciled.** `stage: shipped|superseded|retired|deferred` and folder `completed|archive|shelf` express the same thing twice; nothing checks they agree or prompts a move.
4. **Four sources of plan status**: ROADMAP badge, prose Status line, plan-state block, memory-file description. `resolve_stage` still gives ROADMAP priority for the displayed stage (`plan_index.py:390`) even though the block is called authoritative (:392). The Status line is never rewritten by any tool (S-0306), so it drifts by design and only produces a warning.
5. **Three "verified" notions**: the heading date, `verified:`, `evidence_read:`. `note` restamps the first two; liveness reads only the third when present (`plan_liveness.py:317-326`); maintain's lint demands the heading form with an em-dash (`plan_maintain.py:133`) while plan-state accepts hyphen and `updated`.
6. **Three places for "what next"**: the block's `next:`, the `### What we're doing next` subsection (which `note` warns may contradict the new bullet, `plan_state.py:550-554`), and open jobs.
7. **Three history views of a plan**: `plan_ledger` (derived), `docs/plan_history/` (folded prose), `gauge_check history`, plus `plan_snapshot report --plan`. None points to the others except the block's `history:` field.
8. **Three "one row per plan" tables**: plan-index table, plan-index By-Cluster section, hand-written ROADMAP bullets (201 KB). Also `AWAITING_EVIDENCE.md` (161 KB, hand-kept) overlaps plan-liveness.
9. **Closed-state modelling differs per ledger**: jobs use `status`; decisions have no status (ruling null / text prefix `WITHDRAWN:` / flag); findings have a status only when retracted; ideas/thoughts use `status`; suggestions use `status` with different words. There is no shared notion of open / closed / archived to build one filter on.
10. **No terminal non-success state for jobs** (no cancel/drop), so `done` means both "finished" and "abandoned"; plan-index's aggregate mismatch job "never auto-closes" (plan-index SKILL.md:95-97).
11. **Whole-file rewrite of large ledgers.** Every finding recorded rewrites 20 MB; every job change rewrites 12 MB. `atomic_write_text` needed a 40-try retry for Windows sharing errors (`common.py:183-190`). Size is also why every `list` is slow to read.
12. **`findings_log.save` shrink guard** (:107-110) blocks any future move-out of rows; `job_queue.save`, `decide.save`, `idea_log.save` have no such guard (and no protection against a truncated read either: `ct.read_text` returns "" on error, the cause of the 10-31 wipe — `findings_log.py:78-84`).
13. **Hardcoded root.** `plan_index.py:37` hardcodes `C:\Nascence` and ignores `NASCENCE_ROOT`, while `common.ROOT` honours it; every tool importing `pi.ROOT`/`collect_plans` inherits that on dry-runs.
14. **Locking is uneven**: `skill_manager suggest/resolve` (:95-115), `gauge_check check` (:166-177) and `plan_snapshot snapshot` do load-modify-save with no lock; plan-maintain has "No locking" (SKILL.md:94).
15. **Stale SKILL text.** plan-sync says "Nascence isn't a git repo" (SKILL.md:97); plan-state SKILL says lint exits 1 on problems (:64) and also "always exits 0" (:73); plan-files-audit names a dated report file (SKILL.md:23) while the code writes `plan_files_evidence_audit.md` (`plan_files_audit.py:36`); plan-index SKILL.md:24 has a mangled path; plan-snapshot calls its store append-only while rewriting it.
16. **`plan` slug hygiene**: 1,506 of 5,759 findings have no plan, so they never appear in any plan ledger; `_ungrouped_J-XXXX` sentinels leak from job-run (`job_run.py:674`); thought `promoted_to` uses a `kind:id` prefix and ideas do not.
17. **Session-events log is not a durable history**: earliest live row 2026-11-20, one torn line; yet session-wrap treats it as ground truth.
18. **Tags** exist on ideas, thoughts and (optionally) findings, with no shared vocabulary, no tag on jobs / decisions / plans, and no cross-ledger tag query. `cluster:` on plans is the only shared grouping key and it is plan-only.
19. **Memory duplication**: each plan has a memory file, each handoff has a memory file, plus a `MEMORY.md` line — a parallel index (535 files) that plan-index reads for its "evidence" text.
20. **Open skill suggestions**: in the store only S-0336 (prompt-registry) and S-0337 (plan-maintain: add a pending-restart manifest step) are open (285 applied, 51 declined). `docs/skill_index.md`'s Suggestions section (lines 43-434) still lists many as open (S-0298, S-0019, S-0021, ...), so that generated file is out of date relative to the store; it is regenerated only by `skill_manager.py scan`.

---

## 7. Extension points

**(a) A per-record short summary field**
- Plans: add `summary` to `FIELD_ORDER` in `plan-state/plan_state.py:77`. Unknown keys already round-trip, `set summary="..."` works today with no code change (`_cmd_set`, :432-441), and `plan_index.plan_state_block()` (:315-339) already returns every block key — so `collect_rows()` (:471) can prefer `block.get("summary")` over the memory description for the "evidence" cell. Add a lint check in `lint_one` (:297) and a `FIELD_CHECKS` entry in `plan-schema-audit/plan_schema_audit.py` (list starts :158; "append one entry" is its stated extension surface).
- Jobs: `_make_record` (`job-queue/job_queue.py:201-211`) + `--summary` on `add`/`spawn`/`update`/`done` (:615-679); render in `_fmt_row` (:355-368) instead of `title[:80]`. `done_note` (:480) is already a closing one-liner and is not shown by `list`.
- Findings: `cmd_record` rec dict (`findings-log/findings_log.py:149-153`) + `--headline`; `cmd_amend`'s `new` map (:215-218) to backfill old rows; render in `cmd_list` (:269) and in `plan_ledger.rows_for` (:126).
- Decisions: `cmd_open` rec (`decide/decide.py:150-153`) and `cmd_rule` update (:182-183); render in `cmd_list` (:302-303).
- Ideas / thoughts: rec dicts at `idea_log.py:82-85`, `thought_log.py:94-97`.
- Shared helper: a `one_line(rec)` in `_plan_tools_common/common.py` (beside `resolve_text_arg`, :146) that returns the summary field or falls back to today's truncation, so every reader changes in one place. `plan_ledger.one_line` (:87) is the existing local version.

**(b) An archive operation**
- Plans: a new subcommand in `plan-state/plan_state.py` (it already owns `find_plan` :110, `PLAN_DIRS` :70, the lock, the block and `log_event`), e.g. `archive <slug> --to completed|shelf|archive --why`. It should set `stage`, stamp the block, move the file and its `plan_history` pointer, and log one event. The folder-set constants to unify first: `plan_index.collect_plans` (:105-115), `plan_state.PLAN_DIRS` (:70), `decide.PLANS_DIRS` (:57), `idea_log.PLANS_DIRS` (:47), `thought_log.PLANS_DIRS` (:53), `plan_maintain.lint_conventions` (:117-125) — best moved into `common.py` as one `PLAN_DIRS` / `ARCHIVE_DIRS` pair. `plan_compact.compact` (:364-397) is the model for a safe move (dry-run default, git-dirty refusal, verbatim, atomic write, event).
- Ledgers: add `archive_rows(store, predicate, archive_path)` to `_plan_tools_common/common.py` next to `atomic_write_text` (:172) and `locked` (:212), and have each tool's `load()` optionally read the archive for `show`/`find` (`job_queue.load` :107 and `find` :184; `decide.load` :61 / `find` :76; `findings_log.load` :78 / `find` :119). Three things must change with it: the findings shrink guard (`findings_log.py:107-110`), `next_id` (max over live rows only — `job_queue.py:179`, `decide.py:71`, `findings_log.py:114` — would reissue ids if the highest rows were archived), and the readers that open the files directly: `plan_ledger.read_store` (:66), `plan_state.ledger_rows` (:231) and `open_decisions_for` (:175), `plan_compact.known_ids` (:114), `plan_index.open_decisions` (:427), `job_run._load_findings` (:504).
- Handoffs: `session-wrap/session_handoff.py` `_all_handoffs` (:207-223) is the single reader; an archive subfolder plus a glob change there is enough.

**(c) A tiered read command**
- The pattern to copy is `session_handoff.cmd_resume` (:319-376): `BRIEF_SECTIONS` (:301), `--sections`, `--full`, `_sections()` (:305-316, a generic `## ` splitter).
- Plans: extend `plan_state.cmd_show` (:363-374) with `--brief` (block + `summary` + `plan_ledger.render` header counts, :188-194) and `--section "<heading>"` (reuse `plan_compact.sections`, :98, or `session_handoff._sections`); `job-run/digest.py md()` (:38-44) already produces the heading map with line numbers for an outline tier.
- Ledgers: add `--limit`, `--since`, `--brief` to `cmd_list` in `job_queue.py` (:371, parser :643-653), `decide.py` (:282, parser :344), `findings_log.py` (:254, parser :323), `idea_log.py` (:131), `thought_log.py` (:156); and `--fields` / `--brief` to each `cmd_show` (`job_queue.py:447`, `decide.py:308`, `findings_log.py:275`). `plan_ledger.py` already has the flag set to mirror (`--limit --since --open --kinds --full`, :226-235).
- Estate-level: no host exists. The natural place is a new small command beside `plan-maintain/plan_maintain.py` (which already imports every tool's functions, no subprocess) or in `common.py`, composing `pi.collect_rows()`, `jr.compute()` (`job_run.py:653`), `decide list --open` and `plan_snapshot.cmd_stalled` (:462) into one screen.
