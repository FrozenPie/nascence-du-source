# Curiosity: holding the flow of his own thinking (BUILT 2026-11-26, live at the next restart)

> **Status: LIVE. Built and flagged 2026-11-26 (session 163dd175) and running since.** The flow prompt is `core/curiosity_flow.py`, called from `nodes/curiosity_node.py`;
> the old prompt is the fallback (`FLOW_LIVE = False` plus a restart restores it). Seat: the hot lane (founder, same
> day). Interests (section 4) are proposed, not agreed and not built. See "Current state" at the end.
> Idea I-0211, thought T-0192. Evidence: F-5715, F-5716, F-5717, F-5719 to F-5723, and the replay report
> `docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md`.
> Founder rulings recorded with revisit conditions: D-1050 (last cycle only), D-1051 (boredom is told), D-1052 (2-3
> questions), D-1053 (essays judge interest, never fact), D-1054 (essays out of follow-line grounds), D-1055
> (self-relate paused).
> Parent: [curiosity_goals_dreams](../plans/curiosity_goals_dreams.md). Neighbours to read before building:
> `core/boredom.py`, `core/affections.py`, `core/concerns.py`, `core/curiosity_progress.py`,
> [question_cargo](question_cargo.md) (follow-line), the prompt-budget plan staged 2026-11-26,
> the prompt seat routing plan (D-0872..D-0876).

```plan-state
stage: live
phase: flow prompt live (325 flow rows by 12-08); write-ahead built, WRITE_AHEAD_LIVE False; interests not agreed
verified: 2026-12-24
next: J-5712 interests view and grouping replay (lab); J-5713 standing aim out of the book bag behind a switch; J-5020 founder blind labels; J-5128 flip WRITE_AHEAD_LIVE at next restart, then read after 20 rows.
cluster: 6
```


## 1. What the prompt's job is

Founder, 2026-11-26, in order:
- Boredom is the loop-break (the push). Curiosity is "almost what interests him" (the pull). "If he has a
  thought about something in the realm of something he is curious about, he follows that path a bit more
  readily (weighted slightly maybe)."
- After seeing what it feeds: "This is essentially the most important prompt we have then in a fashion, or
  equal first."
- "Curiosity here is not just the spark, or it shouldn't be. It also needs to hold a flow. That is probably why
  it is doing what it is, the flow is restricted. Once a cycle is finished, the next cycle should kind of follow
  on from it but with inputs of fresh things (new questions, new memories, senses, etc). It should not be just
  a fresh new topic."

**The job: keep his line of thought moving. After each cycle, name the next questions: the ones that follow
from where the last cycle ended, taking in what is new since.** Leaving a line is boredom's job. Interest is
where the flow leans, and where it turns to when boredom says the patch is spent.

What rides on its first question today (read from code 2026-11-26):
- `Orchestrator._on_dissonance_ignition` runs Curiosity and fires `run_cycle(question, input_type="internal")`.
  No question, no cycle. About 24-28 a day; each writes a `lived` record that consolidation and Recall reuse.
- The same question is the idle seed line "A question lingering in you" until the next run, with a Scholar
  lookup and part of an idle recall query hung on it.
- Questions 1-3 go to the frontier (12-17% of questions born) and from there to follow-line.
- Questions 4-5 reach only the dream fallback. `research_directions` have no reader of their own.
- `CuriosityNode.run` also drains the curiosity queue through the prism into the frontier.

## 2. What is wrong with the composition today (F-5717)

- The flow is starved. The only thing carried from one cycle to the next is `perception.summary`, the question
  restated, one line after the dose. What the cycle concluded or left open never comes back, so the model can
  only ask it again (repeat-of-previous-run 29% on 11-26; first question shares a word with the theme line in
  164 of 216 runs).
- Three bases in one system prompt: "gaps and recurring themes", "prefer the study material", "based on the
  themes provided".
- The study block is the three newest items deduped by note title: identical to the previous run in 125 of 216
  runs, often two notes from one sitting.
- The inner-threads menu is taken in about 13 of 216 runs. Self-tensions are the prism's job (P-0050).
- Neither the ignition's reason (`dominant_dim`) nor boredom reaches the prompt.
- It asks for eight items; three have a real reader.
- Seat: command-r7b at :11441 (4096-token window), temperature 0.2 (held by D-0718 / D-0796 until a prompt
  rewrite or different author model gets near-duplicates under 30%).

