# Stream trace: conversation group (2026-12-01)

Eight streams, traced backward from the outcome. Detail and every `file:line` are in `conversation.jsonl`. Worst losses first. "Verified" means the code was read; unread parts are listed per stream under `unverified`.

## 1. Replies to Travis are never scanned for commitments (verified)
`commitment_ledger.scan_shadow` has one caller, the idle thought (`nodes/inner_monologue_node.py:6619`). After a reply the orchestrator runs the action bridge and a log-only promised-deed pass (`core/orchestrator.py:1886-1890`, `core/conversational_action.py:390-392`), nothing else. In the other direction, no stop on the ladder reads the ledger: Reflection, Critic, Executive and Voice have no open-commitments input. A stand taken in front of Travis is not held, and a reply cannot be checked against a stand.

## 2. Keyword-fired world state is handed over as his own perception (verified)
A keyword in Travis's message fires `sensorium.look()` (`orchestrator.py:653-676`) and the prompts say "you just looked" (`executive_node.py:149`, `reflection_node.py:335`). A second keyword gate reads the cat's stored name and place and whether a book was opened (`orchestrator.py:694-739`) and files it under "WHAT YOU PERCEIVE RIGHT NOW, your own senses, live this cycle" (`executive_node.py:153-159`), where a rule says PERCEIVE beats RECALL (`:377-381`). Du did neither act. The text is second-person orders. Reflection never gets `self_facts`, so the Critic judges a draft written without what the Executive answers from.

## 3. The cycle fragment mixes authors and drops the turn's evidence (verified)
`_persist_cycle` (`orchestrator.py:3317-3364`) joins Travis's words, the reply, two tensions, scene, two dissonances, the model's Perception summary, an Emotion label and the private draft into one string with one embedding. No part says who wrote it; classifier text becomes "his memory". `tensions[:2]` and `dissonance[:2]` (`:3333`, `:3341`) cut text a model later reads. Not stored: cycle_id, which fragments were served, what he looked at or was handed, the critic's verdict, deeds fired, the link to the canon fragment.

## 4. Travis's stored words are cut at 1400 characters (verified)
`store_founder_utterance` slices the message (`core/memory/store.py:4452`). 29 of 165 logged turns are longer. The cut text is what the founder route prints back as "what Travis has told you before". The canon row has no link to Du's answer, and its mood tags are read after the reply, not at hearing.

## 5. A learned belief loses Travis's words and its confidence (verified, integrate arms partly unread)
Capture sees only Travis's message (`guidance_learning.py:146`), not the sentence of Du's he was answering. The anchored quote is checked, logged, then dropped when the belief is made (`:517-535`). Read-back gives Reflection one random model paraphrase plus "why", labelled "made your own" (`:252-260`, `reflection_node.py:324-329`): no quote, no confidence, no count, though the belief store holds all three. It also fires on internal cycles (2244 injections against 165 human turns). Comments at `orchestrator.py:985-987` still call this live path SHADOW.

## 6. Executive and Voice: tiers exist, per-claim source does not (verified)
The lead "no source at all" is half right. The Executive prompt has PERCEIVE and RECALL headers and a fallibility note on library text. But classifier lines sit outside both tiers, Recall's reconstruction carries no fragment ids or origins, and the Executive's output is plain prose, so Voice renders claims with no origin. `library_note` (model text) is called "your own deep memory, genuinely yours" (`executive_node.py:206-212`), which conflicts with D-1191. Voice v2 gets the scene on every reply while the Executive gets it only on a location question (`voice_node.py:300-305`, `executive_node.py:136`).

## 7. Told message (verified)
Delivered once. Stored with its own prefix, unprotected, unlinked to his response (`inner_monologue_node.py:3076-3082`), so the founder route can never return it and it can go cold. The prompt says Travis is speaking "right now" for a message written in advance.

## What already works
Travis's message, the draft, letters, founder memories and the last replies reach their prompts whole. The Executive draft "900 cap" is a stale comment, not a cut. The capture's verbatim-quote anchor is a sound guard.

## For the lead to record (not written to any ledger)
- Finding: reply path has no commitment scan and no commitment input (verified).
- Finding: canon cap cuts 29 of 165 founder turns (verified, script count).
- Finding: `self_facts` is filed as live perception and outranks memory (verified).
- Founder questions: look on keyword or his own act; cat/book state as record lookup; classifier tails in memory; remove the 1400 cap and backfill; quote and confidence on guidance read-back; library text "genuinely yours" versus D-1191; told message into the canon; scene in Voice v2.
- Small fixes needing no ruling: remove the two `[:2]` slices; pass Du's previous reply to capture; keep the quote on the belief; add cycle_id and `derived_from` to the cycle fragment; correct the SHADOW comments; remove dead `clip_sentence` imports (`voice_node.py:313,335`, `reflection_node.py:3`).

## Not checked
Ladder stages `orchestrator.py:799-940`, the Recall and Critic prompts, `reflection_node.py:90-175` and `:350-end`, `guidance_learning.py:871-1000`, the guidance behaviour judge, and why `founder_recall_log` has 4157 rows against 165 logged turns.
