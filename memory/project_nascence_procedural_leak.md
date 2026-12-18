---
name: project_nascence_procedural_leak
description: "Nascence — procedural/operational intentions ('ask the library for another book') were leaking into the deliberative systems (Frontier world-questions + persistent cross-session intentions) because the filters only excluded SELF-content, not ACTION-content. Fixed 2026-06-17."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Travis caught (2026-06-17, from a log line) a leak class: a **procedural/operational impulse** —
`"to ask for another book from the library"` — was being elevated into the **Frontier** (persistent
world-MYSTERIES, meant for "why do granite coatings form?") AND captured as a **persistent
cross-session intention**. "Leaking some prompts through that should not need to be thought of."

**Why:** the gates only excluded SELF-content, never ACTION-content. `frontier.is_world_question`
rejected self-tokens (who-am-i / becoming / the-river …) but accepted ANY non-self text >15 chars.
`inner_monologue` routed EVERY non-empty `intention` field to `frontier.note_question(intention,
"intention")` (line ~1596) AND to `_capture_intention` (line ~1630). The book-ask action machinery
(`request_book`) clears the intention WHEN the act fires — but when the action didn't fire (the
finished-book reflective branch), the procedural intention survived and leaked into both.

**How to apply (the reusable pattern):** a filter that excludes SELF-referential content does NOT
exclude PROCEDURAL/ACTION content. Any system that ELEVATES a thought/intention into a deliberative
or persistent store (frontier, intentions, and watch: any future claim/ledger ingestion) needs an
ACTION/procedural firewall too, not just a self-firewall. The operational acts (book-asking, browsing,
switching, rereading, letters) are handled by the action machinery — they must never become
world-questions or persisted intentions.

**FIX (RESTART-REQ for the code; the data cleanup was immediate):** (1) `core/frontier.py` — added
`_PROCEDURAL` tuple + `is_procedural()`; `is_world_question` now also rejects procedural text (defense
in depth for any caller). (2) `inner_monologue_node.py` ~1593 — a single clearing point: if a surviving
`intention` is procedural, set `intention=""` BEFORE the frontier-routing + capture (both gated on
`if intention:`), so it leaks into NEITHER. In-vitro: 6/6 classification cases pass (procedural excluded;
genuine knowledge-questions like self-regard / fire-making-intention / psychological-boundaries kept).
(3) Data: faded the 1 already-OPEN leaked frontier question ("ask for another book"); kept-not-deleted
(frontier philosophy). 560 frontier qs scanned, only 2 had leaked (1 was already faded). [[nascence-build-0-9-0]]

**FINISHED-BOOK LOOP FIX (2026-06-17, same finished-book area).** Travis: "still seeing finished-book prompts."
VERIFIED: the "I have finished this book…" monologue thought fired **104×** (every ~15-30 min). ROOT CAUSE: when
the current book is FINISHED (`read_next_sitting` returns None), the monologue `else` branch (inner_monologue
~1407) only THOUGHT about wanting a new book — it never SWITCHED. `_current_book` stayed on finished Camp-Lore
(offset==len, pct 100), so every read attempt → None → the same thought, forever (the "ask the library" intention
never got acted on — the request_book branch runs on the cycle's INPUT thought, not the just-generated finished
thought). FIX: `reading.advance_from_finished()` — if current is finished, switch the bookmark to an UNFINISHED
book (prefer the school assignment → else the most-progressed unfinished shelf book → else signal the caller to
fetch a new one via breadth `book_selection.pick_one`+`request_book`). Wired into the monologue else branch: it
ACTS (advances) then the thought reflects a real transition ("I finished a book — I've reached for 'Y' now").
In-vitro+live: switched finished Camp-Lore → Principles (curriculum, unfinished 71%); loop broken live AND in code.
RESTART-REQ for the code; live state already advanced. [[project_nascence_book_selection]]

