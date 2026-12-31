# think_equivalence proof run, J-4424 (2026-11-26)

Command: python scripts/think_equivalence.py edit --prove --negative-control --report docs/reviews/think_equivalence_coverage.md (HEAD 55f1215a vs identical working tree; 14 scenarios x 2 modes; Du live, no model call).

```
== HEAD vs working tree, mode raise: IDENTICAL
== HEAD vs working tree, mode canned: IDENTICAL
== coverage of the NEW code: {'blocks': 132, 'open': 100, 'closed': 32, 'never': 0, 'every_line_hit': 54, 'some_lines_unhit': 78, 'lines_hit': 871, 'lines_total': 1793}
   never ran: none
   coverage table written to docs/reviews/think_equivalence_coverage.md
== PROVE old vs old, mode raise: IDENTICAL
== PROVE old vs old, mode canned: IDENTICAL
== NEGATIVE CONTROL swap (adjacent blocks at lines 4083-4106 and 4115-4127 (each appends a seed part)), mode raise: DIFFERENT as required (11)
  reread_hint: USER DIFFERENT
      --- old
      +++ new
      @@ -5,2 +5,2 @@
      -A fantail flirts past with a thin, insistent chatter, looping almost at your shoulder, then gone.
      -The air out here has warmed.
      +It has got warmer out here.
      +From somewhere in the hedge a riroriro spins out its long wistful trill and lets it fall away unfinished.
== NEGATIVE CONTROL drop (self._thoughts_since_sleep += 1 at line 5864), mode canned: DIFFERENT as required (14)
  quiet: SELF DIFFERENT
      _thoughts_since_sleep: old=6b86b273ff34 1  new=5feceb66ffc8 0
  study_directive: SELF DIFFERENT
      _thoughts_since_sleep: old=6b86b273ff34 1  new=5feceb66ffc8 0
  study_music: SELF DIFFERENT
      _thoughts_since_sleep: old=6b86b273ff34 1  new=5feceb66ffc8 0
  study_nature: SELF DIFFERENT
      _thoughts_since_sleep: old=6b86b273ff34 1  new=5feceb66ffc8 0
RESULT: PASS (byte-identical)
```
