---
name: project-nascence-sound-likeness
description: "Sound likeness (staged 12-18, nothing built): an unnamed sound puts Du in mind of a learned one; paused because no tested model ear can judge"
metadata:
  node_type: memory
  type: project
---

Plan `docs/staged/sound_likeness.md`, asked for by Travis 2026-12-18. When Du hears a sound he cannot name he would also get, hedged and in his own voice, what it resembles among sounds he has learned.

- `core/soundscape.py` already computes likeness (`neighbours()`, `distance()`); nothing shows it to him.
- Phase 0 failed: Gemma 4 E4B did not hear, the 12B agreed with only 11 of 25 old verdicts (bar 20), CLAP can tell what a sound is (6/15 first, 11/15 top five of 94) but not whether it is a good example. Its sound-to-sound likeness is unchecked.
- Only the penguin's bray is still unnamed, so new unknown sounds are needed before it would fire.
- Open for Travis: the bars, and which new sounds to add.

Related: [[project-nascence-real-hearing]].
