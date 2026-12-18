# Lifecycle, staleness control and archiving for a large planning estate

Research date: 2026-11-26. Scope: about 290 plan documents, several thousand jobs, thousands of findings,
hundreds of ideas and decisions; the maintainers and readers are LLM agents.

Verification key used throughout:

- **[READ]** the page was fetched in this session and the claim comes from it.
- **[SNIPPET]** only a search-result summary was seen, not the page.
- **[UNVERIFIED]** stated from general knowledge; the page was not fetched or the fetch failed.

Note on fetch method: pages were read through a fetch tool that summarises the page with a small model.
Quoted sentences are as that tool returned them; they were not checked a second time against the raw HTML.

---

## Part 1. The practices: source, mechanism, problem solved

### 1.1 Architecture Decision Records (Nygard, 2011) [READ]
Source: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions

- Mechanism: one short text file per decision (one or two pages), sections Title / Context / Decision / Status /
  Consequences. Status is `proposed` then `accepted`; later it "may be marked as 'deprecated' or 'superseded' with
  a reference to its replacement".
- "If a decision is reversed, we will keep the old one around, but mark it as superseded."
- "ADRs will be numbered sequentially and monotonically. Numbers will not be reused."
- Stored in the project repository beside the code.
- Problem solved: a new reader cannot tell why something is the way it is, so they either accept it blindly or
  change it blindly. The record of the *reason* survives the people.
- Not in Nygard's text: an explicit immutability rule. Nygard says keep and mark; he does not say "never edit".

### 1.2 ADR process with explicit immutability (AWS Prescriptive Guidance) [READ]
Source: https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html

- "When the team accepts an ADR, it becomes immutable. If new insights require a different decision, the team
  proposes a new ADR. When the team accepts the new ADR, it supersedes the previous ADR."
- "The team should treat ADRs as immutable documents after the team accepts or rejects them."
- States: Proposed, Accepted, Rejected, Superseded. A rejected ADR records "a reason for the rejection to prevent
  future discussions on the same topic".
- Every ADR has a named owner who "should actively maintain and communicate the ADR content".
- On acceptance the owner adds a timestamp, version and stakeholder list.
- Problem solved: decisions being silently rewritten, and the same rejected option being re-argued.

### 1.3 MADR template [READ]
Source: https://adr.github.io/madr/

- Front matter: `status` (`proposed | rejected | accepted | deprecated | superseded by ADR-NNNN`), `date`
  (last update, ISO), `decision-makers`, `consulted`, `informed`.
- File name `NNNN-title-with-dashes.md` in one `decisions/` folder.
- The pointer to the successor lives *inside the status value itself*, so a reader who lands on the old record
  cannot miss it.

### 1.4 Python PEP process (PEP 1) [READ]
Source: https://peps.python.org/pep-0001/

- Statuses: Draft, Deferred, Accepted, Provisional, Final, Rejected, Withdrawn, Superseded, Active.
- Deferred: assigned by the author or an editor "when no progress is being made on the PEP". An editor can move
  it back to Draft. This is the honest "nobody is working on this" state, separate from Rejected.
- Withdrawn (the author gave up) is separate from Rejected (the authority said no): who ended it is recorded.
- Rejected PEPs are kept: "it is still important to have a record of this fact". Each PEP also has a
  "Rejected Ideas" section so the same idea is not raised again.
- Supersession is two-way: old PEP gets `Superseded-By`, and "the newer PEP must have a Replaces header".
- Freeze rule: "PEPs are no longer substantially modified after they have reached the Accepted, Final, Rejected or
  Superseded state." After that the PEP is a historical document, and the *living* description moves to the
  reference documentation.
- Active: for process documents "never meant to be completed". A standing policy is a different thing from a
  proposal and has its own status.
- Problem solved: a proposal document being mistaken for current documentation; dead proposals looking alive.

### 1.5 Kubernetes Enhancement Proposals (KEP) [READ]
Sources: https://github.com/kubernetes/enhancements/blob/master/keps/sig-architecture/0000-kep-process/README.md
and the template `keps/NNNN-kep-template/kep.yaml` in the same repository.

- Each KEP is a directory: a prose README plus a small machine-readable metadata file (`kep.yaml`).
- Metadata: `title`, `kep-number`, `authors`, `owning-sig`, `participating-sigs`, `reviewers`, `approvers`,
  `status`, `creation-date`, `last-updated`, `see-also`, `replaces`, `superseded-by`, `stage`
  (alpha/beta/stable), `latest-milestone`, per-stage `milestone` map, `feature-gates`, `metrics`.
