# DuX1 native writer 2: the factory flow investigation as records

2026-12-01. Lab only: `scripts/dux1/native_streams.py`, `door_streams.py`, `tests/test_dux1_streams.py`; data in
`docs/lab/dux1_streams_data/`. No model call, nothing under `data/` touched. Counts are from a real run.

## What was written

Three volumes, one writer each; the review written before the map (rule 5).

- `factory_map` (3,694): FACTORY 460, DESTINATION 73, STREAM 61, HOP 340, LOSS 364, NEED 220, MISSING 150,
  PERCEPT_LINE 32, FILE 80; links INTO 61, HOP_OF 340, RUNS_AT 353, LOST_AT 364, NEED_OF 220, MISSING_AT 150,
  IN_FILE 426.
- `factory_review` (1,714): BREACH 144, CHARTER 54 (kind `assess`), CHANGE 232, PRINCIPLE 10; links BREACH_ON 144,
  BREACH_AT 183 (inferred), CITES 171, CHARTER_OF 54, CHANGES 164, PROPOSED_FOR 178, TOUCHES 380.
- `schema` (80): types, owners, 14 relation types (only those with rows), 5 questions.

Validator 0 errors. Round trip 61 of 61 equal. Unresolved links: 1,103 before the map wrote, 60 after (48 files
no hop traced).

## Door answers (`StreamDoor`, no join in the caller)

**(c) factories_by_impact**: streams, losses, inferred breaches, changes

1. `wandering.perceive` 9, 27, 1, 7
2. `wandering.render -> idle seed` 9, 0, 1, 0
3. idle thought prompt (no prompt id given) 9, 0, 0, 0
4. `store_fragment(inner_thought) + activity_memory.record` 5, 20, 0, 0
5. P-0009 Executive 4, 3, 8, 4
6. P-0007 Reflection 4, 2, 3, 1
7. `literal_will.classify + dispatch.dispatch` 3, 12, 0, 0
8. P-0001 Perception 3, 2, 2, 0
9. P-0010 Voice v2 3, 0, 1, 1
10. P-0062 Closure 2, 4, 3, 2

**(e) breaches_by_principle** (breaches, charters): D-1191 labelling 25, 4; nothing is a fact 25, 1; never cut
22, 0; judge never feeds 19, 0; first person 18, 0; world never leads 14, 1; D-0434 12, 5; own acts 12, 0;
other 10, 1; frozen functions 2, 0. 15 breaches cite two principles and count under both.

**(a) losses_on_path(Commitment ledger)**, first 10, hop order: hop 1 never passed (replies and letters never
scanned, `inner_monologue_node.py:6619`), filter, filter; hop 2 label stripped twice (`commitment_ledger.py:253`,
`:255-260`), never passed; hop 4 slice (deeds 5 of 40, `:763`), filter, never passed; hop 5 filter.

**(b) unmet_needs(same)**, all 4: stands taken in replies (exists: reply text in the cycle); his verbatim words
(string passed to `scan_shadow`); judged deed links (`core/stand_deed_link.py`); `done_when` (`core/done_when.py`).

**(d) changes_for(nodes/inner_monologue_node.py)**: 59 changes; first 10 are C-013, C-040, C-045 to C-052, with
streams and destinations; 8 resolve to no factory.

## Where DuX1 fought

1. **No order on a link.** Hop order sits in the body; the edge table has no ordinal, so the door opens every hop
   to sort. Lists needed an added `n`.
2. **Nothing in a body is indexed.** Losses by `how`, changes needing the founder, an assessment's confidence
   cannot be counted without reading every record. Principles group in SQL only because I made them records.
   `find_word` indexes seven fixed keys (`projection.py:22`); here only `name` matches.
3. **Identity fell on the writer.** 299 factory spellings; 85 carry a prompt id; 0 of 98 census scripts match a hop
   name; 76 of 232 changes resolve to no factory. No "may be the same" link exists, so I chose.
4. **`assess` is only a kind name.** Rater, method, confidence, target are unvalidated body keys; `by` cannot say
   "an agent read this".
5. **One owner per kind**: the review cannot write a FILE only it names; 60 links stay unresolved.
6. **A new question needs a subclass**: `_gate` raises on an unknown name (`door.py:210`).
7. Source limit, not DuX1's: breaches name no hop (BREACH_AT inferred by file:line overlap, 126 of 144).

## Task 3

Reader `du` no longer learns of a missing volume from `get`, `evidence_for`, `situation` (`door.py:196` `_hush`);
`lab` unchanged. `around`, `find_word` and the rest were not changed (inferred to still name a volume).

## Tests

Before 129 pass (118 + 11). After 147 pass (18 new).

## 2026-12-02, J-5385: the gaps above, closed in the format library

Lab only, no model call. Suite 147 -> 162 pass (118 lab + 44 pytest; `tests/test_dux1_gaps_j5385.py` is new).

1. **Identity.** A `MAY_BE_SAME/1` assessment (review volume) with an `ALIAS` link to the spelling and a
   `CANONICAL` link to the record it may be; `Door.canonical_of`, `Door.same_as`, and `factories_by_impact(same=True)`
   resolve through claims that are not rejected and say so. No FACTORY record is changed. Rule `same_symbol_v1`
   (one code symbol in the name, the same one) is the only rule a script can defend: 17 claims, factory records on a
   stream 295 -> 278 identities (460 -> 443 in all). The other spellings need a reader, which `by: agent` now allows.
2. **Order.** `ord` on a relation (validated, in the edge table); `Door.in_order` opens no record at depth `id`.
3. **Indexed keys.** `indexed` on a PAYLOAD_TYPE record -> projection table `body_ix`; `Door.count_by` (lab only).
4. **Assess.** V18: rater, method, target; the target must exist, or be listed unresolved when `target_vol` names
   another volume. BREACH and CHARTER now carry `target`.
5. **Author.** `by: agent` (candidates stay lab, V11). BREACH and CHARTER are `by: agent`.
6. **Reader du.** `_answer` drops every "volume ... is missing" part for `du`, in all questions. Not changed: `get`
   at depth `id` / `envelope` still answers from the projection when the volume file is gone (an existing test
   asserts it); whether that should read as not found is a founder call.
7. **Gate.** An unknown question gets the not-found answer.

Still open: 76 of 232 changes resolve to no factory (their factory text is "new helper", "post-voice": no rule fits).