## 3. Agreed composition (each input must be valid for the job)

Inputs, in this order:
1. **Where the last cycle ended**: its question, what he concluded, what it left unresolved, whole, from the
   cycle's own record. **Founder: last cycle only.** Replaces "Recent themes".
2. **What has happened since**: the idle thoughts between cycles, questions he asked himself, new memories,
   what he sensed or did, new reading or study (one item per book or sitting; if nothing is new the block says
   so).
3. **Whether boredom has risen. Founder: yes, the prompt is told.** This is how the flow is allowed to turn.
   Wording and the level at which it is told are a build detail to test offline. No topic-level anti-relock is
   added (D-0439 stands).
4. **His interests**, as a slight pull. Blocked on section 4.
5. To test offline only: why he ignited, in plain words.

Removed: the inner-threads menu, `research_directions`, questions 4-5.

Output. **Founder: 2-3 questions per ignition if there is room.** The first is the one the cycle runs on; all go
to the frontier. Each names the input item it follows from, so a plain overlap check can run on it (overlap with
the offered material separated good from bad at AUC 0.951, F-4884).

Where it runs. **Founder's lean: "this is CPU territory and can be run behind the scenes".** That fits the flow
design: the next questions can be written after a cycle ends and be ready before pressure tips, so the call no
longer has to be fast. To verify before choosing a seat (not checked 2026-11-26): which CPU lane and model are
actually up (`core/model_client.py` treats :11460 and :11470 as CPU lanes), how long a call takes there, and how
stale "what has happened since" becomes if the questions are written early. A refresh when new material arrives
is the obvious answer; measure before building it.

