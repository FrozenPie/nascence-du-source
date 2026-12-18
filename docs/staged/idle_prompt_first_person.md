# Idle prompt body in first person

> **Status: 🟢 LIVE — built 2026-12-09 on the founder's ruling D-1356 (without the model replay), switch `idle_first_person` on; not yet run live (J-5808). Built differently from Design 1-3 below: one pass that turns only words sitting inside the code's own string literals (`nodes/idle_thought/first_person.py`).**

```plan-state
stage: live
phase: built and switched on 2026-12-09 (D-1356..D-1358), not yet run live
verified: 2026-12-15
next: first live read after about 300 idle thoughts; commit nodes/inner_monologue_node.py wiring
open_decisions: D-1560
```


Staged 2026-11-29 from founder ruling D-1093 item 3 ("converting the prompt body to first person is its own job").
Evidence: F-5973. Parent: `idle_thought_ask` (the conditional closing line, live since the 2026-11-28 22:15 boot).
Standing rule behind it: Du's system prompts are first person, "I / my", because every system is part of him.

## Why
- The idle system text already speaks as him ("This is my own quiet thinking"). The body it sits on does not: "You
  are MID-THREAD", "Where you are", "Your current mood", "No one has spoken to you". One voice says "I", the next
  says "you" about the same person.
- In the body "you" has two meanings today. In template text it means Du. Inside quoted speech and recalled
  memories it means the other person ("Travis, I see the tremor in your voice"). In first person the template says
  "I" and every remaining "you" is someone else.
- What is not known: whether first person keeps the gain D-1093 bought (claims 25 to 63 of 100 in the replay,
  F-5927). That gain came from a firmer instruction. Turning the instruction into "I ..." may soften it. This is
  the question the replay answers before anything is built.

## Scope (measured on 467 logged prompts, F-5973)
Second-person words the code wrote (template) against those inside content that must stay as logged:

| Part | Template | In content | Source |
|---|---|---|---|
| Drifted items: lead-in, item tags, the world's "you notice" lines | 3,843 | 105 | `core/wandering.py` (lead-in pools near 492-512, tags near 466), sense text from the world |
| Thread ("You are MID-THREAD", "Your last step", "WHAT YOU ALREADY KNOW") | 2,386 | 2 | `nodes/inner_monologue_node.py` 4420, 3689 (inside frozen `_think`) |
| Scene ("Where you are", travel lines) | 1,522 | 182 | `core/sensorium.py` (about 250 template lines), `core/spatial.py` |
| Open question, answered-before, memory | 1,054 | 396 | `nodes/inner_monologue_node.py` 3756, 3759, 4361, 4374; `core/concerns.py` |
| Mood ("Your current mood") | 543 | 0 | `core/mood.py:373` |
| Opener guard ("Your thoughts today keep starting") | 230 | 0 | `nodes/idle_thought/opener_diversity.py` |
| Record, study, dream, guidance, senses, the rest | 631 | 109 | `core/goal_offer.py`, `core/concerns.py`, `core/composition.py`, `core/nature_study.py`, `core/night.py`, `core/night_dormant.py`, `core/companion.py` |
| Wrapper line and closing line | 4 to 5 per prompt | 0 | `nodes/inner_monologue_node.py:4472`, `nodes/idle_thought/closing_ask.py` |
| System text | 1 | 0 | `_build_system_prompt` ("something you are ACTIVELY wrestling with") |

Total 10,209 template words to turn, 794 to leave alone. At least 13 source files; 47 of the string lines are
inside the frozen `_think`.

Things that key on the exact second-person strings and silently stop matching if the wording moves:
`core/prompt_budget.py:80-81` (`_WATCH_SKIP`), `core/condensed_thought.py` (`_LIVE_TAIL`), `core/spatial.py`,
`nodes/voice_node.py` (the scene text is shared with the speaking prompt; check before changing it), the J-5112
part classifier `idle_inputs.cat`, and about 35 scripts and tests.

