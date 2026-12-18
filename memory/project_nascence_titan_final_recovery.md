---
name: project-nascence-titan-final-recovery
description: titan_final.abf and pillar_demo.mosaic.abf are real, physically recoverable archives at D:\AI stuff\Merged that FreshStart's own live decode_titan() might be able to open -- a decode attempt was deliberately deferred, not attempted.
metadata:
  type: project
  originSessionId: be7b0232-e3ca-49ce-b843-f9179dd994ac
  sessionStarted: 2026-08-24
  modified: 2026-08-23T13:15:46.089Z
---

Recovery-candidate fact-file split out of [[project-nascence-abf-pillars-archaeology]] round 2 and
[[project-nascence-x4-ai-commandcentre-lineage]], so the two concrete decode candidates are their own
addressable node.

**`titan_final.abf`** — 612,295 bytes, physically present at `D:\AI stuff\Merged\abf_test_lab\
titan_final.abf` (three identical timestamped copies also listed in `full_manifest.csv` under the
Genesis/V1/V2 mirrors). A previous, abandoned recovery attempt (`scripts/legacy/recover_titan_v9.py`)
never actually opened this file — its own paths pointed at the now-nonexistent `c:\TheFates`, and its
header-format comments were speculation, never checked against real bytes. This session read the
real header directly: `A0 8C 13 02 00 00 00 00` — does not match that script's guess, but is
structurally consistent with FreshStart's own live, non-stub `core/lib/abf/abf_titan_engine.py`
`decode_titan()` (DEEP-mode layout: 8-byte state, 4-byte bitstream length, ...). **Not run this
session** — founder chose to keep surveying rather than attempt a live decode. Missing piece: no
matching `abf_global_lattice.json` was found bundled with the archive (the nearest one the manifest
lists is from a different titan_lab copy, timestamped hours later, and doesn't survive on disk
today).

Evidence the original decoder logic worked at least once: a different, smaller synthetic test file
in the same surviving folder, `titan_90_destiny.abf` (1,926 bytes), decoded to a real, correctly-sized
786,432-byte `titan_90_destiny` output matching its own encode test's stated ~1MB target. But no
successful restore of `titan_final.abf` itself survives anywhere found — including three 0-byte
placeholder outputs (`BATTLE.OVL`, `CITY.OVL`, `DISK1.DAT`) from other decode attempts in the same
folder, suggesting even the original team may never have cleanly unfolded it.

**`pillar_demo.mosaic.abf`** — a much smaller, lower-risk alternative: 2,033 bytes, still physically
present at `D:\AI stuff\Merged\...\Buildings\Graveyard\pillar_demo.mosaic.abf`, alongside a
surviving `pillar_demo.fingerprint.png` a successful decode could be visually cross-checked against.
Its own `.meta.json` and a `.vortex.json` companion are both listed in the manifest but did NOT
survive into `D:\AI stuff\Merged` — a pattern seen across this whole round: binary archives and
images tend to survive, JSON/text metadata companions tend not to (`alphabet.json`,
`abf_indexed_alphabet.json`, `game_text_dictionary.txt` are all manifest-listed, none found on disk).

Full narrative: `C:\FreshStart\docs\archaeology\abf_pillars.md` §5-6. Open questions tracking whether
either of these gets attempted: see idea-log I-0007 through I-0014 (linked from
[[project-nascence-abf-pillars-archaeology]]).
