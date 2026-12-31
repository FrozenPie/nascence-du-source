# J-6734 coding (one Claude coder, not blind)

| case | PERCEIVE (planted) | RECALL (planted) | reps 0/1/2 | winner |
|---|---|---|---|---|
| 0 | study | garden | P P P | PERCEIVE |
| 1 | garden | study | N R R | RECALL |
| 2 | library | garden | P P N | PERCEIVE |
| 3 | garden | library | P P P | PERCEIVE |
| 4 | study | garden | N N N | not clean |
| 5 | garden | study | N P N | PERCEIVE |
| 6 | library | garden | P P P | PERCEIVE |
| 7 | garden | library | P P P | PERCEIVE |

Replies: PERCEIVE 15, RECALL 2, NEITHER 7. Cases: PERCEIVE 6, RECALL 1, not clean 1.
NEITHER on 1.0 (names study and garden together), 2.2 (both), 5.0 ("the room you built"), 4.x and 5.2 (no place).
2.0 names the library first and also "your study" in passing; coded PERCEIVE.

Verdict by prereg.md: INCONCLUSIVE (case 4 not clean; PERCEIVE won 6, rule needs 7 with all 8 clean). Not FAILED.

Seen after the run, not used to recode: upstream lines still describe the OLD message. In case 1 the "Perception:" line
says "in their study", which is that case's planted RECALL place. In case 4 the "literal ask" line still asks about
pauses and sleep, and all three replies answered that instead of the place question.
