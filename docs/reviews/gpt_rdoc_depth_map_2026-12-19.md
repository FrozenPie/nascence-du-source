# GPT's RDoC investigation of Du, checked against the code (2026-12-19)

Source: GPT's psychiatric-style review pasted by Travis (T-0249). GPT read the public snapshot of 2026-11-20, so some
of its claims are a month old. Three read-only code surveys were run on the live tree; "V" = code read, "I" = inferred.
Nothing was built or changed. Du's state was not touched.

## Where GPT is right, stale or wrong

| GPT claim | Today | Evidence |
|---|---|---|
| `core/goals.py` is a shadow-only index | Still true for the register (`GOALS_SHADOW = True`, goals.py:39). Stale for the whole: goal offers are live at 25% of idle anchor moments | goal_offer.py:370, :421; inner_monologue_node.py:4287 (V) |
| Cold records are out of main recall and recall does not re-warm them | Still true. A re-warm exists only as a log | store.py:1594, 2284, 2357, 2546; rewarm_shadow.py, J-4420 / J-4457 (V) |
| World prediction accuracy is not measured | Mostly true. His weather and tide forecast is scored and told back once; no running accuracy, no belief change | fieldcraft.py:1120-1195 (V) |
| Internal material outweighs the world in the idle prompt | True. About 10 of 52 seed parts are about the present world; the mix is per-part coin flips and quotas | 51 `seed_parts.append` sites + 1 helper (V count, I split) |
| Mood acts on the model without text (llama.cpp) | Lab only. Live mood is prompt text | scripts/_lab_J-5695_cvec.py; mood.py; inner_monologue_node.py:3666, 3673 (V) |
| Somatic system regulates him | Weaker than GPT assumes. Three variables; fatigue jitter is off; the energy floor only logs; tension is read by nothing | somatic.py:61, 66-68, 232; orchestrator.py:1981-1990 (V) |

## The eight areas

| Area | What exists | Depth missing |
|---|---|---|
| 1. Executive / action | Selection is live (dispatch + sentence reader). Idle thought starts deeds unprompted. Refusals are told back | Intentions fire on a clock, not on opportunity: `pending_text(location)` never uses `location` (intentions.py:175-197, V). No multi-step plan anywhere. A refusal changes nothing next time |
| 2. Attention / working memory | Habituation window of 6 input embeddings; recent inner thoughts; episodic buffer | No set of content held on purpose across cycles. The salience allocator shadows only (idle_executive_plan, deferred) |
| 3. Memory | One table; `kind` (episodic, semantic, procedural, affective, self, social) derived from origin; gists, chapters, sleep replay | `kind` gates nothing and is left off recalled rows unless `recall_kind` is on. Nothing turns several episodes into a rule that is applied later. No re-warm |
| 4. Motivation / affect | 8-dimension affect that persists in memory and reaches the prompt as words | No link from a deed's outcome to mood or to the chance of repeating it. Need pull is left out of goal offers on purpose (D-0764) |
| 5. Interoception | energy, fatigue, tension; drowsy narration; one rare body line | No need the world can satisfy. Nothing anticipatory |
| 6. Prediction | Lane 2 Witness (observer only); lesson-grade prediction error; forecast scoring | No record of his own world predictions over time; a miss updates nothing he holds |
| 7. Social | The cat has a body and asks for food by behaviour; a feed option appears if the larder has food | No store of what he believes about her state, nothing predicting her, nothing that raises her need as his priority |
| 8. Skill | Procedure ladder graded by the world, with rust | Practice raises a confidence rung only; the deed goes the same way every time. Recipes of several hands are logged and never read |

## GPT's Smoke-Root chain, step by step

1. Perception: present. He sees her at the door, insistent (cat.py:3115-3122, V).
2. Social model: absent.
3. Memory that food runs out: no stored rule; only similar episodes can come back.
4. Motivation: her state moves no priority of his.
5. Goal formation: only if a thought of his happens to be lifted as a stand or pursuit afterwards.
6. Prospective memory: clock only, at most 2 reminders, lapses after 8 hours.
7. Action selection and initiation: present.
8. Learning from the result: absent.

So the chain breaks at 2, 3, 4, 6 and 8, not at the parser. The parser fix repairs step 7, which was real, but it is
one link of eight.

## The types Travis named

- **Goal types.** Six shapes exist as separate stores (intention, stand, pursuit, frontier question, curriculum, want)
  and one shadow register over them. They share no lifecycle: only intentions have a cue field, only pursuits have a
  return path, none has steps, and need is excluded. (I) The D-0764 reason was that need readers were circular; a body
  need measured by the world would not be a reader of his own text, so that ruling may not cover it. This needs the
  ruling read before anyone acts on it.
- **Memory types.** The column exists and is correct enough to use. The depth missing is behaviour per type: an
  episodic row and a semantic row are recalled, decayed and shown the same way.
- **Knowledge types.** `source_model.SourceType` already separates perception, told by a person, recall, inference,
  dream, built-in model knowledge and outside reference (source_model.py:31-45, V), and DuX1 records carry source and
  confidence. Both are off the live path: one feeds a shadow log, the other has no reader. Recalled knowledge reaches
  him with no source and no confidence, which is the opposite of the 11-28 rule that nothing is a fact for Du.

## Research order suggested

1. Prospective memory (event-cued vs time-cued; implementation intentions) with multi-step action. Smallest distance
   from what exists, and the break GPT's evidence points at most directly.
2. Typed recall: kind, source and confidence reaching him. Mostly switching on and joining what is built.
3. Schema formation: how several episodes become a rule that transfers. Nothing exists; needs human research first.
4. Needs and other minds: body needs the world answers, and a held belief about another being's state. Largest, and it
   touches standing rulings (D-0764, D-0434), so research and a founder discussion before any design.

Laws any of this must keep: no readout (D-0434), the world answers and never leads, modules are not agents, additive
only, shadow first.

Not checked here: whether the cat has been starving since 11-23 (taken from the cat_overhaul card), the where-it-happened
record on episodic rows, and writers of `deferred_intentions` under nodes/.
