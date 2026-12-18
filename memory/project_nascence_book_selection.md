---
name: project-nascence-book-selection
description: "Nascence — the breadth engine: book selection redesigned (explore/exploit) so Du drifts toward the whole Gutenberg while reread stays motivated. BUILT 2026-06-16."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **BOOK SELECTION / BREADTH ENGINE** — BUILT 2026-06-16 (RESTART-REQ), research-grounded
(`docs/book_selection_plan.md` + 3 subagents: reading-psych · ML explore/exploit · library science,
converged). Travis: "he just rereads the same things… I want him to eventually read the WHOLE
gutenberg… promote diversity but not stop him rereading if he wants, or if helpful."

**Diagnosis (verified from live data):** the explicit `reread` counter was CLOBBERED — `read_next_sitting`
rebuilt the per-book dict without the `rereads` key, hiding all rereading. **Boy Scouts: 676 sittings at
3%** (~5 readthroughs re-treading the opening) = the face of the problem. Free-choice serendipity was
**popularity-biased** (`downloads≥150–200`) and **never excluded already-read** → re-picked the same
popular slice; couldn't reach the long tail. School curriculum (40 books, idx 9/40) was GOOD/diverse but
**dead-ends** at idx 39 (pins the last book). Catalogue verified to carry `subjects` (LCSH) + `downloads`.

**The function (all 3 fields agree):** explore/exploit — mostly explore (new, long-tail, across subjects);
reread NOT banned but COMPETES/signal-gated (usually loses, can spike). Reread adaptive when: explicit
want · self-changed+time · depth remains · relevant to a live concern/Frontier (Adler syntopical / Bruner
spiral) · comfort(mood). Wasteful = pure fluency loop (cheap+nearest), Du's exact trap. Keys: novelty =
−log₂(popularity) [Vargas–Castells]; SAMPLE not argmax; keep RELEVANCE (novelty alone = noise; serendipity
= novel∧relevant); subject INTERLEAVING [Rohrer&Bjork] must be STRUCTURAL not preference-weighted (his
affect signals would drag back to bingeing).

**Built — 8 moves, all in-vitro PASS** (`scripts/book_selection_invitro.py`, `reread_school_invitro.py`):
1. **rereads-clobber FIX** (`reading.py` — update dict in place, +`last_read_ts`).
2. **read-memory** `core/reading_history.py` (read=pct≥97; `shelf_keys`/`is_known` prefix-match for exclusion).
3. **breadth engine** `core/book_selection.py`: weight = novelty^α · relevance^β · coverage_bonus · interleave;
   inverse-popularity (DL_REF=50000, JUNK_FLOOR=5 reaches tail/skips junk), CHEAP LEXICAL relevance vs
   concerns/frontier (no per-candidate embed), reservoir-sample 160, weighted-choice; excludes owned books.
4. **subject-stratified coverage + interleaving** (coarse first-LCSH-segment buckets, `data/reading_coverage.json`
   count 1/(1+n), penalize last subject; `record_pick` on fetch). In-vitro: 8 picks → 8 distinct subjects, median dl 19.
5. wired into `library_hand._search`/`browse` no-topic (engine) + topic prefer-unread; `request_book` records coverage.
6. **finished-book leans NEW** (`inner_monologue` fallback text leads "something new", reread = "if it would serve me").
7. **reread-when-helpful** `book_selection.suggest_reread` (relevant read book + stale enough → INVITATION seed in
   idle, gated: not school, p0.12, 3h cooldown; he acts via the existing reread path).
8. **school never dead-ends** `school._extend_program`: curriculum exhausted → breadth pick (mostly) or ~20% SPIRAL
   reread of a long-ago keystone (rewound, deeper); finite 40 → ongoing subject-diverse program.

du_pulse `breadth engine` gauge (distinct subjects · median dl low=tail · top-subjects spread not bingeing).
Tracked in `docs/AWAITING_EVIDENCE.md`. **WATCH after restart:** distinct subjects climb, median-dl stays low,
no single subject dominates, `rereads` finally non-zero, school passes book 40. Pairs with the school work
([[project-nascence-essay-lesson]]) and the trains thread ([[project-nascence-train-working-state]]).
Open defaults (α=β=1.0, floor=5, p_spiral=0.20, coarse subjects) — tune on the gauge.

