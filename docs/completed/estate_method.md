# The Estate Method: one front door and four depths for plans, jobs, ideas, thoughts, decisions and findings

**Status:** BUILT, Phases 1-6 (checked 2026-12-08; the plan-state block is the record).

Earlier status text, kept as history: ⚪ PARTIAL 2026-11-26 (T-0194). Phase 1 is built and in use: the `estate` tool, cards for every live
plan and every open idea and thought, the generated `docs/map/`, the triage docket and the rules file. Phases 2
to 6 are designed here and wait on founder rulings (section 8). Rules for sessions:
`docs/guidelines/estate_method.md`. Builds on [[planning_process_redesign]] (2026-09-27), which gave plans their
state block, derived ledger and history fold; this plan covers what that one left out.

```plan-state
stage: shipped
phase: Phases 1-6 built (Phase 6 handoff/review cards J-5168); big maps stay hand-written and cold (D-1102 a, 2026-11-30)
verified: 2026-12-15
gate: none: D-1068..D-1071 ruled 2026-11-27
next: Closed 2026-12-08 (founder). Check jobs still open: J-5060.
cluster: 8
```

## 1. The problem, measured (2026-11-26)

All numbers below were measured tonight. Sources are in `docs/reviews/estate_method_research_2026-11-26/`.

**What agents load** (`audit_read_patterns.md`: all 4,907 transcripts, 4.06 GB, 2026-08-28 to 2026-11-26):
- Planning-estate text is 37.2% of all tool-result characters (157M of 423M).
- Subagents make 3,723 of 4,073 plan-doc reads. 88% of subagents load estate text: median 16.6k characters,
  90th percentile 93.7k.
- Ledger-tool output is 44.9% of the estate load and plan-doc reads 41.0%. Four subcommands make 69% of the tool
  output: `job_queue show`, `findings_log record`, `findings_log show`, `decide show`.
- 70% of plan reads are partial and 49% are a repeat read of the same file in one transcript: agents page.
- 84 reads were refused for size, 941 returned 25k characters or more, and 140 assistant messages near a plan
  read mention stale, superseded or contradictory content.
- 2 plan docs take 20% of all reads; 111 of 288 files were read once.

**What the estate holds** (`audit_toolchain.md`, and my own count):
- 153 plan docs in `plans/ staged/ shelf/` (median 17k characters, largest 163k, 20 over the 40 KB cap), 111 in
  `completed/ archive/`.
- 5,039 jobs, of which 4,584 are done and still in the live 12 MB file. 5,766 findings, 20 MB. 1,066 decisions.
- 212 ideas with 167 never triaged; 194 thoughts with 138 never triaged.
- The maps are too big to be maps: `ROADMAP.md` 200 KB, `AWAITING_EVIDENCE.md` 161 KB, `skill_index.md` 160 KB.

**Why it is this way** (`audit_toolchain.md`):
- No store has a short authored summary. Every one-line view is a cut at 80 to 160 characters.
- Only two readers have depths (`session_handoff.py resume`, `plan_ledger.py`). No plan reader gives one section.
  `show` on every ledger prints the raw row.
- No ledger has an archive. Closed state is modelled five different ways and jobs cannot be cancelled, only done.
- Seven tools detect staleness; none does more than print. Nothing ages ideas, thoughts or ungated jobs.
- Stage and folder are never reconciled: 20 finished or dead plans sit in live folders.

## 2. What outside practice says

Three research passes (reports in the same folder; each marks what was read first-hand and what was not).
The points this design uses:

1. Three tiers with budgets: an index line of about 100 tokens, a body under about 5k tokens, linked detail that
   costs nothing until read. A hard cap on the always-loaded index of 200 lines or 25 KB (Anthropic skills and
   Claude Code memory docs).
2. A stale near-copy is the most harmful extra text. In one 18-model study a single similar-but-wrong passage
   measurably hurt answers (Chroma, "context rot"). So: one home per fact.
3. A shorter view must keep a pointer to the whole text (Manus, "restorable compression"). This matches the
   project's own no-cut rule: a lower depth is authored, not trimmed.
4. Separate "last modified" from "last verified". For automated maintainers the bigger risk is the reverse of the
   stale bot: a pass that touches everything makes everything look fresh.
5. Timers nominate, they do not close. A 20-project study found stale bots sped up closure and came with a drop
   in contributors; valid work was closed.
6. Archive on events (finished, superseded), not on age. Mark in place and filter the index; if a file moves,
   leave a short stub. Ids are never reused.