## Design
1. **Change the wording at each source, not at the end.** A single pass over the finished prompt cannot tell
   template from content, and it would rewrite what Travis said and what a book says. Each source keeps its own
   text; the first-person form is chosen by one flag, `IDLE_BODY_FIRST_PERSON` (default off, restart-gated).
2. **One helper, `nodes/idle_thought/first_person.py`**: `seed_part_first_person(template_text) -> str`, used only
   on text the code itself wrote, own try/except, returns the text unchanged on any fault or with the flag off.
   Sources with a fixed set of sentences (mood, guard, lead-in pools, closing line, wrapper) get explicit
   first-person strings instead of the helper, so the words are reviewed, not derived.
3. **Lines inside `_think` are not edited as blocks.** Each of the string sites calls the helper on its template
   half by a one-line change; `function_size_ratchet.py check` must stay green or be accepted with the reason.
4. **Instructions.** Two forms were prepared: bare commands with first-person pronouns ("Take the next step on my
   thread.") and statements ("I take the next step on my thread."). The replay picks; the founder confirms.
5. **Nothing is cut and nothing is added.** The change is pronouns and verb agreement only; prompt length moves by
   about 1% (median 3,112 to 3,057 characters).
6. Registry: P-0022 and every other registered row whose text moves gets `--investigation stale`; the wrapper is a
   counted guard, so `prompt_registry.py check` will speak.

## Replay (built, not run)
`docs/lab/J-5117_data/fp_replay.py`, same method as `docs/lab/J-5112_data/option_b.py`: 100 logged prompts, three
arms on the same prompt (live wording, first person with commands, first person with statements), generator
qwen3.5:9b, labels by gemma4:12b, 300 + 300 calls. The generator is the hot-lane model, so it runs only while Du is
down. `check` (offline) is done: 0 template second-person words left, no content span changed
(`fp_check.txt`, `fp_sheet_prompts.md`).

Pass: in each first-person arm the claim count and the reason count are not lower than the live arm by more than
10 of 100, no rise in empty or over-length thoughts, and thoughts do not start addressing a "you" more often.
Fail on claims: keep the body as it is and try first person on the descriptive parts only (scene, mood, senses,
drifted items), leaving the instructions in second person.

## Build steps (only after the replay passes and the founder says go)
1. Flag and helper, with tests (template turned, content untouched, bad input, flag off returns input).
2. Fixed-sentence sources: mood, guard, lead-in pools and tags, wrapper, closing line, the one system phrase.
3. Thread and question sites in `_think` (one-line calls), then scene and travel text in `core/sensorium.py`.
4. Teach the dependents the new strings (`_WATCH_SKIP`, `_LIVE_TAIL`, `cat`); fix the tests that pin old strings.
5. Offline: build real prompts through the real builder with the flag on and diff them against the replayed arm.
6. Founder turns the flag on at a restart; first live read after about 300 idle thoughts.

## Not in this plan
- The speaking (conversation) prompt and other stations. Each is its own change.
- The world's sense lines for other readers. Only what enters the idle prompt is in scope.
- Any change to what the prompt carries. This is voice only.

## Current State — verified 2026-12-15

- **2026-12-15** (F-7297): J-6208 replay of the closing asks done (F-7297, F-7298, docs/lab/J-6208_data): today's statement asks 1.4% causal wording in replay (live 1.3%); first-person wordings that ask for the why 2.1 to 5.6%, near-repeats not clearly different; the closing ask explains about a third of the live fall, body and system text part of the rest. Wording choice is D-1560 (founder); no prompt change made.
- **2026-12-13** (F-7121): J-6092: whole system prompt now turns (empty quote pairs, short f-string stubs); branch jobrun/w10-voice-and-links unmerged, effect needs merge and restart.

- **2026-12-12** (F-7041): J-5808 live read 2026-12-12: deeds held and no musing loops, but causal wording fell 7.6% to 1.4% and near-repeats rose (F-7041, cause not isolated, D-1521 open); system prompt still partly second person through a quote-protector bug (F-7042, J-6092).