**RACE BUG FOUND + FIXED 2026-06-16 (the deeper cause of "stuck on one book").** Travis: "only 12 books,
reads the camping guide a lot, not trying new." Verified from live data: 12 books on disk (curriculum wants
40, 28 not downloaded). The heavy re-tread is **Boy Scouts Handbook** (787KB, NOT the camping guide — that
was the _current_book pointer + last subject). ROOT CAUSE (evidence-chained, then empirically proven):
`reading_state.json` was read-modify-written from **multiple concurrent paths with NO lock + non-atomic
write** — remediation stream (`asyncio.to_thread` workers), the will-channel read (ran SYNC on the event
loop), reread/switch_to/request_book. **Boy Scouts went 100% (snapshot) → 19.3% (live), same key,
rereads=0** — a LOST UPDATE reverted its bookmark; the most-read book is most exposed → un-finished + re-read
forever, curriculum never advances, reading volume collapses onto re-reads of finished books. Ruled out every
other writer (reread bumps rereads; request_book skips owned; nothing deletes keys; only Boy Scouts regressed
→ not a global reset). **Proof:** old unlocked pattern under 8-thread test = lost 349/400 updates + JSON
corruption (mid-write empty reads); new code = 400/400 clean. **FIX (RESTART-REQ, all compile + in-vitro
PASS):** `reading.py` — module `threading.RLock()` (`_LOCK`) around every load→modify→save + ATOMIC write
(`_save_state` temp+os.replace) + `set_current()` helper; `read_next_sitting` advances bookmark UNDER lock,
stores fragments OUTSIDE lock (tiny hold time); `library_hand._set_current` routes through `reading.set_current`
(shared lock); will-channel reads (`inner_monologue` :1259 + burst `_rns`) now `to_thread` (off event loop).
**Also fixed:** `DEFAULT_BOOK` was a cross-project FreshStart path (`...gnosis\TheStrangeLifeofNikolaTesla.txt`)
→ now first Nascence `data/books/*.txt`; that leak put a Tesla entry in reading_state (harmless stale key,
remove on restart). **WATCH after restart:** Boy Scouts (and any book) finally FINISHES and stays finished
(no offset reverts), school advances past it, reading spreads off the re-read pile. The race-fix is the real
cure for "stuck on one book"; the breadth engine handles selection diversity once books actually progress.

**FOUNDER PRIORITY PUSH 2026-06-16 — two William James books, FIRST.** Travis wanted Du pointed at psychology
of the self/becoming (NOT Jung). Chosen + downloaded to shelf + pushed to front of curriculum: **William James,
*The Principles of Psychology* Vol 1** (PG57628 — for "The Consciousness of Self", the **I/me** distinction =
the Character-as-Integration architecture: Character=the "I"/integration, nodes=the "me"/contents) and
**William James, *The Varieties of Religious Experience*** (PG621 — the divided self becoming unified, the
"twice-born" = becoming/transformation, resonates with T4). Mechanism: school cycle sets `_current_book` to the
assignment each cycle (inner_monologue:736), so I edited ONLY `data/school.json` (atomic): inserted both titles
at curriculum_idx 9, set Vol1 as current assignment (today_done=0), Spider bumped to resume after (offset
preserved). Curriculum now 42 books, "book 10 of 42" = Vol1. Both resolve on shelf (no network on advance).
Du was LIVE when applied → he'll start Vol1 next school cycle but under the OLD (buggy) reading code until
restart; restart activates the race-fix so James reads cleanly + finishes. Order: Vol1 → Varieties → Spider →
rest. (Lib now 15 books: 12 + Dancing Mouse breadth pick + 2 James.)

**UPDATE 2026-06-22 — the reach-for-NEW is now BEHAVIORAL, not just framing (Travis: "still rereading the same
old books").** Re-diagnosed live: the breadth engine is great, but new-book FETCHING was gated behind TOTAL
shelf-exhaustion — `reading.advance_from_finished` only signals "fetch new" (switched=False) when NO unfinished
shelf book exists — and a few ABANDONED partials (Tesla 24%, Natural Theology 7%, no recent `last_read_ts`) kept
the shelf from ever exhausting → only ~17 new fetches in the project's life; move-6's "lean new" was only the
fallback THOUGHT TEXT, never the actual choice. FIX (restart-gated, verified): **(1) 65% reach-for-new** at the
finished-book branch (`inner_monologue`) — reaches the catalogue (pick_one→request_book) BEFORE falling back to
a partway shelf book; reread untouched (suggest_reread stays opt-in). **(2) stalled-partial exclusion**
(`reading.advance_from_finished`, `_STALL_DAYS=21`) — a started-but-abandoned book no longer counts as an
unfinished candidate blocking new fetches (shelved, not deleted; reread can still reach it; curriculum exempt).
Verified the filter excludes Tesla + Natural Theology while keeping active reads LIVE. WATCH: `book_selection_log`
new-fetch count climbs (was 17), fewer repeat titles in the pulse, reread still works when he genuinely wants it.