- Status values: `provisional` (accepted as worth doing, still being defined), `implementable` (approved to
  build), `implemented` ("no longer actively changed"), `deferred` ("proposed but not actively being worked on"),
  `rejected` ("kept around as a historical document"), `withdrawn`, `replaced` (`superseded-by` must point to the
  new one).
- `status` (is the design agreed) and `stage` (how far the build has got) are two separate fields.
- The process document itself lists "orphaned" and "retired" KEPs only as metrics to track; it sets no stale rule.
- Problem solved: tools can list, filter and check hundreds of proposals without parsing prose.

### 1.6 Rust RFC process [READ]
Source: https://github.com/rust-lang/rfcs/blob/master/README.md

- Open pull request, then a Final Comment Period: a team member proposes a disposition (merge, close or postpone)
  and "the FCP lasts ten calendar days". New substantial arguments cancel the period.
- Merged means "active", and "being 'active' is not a rubber stamp"; it "implies nothing about what priority is
  assigned to its implementation".
- "Every accepted RFC has an associated issue tracking its implementation." The design text and the work tracker
  are different objects that point at each other.
- "Once accepted, RFCs should not be substantially changed. Only very minor changes should be submitted as
  amendments. More substantial changes should be new RFCs, with a note added to the original RFC."
- Postponed is for "not yet"; if the team would never accept it, it is closed, not postponed.
- Problem solved: agreed-in-principle being confused with scheduled; endless open-ended discussion.

### 1.7 Diátaxis [READ]
Source: https://diataxis.fr/start-here/

- Four document kinds on two axes (action or cognition; study or work): tutorial, how-to guide, reference,
  explanation.
- "Crossing or blurring the boundaries described in the map is at the heart of a vast number of problems in
  documentation."
- Problem solved: one document trying to serve several needs, which makes it long, hard to keep current, and hard
  to find things in. Transfer to a planning estate: a file should be one of *design* (why and what), *state*
  (where it stands now), *history* (what happened), or *procedure* (how to run it), not all four.

### 1.8 Google documentation practice: freshness, owners, deletion [READ]
Sources: https://abseil.io/resources/swe-book/html/ch10.html (Software Engineering at Google, ch. 10) and
https://google.github.io/styleguide/docguide/best_practices.html

