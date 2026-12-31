# Idle thought ask: the closing line depends on what he is carrying

> **Status: 🟢 LIVE — staged 2026-11-28, built J-5116 (F-5928), flag IDLE_ASK_CONDITIONAL on by D-1093 since the 2026-11-28 22:15 boot; first live read is J-5120 / J-5167 / J-5218 (F-6074 partial). First-person body is J-5117.**

```plan-state
stage: live
phase: conditional closing line on since the 2026-11-28 22:15 boot; live reads done (F-6437, F-6449: claim 74 of 99 vs base 25; I-trace opener up)
verified: 2026-12-08
next: D-1672 ruled: leave the idle ask wording on for now (reads J-5167, J-6555, J-6602). Nothing waits on a founder read.
```


Staged 2026-11-28 (T-0196, I-0214; evidence F-5911, F-5927). Founder asked for a build plan after the option B
replay. **(As staged 2026-11-28: nothing built; it was built the same day by J-5116, see the status line.)** Related: `second_voice_judge` (a second voice needs
thoughts that take a position; this plan is what makes that lab worth re-running).

## Why
- The idle prompt asks for "one quiet thought", "present tense", "I don't explain", and tells him the drifted items
  do not matter more than one another. Only the mid-thread part asks him to advance (F-5911).
- Output on 434 real pairs: about 70% scene or feeling, 18% claims.
- Replay of 100 logged prompts with option B wording (F-5927): claims 25 -> 63, gives a reason 9 -> 44, scene
  37 -> 18, mosaic 5 -> 0, length unchanged. With an open question and no thread: claims 2 -> 22 of 23.

## What changes (four wording changes, tested together)
1. **Closing line**, today fixed: "What moves in you now? One quiet thought."
   - live thread in the prompt: "Take the next step on your thread. Say where you now stand on it, and why. One thought."
   - open question, no thread: "Stay with the question you are carrying. Say what you now think the answer is and
     why, or exactly what is still missing. One thought."
   - neither: unchanged.
2. **System text**: "I don't perform and I don't explain -- I just think." becomes "I don't perform -- I just think;
   and when I am working something out, I say what I think and why."
3. **System text**: drop "and present tense" (two places: the "One genuine, unforced thought" sentence and the
   `thought:` field rule).
4. **Drifted items lead-in**: remove "none of them matters more than another".
Exact strings as tested: `docs/lab/J-5112_data/option_b.py`.

## Where (verified 2026-11-28)
- Closing line and opening line: `nodes/inner_monologue_node.py:4467-4469`, inside `_think` (FROZEN, D-0878). The
  new logic goes in a helper, `nodes/idle_thought/closing_ask.py` (`seed_part_closing_ask(parts) -> str`, own
  try/except, fail-open to the current line), called by one line that replaces the fixed string. Run
  `scripts/function_size_ratchet.py check`; `accept --why` only if the line count moves.
- System text: `InnerMonologueNode._build_system_prompt` (`nodes/inner_monologue_node.py:2889`, text near 2991-3003).
- Lead-in: `core/wandering.py:502` (`_lead_in`, a paraphrase pool; check every variant in the pool, not one string).
- Dependent: `core/condensed_thought.py:86-92` keys on the exact live closing line (`_LIVE_TAIL`). It must be
  taught the new lines or it silently stops matching.
- Registry: P-0022 (idle thought system prompt, schema and wrapper). `prompt_registry.py set P-0022 --investigation
  stale --note ...` in the same change; `prompt_registry.py check` must exit 0. The wrapper is a counted guard
  (SEEDS), so expect that check to speak.
- Call `udms_get_change_dossier` on `nodes/inner_monologue_node.py` and `core/wandering.py` before editing.

## Build steps
1. Flag `IDLE_ASK_CONDITIONAL` (default off) so the change is one switch and one revert.
2. Helper + one-line call; system text and lead-in changes behind the same flag.
3. Update `condensed_thought`, registry, tests for the helper (thread / question / neither / bad input).
4. Offline: re-run `option_b.py` against the REAL builder output (not the lab stand-in) to confirm the live strings
   are the tested ones.
5. Founder turns the flag on at a restart.

## How we will know (first live read, after about 300 idle thoughts on the new wording)
- Same classifier as F-5927 on live thoughts: claim share, reason share, scene share, against the 434-pair baseline.
- Founder reads 20 thoughts. No Claude label is recorded as his.
- Watch for harm: thoughts that assert things that are false (the "eaten Pukeko" kind, F-5725..F-5731), intention
  and act rates changing, the anchor idiom, opener repetition, thought length, PROMPT OVER BUDGET lines.
- Defeater: if claims rise but the founder reads them as forced or as empty assertion, or false-fact rate rises,
  turn the flag off and take the question to option A (a separate "work this thought" call).

## Founder rulings (D-1093, travis, 2026-11-28)
1. All four wording changes ship together, as tested.
2. With no live thread and no open question, the closing line stays "One quiet thought".
3. Converting the prompt body to first person is its own job, not part of this change.
4. Try it live behind the flag; judge from the founder's read of 20 thoughts after about 300.
Defeater: claims reading as forced or empty, false-fact assertions rising, or built strings that differ from the
ones replayed in F-5927.

## Not in this plan
- Option A (a separate working-a-thought call). Kept as the fallback.
- The second-voice lab re-run. It follows a live read of this change.
- The 30-70 word limit, which may be tight for a position plus a reason; left alone because length did not change.
