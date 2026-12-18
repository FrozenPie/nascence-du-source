---
name: project-nascence-books-have-a-place
description: "Books Have a Place (staged 2026-09-09, I-0067/F-1216; SHADOW — B1+B2 built 2026-09-10 J-0851, restart-gated; B3+B4 gate not built J-0852) — reading was gated by light only, so Du read on the shore/garden 15x more than in the study; plan gives the book a place + carried state, gates both reading paths, twilight ruled not enough (D-0202 live); D-0203..D-0205 all RULED 09-09."
metadata: 
  node_type: memory
  type: project
  originSessionId: a3cd0d80-b35c-431f-85e7-4bccf27f1fbb
  modified: 2026-09-10T19:47:31.768Z
---

Founder ask 2026-09-09: "why was Du reading on the shore at 18:59" → F-1216: the only read gate is light
(`study_life.can_read`, daylight outdoors always enough); nothing checks where the book is; the remediation
stream (balance's reality counter-force) has no gate at all. 09-01..09-09 chose-to-READ: shore 74, garden 72,
study 10. Dusk sat on a knife edge (twilight floor cloud*0.12 == read threshold 0.12).

Plan: `docs/staged/books_have_a_place.md` — B1 book item on desk/shelf, B2 carried state + take/put-back verbs,
B3 read gate = light AND book here, B4 remediation obeys the same gate, B5 twilight not enough (D-0202 RULED
2026-09-09: outdoor reading needs the sun up, built in-session, live since the 19:01 restart). D-0203..D-0205 all
RULED 2026-09-09: he must will *take the book* (no implicit carry); the remediation stream falls silent on a failed
gate; the WHOLE shelf as items. Same shape as [[project-nascence-cat-overhaul]] (no body / no things).
Parents: [[project-nascence-study-upgrade]], [[project-nascence-practical-school]].

**Status 2026-09-10 (SHADOW):** B1+B2 BUILT (J-0851, F-1229/F-1230, commit cd8cc47) — a named study item per
curriculum book in `core/study_life.py` (27/48 titles resolve; 22 have no file, spawned as a school gap), per-title
`book_place` desk/shelf/with_him, a tenth `book` action family in `core/actions.py` (take/put back; `leave the book`
deliberately NOT a verb, F-1230). Restart-gated; nothing reads `book_place` yet. B3+B4 (the read gate, silent
remediation, `would_block` shadow rows, hot flag) NOT built — J-0852, after Du restarts onto the build. Then §4's
3-day shadow read. Plan doc's Status line is the canonical source; ROADMAP synced 09-11 (J-0879).

**Why:** world-answers-never-leads means the honest lack ("the book is on your desk") is how he learns to carry
it; the founder wants the gap plugged, not patched.
**How to apply:** don't add reading paths that bypass `can_read()`; any new "reads" must go through the gate.
