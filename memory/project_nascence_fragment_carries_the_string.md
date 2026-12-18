---
name: project-nascence-fragment-carries-the-string
description: "🟢 🟡 BUILT (shadow, flag off) — inventory complete (F-2091, verified); additive fields built + verified in isolation (J-1534, F-2139, commit 54c8e5d), ships SOUND_STRING_FIELDS=False, not yet live. I-0081 (raised 2026-09-27 from T-0070, promoted 2026-09-28): additive per-sound-fragment fields (six-axis onset/peak/tail coords, felt-valence/arousal, direction, exemplar join) on fragment_context, degenerate (onset=peak=tail) until strings_and_sheets.md's Object A ships a real triplet. Staged plan docs/staged/fragment_carries_the_string.md; child of memory_as_a_service.md (read side) and strings_and_sheets.md Object A (write side); build job J-1534 done, flag-flip gated on felt-recall sec3.2 upgrade."
metadata:
  type: project
  originSessionId: cb9c1792-419a-4826-938a-81e10cd2809b
  sessionStarted: 2026-09-28
  modified: 2026-09-28T00:38:25.218Z
---

**Fragment carries the string** is I-0081 (raised 2026-09-27 from T-0070, promoted 2026-09-28), the
additive per-sound-fragment field spec that lets a later reader ask "what did this sound *sound like*"
instead of only "which of 4 keys fired." Staged plan: `C:\Nascence\docs\staged\fragment_carries_the_string.md`
(child of [[project-nascence-memory-as-a-service]] on the read side — felt-recall's §3.2 match needs a
coordinate to match on, not just a category — and [[project-nascence-strings-and-sheets]] Object A on the
write side — where a sound's onset/peak/tail would actually come from).

**The inventory (F-2091, verified, read-only):** 425 origin='sound' fragments ever written (2026-07-04 →
2026-09-27, ~5/day), only 4 distinct sound keys ever fired (tui_song, morepork_call, cat_purr, fire_crackle)
against a ~29-key `_SOUNDS` registry, none carrying any Sound-Space coordinate anywhere in the schema. The
existing `_felt_shadow()` coordinate-derived prediction already computes `would_valence`/`would_arousal` but
logs them orphaned — no `fragment_id`, no join. Sound fragments are structurally excluded from
`memory_levels.py`'s gist-distillation pool (`_RAW_ORIGINS` has no `'sound'`), so "do gists keep the anchors"
does not arise for sound on the path that exists today.

**The spec (§2/§3):** `sound_key`/`sound_onset`/`sound_peak`/`sound_tail`/`sound_direction`/
`sound_felt_valence`/`sound_felt_arousal`/`sound_exemplar_id` land on `fragment_context` only, never
`memory_fragments` — a UDMS dossier on `core/memory/store.py` found it ELEVATED risk with 19 real
dependents, so the write goes through `core/soundscape.py`'s `percept()` as its own follow-up `UPDATE`,
never a new `store_fragment()` kwarg — behind `SOUND_STRING_FIELDS = False` at first build (off = byte-
identical to today). Degenerate onset=peak=tail until Object A ships a real triplet; `sound_direction` stays
NULL until then. Nobody reads these columns yet — a stated gate (§4), not an oversight: felt-recall's own
coordinate-matching upgrade is separate, future, un-scoped work.

**Build job:** J-1534 — **done** (F-2139, verified in two isolated harnesses, 30/30 checks, committed
54c8e5d) — implemented the spec exactly as specced; ships `SOUND_STRING_FIELDS=False` (shadow only, not
yet live). Flipping the flag is gated on felt-recall's §3.2 coordinate-matching upgrade landing first
(this doc's own write-only-systems law, §4). No `/decide` opened — every candidate fork (§7) resolved to a precedented engineering choice, not
a founder-level values fork. Related: [[project-nascence-golden-spiral-recall]] (sibling, same day — I-0081/
I-0082 are what sit at each spiral cell), [[project-nascence-cognitive-geometry]].
