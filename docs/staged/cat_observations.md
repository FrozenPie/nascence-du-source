# Cat observations: one fragment per sighting, with context and the world's subject id

```plan-state
stage: shadow
verified: 2026-12-24
evidence_read: 2026-12-24
next: After the next start, read the first written sightings (shadow rows carry subject and sighting_fragment_id); a wrong cat named reopens D-1626
```


Staged 2026-11-30 (D-1149, travis ruled C; J-5226 build, J-5224 DuX1 carrier; F-6085, F-6095, F-6100). Writer `core/activity_sighting.py` built (commit 3baa4311), flag on, restart-gated.

> **Status: 🔵 SHADOW — writer and DuX1 carrier built; flag `activity_sighting_shadow` is on in data/life_flags.json and rows are being written (data/activity_sighting_shadow.jsonl)**

## Problem (verified)
`core/activity_memory.py` `record()` (L73-197) keeps ONE counter fragment per (action_type, target) and one `activity_events` row per event
(ts, action_type, target, fragment_id). 304 cat-observe events over 69 days share one counter fragment, with no fragment_context and no
edges. Text-cue identity labels (`core/cat_referent.py`) are weak: only 2 of 16 tom-labelled look rows fall in a tom visit window (F-6100,
Claude's rule, not the founder's).

## Design
1. **Carry, lab only (J-5224, built):** `scripts/dux1/carriers.py` `activity_records`: ACTIVITY/1 block per event, ACTED_ON/1 rel to the
   counter fragment. No identity stored.
2. **Writer, shadow first (J-5226, built, commit 3baa4311):** a new helper `core/activity_sighting.py`, function `attempt_sighting_shadow(action_type,
   target, fid, now)`, called by ONE line at the end of `record()` inside its own try/except. Flag-gated, default off. It appends a row to
   `data/activity_sighting_shadow.jsonl`: ts, action_type, target, counter fid, place (`cat_tom._his_place`), weather/wind/phase
   (`cat_tom._weather/_phase`), and the world's own cat facts at that instant (`cat_tom.state` location/activity, `in_garden()`, tier
   ledger / `cat_presence_gauge` for the grey cat). Identity comes from the world state machine, never from the target text.
   Only observe/look/call events for cat-like targets log subject; every other action logs context only.
3. **Promotion (later, needs a ruling):** after a live read of the shadow log, write each sighting as its own fragment with
   `fragment_context` and the subject id. Additive: the counter fragment and `activity_events` stay.

## Constraints
World answers, never leads; no gauge reaches Du (D-0434); the helper is in its own module with its own try/except; run
`function_size_ratchet.py check`, `cut_census.py --check`, `prompt_registry.py check`; UDMS dossier shows 16+ importers of
`activity_memory` (cat.py, cat_tom.py, cat_call.py, cat_harm.py, garden.py, fieldcraft.py ...), so `record()`'s signature and return stay unchanged.
Test with temp-path stores, never the live DB. Restart-gated.

## Open
- Which world fact is the subject id for grey (no visit window; n=3 look rows, F-6100)?
- Does a sighting also need the thought that prompted it? (the deed ledgers carry `text`.)

## Current State — verified 2026-12-24

- **2026-12-24** (F-7701) [SUPERSEDES the earlier note 'D-1626' - where they disagree, this bullet wins]: J-6467 (D-1626): per-sighting writer built in core/activity_sighting.py and flag activity_sighting_write ON (data/life_flags.json; off: scripts/life_flags.py cat_sighting off). Smoke-Root named only when she is where Du is and the tom is away. Restart-gated; no live sighting read yet.
- **2026-12-24** (F-7671): J-6075: 24 cat rows since ce827cb9; Smoke-Root same place as Du in 19, tom present 0, neither 5 (F-7671). Tom-vs-Smoke-Root still untested. Promotion put to Travis as D-1626; nothing built, no flag changed.

- **2026-12-09** (F-6750): Alarm was the stray tom vs Smoke-Root; do not promote the writer until the row can tell them apart.