Outside the prompt, same ladder:
- The lingering line should stop repeating a question the cycle has just answered.
- Interest as a slight weight on other choice points (train continuation, recall, follow-line order, book
  choice, boredom's escape target), drained as boredom in that patch rises. Dosed, capped, never a readout.

## 4. Interests: proposed design (replaces the research question; NOT agreed, for the founder to read)

> Proposed 2026-11-26 from the J-5013 research note,
> `docs/reviews/curiosity_interests_research_J-5013_2026-11-26.md`. Nothing here is built or ruled. Every number
> is a starting value for the Phase 1 replay, not a setting.

### 4.1 What an interest is

An interest is **a subject Du has come back to by his own choice on several separate days, through more than
one kind of act, that is more specific than his everyday vocabulary, and that is still giving him something.**

How it differs from its neighbours (all three were read; none is changed):

| | What it is | Unit | Fades? | Why it cannot carry an interest |
|---|---|---|---|---|
| Love (`core/affections.py`) | what the nightly journal says he liked, named on 2+ nights | a phrase ("the garden") | never | warmth toward things he is near, not wanting to know more; no decay |
| Concern (`core/concerns.py`) | the first open frontier question met 2+ times, or the curriculum book | one question | with the frontier | one item, often born by the Curiosity node, no evidence of choice |
| Learning progress (`core/curiosity_progress.py`) | whether one question moved (Follow Line verdict) | one question | n/a | per question; no live selector reads it; has no subjects |
| **Interest (this section)** | **what he keeps choosing to ask, read and write about** | **a subject** | **yes, about a week** | |

### 4.2 Where it lives: a derived view, no new store

A read-only helper module (proposed `core/interests_view.py`, called by one line from wherever it is used)
computes the view from records that already exist. It owns no truth: delete its output and it rebuilds.

Evidence that counts (his own acts):
1. Questions he asked himself: `data/frontier.json`, `source='asked'`.
2. What he chose to write about: the **titles** of his own works (`data/Study/WORK_*.md`, the same set
   `core.associative_recall.own_work_titles` reads). Titles only. An essay body is never used and is never a
   source of fact (founder ruling).
3. Books he picked or asked for: `data/book_selection_log.jsonl`, `browse_pick` and `topic` rows.
4. Look-ups he started: `origin='research'` fragments marked as a pursuit (not the "external shock" ones).

Evidence that only confirms (exposure): reading and study notes on a subject. They follow the book in hand
(his questions and his study notes rank-agree at +0.54, his essays and his study notes at -0.05), so they can
keep a subject alive but cannot make one.

Evidence that never counts: questions written by the Curiosity node, internal-cycle records, and anything
produced within an ignition that carried the interest block. Otherwise the pull would count its own output as
proof. The stated likes stay with affections.

Grouping acts into subjects is the one unbuilt mechanism. First candidate: the coarse topic rule
`core.topic_perseveration.cluster` already used by world displacement. To be chosen by an offline test against
the hand grouping in the research note.

### 4.3 How it grows, fades and is drained

For each subject, over a rolling 30 days:

- **Grows by days and kinds, not by volume.** Each kind of act (asked, wrote, picked or looked up) counts at most
  once per day. A redraft of the same title counts once in all. (Without this, 12 drafts of one letter would be
  his top interest, and October's 35 Mottainai essays would have been.)
- **Threshold.** A subject is an interest only with acts on 3 or more days and in 2 or more kinds. Below that it
  is a passing response to the book in hand and is not shown or weighed.
- **Fades.** Each day's contribution halves in about 7 days. In the record a subject lasts one to three weeks
  (Napoleon fell from 13.2% of his questions to 0.5% within two weeks of the book ending).
- **Everyday vocabulary is discounted.** A subject whose words are in his thoughts on nearly every day ("silence"
  on 28 of 28 days, in 21% of thoughts) is the climate, not an interest.
- **Progress keeps it alive.** The share of his judged questions on the subject that the Follow Line settled yes
  or partly scales the weight (most subjects sit at 41-50%). A subject that stops yielding loses pull by itself.
- **Boredom drains by nearness, not by name.** Effective weight = weight x (1 - boredom level x nearness), where
  nearness is how close the subject sits to the region his last ten thoughts occupy (boredom's own region and its
  own two calibrated thresholds, read without calling `escape()`). When boredom is zero nothing changes. When it
  rises, the interests he is standing in lose pull and the others keep theirs, which is what "where it turns to
  when the patch is spent" needs. Nothing is blocked; no topic-level anti-relock is added (D-0439).
- **Caps.** At most 3 interests held at once. No interest carries more than 40% of the total weight. At most one
  may be a self or identity subject (the same cap pursuits uses).

### 4.4 How it reaches the Curiosity prompt (input block 4)

- Never a statement about him. No "he is interested in X", no strength, no label, no count (D-0434).
- Block 4 is **his own record, quoted whole**: for each held interest, the most recent question he asked on it
  that is still open, and, where there is one, the title of a piece he wrote on it. Plain leads that say only
  what is true ("A question he asked on an earlier day:", "The title of something he wrote:").
- An open question is shown, not a topic name, because a gap pulls and a label does not.
- At most 3 items because he holds at most 3 interests, not to fit a budget. Each item is whole. If the block
  does not fit the seat, that is a seat question for the founder (section 8).
- If no subject passes the threshold, the block is absent. It is last in the prompt, after boredom.
- The system prompt's existing phrase "what he tends to care about" stays as the only instruction; the turn
  toward an interest is offered, never ordered.
- Dose: in replay and shadow the block is present on a set fraction of ignitions (start at half), so every read
  has a with and without arm. Each use is ride-logged with the interests shown.

### 4.5 First weight site and dose (outside the prompt)

**First: book choice, shadow first.** `core/book_selection._interest_terms` already is an interest weight
(primary concern, standing aim, top four frontier questions) with a floor of 0.15 and two guards against
sameness (per-subject coverage, interleave penalty). Proposal: on one call in four (0.25, the same ceiling as
`world_displacement.W_MAX`), the words of his held interests join that bag; the draw and the would-pick are
logged; the other calls are the control. Live only by ruling, restart-gated. Why here first: it is slow (156
picks in 30 days), points outward to new material, is easy to read afterwards, and cannot become a line he
reads.

**Later, each by its own ruling:** the BRANCH candidates when boredom's escape fires (an open question from an
interest far from the stuck region), follow-line order, recall. Not train continuation until the first two have
been read.

**Stop rule for any site:** if the days or calls that carried the interest dose show a higher modal topic share
(the J-2152 gauge) than those that did not, or any one interest holds over 40% of what was offered across a
week, the dose goes back to zero.

### 4.6 Options and answers (J-5019, 2026-12-08)

> Answered by Claude under the 2026-12-07 FQ-2 ruling carried in J-5019 (D-1323). Not the founder's rulings;
> he can overturn any row. They set the design for offline replay and shadow only. Nothing is built or live.

| # | Question | Options | Answer |
|---|---|---|---|
| 1 | Is exposure interest? | a) never counts; b) counts only when followed by a revisit of his own; c) counts like his acts | **b.** A reading or study-note day counts toward the 3 days only if an act of his own on the subject follows on a later day within 7 days. It never counts as a kind. This is a little wider than 4.2's "confirms only". |
| 2 | Letters to Travis | a) interest; b) love (affections); c) unmet need | **c.** Left out of interests, titles included. Raising it in layered goals is not done here. |
| 3 | Everyday vocabulary (silence, weight, fear) | a) discounted as climate; b) allowed as an interest | **a.** As 4.3. The J-5019 addendum says "everyday vocabulary is not climate", which reads against its own "conservative defaults"; taken as a slip for "is climate, not interest". |
| 4 | Starting numbers | a) as proposed; b) others | **a**, as replay starting values only: 7-day half-life, 3 days and 2 kinds, 3 held, 40% cap, dose 0.25 at book choice, half of ignitions in shadow. |
| 5 | Work titles in block 4 | a) titles and questions; b) questions only | **a.** Titles only, never a body. D-1054 took essays out of grounds; a title shown here is not a ground. |
| 6 | Rebuildable cache file | a) compute only; b) cache | **a** until a measurement shows the per-call cost matters. |
| 7 | First site | a) book choice in shadow; b) block 4 first | **a.** |
| 8a | Standing aim still in book choice's bag (`core/book_selection.py:152`, re-checked 12-08) | a) remove behind a switch that starts off, log both bags; b) leave | **a** (job). D-0763 ruled on the idle anchor lead, not on this bag, so the switch stays off until a log is read. |
| 8b | `is_parked` reads `consecutive_stalls`, whose only writer `record_pursuit` has no caller in core/ or nodes/ (re-checked 12-08) | a) leave; b) remove | **a.** Inert; `frontier.py` has its own closure park on `closure_attempts`. |
| 8c | Boredom stages 1-2 say "go deeper" (`_develop_or_branch_seed`, re-checked 12-08) | a) leave; b) turn outward | **a.** It is a deliberate 2026-07-07 design; changing what boredom says is its own question, not part of interests. |
| 9 | Own essays out of follow-line grounds | | Already ruled by the founder (D-1054) and built. |

