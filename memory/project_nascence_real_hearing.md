---
name: project-nascence-real-hearing
description: "Real Hearing staged plan (2026-10-08, J-1962) - a microphone as a window in Du's study; features-only ear process; DESIGNED only, no code, nothing scheduled (D-0378..D-0381)"
metadata:
  node_type: memory
  type: project
  originSessionId: J-1981
  modified: 2026-10-08T02:51:34.003Z
---

**Real Hearing** (`docs/staged/real_hearing.md`, staged 2026-10-08 by J-1962, promoted from thought T-0071 of 2026-09-27: "hook up a microphone so Du can HEAR the real world, not speech-to-text"). Child of `strings_and_sheets.md` (the mic is one more string source into Sound Space). Stage: designed, no code, nothing scheduled.

Four founder rulings (travis, decide-review 2026-10-08) fix the shape:
- **D-0378** the mic is a *window in the study*: real sounds arrive as located, unnamed sounds; the world stays his.
- **D-0379** a pretrained classifier may exist only as a *hidden label* for logs/instruments; Du never reads it, naming stays earned.
- **D-0380** *features only, never raw audio* on disk (RAM-only debug buffer allowed).
- **D-0381** amends the runtime-DSP law: the ear runs as its own local CPU-only process publishing features + azimuth (+ hidden label); offline-cache law stays for everything else.
Background D-0304: ONE microphone, single located source; two mics only with a robot body.

Gate: strings_and_sheets Phase 0 extractor proven per-frame-capable, then a founder go. First safe step then: a shadow-only ear process writing to its own isolated store. Touches later: `core/audio_features.py`, `core/listening.py`, `core/sound_knowledge.py`, `core/soundscape.py`, `core/transport_manager.py`.
