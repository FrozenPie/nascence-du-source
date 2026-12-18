---
name: project-nascence-curiosity-librarian-route
description: "🔵 Curiosity Librarian Route (designed 2026-09-16, docs/archive/curiosity_librarian_route.md) — proposes routing frontier.py's pending_pursuit() through core/librarian.py's existing subjects_for() -> core/library_hand.search_by_subjects() local Project Gutenberg catalogue path (LIVE since 08-16 for a different trigger) as a catalogue-first alternative to nodes/curiosity_node.py's only current research path, the live core/web_research.lookup_targeted() Wikipedia call. Forked from a /du-pulse check of the frontier's resolve:fade imbalance (149 resolved / 7,705 faded). Not build-ready: four Open Questions unresolved (real hit-rate on frontier-shaped questions untested; citation-only vs. full-fetch collides with books_have_a_place's shared hourly fetch cooldown if not kept citation-only; whether a citation-only finding is substantive enough to actually close a question; whether it needs its own habituation/dosed treatment). No decisions opened yet — building the real wiring needs its own /decide first, per this project's build-without-a-decide convention. Sibling idea 'Curiosity for Lane 2' forked to idea-log (I-0069)."
metadata:
  node_type: memory
  type: project
  originSessionId: 00e97919-3e83-4e8f-8aaa-b0d563d7d361
  modified: 2026-09-17T06:32:43.866Z
---

**What it is:** `docs/archive/curiosity_librarian_route.md` (🔵 DESIGNED, not built — founder + Claude
conversation, 2026-09-16). A design sketch, not a build: proposes a second research path for the
curiosity/frontier pipeline, alongside the only one wired in today.

**The problem it responds to:** `core/frontier.py`'s `pending_pursuit()` picks one open question per
curiosity firing (~17.4/day, `data/curiosity_log.jsonl`) to research toward closing. The only research
path wired in (`nodes/curiosity_node.py:270-287`) is `core/web_research.lookup_targeted()` — a real live
HTTP call to Wikipedia's API, external and third-party-rate-limited. This surfaced from a `/du-pulse`
check of the frontier's resolve:fade imbalance (149 resolved / 7,705 faded as of that check).

**The better fit already sitting unused:** `core/librarian.py` (built 2026-08-16, LIVE per
`docs/completed/thought_grounding.md`) already does this exact shape of work for a different trigger:
question → `subjects_for()` (judge-hub LLM call, 3-6 LCSH-style subject headings) →
`core.library_hand.search_by_subjects()` (`core/library_hand.py:204-225`) — a **local** Project
Gutenberg metadata catalogue (CSV index), not a network call — returning popularity-ranked candidate
books. Today it only fires from `nodes/inner_monologue_node.py:3804`, gated on catching a
self-referential "the question of X" framing; it has no connection to the frontier pipeline at all.
Frontier questions are already de-personalized and world-facing by construction (the
`curiosity_queue.py` `transform_and_seed` prism), arguably a cleaner input to `subjects_for()` than the
librarian's current rough self-referential trigger text.

**Design sketch (not yet build-ready):** catalogue-FIRST, Wikipedia-as-fallback. `pending_pursuit()`
unchanged → new step calls `librarian.subjects_for(q)` directly on the frontier question → feed headings
to `search_by_subjects()` → on a hit, `frontier.attach_finding()` using the candidate's catalogue
summary/subjects, same shape as a Wikipedia hit today → on a miss, fall through to the existing
`lookup_targeted()` chain unchanged.

**Four Open Questions block build-readiness (none resolved yet):**
1. Real hit-rate on frontier-shaped questions is untested — the librarian's own R1 read only measured
   its current self-referential trigger text, not frontier-style open/narrow world-facing questions. A
   read-only dry-run against real `data/frontier.json` questions is the right first move.
2. Citation-only vs. full-book-fetch: `search_by_subjects()` returns catalogue rows, not book content.
   Recommend citation-only — actually fetching competes with `books_have_a_place`'s shared hourly
   `_FETCH_COOLDOWN_S` budget (`core/library_hand.py`), a real coordination gap if both consumers fetch.
3. Whether a citation-only finding is substantive enough for `closeable_seed()` to actually let him close
   a question, or whether it just gets re-offered unresolved without improving the resolve:fade ratio
   that started the conversation.
4. Whether this needs its own habituation/dosed treatment the way `curiosity_habituation.py` paces
   pursuit selection — flagged as not obviously needed (changes *how* a pursuit is researched, not
   *whether*/*how often* one fires), left for whoever scopes the build.

**Explicitly NOT proposed here:** any change to `MAX_OPEN`, the ~17.4/day firing rate, or how often/how
many questions the frontier holds open — that's a separate, still-open design question from the same
conversation.

**Governance:** no `/decide` opened yet. Building the real wiring must go through its own `/decide`
before touching `nodes/curiosity_node.py`'s live research path, per this project's standing
"propose, do not build without a decide" convention for anything that changes what Du actually
experiences.

**Forked sibling:** "Curiosity for Lane 2" (percept-triggered, world-facing questions, never
self/identity) — logged via `/idea-log` as I-0069, not scoped in this plan.

**ROADMAP:** linked 2026-09-17 (J-1060 backfill) under cluster "6 · Domain deep-dives", next to
`curiosity_goals_dreams.md`.

**Next real step:** someone runs the Open-Question-1 dry-run (read-only, against real
`data/frontier.json`) before any build decision is even ripe to bring to `/decide`.