7. Ideas stay out of the job queue. "Backlog bankruptcy" applies to intentions only, never to findings or
   decisions.
8. A ready-work query is the only front door for "what next" (beads `bd ready`, Task Master `next`). The estate
   already has this in `job_queue.py next`.
9. Stale text is obeyed. One paper found stale references in 23% of 356 repositories' agent config files.
10. The ceremony can become the burden. So this design adds one tool and no new step to ordinary work beyond
    writing a card.

Not verified first-hand, so not relied on: beads' compaction tiers, GTD review steps, Kubernetes stale-day
thresholds, the body of the "Evaluating AGENTS.md" paper.

## 3. The design

### 3a. Four depths

| Depth | Content | Where | Typical size (measured) |
|---|---|---|---|
| 0 line | authored line + live state | `docs/map/*.md`, `estate find`, `estate list` | 160 characters |
| 1 card | what it is, when to open it, live state, open decisions and jobs, section list | `estate get REF` | plan 1.6k (body median 17.2k, so 11 times smaller); job 0.5k (raw row 2.0k) |
| 2 body | one plan section whole; one record whole | `--section N`, `--depth 2` | as big as it is |
| 3 cold | history, evidence, finished and archived | by id or path | not loaded by default |

A reader starts at 0 and goes down one depth at a time, only on the items its task touches.

### 3b. Cards

A card is a short authored record: `line` (160 characters, what the thing is), `open_when` (200 characters, the
tasks for which to open it), `keywords`, `touches` (code paths), `parent`. It says what the thing is and never
where it is up to. State is joined in live from the plan-state block or the ledger row at read time, so a card
cannot go stale when work moves. It carries a hash of its source's shape (a plan's title and section headings; a
record's main text) and is reported stale when that changes.

Cards live in one side store, `docs/estate_cards.jsonl`, owned by the `estate` tool. This was chosen over adding
a `summary` field to six tools because it touches no existing store or tool and can be removed by deleting two
paths.

### 3c. The map

`docs/map/` is generated by `estate map --write`. `MAP.md` is the front door and is capped (200 lines, 25 KB;
it is 3 KB now). `plans.md` has one line per live plan by cluster. `work.md` has open decisions, jobs waiting on
the founder, jobs in progress, and ready-job counts per plan. `intentions.md` has open ideas and thoughts.
`cold.md` lists finished and archived plans by title. `triage.md` is the docket.

### 3d. One home per fact

A plan's state is its block. A record's state is its row. Everything that repeats state is either generated or
a defect. The card writers found 28 plans whose own header and block disagree; these are on the docket as
`CARD_FLAG`.

### 3e. Lifecycle

Timers nominate; closing needs a look and a typed reason through the owning tool. Thresholds are in the
guideline (R11). Parked items name what wakes them. `verified:` moves only when someone checked.

### 3f. Archive

Events, not age. Plans keep their five folders (ruled 2026-09-27) and readers obey the stage word. Decisions are
never archived; findings are never deleted. Closed jobs, closed ideas and old handoffs are cold: absent from the
maps, fetched by id. Physically moving them is Phase 4.

## 4. What Phase 1 built (2026-11-26)

- `C:\Users\USER\.claude\skills\estate\estate.py` with `SKILL.md`: `get`, `brief`, `find`, `list`, `triage`,
  `map`, `cards`, `check`. Read-only on every ledger.
- `docs/estate_cards.jsonl`: 153 plan cards and the open idea and thought cards. Written by Sonnet subagents
  from the head of each doc, then length-checked on import. Several agents read less than they were told to
  (20 to 60 lines of a plan; one batch read only the first 330 characters of each idea). The cards are good
  enough to route by and are not evidence of anything.
- `docs/map/` (six files, 135 KB in all; the front door is 3 KB).
- `docs/guidelines/estate_method.md`: 16 rules.
- A pointer in `CLAUDE.md`.

First docket: 341 nominations. 89 ideas and thoughts the card writers think are absorbed into a plan or are
not ideas (unverified; treat as leads), 69 old thoughts, 62 old ideas, 21 open jobs on closed plans,
20 finished plans in live folders, 20 plans over cap, 18 card flags, 12 open jobs on cold plans, 11 plans with
no block, 8 off-vocabulary stages, 5 jobs in progress over 7 days, 5 jobs naming a plan with no doc.

Not built, by choice: nothing was closed, dropped, moved or edited in any plan or ledger.

## 5. Phases still to build