- Freshness annotation, exact form shown in the book:
  `freshness: { owner: 'username' reviewed: '2019-02-27' }` in a comment at the top of the document. Reminders go
  to the owner when the document has not been reviewed for a period (the book's example is three months).
  Showing "Last reviewed by..." as a byline "led to increased adoption".
- "Documents without owners become stale and difficult to maintain."
- Canonical source: "determine the primary source and consolidate other associated documents into that primary
  source". Their case: 7 to 10 separate documents on setting up one system, "only a few of which seemed to be
  maintained".
- Their old wiki: "around 90%" of documents had no views or updates in the previous few months when it was
  retired.
- Obsolete documents: "either remove it or identify it as obsolete". Even on an unowned page, a note saying
  "This no longer works!" "is more helpful than saying nothing".
- "A document should have, in general, a singular purpose, and stick to it."
- Style guide: "A small set of fresh and accurate docs is better than a large assembly of 'documentation' in
  various states of disrepair." "Dead docs are bad. They misinform, they slow down."
- Deletion procedure: "First delete what you're certain is wrong, ignore what's unclear." "Default to delete or
  leave behind if migrating. Stragglers can always be recovered." "Iterate."
- "Change your documentation in the same CL as the code change."
- The book admits measurement tooling for accuracy and freshness "have still not caught up".
- Problem solved: doc rot, duplicates, and the reader's inability to tell whether a page can be trusted.

### 1.9 PARA (Forte) [READ]
Source: https://fortelabs.com/blog/para/

- Four top-level buckets ordered by actionability: Projects (short-term, with a goal), Areas (ongoing
  responsibility, no end date), Resources (reference), Archives ("anything from the previous three categories
  that is no longer active").
- Trigger for archive: completion, being put on hold, or loss of relevance. Things are organised by "the projects
  and goals you are committed to right now", not by subject.
- The page does not say how archives stay findable.
- Problem solved: the active set drowning in inactive material. Its Project/Area split maps to "a plan that
  finishes" versus "a standing responsibility that never finishes" (compare PEP `Active`).

### 1.10 Johnny Decimal [READ, index details UNVERIFIED]
Source: https://johnnydecimal.com/10-19-concepts/11-core/11.01-introduction/

- At most 10 areas, at most 10 categories per area, items get an ID `AA.BB`. "The 'no more than 10' concept is at
  the heart" of the method.
- Numbers, not names, hold position: adding an item does not move the others, so location memory and links
  survive.
- An index ties it together (its format was not read).
- Problem solved: unbounded folders and names that reorder. Transfer: cap the fan-out at every level of any
  navigation page, and give things permanent IDs that are independent of their title and folder.

### 1.11 Zettelkasten [READ]
Source: https://zettelkasten.de/introduction/

- One thought per note (atomicity is "a guiding compass", not a law).
- "Each Zettel needs a unique address"; using titles as IDs is discouraged because renaming breaks links.
- "Always state explicitly why you made" a link; bare links "will not create knowledge".
- Structure notes: "a Zettel about other Zettel and their relationships". Luhmann's register "was only a list of
  possible entry points to the biggest and most important clusters", not a full tag system.
- Problem solved: navigation at scale without a rigid hierarchy. Transfer: findings and ideas are atomic records
  with fixed IDs; a small number of hand-curated entry-point pages per topic do the navigating; typed links
  (supersedes, evidence-for, blocks, spawned) beat untyped "see also".

### 1.12 Getting Things Done: weekly review and someday/maybe [UNVERIFIED]
Source attempted: gettingthingsdone.com weekly review checklist (PDF could not be parsed; two page URLs 404).

- From general knowledge of Allen's method: a fixed-cadence review in three passes. Get clear (empty the
  inboxes), get current (review next-action lists, calendar, waiting-for list, project list; every project must
  have a next action), get creative (review someday/maybe; promote or delete).
- Someday/maybe is an explicit parking list that is *off* the active lists but *is* reviewed on the cadence.
- Waiting-for is a separate list of things blocked on someone else, each with who and since when.
- Problem solved: lists lose trust the moment they stop matching reality; the review is what keeps them trusted.

### 1.13 Scrum Guide: one ordered backlog, "ready" [READ]
Source: https://scrumguides.org/scrum-guide.html

- The backlog is "the single source of work undertaken by the Scrum Team", "an emergent, ordered list".
- One person is accountable for ordering it; they may delegate but "remain accountable".
- Refinement "is the act of breaking down and further defining" items; an item that can be done in one sprint is
  "deemed ready".
- A team "must fulfill or abandon one Product Goal before taking on the next".
- Problem solved: several competing lists; items being pulled before they are workable.

### 1.14 Backlog bankruptcy [READ one practitioner article; others SNIPPET]
Source read: https://www.productplan.com/blog/backlog-bankruptcy
Snippets only: mountaingoatsoftware.com/blog/product-backlog-bankruptcy, scrum.org/resources/blog/clean-out-product-backlog

- One team deleted every item not planned for a near-term sprint, over 600 items, after exporting the whole list.
  The export was never reopened.
- Rule offered: "I suggest deleting anything in your backlog that is older than six months"; "if an idea has high
  enough value for customers, it will come back".
- Warning signs: the backlog is "a dumping ground for every random idea"; hours each month go to re-ordering
  items that never get near work.
- The fix that outlasts the purge: ideas go to a separate list from committed work.
- This is practitioner opinion, not a standard. Snippets from other sources prefer "retire with a recorded reason"
  over outright deletion.

### 1.15 Kanban Guide: WIP limits and item age [READ]
Source: https://kanbanguides.org/english/

- "Kanban system members must explicitly control the number of work items in a workflow from started to
  finished."
- Work is pulled only "when there is a clear signal" that capacity exists.
- The workflow definition must say when an item counts as started and as finished.
- Service level expectation: a forecast of start-to-finish time with a probability, based on real past cycle
  times. Work item age (time since start) is watched against it: "ensuring work items do not age unnecessarily".
- Problem solved: many things started, few finished; items that sit "in progress" for ever.

### 1.16 Stale-issue automation [READ]
Sources: https://github.com/actions/stale ;
https://github.com/kubernetes/community/blob/master/contributors/guide/issue-triage.md

- `actions/stale` defaults: marked stale after 60 idle days, closed 7 days later, close reason `not_planned`,
  label removed on any update. Exemptions by label, milestone or assignee.
- Kubernetes: "When an issue goes 90 days without activity, the k8s-triage-robot adds the `lifecycle/stale`
  label." `/lifecycle frozen` exempts an issue. A reporter who does not answer an information request in 20 days
  gets the issue closed. [UNVERIFIED from memory: stale is followed by `lifecycle/rotten` after 30 more days and
  close after a further 30; the pages read name `rotten` but give no numbers.]
- Kubernetes triage states are separate from lifecycle: `needs-triage` is applied automatically to every new
  issue; a person from the owning group moves it to `triage/accepted`. "If an issue lacks a priority label, this
  means it has not been reviewed and prioritized yet." There is a specific priority
  `priority/awaiting-more-evidence`: "possibly useful but lacks enough support".

### 1.17 Issue hygiene at a very large project (VS Code) [READ]
Source: https://github.com/microsoft/vscode/wiki/Issue-Grooming

- Missing information: closed if not supplied "within 7 days".
- A feature request stays open only if it is affordable *and* one of: a reasonable chance of being built within
  24 months, "more than 20 up-votes or more than 20 comments", or judged bold and forward-looking. Otherwise it
  is closed `*out-of-scope`.
- Every closure has a typed reason: duplicate, out-of-scope, as-designed, not-reproducible, upstream,
  extension-candidate, won't-fix (with the reasoning written down).
- Problem solved: an open list that is a wish list. Closure is a decision with a reason, made at triage, not a
  timeout.

### 1.18 Criticism of stale bots [READ]
Sources: https://drewdevault.com/blog/stalebot/ ;
Khatoonabadi et al., "Understanding the Helpfulness of Stale Bot for Pull-Based Development: An Empirical Study
of 20 Large Open-Source Projects", ACM TOSEM 33(2), 2023, DOI 10.1145/3624739 (abstract read through the DOI
metadata service; the full paper was not read).

