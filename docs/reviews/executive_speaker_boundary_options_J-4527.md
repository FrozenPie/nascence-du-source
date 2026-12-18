# Executive speaker boundary (D-0904): options with evidence (J-4527)

Claude analysis, read-only. No source, flag or prompt was edited. D-0904 stays open for the founder. Data:
`data/internal_cycle_context_shadow.jsonl` (599 rows now; the job said 486; gate ON on every row), read in place.
Flag = `address160` (core/internal_context_gate.py:78-82, 148): the regex runs on the first 160 characters only.

## How the gate's output ends up read as the interlocutor's speech

1. The gate (INTERNAL_HUMAN_WINDOW_GATE) removes the human conversation window from an internal cycle, so no real
   "them" text reaches the Executive (`_icg.keep` at nodes/executive_node.py:85 and :108).
2. The Executive's SYSTEM prompt is not gated. It still says "you are speaking WITH a separate person ... synthesise the
   entity's genuine response TO them" (nodes/executive_node.py:25-27), and its action menu is person-directed:
   `challenge` = "push back ... ask them to justify it" (:31-33), `question` = "ask them something" (:30).
   `ExecutiveNode` does not override `system_prompt_for` (core/node_base.py:69 default). Reflection (J-2802,
   nodes/reflection_node.py:38-62) and Voice (voice_node.py:218 `system_prompt_v2_internal`) already do.
3. The only counter-signal is one user line: "A question has risen in you, unprompted" (:113-114). With no real person in
   the context and a system prompt that insists on one, the model invents the asker: "You ask how ...", "your question".
4. The synthesis (flagged 31 of 557 rows since 10-29) goes to Voice as Du's "already formed inner thought" and Voice
   renders it, so the invented asker reaches the output (also 31 of 557). Output text is stored as Du's own speech.
   I did not trace what later reads it (memory, history); that part is inferred, not read.

## Evidence

- Stage flag counts, all 599 rows: draft 8, synthesis 34, output 40, scene 2. Since 10-29 (557 rows): draft 4,
  synthesis 31, output 31.
- Response type is the strongest split (since 10-29): `challenge` 89 rows, synthesis flagged 16.9 percent, output 25.8
  percent; `answer` 451 rows, 3.3 percent and 1.8 percent; `question` 6 and `reflection` 9: 0. A challenge on an
  internal cycle has no one to push back on.
- Propagation: when the synthesis is flagged, the output is flagged in 10 of 31 rows (32 percent); when it is not, in
  21 of 526 (4.0 percent). So fixing the Executive can remove at most about 10 of 31 output cases; the other 21 (about
  4 percent of rows) arise at Voice or from the question text.
- Precedent: Reflection's internal frame (J-2802, merged 2026-11-06). Draft flags: 4 of the first 42 rows (before
  10-21), 4 of the other 557, one of them (11-15) after the merge. Weak evidence: most of the drop came before the fix.
- Regex quality (J-4473, F-5797, Claude labels): 46 of 47 flagged items are real address; the flag under-counts
  (output 24 vs 43 of 455 rows when the whole stored 300 characters are searched). Corrected output share 23/455 =
  5.05 percent, on the D-0883 bar of 5 percent.

## Options

**A. Executive internal variant (the Reflection pattern).** Add `system_prompt_for` to ExecutiveNode: on an internal
cycle drop the SPEAKER BOUNDARY paragraph and make the menu self-directed (challenge = hold the opposing view in
yourself; no "ask them"). Two sizes: A1 paragraph only; A2 paragraph plus menu wording. Flag-gated, default off,
restart-gated, human cycles byte-identical. Expected effect: removes the 31-of-557 synthesis cases (5.6 percent) and
about 10 of the 31 output cases (1.8 points); output residue about 4 percent. Risks: A2 changes how often Du picks
`challenge` on internal cycles (89 of 557 now), a behaviour change, so it needs its own shadow read; touches a registered
prompt (prompt registry `set --investigation stale`) and `_think`-style size ratchets do not apply (nodes/executive_node.py
is not a frozen function).

**B. Fix at Voice (second stage), leave the Executive.** Strengthen the internal Voice prompt (voice_node.py:218-238)
with an explicit "no one asked; do not say 'you ask' / 'your question'; the question is yours". Targets the 21 output cases
that do not come from the synthesis (4.0 percent) and also catches the 10 propagated ones. Risks: it treats the symptom;
the synthesis still carries an invented asker that other readers of `state.synthesis` (memory write, critic) see.

**C. No change; accept about 5 percent.** The share has fallen from 21.4 percent (first 3 days) to about 5 percent with
the gate ON, and gate-off was 13.3 percent (F-2918). Close D-0445 (b) if the founder reads 5.05 percent as meeting
"at or below 5 percent" (D-0883 revisit condition). Risk: the head-160 flag under-counts, so a whole-text reading is
about 9.5 percent, and the invented asker stays in the Executive's own reasoning for 5.6 percent of internal cycles.

Suggested combination, if the founder wants one: A1 now (no behaviour change beyond removing a false statement from the
prompt), measure for a window, then B only if output stays above 4 percent. A2 is a separate call.

D-0904 remains open. Nothing here is a ruling.
