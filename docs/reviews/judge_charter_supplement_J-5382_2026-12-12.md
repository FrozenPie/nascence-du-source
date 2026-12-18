# Judge charters: the rows that were missing, in the FQ-04 order (J-5382, 2026-12-12)

Read-only. No model called, no switch, flag, prompt or code changed. Du is down.

## Where the whole audit is

| Piece | File | Covers |
|---|---|---|
| Charters: purpose, receives, could, should, goes to, keep/rewire/retire | `factory_flow/charters/charters_A.jsonl`, `charters_B.jsonl` (12-02) | 54 judges, P-0097 (dead) left blank |
| Self judge definition and school judge spec | `factory_flow/charters/self_and_school_judge.md` | design notes, nothing built |
| Calls per week, void rates, retire ranking | `judge_charter_audit_2026-12-09.md` (J-5869) | 42 rows |
| This file | here | P-0088, P-0035, P-0018, P-0042 had no charter; P-0102, P-0103 restated as they stand today; four smaller judges added |

## The rule the verdicts are read against (it moved after F-6298)

- Barred from Du: world-simulation truth he has not perceived (D-1475, 12-11).
- A model's built-in knowledge in his own voices is part of him, to be labelled with which model (founder 12-11). So the grounder is no longer wrong merely for knowing about seaweed.
- Outside or model text reaches him only with source and confidence (D-1191). A teacher may grade him if labelled and fallible (D-1194). Gauges never reach him (D-0434).

## The six, in the ordered sequence

### 1. Grounder, P-0088

| Field | Answer |
|---|---|
| Purpose | Say what a self-thought's literal referent rests on in the world |
| Receives now | Nothing: `core/deliberation.py:54` `ENABLED = False` (D-1217, 12-10) |
| Goes to | Nowhere. When on, under `obs_deliberation`, the observer only |
| Should receive | If ever revived: the thought whole and what he has himself perceived about the referent |
| Could receive | His own percept and reading records of the referent; the model's name and date as a label on its answer |
| Verdict | **Retire** (already stopped). It is a second voice, not a judge: it produced text, not a verdict |

### 2. Deliberation pass 3, P-0035

| Field | Answer |
|---|---|
| Purpose | Rewrite the thought holding both it and the grounding |
| Receives now | Nothing (same switch; `skip_pass3` is also on) |
| Goes to | Nowhere. It once returned the rewrite as the thought he kept (F-6298) |
| Should receive | Not applicable |
| Could receive | Not applicable |
| Verdict | **Retire** (already stopped). Not a judge: it is a maker |

### 3. Guidance classify, P-0018

| Field | Answer |
|---|---|
| Purpose | Is a new lesson the same as, against, or unrelated to a belief he holds |
| Receives now | The belief's principle and the new lesson, whole (`core/guidance_learning.py:829-830`); seat :11441, never the hot lane (`:809-821`) |
| Goes to | **Into his chain, as a silent gate:** assimilate / accommodate / new belief (`:1014-1019`) |
| Should receive | Both texts whole, plus who taught each and when |
| Could receive | The stored founder quotes behind the belief (`guidance_belief_quotes.json`); each side's scope |
| Verdict | **Keep.** No world truth in. A failed call returns "unrelated", the safe side. Provenance is the one thing missing |

The paired behaviour judge P-0106 / P-0172 is observer-only and already chartered (charters_B).

### 4. Follow-line judges, P-0102

| Field | Answer |
|---|---|
| Purpose | Do the grounds support the why; does the objection cut; do the consequences follow |
| Receives now | His question, grounds with their origin label, the generated why and objection, consequences, all whole (`core/follow_line.py:1336-1380`). Judged in sleep since D-1449 |
| Goes to | **Reaches him by choosing sentences:** what is shown, and the line "What you found did not settle it." (`:123`, `:1668-1670`) |
| Should receive | Claim and whole grounds; for consequences, whether each is grounded |
| Could receive | Each ground's age (the evidence judge already shows it; `_glines` at `:1336-1337` shows origin only) |
| Verdict | **Rewire, already built and owned.** Switch `own_why` (J-5863, default off) stops the model why and the "supported" judge, so "did not settle it" is no longer said, and consequences arrive marked as only supposed. J-6046 holds the flip (founder reads the wording first) |

### 5. Tension resolution, P-0103

| Field | Answer |
|---|---|
| Purpose | Did a thought settle an open tension |
| Receives now | The tension's label and the thought, whole (`core/tension_ledger.py:759`, strict form, `core/schema.py:1395`) |
| Goes to | **Into his chain, as a silent gate:** only a yes retires the tension (`:983-1010`) |
| Should receive | The thought and the tension's member events |
| Could receive | Earlier failed attempts on the same tension |
| Verdict | **Keep.** No world truth in; fails closed. The member-events variant is tested by J-5572 (needs hubs); J-4982 holds the relabel |

### 6. Self-interrogation, P-0042 with grade P-0105

| Field | Answer |
|---|---|
| Purpose | Du turns and looks at his own thought; the panel grades it genuine or hollow |
| Receives now | Nothing is asked: `judge_off_self_interrogation` is on (D-1432). Inputs are saved whole to `data/judge_pending/` |
| Goes to | Nowhere while off; `DOUBT_SEED = False` (`core/doubt_seed.py:36`) even when on |
| Should receive | The thought, what led to it, his held stands and deed record; no panel verdict, no gauge |
| Could receive | His earlier doubts on the same line |
| Verdict | **Keep off as ruled.** D-1413: grade by whether the next thought changes, no model. The self judge the 12-01 principle asked for therefore has no armed generator today; live self-checks are the Critic and his own `settled` / `set_down` words |

## Judges with no charter in the 12-02 files

| Judge | Purpose | Receives now | Goes to | Should / could receive | Verdict |
|---|---|---|---|---|---|
| Watershed add or replace, P-0094 | Does a candidate self-description add to him or replace something | Committed claims (first 40 only, `core/left_lane.py:1430,1459`), the candidate, cluster samples | Gate on his self (into chain, silent) | All committed claims; could carry the date of each | Keep. The 40 cap drops claims once the list passes 40 (last count I have: 23, J-3805) |
| Stand second look, P-0116 | Is a new stand a stand or an insight, and what kind | Statement and scope (`core/commitment_ledger.py:1003`; the log row slices them at 300 and 120 and the same strings are sent) | Into chain: the kind stops word-overlap retirement (`:723`) | Statement, scope and the thought it came from, whole | **Rewire: cut input.** `statement[:300]` and `scope[:120]` break the no-cut rule |
| Done-when second call, P-0132 | What would another record see if the stand were met | Thought and statement | Shadow log (`DONE_WHEN_SECOND_CALL_LIVE = False`) | As now | Keep as shadow; it is his own voice, not a judge |
| School graders, P-0078 / P-0079 | Grade a writing or observation lesson | The school piece whole (per J-5869; not re-traced) | **Reaches him** as a teacher (`teacher_grade` on) | The piece and lesson material; could hold an answer key (I-0222) | Keep: an interlocutor, labelled and fallible, not a decoupled judge (D-1194) |

## What changes what reaches Du

Nothing here was applied. Follow-line wording waits on J-6046. The P-0116 cut is a defect in a gate on his stands and is raised as its own job. No other new escalation.