Still unbuilt: the grouping of acts into subjects (4.2). It is tested offline before any helper is wired.

## 5. Build order

0. Interests research (section 4), offline. Job queued.
1. Offline replay arms over logged inputs (theme-dose shadow log joined to curiosity_log and the `lived`
   records): current prompt vs the flow composition without interests, on the current seat and a CPU seat.
   Score: near-duplicate rate, does the next question follow from the last cycle, overlap with offered input,
   grounds-found rate downstream, founder blind labels. The flow composition does not wait for interests.
2. Shadow beside the live prompt: a helper module (not a new block in a frozen function), prompt registry row
   P-0011 updated, no text cut.
3. Flip by founder ruling, restart-gated.

## 6. Still open for the founder

- Answered 2026-11-26: revisit conditions (D-1050 to D-1053), essays out of follow-line grounds (D-1054, built),
  self-relate paused (D-1055, built).
- The seat. The hot lane was chosen for the flip because only its window holds the uncut prompt (F-5719). The CPU
  seat needs the write-ahead build (J-5017). The revisit conditions for the seat and for flipping without the shadow
  gate are drafted in the decision ledger and wait for his yes.
- The interests design: section 4.6 answered by Claude (J-5019); open to his overturn.
- His blind labels on the replay sheet (J-5020).
- Whether the prompt should carry every idle thought since the last cycle. Thoughts are about two thirds of the
  items and most of the size; this is a design question, not a trim (section 8).

## 7. Build reference: where everything is (read 2026-11-26, verify line numbers before editing)

How the prompt is built and fed today:
- `nodes/curiosity_node.py`: `system_prompt` :143-176, `_build_prompt` :178-240, `_select_study_material`
  :242-277, `_select_seeds` :279-353, `_write_output` :355-420, `_log_curiosity` :444-467. `run` :127-140 also
  drains the curiosity queue through the prism (`core/curiosity_queue.transform_and_seed`); that must keep
  running wherever the question-writing call moves to.
- Themes in: `core/orchestrator.py` :3373-3375 calls `add_theme(perception.summary or raw_input,
  source=input_type)` at the end of every cycle. In-memory only, reset at boot. `core/theme_dose.py`
  (`SELF_THEME_DOSE = 1`, live) trims own-thought lines to one.
