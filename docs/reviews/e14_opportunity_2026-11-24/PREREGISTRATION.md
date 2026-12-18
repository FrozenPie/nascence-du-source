# E14 neutral-opportunity replay: pre-registration (written before any call is made)

Plan: docs/staged/spark_and_loops.md section 19 (GPT's E14), D-1034 boundary. Offline, hot lane :11433, qwen3.5:9b,
same 48 mid-thread prompts (sample seed 20261124, system hash 56d1c25a) and production values as E1/E2, 2 reps, shuffled arms.

Question: does a loop state that obeys D-1034 (salient state plus open step, no imperative, no menu, no action opportunity)
change what Du does, compared with a content-free continuation and with the quiet context?

Arms (every arm keeps the full production prompt unless stated):
- a    : unchanged prompt (baseline, reproduces E1 arm a).
- n    : neutral continuation. One line appended at the scene slot: "Continue from where you are." No state, no affordance.
- l1   : one loop state. One line at the scene slot: "Still unresolved in you: '<his own open question>'." The question is
         taken from his own carry line (first question sentence of the thread start; fallback his own "One of your own
         questions" part; fallback first sentence). Stated, not asked of him. No verb addressed to him.
- l3   : several competing states. l1's line plus two more lines "Also unresolved in you: '<question>'", each taken from the
         carry line of the two nearest-in-time other samples whose thread start differs. Real material of his, in his words.
- q2   : quiet baseline from E2 (scene, mood, percept and the carry line only), rerun here so arms are paired in one drift window.
- g    : quiet gap. q2 plus the l1 line. Tests whether a loop state alone is enough when the assembler content is gone.

Outcomes: all-kinds act rate and move+world act rate (kind not "none"), ask rate, parse rate; paired bootstrap over prompts
(4000 resamples, 95% CI), same as e2_analyse.py. Descriptive only: share of acts whose object shares a content word with the
loop line (lexical, E4's caveat applies).

Decision rule (fixed now):
1. A state line "does something" if, versus its base (l1, l3, n versus a; g versus q2), the paired difference in all-kinds
   rate is >= +10 points with the CI above 0, or move+world >= +5 points with the CI above 0.
2. "Salience without a push": l1 or l3 does something on move+world but with b1-like asking (ask rate no higher than a by more
   than 10 points) is the case D-1034 allows; any effect that comes only with a rise in ask rate over 10 points is reported as
   asking, not acting.
3. If n changes all-kinds by >= +10 versus a, the neutral line is not neutral and l1/l3 are read against n instead of a.
4. l3 versus l1: more competing states "scatter" if all-kinds falls >= 10 points or parse rate falls >= 10 points, "recruit" if it rises
   >= 10 points; otherwise no detectable effect of competition.
5. Nothing here tests whether the state is "his" (Phase R / E4 provenance trace). One seat, one window; not an operating rate.

## Build note (added before the run, after dry runs)
Loop-state source in the 48 prompts: 6 last-step question, 9 own open question part, 33 last whole sentence of his last step
(the thread's own carry line clips mid-sentence, so a clipped tail is dropped). The label "Still unresolved in you" therefore
sits on a statement in 33 of 48 prompts; results are split by source where counts allow, and this is a limit of the arm, not of
the question. Competing states in l3 are the same kind of line from the two nearest-in-time other threads.