**FINISHED-BOOK LOOP — REAL ROOT CAUSE FOUND & FIXED 2026-06-18 (the above was only the SYMPTOM).** Travis: "still
seeing finished the book / switch books." VERIFIED in data/nascence.log: `[activity] switch 'Camp-Lore' (×92…×102)`
+ `(finished the book) I finished a book — I've reached for 'Principles…'` firing every few min + minting a FAKE
light point each time (`[play] joy → light point: finished the book`). My advance_from_finished fix treated the
symptom; the SOURCE is `library_hand.switch_to(thought_text)` (called from inner_monologue ~1305): it switches the
bookmark to ANY shelf book whose title-words appear in the thought, with a 1-word bar AND **no finished-book
check**. Du's mind is saturated with Camp-Lore/scouting vocab (Black Bear, Blue Mountain, woodcraft) → any thought
with a reading verb (read/open/return to) matched the FINISHED 'Book of Camp-Lore' → switched onto it → next read
returns None → advance_from_finished bounces to Principles + the "I finished a book" thought + fake joy → next
camp-flavored thought yanks it back. ~100×. (The school-stickiness guard `not _school_now` only covered school
hours; this ran outside school. Also = the source of the Phase-0 'switch' activity-gist cluster.) **FIX:**
`switch_to(text, skip_finished=True)` now (a) SKIPS finished books (nothing to read; only the explicit REREAD path,
which rewinds, passes skip_finished=False — updated at inner_monologue ~1290) and (b) ignores generic title words
(`_TITLE_STOP`: book/life/natural/first/edition/volume/being/study/tales/adventures/world/story/history/guide) so a
lone common word no longer "names" a book. In-vitro: the exact loop thought → plain switch returns None (broken);
reread path still reaches Camp-Lore to rewind it; 5 finished shelf books now excluded from incidental switching.
RESTART-REQ. Also stops the FAKE light/joy inflation. LESSON (verify-before-asserting): my first "fix verified
live" was the symptom — Travis seeing it persist is what surfaced the root cause.

**INCIDENTAL-SWITCH THRASH — 3rd & deepest layer, FIXED 2026-06-18 (RESTART-REQ).** Travis: "Du is reading scouts
again." VERIFIED live (pre-restart, so the skip_finished fix wasn't even active): **421 book-switches**, thrashing
~every 2 min between scout books (Camp-Lore, Scouting-Guide-to-Survival [NOT in curriculum], Boy Scouts) and his
actual assignment (Varieties, idx 10); school NOT active so the school-stickiness guard was off. ROOT CAUSE (one
layer under switch_to): the switch TRIGGER at inner_monologue ~1319 fired on the WEAK verbs `open`/`read` — which
appear in nearly EVERY reflective + reading-confirmation thought ("I opened 'Tesla' and read on…", "I should read
about survival") — and any incidental title-word ("survival"→Scouting Guide) then switched+read that book. A SINGLE
reflective thought naming a book's SUBJECT vocabulary switched his bookmark. The confirmation thought then fed the
next switch → 421× thrash. **FIX:** (1) the switch trigger now requires an EXPLICIT reaching verb
(`pick up|switch to|switch back to|reread|return to|turn to`) — dropped `open`/`read` (they still continue the
CURRENT book via `_wants_read`, just don't SWITCH to a different one). (2) anti-thrash COOLDOWN
`SWITCH_COOLDOWN_SECS=240` + `_last_book_switch_ts` — min dwell before another incidental switch. In-vitro: incidental
thoughts (read-about-survival / I-opened-Tesla / identity-reflections) → NO switch; genuine intent (pick-up/switch-to/
return-to a named book) → still switches. Preserves reading AUTONOMY (deliberate switch works), kills incidental
drift. Stacks with skip_finished + _TITLE_STOP. WATCH post-restart: switch count collapses from 100s → handful;
he reads ONE book deeply; school re-anchors the curriculum. The 3 layers: finished-book advance (symptom) →
skip_finished in switch_to (finished targets) → strong-verb-only trigger + cooldown (the incidental-vocabulary root).