**Phase 2. Move the readers (no ruling needed).** `job-run` and `nurse-rounds` dispatch templates hand subagents
`estate brief J-NNNN` in place of "read the plan". `job_queue.py show`, `findings_log.py show` and
`decide.py show` default to the card view with `--full` for the raw row, and each `list` gains `--limit` and
`--since`. `findings_log.py record` prints one confirmation line, not the row. `idea_log.py add`,
`thought_log.py add` and `plan_state.py init` take `--line` and write the card. `/session-wrap` runs `estate
map --write` and `estate check`. Measure: rerun `scan_transcripts.py` (kept in the research folder) two weeks
after; the 37.2% share is the baseline.

**Phase 3. Work the docket (needs ruling Q2, Q3).** A batch review of old and nominated ideas and thoughts in
the style of `/decide-review`. A `plan_state.py move SLUG` command that moves a finished plan to its folder,
rewrites links in ROADMAP and other plans, and leaves a five-line stub at the old path. A cancel reason for jobs
(`job_queue.py close ID --reason duplicate|obsolete|superseded|out_of_scope --note`), since today a job that
should not be done can only be marked done. Fix the 11 missing blocks and 8 off-vocabulary stages. Fold or split
the 20 plans over cap.

**Phase 4. Cold ledgers (needs ruling Q1).** At a monthly cut-off, done jobs older than 30 days move from
`job_queue.jsonl` to `docs/archive/ledgers/job_queue/YYYY-MM.jsonl`. Ids stay permanent: the tools keep a small
id index so `next_id` and `show` still work across both. Findings do not move (the ledger refuses to shrink, by
design); they get an authored headline at record time. Needs changes in `job_queue.py`, `job_run.py`,
`nurse_rounds.py`, `findings_log.py spawn-job`, `plan_ledger.py`, `build_edges.py` and `session_handoff.py`, all
of which read the file directly. Test on temp-path stores first.

**Phase 5. The big maps (needs ruling Q4).** `ROADMAP.md` (200 KB), `AWAITING_EVIDENCE.md` (161 KB) and
`skill_index.md` (160 KB) are read as maps and are 6 to 8 times over the front-door cap. Options are in Q4.

**Phase 6. Handoffs and reviews.** 187 handoffs and 375 review files have no index beyond a hand-kept memory
file. Give each a card at write time and add `handoffs.md` and `reviews.md` to the map; handoffs older than 30
days and reviews no plan cites become cold.

### 5a. Phase 6 design (J-5044, 2026-11-30; design only, estate.py not yet extended)

**Measured today** (scripts in the session scratchpad, J-5044). The counts in the brief are out of date.
- Handoffs: 193 `HANDOFF_*.md` plus 5 old `session_*_summary.md` (198 files, 1.73 MB, median 7.9 KB). 83 are older than 30 days, 110 are not. Every new one
  already has the same four headed parts (`## Session timing`, `## Continue with`, `## Summary`, plus Decisions/Findings/Builds/Open).
  190 of 193 have a hand-written memory file `project_nascence_session_handoff_<same stamp+slug>.md`; that file and its MEMORY.md line are the only index today.
- Reviews: 399 files in `docs/reviews`, of which 174 are top-level `.md` (168 start with an H1 title), 127 more `.md` sit in 15 subfolders, the rest
  are data, scripts and csv. Of the 174: 64 are cited by a hot plan (`docs/plans`, `docs/staged`), 11 more only by an open job, 99 by neither.
  Of those 99, 7 are cited only by a completed or archived plan. 11 are generated reports (`plan_*_audit`, `plan_maintain_run`, founder waiting sheet).

**1. Cards.** Same store (`docs/estate_cards.jsonl`), same record shape, two new `type` values: `handoff` and `review`. The card id is the file stem
(`HANDOFF_20261129_190602_evidence-jobs-memory-annotation-pulse-checks`; `J-3290_stale_patch_cue_shadow_read`). `get REF` resolves a stem the way it resolves a
plan slug, so `estate.py get HANDOFF_...` prints the card, and `--section N` prints one `##` section whole. `validate_card` and the 160/200 limits are unchanged.
- Handoff card: `line` = what the session did; `open_when` = what question this handoff answers; `parent` = the plan slug most of it touched. Written at wrap time by
  the wrapping agent (the only one who knows), as one extra argument to `session_handoff.py` (`--line`, `--open-when`), which then runs `estate.py cards set`.
  Not derived from the Summary text by a script: a cut or auto-extracted sentence is the failure the estate is meant to avoid. Old handoffs are carded by an
  agent batch from their H1 plus Summary, 193 cards, read only, no file edited.
