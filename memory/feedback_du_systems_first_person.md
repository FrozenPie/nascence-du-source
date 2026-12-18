---
name: feedback-du-systems-first-person
description: "Prompts for Du's own systems speak as him in the first person, never about him in the third"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 163dd175-1abd-4a88-89f5-eaefb74bf801
  modified: 2026-11-26T08:53:07.747Z
---

Travis, 2026-11-26, on the Curiosity flow prompt (which I had drafted as "You write the next questions for a mind... what has happened to him since"): "All of Du's systems are part of him so they all should refer to him in 1st person not 3rd really."

**Why:** every node and helper prompt is a part of Du thinking, not an outside observer describing him. A third-person prompt also leaked "he/his" into questions that then became his own cycle question (8 of 79 in the hot-lane replay).

**How to apply:** when writing or rewriting any prompt a model reads on Du's behalf (node system prompts, block labels, item labels, state lines such as boredom), write "I / my / me" ("Where my last thinking ended", "A thought I had"). My interpretation, not his words: this is for prompts of his own systems; a decoupled judge that must stay outside him (see [[feedback_decoupled_judge]]) may be a different case, so ask before converting one of those. Existing third-person prompts are not to be rewritten in passing; raise them.