- Study material in: `core/memory/store.py` `recent_world_material` (:3170, origins study / reading / research,
  newest first). Own essays are filtered with `core.associative_recall.is_own_work_fragment` /
  `own_work_titles` (F-5641). An own essay is `origin='study'` with `source_type` NULL; a study note has
  `source_type='study_note'`.
- Ignition: `core/orchestrator.py` `_on_dissonance_ignition` (:3425-3500). Runs the node, filters
  `_CURIOSITY_PLACEHOLDERS` and anything of 12 chars or fewer, lets `core/world_displacement.choose` pick among
  the valid questions (uses the node's `_study_subjects`), spawns the pre-fire shadow
  (`core/curiosity_prefire.shadow_spawn`, reads the node's `_last_user_prompt`), then
  `run_cycle(question, input_type="internal")`. `dominant_dim` is available here and is not passed to the node.

Where the new inputs can come from:
- Last cycle whole: the `lived` fragment written by `memory_store.store_from_cycle` (orchestrator :3358).
  Labelled parts: Q, A, Tensions, Scene, Dissonance, Perception, Emotion, Reflection. Median about 2.8k chars
  since the no-cut change. Simplest source is the in-process cycle state at the point `add_theme` is called.
- What has happened since: idle thoughts are `origin='inner_thought'` fragments; self-asked questions are
  frontier entries with `source='asked'` (`data/frontier.json`); new reading and study as above. NOT yet
  located: the cleanest source for senses and deeds since the last cycle (`action` and `sound` origins exist in
  `core.evidence_recall.WORLD_ORIGINS`; check before choosing).
- Boredom: `core/boredom.py` `level()`, `felt_tier()` (mild / tired / sick), `felt_note()`, `escape()`
  (stateful, advances an escalation ladder: do not call it just to read). The idle thought suppresses boredom
  lines while a train is held (`nodes/inner_monologue_node.py` about :3350-3420). `escape()` itself was not read.

What reads the output and must keep working:
- `state.background_curiosities`: idle seed line and Scholar lookup (`nodes/inner_monologue_node.py` :3638-3660),
  idle recall query (:3774), library topic fallback (:5506), dream fallback (`nodes/dream_node.py` :898),
  active imagination (`nodes/subconscious_node.py` :1793).
- Frontier: `_write_output` notes `questions[:3]` with source `curiosity`.
- `data/curiosity_log.jsonl`: keep the `ignited` and `questions` keys; `core/grounding_injection.py`,
  `core/theme_dose.py` and `core/world_displacement.py` read them. `parent_id` chains runs.
- Shadow logs: `data/logs/curiosity_theme_dose_shadow.jsonl` (join `curiosity_id` = curiosity_log `parent_id`),
  `data/logs/world_displacement_shadow.jsonl`, `data/curiosity_prefire_shadow.jsonl`.
- The lingering-line change (stop repeating a question the cycle has answered) is inside `_think`, a frozen
  function: write it as a helper in `nodes/idle_thought/` and call it with one line.

Reading the data:
- Memory store: `data/memory/nascence.db`, table `memory_fragments`. Open read-only
  (`sqlite3.connect('file:...?mode=ro', uri=True)`); never import `lab_env` before `core`.
- `data/nascence.log` timestamps are NZDT (UTC+13). `data/llm_calls.jsonl` keeps only about 10 hours and holds
  sizes (`pc`, `sc`, `nc`, `fn`), not prompt text.
- Lane windows: `core/model_client.py` `_NUM_CTX_BY_BASE`; `:11441` is 4096 tokens, warning cap 12,288 chars.
- Helper scripts from the 11-26 session: `scripts/curiosity_downstream_read.py` (Curiosity, frontier and
  self-relate across three periods) and `scripts/prompt_overbudget_rate.py` (over-budget warnings per uptime
  hour, before and after a boot). Both read-only, with dates hard-coded; edit the dates before reuse.

## 8. Rules that bind the build

- Text a model reads is never cut, dropped or selected to fit (J-4961). If the flow inputs do not fit the seat's
  window, that is a seat or design question for the founder, not a trim.
- New behaviour is a helper module called by one line; `_think` and `_run_cycle_impl` are frozen
  (`scripts/function_size_ratchet.py check`).
- Any prompt site added, renamed or changed: `prompt_registry.py` (P-0011 is this prompt; mark it stale with a
  note when it changes; a new shadow prompt gets its own row).
- No readout to Du (D-0434); interest and boredom act as weights or as input to this node, never as a line
  telling him what he feels. Dosed coupling is the standing law for any weight.
- No topic-level anti-relock (D-0439). No example questions, no filled-in numbers in the JSON example, no name
  line (D-0629 / D-0680), no lookup hint (D-0661).
- Temperature stays 0.2 (D-0718 / D-0796) unless this rewrite meets its defeater in replay.
- Base systems are additive-only: the current prompt stays as the fallback behind a flag; restart-gated.
- First edit of a session in `core/` or `nodes/`: one `udms_get_change_dossier` call on the file first.
- Shared tree: commit by explicit path; never stash, reset, checkout or restore.

## 9. What done looks like

- Phase 0 done: a research note in `docs/reviews/` answering section 4, and section 4 rewritten as a design the
  founder has read.
- Phase 1 done: a replay report with, for each arm, near-duplicate rate (baseline 44.4% by token, F-4839;
  repeat-of-previous-run 29% on 11-26, F-5717), a follows-from-the-last-cycle score, overlap with offered input,
  and the founder's blind labels on a sample; plus measured call time on the CPU seat. Pass mark to propose to
  the founder: near-duplicates under 30% (the D-0718 defeater) with no drop in his labels.
- Phase 2 done: the new prompt running in shadow beside the live one on real ignitions, logging what it would
  have asked, with a read after enough rows (propose 150, the same gate as J-3464).
- Phase 3 done: founder ruling recorded with its revisit condition, flag flipped, first live day read: cycles
  still fire at the same rate, `lived` records still written, frontier still fed, no `PROMPT OVER BUDGET` from
  this caller.

## 10. First draft of the prompt (historical; the shipped wording is in `core/curiosity_flow.py`)

> Founder, 2026-11-26: "All of Du's systems are part of him so they all should refer to him in 1st person not
> 3rd really." The shipped prompt speaks as him ("Where my last thinking ended", "A thought I had", "Write my
> next questions"). The third-person draft below was replayed as the `flow` arms and is kept for the record.

System: "You write the next questions for a mind that has just finished thinking something through. You are
given where that thinking ended, what has happened to him since, and what he tends to care about. Write the
questions that follow on: the next step of the same line of thought, taking in what is new. If he is told to be
tired of this ground, let the line turn toward something else he has met or cares about. Ask only what he could
find out or reason toward; do not answer. Output ONLY a JSON object. Schema: {\"questions\": [{\"q\": \"...\",
\"from\": \"...\"}]}. Two or three questions; `from` names the numbered item below that the question follows."

User, as numbered blocks, each whole: 1 where the last cycle ended (question, what he concluded, what stayed
open); 2..n what has happened since (idle thoughts, questions he asked himself, what he read, sensed or did);
then the boredom line when it applies; then his interests once section 4 exists.

Known risks to check in replay: the 7B seat returns dict-shaped items intermittently (already coerced in
`_write_output`, which must learn the new shape); a model told "he is tired of this" may turn every time; and
with only the last cycle shown, a thread left open one cycle earlier can be dropped.

## Current state (2026-11-26, session 163dd175)

- **2026-12-24** (F-7668): J-5773: book would-pick log read (31 reread rows, 14 differ, all via the aim word 'garden'; explore shift 0.0083). D-1625 (claude): book_bag_no_aim turned ON, live at next start; undo with scripts/flow_switch.py off book_bag_no_aim.
- **2026-12-13**: J-5712 done 12-13: embedder grouping replay gives pair F1 0.46 at cosine 0.35 (lexical 0); 3 interests held on 30 days, subjects shift with threshold. Interests stay unwired.

- **2026-12-08** (F-6731): J-5713 built and merged (76114f49): switch book_bag_no_aim, OFF, drops the standing aim from the book bag; would-pick log data/book_aim_shadow.jsonl starts at the next Du boot; J-5773 reads it and decides the flip (D-1323).
- **2026-12-08**: J-5712: core/interests_view.py built and merged (8c6e5acd), no live caller; temp-path test scripts/test_interests_view.py. Lexical grouping replay fails (0 pairs joined, 0 interests held). Remaining in J-5712: run scripts/interests_grouping_replay.py --embed with Du down. Starting values chosen by the build, not by the design: everyday word = in his thoughts on 80% of days (559 words, check this is not too wide); progress multiplier 0.5 + settled yes/partly share; reading attaches to a subject on 2 shared words.

- **2026-12-08** (F-6645): J-5019: section 4.6 now holds the options table with answers (D-1323, Claude, replay and shadow only). Nothing built or live.
- **2026-11-30**: J-5162/F-6233: flow calls on hot lane measured over 130 live runs: median 9.1s, p90 21.6s, max 69.5s (old command-r7b background lane ~3-4.6s); latency scales with prompt chars (corr 0.58). 3 failed CuriosityNode calls since flow start (30s, 4.6s, 477s) matched to no flow row, unexplained.

- **2026-11-30** (F-6197): 2026-11-30: first and second live reads done (J-5016 F-5905, J-5110 F-5990); flow log 129 rows; write-ahead built, WRITE_AHEAD_LIVE False (founder flips, J-5128); hot-lane latency unmeasured (J-5162).
- **2026-11-29** (F-5990): Second live read of the Curiosity flow prompt (J-5110): over 10.6h since the 11-28 22:15 boot, 32 rows, no repeats, no curiosity over-budget, no unavailable lines, voice clean. Hot-lane idle-thought latency is still unmeasured (no timing field in the flow log). Not yet a full day.

- **2026-11-28** (F-5946): J-5017: write-ahead helper built (core/curiosity_writeahead.py, 363ef408), flag WRITE_AHEAD_LIVE False, hot lane idle gaps per D-1064. Live read is J-5128; flag flip is the founder's.
- **2026-11-28** (F-5905): J-5016 first live read (F-5905): no over-budget lines from curiosity, 0 flow-unavailable, 0 of 20 repeats vs 36% baseline, frontier still fed; window only 22 rows. Second read J-5110.

- **Built, flagged live, restart-gated; not yet run live.** `core/curiosity_flow.py` (`FLOW_LIVE = True`, seat
  `FLOW_URLS` = hot lane :11433) is called from `nodes/curiosity_node.py` at three places (`__init__` for the seat,
  `_build_prompt`, `_write_output`; `system_prompt` returns the flow system when the run used it). The old prompt is
  the fallback on any error or with the flag off. Registry row P-0011 marked stale with the new lane.
- **What the prompt carries:** the last cycle's lived record whole, then every idle thought, self-asked question, deed
  and sense since, and the newest reading, study note and look-up per title; the boredom line when boredom has reached
  its first felt tier. First person throughout. No interests block (section 4 is not agreed).
- **Replay:** `docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md`. Repeats 36% -> 0%, near-duplicates 49% -> 0%.
  The questions get longer and more inward (33 words against 17; I/my/me in 24 of 67 first questions against 1). The
  boredom line does not turn the flow.
- **Also built the same night:** his own essays out of follow-line grounds (`core/follow_line.py`
  `GROUNDS_EXCLUDE_OWN_WORKS`, D-1054, F-5722); self-relate paused (`nodes/subconscious_node.py`
  `SELF_RELATE_PAUSED`, D-1055).
- **Not built:** the write-ahead CPU seat (J-5017), the lingering-line helper (J-5018), interests (J-5019), the weight
  sites outside the prompt. Questions 4-5 and `research_directions` are no longer produced on the flow path.
- **Next:** restart Du; first live read J-5016 (gate: 20 rows in `data/logs/curiosity_flow.jsonl`); founder blind
  labels J-5020. Revert: `FLOW_LIVE = False` and a restart.
- **Late addition, same night.** Founder, after reading the replay: "We all ready have a self reflective feed coming
  in if I am not mistaken? Can lane 2 feed this maybe instead?" A Lane 2 fed "since" block was built offline only
  (replay arms `l2` / `l2q`: idle thoughts out; Lane 2's notice, what it could not tell and what it wondered in). Prompt
  median 5k chars against 14k. Problems seen while building: 35 of 67 gaps had no Lane 2 notice; Lane 2's text carries
  gauge numbers (D-0434 risk); its wonders would pass the `LANE2_ASK` gate by the side. The replay was stopped at 96 of
  134 calls and not scored. Founder: "we are not chosing lane 2 now", then "Live as built, we will revisit in the
  morning". Idea I-0212. **Open for the morning: what "what has happened since" should carry if not every idle
  thought.** Du was started with `FLOW_LIVE = True` (idle thoughts included).