- Review card: written by the author of the review at creation, `line` plus `open_when`, `parent` = plan slug, and the job id in `keywords`. Generated reports
  (`plan_*_audit`, `plan_maintain_run`, the waiting sheets) get no card; they are listed by a fixed line in `reviews.md` because their tool regenerates them.
- State is never on a card. A review that backs a finding is joined in live: the card view lists the finding ids whose evidence names the file.

**2. Maps.** `estate.py map --write` also writes `docs/map/handoffs.md` (newest 30 days, one line each: date, slug, line, parent plan, and the one-line
"Continue with" goal) and `docs/map/reviews.md` (the warm reviews, grouped by parent plan). `MAP.md` gains two lines pointing to them with counts. Estimated size:
110 handoffs at about 200 characters is 22 KB; reviews warm 75 at 200 is 15 KB. Each file carries its own cap (25 KB) like `work.md`. If a file
passes its cap that is a design question, not a trim (the existing MAP_OVER_BUDGET rule).

**3. Cold rule (nominates, never moves).**
- Handoff cold = older than 30 days by the stamp in its name. Overrides that keep it warm: a plan whose block names it, or a card flagged `keep`.
  By today's numbers 83 handoffs go cold. Cold means absent from `handoffs.md`, still fetched by stem or by `find --all`.
- Review cold = no hot plan cites it by file name AND no open job or open decision names it. By today's numbers 99 of 174 go cold; 64+11 stay warm.
  Cited by a finding only is cold on purpose: the finding keeps the pointer, and the file is fetched by name. Subfolders and data files follow their folder's
  top-level report. A new review is warm for 14 days whatever its citations, so it is not cold before a plan has had a chance to cite it.
- Nothing is moved, renamed or deleted. This follows the lifecycle rule R11: timers nominate; a physical move is a later, separate ruling.

**4. Checks.** `estate.py check` gains `HANDOFF_UNCARDED` / `REVIEW_UNCARDED` for files younger than 14 days with no card (RED), and `triage` gains
`COLD_NOMINATE` rows for the two rules above. `cards missing --type handoff,review` lists the backlog.

**5. What the memory files become.** The 190 hand-kept memory files stay (they feed memory-links and recall). The MEMORY.md lines for old handoffs are not
removed here; a later job can point those lines at `handoffs.md` once it exists. No part of this design edits memory.

**Build order (new jobs).** (a) estate.py: resolver for the two types, `cards set` accepts them, `cards missing --type handoff,review`. (b) `session_handoff.py` takes
`--line/--open-when` and writes the card. (c) agent batch writes 193 handoff and about 100 warm-review cards. (d) `map` writes the two files, `check` and `triage` gain
the rules. (e) rescan 2 weeks later for whole-file reads of handoffs and reviews (the baseline is J-5060's). Risk: card batch quality for old reviews (an agent reading
a 20 KB review to write one line); mitigated by reading only the H1 and first 40 lines, which is the same depth the card is for.

**Founder questions raised by this design.** None blocking: it adds nothing that moves or deletes. The one choice worth a ruling later is whether cold reviews
and handoffs should ever be physically moved to an archive folder (Phase 4 style); this design leaves them in place.

## 6. How to tell if it worked

- Estate share of tool-result characters falls from 37.2% (rerun the scan after Phase 2 has been live two weeks).
- Whole-file plan reads fall (baseline: 30% of reads whole, median 24.6k characters).
- Size-refused reads fall from 84.
- Docket counts fall and stay down: old ideas and thoughts 131, finished plans in live folders 20.
- `estate check` is GREEN at each wrap.

If the share has not moved after Phase 2, the cause is most likely that agents still reach for `Read` first; the
next step would then be a hook, not more rules.

## 7. Risks

- **The card store becomes one more thing nobody maintains.** Guard: cards carry no state, `check` goes red on a
  missing card for a live plan, and `cards stale` names changed sources.
- **The map goes stale.** Guard: it is generated, and `check` goes red when a ledger is a day newer than it.
- **Nominations get treated as verdicts.** Guard: rule R11, and the tool has no close command.
- **A second summary layer drifts from the first.** The Status line in each plan header still repeats state in
  prose. Phase 3 should shrink it to one line that the block generates.

## 8. Questions for the founder

- **Q1 (D-1068).** Cold ledgers: may done jobs older than 30 days move out of `job_queue.jsonl` into monthly cold
  files, ids still resolving?
- **Q2 (D-1069).** Old ideas and thoughts: batch questionnaire to you for every drop, or may an agent pass drop
  the plainly absorbed and duplicate ones with a typed reason and bring you only the rest?
