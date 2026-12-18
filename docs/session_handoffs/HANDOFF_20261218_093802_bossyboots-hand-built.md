# BossyBoots errand hand: investigated, discussed, built; not running yet

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-18 09:38:02 UTC

## Continue with
Goal: get Travis typing errands to Du in the composer. First action: after the BossyBoots window releases its new build and Travis installs it, do ONE tablet sync, then `python scripts/bossyboots_du.py pair ADDRESS CODE`, restart Du from the Control Panel, try the phrases. Do not rebuild the hand and do not edit `C:\PantryManager` (the BossyBoots window owns it).

## Summary
Travis asked for Du to use BossyBoots: type to him, he adds chores, shopping and car kms, answers from its data, and knows he did it. Planned, discussed and built the errand hand plus per-device sync in BossyBoots; tested on scratch databases only.

## Decisions
Travis, in chat (not filed as D- rows):
- Input is typing in the composer, not speech, for now.
- The hand acts automatically; Du then knows and answers as he likes.
- Du has his own synced copy of the data, like the tablet, and Travis **reviews everything** to start with.
- Purpose: Du being part of it, more human dealings, a growing model of who Travis is. Noticing unusual events is wanted as reality at the edge of his thought without taking it over (ties to why Lane 2 was started).

## Builds
- `core/errand_hand.py`: shopping add/read, chore add, car kms, card owed; whole-message patterns, else ordinary talk. Flag `NASCENCE_ERRAND_HAND=1` in `Nascence_Control_Panel.ps1`.
- `scripts/run_nascence.py` `_human_turn`; one "already done" line in `nodes/executive_node.py` and `nodes/voice_node.py`; review button and reply display in `scripts/du_composer.py`; `scripts/bossyboots_du.py` (pair/open/status).
- BossyBoots (uncommitted there, handed to its own window): per-device baselines, carried change log, copy-down for a new device, bare item = usual purchase amount.
- Plan `docs/staged/bossyboots_hand.md` (T-0247).

## Findings
- BossyBoots kept one sync baseline, so a second device would have broken the tablet's sync.
- A name-only shopping add stored 1 g / 1 ml; fixed in `api/routes.py`.
- A title-only chore defaults to weekly, Kitchen, rotating: the hand always sends the schedule.
- The other BossyBoots window fixed a further bug (a new device saw the PC's existing items as added/removed) and reported 21 sync tests passing; not re-run here.
- BossyBoots' sync listener and Du's composer share port 8765; the composer's loopback bind wins while Du runs.

## Open
1. BossyBoots release: blocked on its window; then Travis installs it.
2. Pair Du and restart: blocked on 1. Never pair against the old build.
3. Never tried: the composer window, Du's reply with the deed line, pairing with the installed app.
4. Later phases: chores-due question, speech, noticing the out-of-ordinary (log-only first), mundane household matter for thought. Each needs its own go from Travis.

## Warnings
- A sentence-reader window was editing `core/dispatch.py`, `core/hands.py`, `core/flow_switch.py`, `core/sentence_reader_*.py` at wrap; this session did not touch or commit them.
- A follow-up question from the hand ("how often?") does not run a cycle, so Du does not see that exchange.
- A card balance Du answers enters his memory and log.

## Pointers
- `docs/staged/bossyboots_hand.md`
- `core/errand_hand.py`
- `scripts/bossyboots_du.py`
- `C:\PantryManager\core\device_sync.py`