- DeVault: inactivity is not evidence the problem went away; auto-closing removes the place where details and
  workarounds accumulate. "There is no shame in having a lot of open issues." His alternative: discussion happens
  elsewhere and a ticket is created only once the bug or feature is *confirmed*, so every ticket is actionable.
- The empirical study (20 projects): after adopting the bot, more pull requests were closed and reviews were
  faster, but there was "a considerable decrease in active contributors"; relying on the bot alone "may be
  harmful".
- Snippets from project discussions (Django, Gutenberg, Angular) [SNIPPET]: closures caused duplicate filings;
  rare-but-real bugs never get fixed; the compromise most reached is "label for triage, a person closes".

### 1.19 Records management: retention schedules [READ one page, SNIPPET others]
Source read: https://www.archives.gov/records-mgmt/scheduling/implementation
Snippets: California State Archives records handbook ch. 5; Texas State disposition-dates page.

- Every record belongs to a *series*, and each series has a schedule: a cutoff, a retention period, and a
  disposition (destroy, or transfer to the permanent archive).
- The retention clock is either age-based (from creation) or event-based ("when a specific event occurs").
  Notation seen in snippets: "CE+x" (calendar year end plus x) and "AC+x" (after completion of an event plus x).
- "Cut off, or break, files regularly": a running file is closed at intervals so the closed block can age out as
  a unit.
- Temporary versus permanent is decided per series, in advance. Agencies "may only destroy records based on an
  approved agency schedule".
- Retention can be extended (a hold) for an audit or dispute.
- Moving to inactive storage does not need approval; destruction does.
- Problem solved: ad-hoc keep-or-delete decisions made one item at a time. The decision is made once per *class*.

### 1.20 Keep a Changelog [READ]
Source: https://keepachangelog.com/en/1.1.0/

- A curated, newest-first list of notable changes with ISO dates, grouped by type (Added, Changed, Deprecated,
  Removed, Fixed, Security), with an `Unreleased` section on top.
- "Using commit log diffs as changelogs is a bad idea: they're full of noise." An entry documents "the noteworthy
  difference, often across multiple commits".
- A pulled release is marked `[YANKED]` and stays in the list: "The [YANKED] tag is loud for a reason."
- Problem solved: history that is either absent or an unreadable raw dump. Transfer: a plan's history file is a
  curated changelog, not a pile of dated status paragraphs, and a retracted entry stays visible and loudly marked.

### 1.21 Event sourcing and snapshots (Fowler) [READ]
Source: https://martinfowler.com/eaaDev/EventSourcing.html

- "Capture all changes to an application state as a sequence of events." Current state "is purely derivable from
  the event log, you can cache it anywhere you like".
- Snapshots exist because replaying everything is slow; recovery is snapshot plus events since.
- Correction is by a reversing or compensating event, not by editing the log.
- "We can determine the application state at any point in time."
- Problem solved: state and history fighting over one place. Transfer: the ledger of events is append-only and
  authoritative; the "current state" block in a plan is a snapshot that a tool can regenerate and check.

### 1.22 Single source of truth and generated views [partly READ, partly UNVERIFIED]
- READ (Google SWE book): consolidate to one primary source; "Duplication is evil ... Link to it instead"
  (style guide).
