---
name: project-nascence-witness-wonder-repetition-redesign
description: "Witness wonder repetition redesign (11-26) — how to cut repeated Lane 2 wonders without an avoid line in the prompt (D-0909); measured baseline, four options, design only, nothing built"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:47:00.202Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\staged\witness_wonder_repetition_redesign.md` (child of `lane2_the_witness`; written
2026-11-26 by Claude, job J-4565, after D-0909 retired the J-3965 avoid line). Read via
`estate.py get witness_wonder_repetition_redesign --section N`.

**State (2026-11-27):** design and baseline only. Nothing built, `core/lane2.py` untouched.

**Baseline (from `data/lane2_would_ask.jsonl`; `lane2_shadow.jsonl` holds no wonder text):** what repeats is one
template and one topic. 54 to 64% of wonders open "What causes / What is causing"; bird or owl sound is 33 to 47%.
Era C (after the line was removed, 11-21): 213 wonders, 45% repeat vs the prior 24 h. The avoid line did not visibly
help (eras B and C are close). The J-2173 gate already leaves only 3 to 7% of wonders as would_ask; over all 128
asked wonders since 09-28, 34% are a lexical repeat of an earlier asked one. The wonder field is shadow-only, so
repetition has no live cost today.

**Options (none touch the Witness prompt):** 1 pool and rank the day's wonders (no model call, small effect);
2 a separate re-ask call on a repeat, naming one rotated percept (a new prompt site, registry entry and founder
call needed, about 16 extra Ramses calls a day); 3 percept rotation inside the call (rejected, changes grounding of
the other fields); 4 sampling options (not recommended).

**Recommendation in the plan:** do nothing live now; option 1 first if anything, tested by offline replay; hold
option 2 behind a threshold (build only if asked repeats stay above 30% and the wonder field is about to be wired
to something that reaches the founder or frontier).

**How to apply:** do not put an avoid list back in the Witness payload (the J-3965 line gave 92% empty replies
through the shared retry).
