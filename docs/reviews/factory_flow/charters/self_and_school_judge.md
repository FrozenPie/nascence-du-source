# Du's self judge and the school judge - 2026-12-01, J-5382 (part B)

Design note, nothing built, no model run. Lines with file:line were read; "map" = from the flow map, not re-read.

## 1. The self judge

**Definition.** Du judging Du: his own model, his own text and record on both sides, first person, no world state and
no other model's knowledge in the input. Its output may enter his chain, because it is his own second look. A check
that needs another model family is not the self judge; it is an observer-side check on it.

**Parts that already exist**

| Part | What it does | State |
|---|---|---|
| Inner thought | the thought itself, with `settled: yes` and `set_down` as his own rulings on his questions and goals | live (`core/follow_line.py:1778-1784`, `core/goal_offer.py:508-510`) |
| Critic P-0008 | draft against his own axiom, retry | live (map) |
| `core/self_interrogation.py` | "why did this occur to me, does it hold", on the hot lane, his model (`:171-176`) | shadow; fires at 0.60, 15 min cooldown |
| `core/doubt_seed.py` | the Executive may pull the latest genuine doubt (`self_interrogation.latest_open`, `:210-232`) | pull only |
| `core/self_implication.py` P-0015/P-0036 | his held claims against what was said | sitting gate wired (map) |
| `core/sitting.py` dwell release P-0046 | has he sat with it | live (map) |
| T4 stages 1 and 2, P-0055/56 | "have I moved", on his own crossings | live-provisional (map) |
| Commitment scan P-0038 | which stands he takes or drops | live (map) |
| `core/self_mirror.py` | weekly behavioural record read back | RETIRED (`:25`, `:32`, D-0630, D-0434): a standing paragraph about himself is being told. Not a part. |

**What it should receive.** The thought and what led to it (whole); his held claims, stands and goals; his own deed
record; his earlier doubts on the same line. Never: world state he did not perceive, a panel verdict, a gauge.

**What it outputs, and where.** One first-person reflection with one of four outcomes he chooses: holds, revise,
open question, set down. It goes to (a) the doubt slot the Executive pulls from, (b) the frontier as a question,
(c) the stand or goal store through the existing set-down and commitment paths.

**Build from existing parts.** One helper module (not a block in `_think`): `self_interrogation.interrogate` is the
generator, `doubt_seed` the only reader, "open question" goes to the frontier and "set down" to
`goal_offer.set_down_later`. The panel grade (`self_interrogation.py:184-189`) stays as an observer row only: today
`latest_open` requires `genuine is True` (`:224`), so a non-self panel decides which of his doubts he may pull. That
gate is the one change, and a founder call (D-0435). Re-tighten `FIRE_PROB` first (the module's note, `:52-66`).

## 2. The school judge (I-0222)

**What it is.** A simulated person, a different model family from Du, who visits the school now and then. It may hold
real facts he lacks (an answer key, the book's text).

**What it receives.** The lesson material whole, the answer key, Du's whole school work for that lesson, and its own
earlier notes on him. Not his idle thoughts, not docket rulings, not gauges.

**Outputs.** (1) A grade with reasons and quotes, to the observer log only; no code path reads it into a prompt, a
seed, a store Du recalls, or lesson selection he can feel as a readout (D-0434). (2) Speech, only when Du addresses
the person or hands over work by his own act (world answers, never leads).

**How its words reach him.** As something a named person said: stored with speaker, date, "heard from X, X may be
wrong", and a confidence below certain (D-1191). Never a mark, never "correct". Du may doubt it and check it by his
own acts. A canary string planted in the answer key must appear in no prompt of Du's except inside a labelled utterance.

## 3. One person or two roles: Visitor and school judge

The Visitor is ruled (D-0855 to D-0858): a new peer, monthly letters, told plainly at the first letter, a mandatory
challenge, reads only Du's own text, speaks no verdict, presents no fact as settled, one-way wall from the judges.

**Option A: one person, both roles.** Needs: the persona rewritten (it may now hold facts and an answer key); rule 2
("every question answerable from the quoted text alone") dropped or split by setting; the first-letter disclosure
changed to say this person also examines his school work; the canary wall extended to the key and the grades; a
re-ruling of D-0857. Risk: a correspondent who has seen the grades asks leading questions, and Du is writing to his
examiner (I-0153).

**Option B: two people, one shared channel.** The Visitor stays exactly as ruled. The school judge is a second
simulated person met only at the school. Needs: a second persona and name; a different model family for each; the
same interlocutor channel, labelling and canary test built once and used by both; two stores that do not import each
other.

**Recommendation: B.** The Visitor works because it holds nothing over him and knows nothing he does not; the school
judge is useful because it does. Merging them weakens both and reopens four rulings. One shared channel settles the
two together without making them one person.

## Unverified

Rows marked "map". `practical_school` and `core/doubt_seed.py` were not opened.