- UNVERIFIED (general knowledge, not fetched): the DRY principle from *The Pragmatic Programmer* ("every piece of
  knowledge must have a single, unambiguous, authoritative representation"); the Kubernetes and PEP sites
  generate their index tables from per-document metadata rather than maintaining an index by hand.

### 1.23 "Docs that lie" [UNVERIFIED as a named source; supported by 1.8]
- No single primary source was read under this name. The supported form is Google's: dead docs "misinform", and a
  wrong page is worse than a missing page because the reader acts on it. The failure modes are collected in
  Part 4.

---

## Part 2. Recommended status vocabulary and state machines

### 2.0 Cross-cutting rules, drawn from the sources

1. **Two fields, not one.** Keep *disposition* (is this agreed) separate from *progress* (how far built). KEP
   does this with `status` and `stage`; Rust does it with RFC versus tracking issue.
2. **Every terminal state carries a typed reason and a pointer.** VS Code closes with a typed reason; PEP and KEP
   require a two-way supersession link; AWS requires a written rejection reason.
3. **Who ended it is part of the state.** `withdrawn` (author) is not `rejected` (authority) is not `expired`
   (timeout) (PEP, KEP).
4. **An honest idle state exists and is not a failure.** `deferred` (PEP, KEP), `postponed` (Rust), someday/maybe
   (GTD). It must name its wake condition, and "never" must be closed instead (Rust).
5. **No state without an exit.** Each non-terminal state below has an exit condition and an expiry action. Expiry
   never deletes and never silently closes; it moves the item to a *review queue* (see 4.1).
6. **Frozen after resolution.** Accepted, rejected, superseded and done records are not rewritten; changes are a
   new record plus a note on the old one (PEP, Rust, AWS).
7. **Clocks are event-based where possible.** Records practice distinguishes age-based from event-based
   retention; "no activity for N days" is the weakest trigger and should only ever *nominate*.
8. **IDs are permanent, never reused, independent of title and folder** (Nygard, Zettelkasten, Johnny Decimal).

### 2.1 Plans

Fields: `id`, `title`, `kind` (`proposal` | `standing`), `status`, `stage`, `owner`, `created`, `last_reviewed`,
`review_by` or `wake_condition`, `replaces`, `superseded_by`, `tracking` (the jobs that implement it),
`resolution_reason`.

`kind: standing` is PEP's `Active` and PARA's Area: a policy or ongoing responsibility that is never "done". It
has only `active`, `superseded`, `retired`, and a mandatory periodic review.

| Status | Meaning | Exit | Expiry (what happens if nothing does) |
|---|---|---|---|
| `draft` | Being written; not agreed | to `proposed` when the design is complete enough to rule on; to `withdrawn` | No edit and no linked job activity for one review interval: nominate for `deferred` or `withdrawn` |
| `proposed` | Complete, awaiting a ruling | to `accepted`, `rejected`, back to `draft` with listed action points | A ruling request older than the interval goes on the decision-maker's waiting-for list; it never auto-resolves |
| `accepted` | Agreed in principle; says nothing about priority | to `in_progress` when the first tracking job starts; to `deferred`; to `superseded` | Accepted with no tracking job after one interval: nominate for `deferred` (this is the "accepted but nobody is doing it" case Rust warns about) |
| `in_progress` | At least one tracking job is open and moving | to `implemented` when exit criteria are met; to `deferred`; to `superseded` | No tracking-job state change for one interval: nominate for `deferred`; flag as aged work |
| `implemented` | Built; the plan text is now history | to `superseded` only | None. The living description moves to reference docs or code (PEP rule). Eligible for archive after a cool-off |
| `deferred` | Deliberately not being worked; has a named wake condition | to `draft` or `accepted` when the wake condition is met; to `withdrawn` | Reviewed on the slow cadence. A wake condition that has become true or impossible is the trigger, not age |
| `rejected` | The authority said no; reason recorded | terminal | Archive after cool-off; kept for ever as the "don't re-argue" record |
| `withdrawn` | The author gave up; reason recorded | terminal | Archive after cool-off |
| `superseded` | Replaced; `superseded_by` set and the successor has `replaces` | terminal | Archive when the successor is accepted |

`stage` (only meaningful from `accepted` on): `not_started`, `shadow` or `trial`, `live`, `verified`. A plan can
be `accepted` at stage `shadow` for months; that is a progress fact, not a status.

### 2.2 Jobs (tickets)

Fields: `id`, `title`, `status`, `kind`, `origin` (finding, decision or plan that spawned it), `owner`,
`created`, `started`, `blocked_on` (ID or named condition), `close_reason`, `duplicate_of`.

| Status | Meaning | Exit | Expiry |
|---|---|---|---|
| `new` | Filed, not yet triaged (Kubernetes `needs-triage`) | to `ready`, `needs_info`, `parked`, or closed with a reason | Untriaged past a short limit is a *triage backlog* metric; it is the triager's debt, not the job's fault |
| `needs_info` | Cannot be acted on as written | to `ready` when supplied | Short fixed timer (VS Code 7 days, Kubernetes 20): close as `insufficient_info`. This is the one place a timer may close, because the item was never actionable |
| `ready` | Triaged, actionable, unblocked, sized to one sitting (Scrum "ready") | to `in_progress` by pull; to `blocked`; to `parked` | Ready and unpulled past the interval: nominate for `parked` or `wont_do`. Ordering is one accountable owner's job |
| `in_progress` | Started; counts against the WIP limit | to `done`; to `blocked`; back to `ready` (released) | Age beyond the service-level expectation (the 85th percentile of past cycle times): flag, and release the claim if the holder is gone |
| `blocked` | Waiting on a named thing (GTD waiting-for) | to `ready` when the blocker resolves | Re-check the *blocker*, not the clock. A blocker that is itself closed or dead moves the job to review |
| `parked` | Someday/maybe: valid, not now | to `ready` on promotion | Reviewed on the slow cadence; after two reviews without promotion, nominate for `wont_do` (the bankruptcy rule, applied gently) |
| `done` | Finished; evidence linked | terminal | Leaves the active view immediately; moved to cold storage at the next cutoff |
| `wont_do` | Closed with a typed reason: `duplicate` (with pointer), `out_of_scope`, `obsolete`, `superseded`, `insufficient_info`, `not_reproducible` | terminal; reopen only by a new event | Same as `done` |

WIP limit: an explicit cap on `in_progress` per worker and overall (Kanban). `blocked` items do not hide from the
limit for ever: a separate small cap on `blocked` stops the limit being dodged.

### 2.3 Ideas

| Status | Meaning | Exit | Expiry |
|---|---|---|---|
| `captured` | Raw; nobody has assessed it | to `shaping`, `parked`, `dropped`, `merged` (duplicate of another, with pointer) | Unassessed past the interval: goes to the review queue in a batch |
| `shaping` | Being turned into something rulable | to `promoted`; to `parked`; to `dropped` | No change for one interval: nominate for `parked` |
| `parked` | Kept, not pursued; wake condition optional | to `shaping` | Slow-cadence review; "if it matters it will come back" permits dropping after two reviews |
| `promoted` | Became a plan or job; pointer set both ways | terminal | Archive at next cutoff |
| `dropped` / `merged` | Closed with a reason or pointer | terminal | Archive at next cutoff |

Ideas are deliberately *not* in the job queue. That separation is the one thing every backlog source agrees on
(DeVault's confirmed-tickets-only; the bankruptcy article's separate idea list; Kubernetes
`awaiting-more-evidence`).

### 2.4 Decisions

| Status | Meaning | Exit | Expiry |
|---|---|---|---|
| `open` | A question is posed and waiting on the decision-maker | to `ruled`; to `withdrawn` (question no longer matters); to `merged` | Never auto-resolves. Age is reported as the decision-maker's waiting list. A question whose premise has changed is re-posed as a new record, not edited |
| `ruled` | Decided; immutable; carries its revisit condition | to `superseded` (by a newer ruling); to `revisit_due` | The revisit condition is the expiry. It is checked by event where possible |
| `revisit_due` | The revisit condition has fired; the ruling still stands until re-ruled | to `ruled` again (reaffirmed, as a new linked record) or `superseded` | Stays loudly flagged; a ruling in this state must be shown with a warning wherever it is cited |
| `superseded` | Replaced; pointer both ways | terminal | Kept for ever in the log; never removed |
| `withdrawn` / `merged` | Closed with reason or pointer | terminal | Kept |

Decisions are never deleted and never archived out of the log: the log is short per entry and its whole value is
completeness (Nygard, AWS, PEP's rejected records). Only the *index view* filters to current rulings.

### 2.5 Findings (not asked for, but the same estate)

Findings are atomic, dated observations and behave like events, not documents: they are append-only and are never
edited. Their lifecycle is about *currency*, not workflow: `current`, `superseded_by` (a newer finding), 
`retracted` (wrong; stays visible and loudly marked, like a yanked release), `absorbed` (the fact now lives in a
plan, reference doc or code, with a pointer). A finding's confidence level is fixed at the time of recording; a
later check is a new finding that links back.

---

## Part 3. Archiving rules that mature projects actually use

### 3.1 What triggers archive

| Trigger | Source | Type |
|---|---|---|
| Reached a terminal status (implemented, rejected, withdrawn, superseded, done, wont_do) | PEP, KEP, PARA | event |
| A successor was accepted | ADR, PEP, KEP | event |
| A cool-off period after the terminal event (so recent work stays at hand) | records "AC+x" | event plus age |
| A regular cutoff: the running file is broken at a fixed interval and the closed block ages out as a unit | records "cut off files regularly" | calendar |
| Put on hold | PARA | event |
| No views or updates for a long period | Google wiki retirement (90% unused) | age; nominate only |
| A bulk purge of everything not near-term | backlog bankruptcy | one-off, with export first |

The pattern: mature practice archives on **events**. Age alone nominates.

### 3.2 Where it goes

- **Proposals and decisions stay in place and are marked** (ADR, PEP, KEP, Rust). The file does not move; its
  status changes and the *index* filters it out. This keeps every existing link working. This is the dominant
  pattern for anything with a permanent ID.
- **Active-set material moves to a parallel archive tree** (PARA) when the folder itself is the working view.
- **High-volume records move by block at a cutoff** (records management): closed jobs and old findings go to a
  dated cold file per period.
- **Bulk purges export first** (backlog bankruptcy), and the export is kept even though it is rarely reopened.
- Git history is the last-resort archive ("stragglers can always be recovered", Google), but it is not a
  *findable* archive and should not be the only one.

For this estate the two patterns combine: plans and decisions are marked in place (or moved with a stub, 3.3);
jobs, findings and ideas are cut off by period into cold files, with the ID index retained.

### 3.3 What stub is left behind

From the sources, the minimum a reader who lands on a dead item must see, at the very top:

1. Status, loud, on the first line (the `[YANKED]` principle; Google's "This no longer works!").
2. The pointer to the successor or to where the live truth now is (PEP `Superseded-By`; MADR puts it in the
   status value; PEP says the live description moves to the reference docs).
3. The reason in one sentence (AWS rejection reason; VS Code typed closure).
4. The date and who or what resolved it.
5. If the body moved: the new path.

If a file is physically moved, the old path keeps a stub of those five lines and nothing else. The ID never
changes and is never reused (Nygard).

### 3.4 How it stays findable

- **Permanent IDs plus one generated index** covering *all* statuses, with the default view filtered to live
  ones. The index is generated from per-item metadata (KEP `kep.yaml`, PEP headers), never hand-maintained.
- **Two-way links** between old and new (PEP requires both headers; KEP requires both fields). A checker can
  verify that every `superseded_by` has a matching `replaces`.
- **Entry-point pages** per topic (Zettelkasten structure notes) that list current items and, separately, the
  resolved ones.
- **Bounded fan-out**: no navigation page lists more than a screenful of choices (Johnny Decimal's ten).
- **Rejected and withdrawn items are searched before a new one is filed** (PEP "Rejected Ideas"; AWS "to prevent
  future discussions on the same topic"). For agents this is a mandatory pre-filing lookup.
- **A curated history file per plan** (Keep a Changelog) so the story can be read without replaying raw events.

---

## Part 4. Criticisms and failure modes, and how to avoid them with automated maintainers

### 4.1 Stale bots close valid work
- Evidence: DeVault; the 20-project study (faster closure, fewer active contributors); project threads reporting
  duplicate filings and never-fixed rare bugs.
- Root cause: inactivity measures *attention*, not *validity*.
- With agents: the temptation is larger because an agent can close thousands of items cheaply. Rule: a timer may
  only **nominate** into a review queue. Closure needs a recorded reason from a fixed list, produced by actually
  checking the item against the present state of the system (does the file still exist, is the blocker closed,
  was it done under another ID). The only timer-driven closure is `needs_info` that was never answered.
- Exemption labels (`frozen`, confirmed, has-owner, has-milestone) are in every mature setup; keep an equivalent.

### 4.2 The opposite failure: activity that is not evidence
- Human bots reset the clock on any comment ("commenting will keep it open for another 90 days", Kubernetes).
  Users learn to post "still relevant" to defeat the bot.
- With agents this is worse: an automated pass that touches every file, re-stamps a date or rewrites a status
  block makes *everything* look fresh. Rule: `last_reviewed` may only be written together with a statement of
  what was checked and against what evidence. Bulk edits, reformatting and index regeneration must not move it.
  Keep "last modified" and "last verified" as different fields.

### 4.3 Metadata nobody maintains
- Google's own book says freshness tooling "has still not caught up"; freshness dates only worked once the owner
  was named and shown publicly, and when the update went through review.
- KEP's process doc tracks "orphaned" KEPs as a metric, which admits that owner fields rot.
- With agents: (a) keep the hand-entered field set tiny; (b) derive everything derivable (last activity, linked
  jobs, whether cited files exist) at read time instead of storing it; (c) a validator refuses a status change
  that lacks its required companion field (no `superseded` without `superseded_by`, no `deferred` without a wake
  condition, no terminal state without a reason); (d) an "owner" that is an agent session is not an owner, so
  ownership must name a durable role or the human.

### 4.4 Docs that lie: state and history in one file
- A plan that accumulates dated status paragraphs ends up with several "current" sections that disagree. Readers
  (and agents) pick the first or the longest.
- Fix from event sourcing and changelogs: one snapshot block that is regenerated or checked, plus an append-only
  history elsewhere. From PEP: once resolved, the document is history and must say where the live truth is.
- Fix from Diátaxis and Google: one purpose per document.

### 4.5 Status that is asserted, not observed
- "Implemented" written by the author of the work is a claim. KEP separates approvers from authors; PEP statuses
  are set by editors or the council, not the author.
- With agents: the transition to `implemented`, `done` or `verified` should require evidence that a different
  pass can re-check (a test, a log line, a file), and the status vocabulary should distinguish "built" from
  "verified live". Agents are prone to marking their own work complete.

### 4.6 Duplicates and split truth
- Google found 7 to 10 documents for one task. Angular's stale closures were reported to raise duplicate filings.
- With agents: filing is nearly free, so duplication grows faster than with people. Rules: a mandatory search of
  open *and* closed items before filing; `merged` and `duplicate_of` as first-class closures; one canonical
  document per topic with others reduced to stubs.

### 4.7 Supersession chains and orphans
- A superseded by B superseded by C leaves A pointing at a dead record. PEP and KEP require both directions but
  nothing collapses chains.
- With agents: a checker walks every chain to its live end and reports cycles, dangling pointers, and old records
  whose successor was itself rejected or withdrawn (in which case the old one may still be in force).

### 4.8 "Deferred" as a graveyard
- Rust's rule: postpone only what you might do; close what you never will. Without that rule the idle state
  becomes a second backlog.
- Fix: no parking without a wake condition or a review date, and a hard count on the parked set per area. The
  slow-cadence review must end in promote, re-park with a new condition, or close.

### 4.9 Bankruptcy loses real knowledge
- The bankruptcy article's defence ("it will come back") holds for customer feature requests. It does not hold
  for one-off investigation results or rare defects, which do not come back by themselves.
- Fix: bankruptcy applies to *intentions* (ideas, unstarted jobs), never to *observations* (findings) or
  *rulings* (decisions). Export before any purge.

### 4.10 Immutability used as an excuse for clutter
- Supersede-not-edit, applied to everything, multiplies records. Rust and PEP both allow minor amendments in
  place. Rule: typo and pointer fixes are edits; any change to what was decided is a new record.

### 4.11 Review cadence that nobody runs
- GTD's review fails for people because it is skipped. An agent will run it every time, but will also rubber-stamp
  it. Make the review produce countable outputs (items promoted, closed, re-parked, each with a reason) and have a
  second pass sample and re-check a fraction of the "still valid" verdicts.

### 4.12 Cheap automation hides the size of the estate
- Kanban's WIP limit works by making overload visible. If agents can always process "one more", nothing pushes
  back on intake. Keep explicit caps on: jobs in progress, jobs blocked, plans in progress, open decisions waiting
  on the human. The last one is the real bottleneck in a one-human estate and should be the cap that throttles
  everything upstream.

---

## Sources actually fetched

- https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
- https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html
- https://adr.github.io/madr/
- https://peps.python.org/pep-0001/
- https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/sig-architecture/0000-kep-process/README.md
- https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/NNNN-kep-template/kep.yaml
- https://raw.githubusercontent.com/rust-lang/rfcs/master/README.md
- https://diataxis.fr/start-here/
- https://abseil.io/resources/swe-book/html/ch10.html
- https://google.github.io/styleguide/docguide/best_practices.html
- https://fortelabs.com/blog/para/
- https://johnnydecimal.com/10-19-concepts/11-core/11.01-introduction/
- https://zettelkasten.de/introduction/
- https://scrumguides.org/scrum-guide.html
- https://www.productplan.com/blog/backlog-bankruptcy
- https://kanbanguides.org/english/
- https://github.com/actions/stale
- https://raw.githubusercontent.com/kubernetes/community/master/contributors/guide/issue-triage.md
- https://raw.githubusercontent.com/kubernetes/community/master/contributors/devel/automation.md
- https://kubernetes.io/docs/contribute/participate/issue-wrangler/
- https://github.com/microsoft/vscode/wiki/Issue-Grooming
- https://drewdevault.com/blog/stalebot/
- https://api.crossref.org/works/10.1145%2F3624739 (paper metadata and abstract only)
- https://www.archives.gov/records-mgmt/scheduling/implementation
- https://keepachangelog.com/en/1.1.0/
- https://martinfowler.com/eaaDev/EventSourcing.html

Not read (failed or not attempted): the GTD weekly review checklist; the Mountain Goat and scrum.org backlog
bankruptcy pages; the Johnny Decimal index page; the Kubernetes stale/rotten day thresholds; *The Pragmatic
Programmer*; any named "docs that lie" source; the full text of the stale-bot paper.