- **Q3 (D-1070).** Finished plans in live folders: build the move command (stub left behind, links rewritten) and
  move the 20?
- **Q4 (D-1071).** `ROADMAP.md`: leave it hand-written and cold, split it per cluster, or generate the status
  rows and keep only the narrative?

## Current State — verified 2026-12-15

- **2026-12-15** (F-7267): J-6192 (F-7267): the over-cap maps are split in two, every row kept, and estate.py check now tests every generated map (12 files beside MAP.md) against 25,000 B. New files: plans_waiting.md, work_jobs.md, thoughts.md, handoffs_older.md, reviews_new.md (untracked until the next map commit). Backups: estate.py.bak_j6192_20261215, SKILL.md.bak_j6192_20261215.
- **2026-12-15** (F-7252): J-6150 (analysis by Claude, F-7252): the handoffs.md and reviews.md budget RED comes from write rate. Design proposed, not built: split each map in two (handoffs by age 0-14 / 15-30 days; reviews by cited vs new-grace only), same 25,000 B cap per file, every row kept. Rejected: shorter window (drops rows; 7-day review grace still 23.4 KB), higher cap (handoffs peaked at 26.8 KB, reviews 27.9 KB), split by month (115 reviews in 15 days would pass the cap). No founder ruling needed: nothing is moved, deleted or cut, and it is reversible. Build is J-6192.

- **2026-12-12** (F-6951): J-5060 rescan done 2026-12-12 (F-6951): estate text 28.9 pct of tool-result chars (18.4 pct without estate.py output) vs 37.2 baseline; plan-doc reads 97 in 2 weeks, 86 pct subagent; 0 size refusals; estate.py brief/get/find ~26x plan Reads; findings show --full 19 pct; D-1071 defeater not met (0 whole reads of ROADMAP/AWAITING_EVIDENCE/skill_index since 11-29).
- **2026-11-30** (F-6030): J-5172: job-run and nurse-rounds templates now card reviews/plans/ideas/thoughts they write; cold reviews/handoffs stay in place

- **2026-11-30** (F-6014): 2026-11-30 (J-5168, F-6014): Phase 6 built. estate.py resolves handoff and review stems (get, --section, find, cards set --parent --keep, cards missing --type handoff,review); map writes docs/map/handoffs.md (115 warm, 20 KB) and reviews.md (122 warm, 16 KB); triage COLD_NOMINATE (83 handoffs, 42 reviews, nothing moved); check RED on uncarded handoffs or reviews under 14 days old and on either map over 25 KB; session_handoff.py card writes a handoff's card. 198 handoff cards and 122 review cards written live (old ones from H1 plus Summary head only, so quality is one line each). Design deviation: a review is warm for 14 days whatever cites it, giving 122 warm against the design's 75. Generated reports and files starting with an underscore take no card.
- **2026-11-30** (F-6007): Phase 6 design written (J-5044, 2026-11-30): section 5a has measured counts (193 handoffs, 83 cold by the 30-day rule; 174 review md, 99 cold by the no-citation rule), card types, the two new maps, cold nominations and build order. Nothing built, nothing moved. Build job spawned from this finding.

- **2026-11-29** (F-5981): Phase 5 (the big maps) done under the current D-1071 ruling (J-5059, 2026-11-29): ROADMAP.md and AWAITING_EVIDENCE.md stay hand-written and now carry a cold-reference banner; MAP.md lists the three files; estate.py reads them by section and by entry (get ROADMAP, --section N, --match WORDS). No status rows were generated and nothing was removed, because the generate ruling the job was briefed from was replaced ten minutes later. D-1102 asks the founder which of the two rulings he meant. J-5060 (rescan after 2026-12-11) now also counts whole-file reads of the big maps, which is the D-1071 defeater. The section 5 and section 8 wording for Phase 5 and Q4 still reads as unruled.
- **2026-11-29** (F-5972): Phase 5 follow-up done (J-5064, 2026-11-29): the finished-plan triage list is empty. Four more plans moved (train_courier_cargo_ids to completed; dosed_coupling_matrix_items, dream_episode_prompt_budget and living_substrate_musings to archive) and seven had a wrong stage word corrected instead of being moved. Follow-ups: J-5148 (gated maths hint read) and J-5149 (flip the wind-on-skin shadow flag that was missed at the 2026-11-28 boot).

- **2026-11-26** (T-0194): Phase 1 built in one overnight session. Research and audits in
  `docs/reviews/estate_method_research_2026-11-26/`. Nothing in any plan or ledger was closed, moved or edited.
