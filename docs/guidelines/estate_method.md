# The Estate Method: how plans, jobs, ideas, thoughts, decisions and findings are kept and read

Written 2026-11-26 (T-0194). Design and evidence: `docs/completed/estate_method.md`. Readers of this file are AI
agents and subagents. It is a standing rules file, so it is kept under 10 KB: a rule that needs a long
explanation gets one in the plan, not here.

Tool: `python C:/Users/USER/.claude/skills/estate/estate.py` (below: `estate`).

## The four depths

| Depth | What you get | How | Size |
|---|---|---|---|
| 0 line | one authored line per item, plus its live state | `docs/map/*.md`, `estate find WORDS`, `estate list TYPE` | 160 chars |
| 1 card | what it is, live state, open work on it, section list | `estate get REF` | about 2 KB |
| 2 body | one plan section whole, or one record whole | `estate get SLUG --section N`, `estate get ID --depth 2` | as big as it is |
| 3 cold | history, evidence, finished and archived material | by id or path only | never by default |

`REF` is a plan slug or a `T- I- J- D- F- S-` id. A lower depth is a separately written record that points at
the whole text. It is never a cut of the text.

## Reading rules

**R1. Come in by the front door.** Start at `docs/map/MAP.md`, or `estate find`. If you were handed a job, start
with `estate brief J-NNNN`: it gives the briefing whole and the plan's card.

**R2. Go down one depth at a time, and only on the items your task touches.** Line, then card, then the sections
you need. Do not `Read` a plan doc, `ROADMAP.md`, `AWAITING_EVIDENCE.md`, `skill_index.md` or a `.jsonl` ledger
whole. Do not run a ledger tool's bare `list` without a filter. `ROADMAP.md`, `AWAITING_EVIDENCE.md` and
`skill_index.md` are cold reference files (D-1071): hand-written, kept whole, never the front door. Reach them with
`estate get ROADMAP` (section list), `--section N` (one section) or `--match WORDS` (only the entries that mention
those words, each whole).

**R3. State is read live, never from prose.** A plan's state is its `plan-state` block. A record's state is its
ledger row. If the Status line, a briefing, ROADMAP or a handoff says something different, the block or row is
right and the difference is a defect: fix it if it is in your scope, otherwise record it (`findings_log.py
record`). Do not act on the prose.

**R4. Look before you file.** Before adding a thought, idea, plan or job, run `estate find` on its key words.
If the thing exists, add to it. A second copy of a fact is how the estate went stale.

## Writing rules

**R5. One home per fact.** Current state goes in the block (`plan_state.py set`) or the ledger row, through the
owning tool. Maps are generated from those. Do not write state into a Status sentence, a second doc or a memory
file and leave the block alone.

**R6. Every new plan, idea and thought gets a card when it is created.**
`estate cards set REF --line "..." --open-when "..." --keywords a,b,c --session ID`. A card says what the thing is
and when to open it. It never says where the thing is up to, so it does not go stale when work moves. Rewrite it
when `estate cards stale` names it.

**R7. `verified:` moves only when someone checked.** It means "I compared this doc with the code or the logs
today". A bulk pass, a reformat or a card write must not move it. Modified is not verified.

**R8. Finished records are frozen.** A done job, a ruled decision and a recorded finding are not rewritten. A
change of substance is a new record that points back. Typo and pointer fixes are fine.

**R9. History out of the body.** A plan body holds the design and one Current State section. Dated progress goes
to `docs/plan_history/<slug>.md` (`plan_compact.py`) and is recovered with `plan_ledger.py <slug>`.

**R10. Size limits are design limits, not cut instructions.** Plan body 40 KB; `MAP.md` 200 lines and 25 KB; a
card line 160 characters. When something is over, restructure it: fold history out, split the plan into child
plans, split a map section into its own file. Never trim design text to fit.

## Lifecycle rules

**R11. Timers nominate. They never close.** `estate triage` lists items that have sat too long or that
disagree with themselves. A nomination is a request to look. Closing needs someone to open the item, read it,
and close it through its own tool with a reason that says which kind of ending it is: promoted, dropped,
duplicate of X, superseded by X, withdrawn, done. Keeping it open is also an ending of the look:
`estate cards look ID --note "why it stays open" --session ID` records the date and restarts the timer.

| Item | Nominated when | The look ends in |
|---|---|---|
| Thought, open | 30 days | promote to idea or plan, or drop with a reason |
| Idea, open | 60 days | promote, or drop with a reason |
| Job, in progress | 7 days | finish, or `release --why` |
| Job, open, no gate | 45 days | add a gate or wake condition, or close with a note saying why not |
| Decision, open | 21 days | founder's list (`/decide-review`), or withdraw |
| Plan, not finished | `verified:` older than 45 days | check against code, then `set --touch` |

**R12. Parked means it names what would wake it.** A deferred plan, a gated job and a ruled decision each carry
their wake condition (`gate:`, `not_before`, defeater). If nothing would ever wake it, it is closed, not parked.

**R13. Ideas are not jobs.** A job is confirmed work someone could start. A possibility goes in the idea or
thought log. A question for the founder is a `/decide open` or a `needs_input` job, never a sentence in a plan.

**R14. Archive on events, not on age.**
- Plans keep their folders (founder ruling 2026-09-27). Readers obey the `stage:` word, not the folder.
  `shipped` belongs in `completed/`, `superseded` and `retired` in `archive/`, `deferred` in `shelf/`. Do not
  move a plan by hand: `estate move SLUG --to FOLDER --why "..." --write --session ID` (D-1070). It refuses a
  stage that does not match the folder and a plan with open jobs, rewrites links in live documents only, and
  adds the `--why` line to `completed/INDEX.md` or `archive/README.md`. For `completed/` the why is the evidence
  the thing FIRED (that folder's standing rule), so check the stage against code and logs first. Old paths in
  ledgers, handoffs and code are left as written and resolve by slug: `estate get old/path.md`.
- Decisions are never archived. Findings are never deleted.
- Done jobs older than 30 days live in monthly cold files, `docs/archive/ledgers/job_queue_YYYY-MM.jsonl`
  (D-1068). `job_queue.py archive` moves them (dry run; `--write --session ID` acts) and `show`, `estate get`
  and `estate brief` still find them by id. A reader that needs every job reads the live file plus
  `common.cold_job_files()`. A cold job is never edited. Commit the cold files with the live file.
- Promoted and dropped ideas and old handoffs are cold too: not in the maps, fetched by id.

## Handing work to a subagent

**R15. Hand over a slice, not a document.** A subagent brief names the job id (`estate brief J-NNNN`) or the
plan slug and the section numbers it needs. Do not paste a plan. Do not tell a subagent to "read the plan".
Subagents made 91% of all plan reads when this was measured, each arriving cold on one job.

## End of session

**R16.** Before `/session-wrap`: `estate map --write --session ID`, then `estate check` (must print GREEN, or
each RED line is fixed or reported). Card anything you created.

## What not to do

- Do not hand-edit `docs/map/*` or `docs/estate_cards.jsonl`. The map is generated; cards go through the tool.
- Do not close, drop or move something because a timer nominated it. Open it first.
- Do not add a new index, tracker or summary file by hand. If a view is missing, it is a new generated map
  section or a card field.
- Do not copy state from one place to another. Point at it.
- Do not treat a card or a map line as evidence. It tells you where to look.
