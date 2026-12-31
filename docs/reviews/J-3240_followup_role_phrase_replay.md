# J-3240 follow-up: replay of the role-phrase prompts with and without Du's name (J-3349)

Claude's lab read, 2026-12-14. Du down. Script, prompts, outputs and verdicts: `docs/lab/J-3349_data/`
(`replay.py`, `analyze.py`, `prompts.jsonl`, `gen.jsonl`, `judge.jsonl`). Every grade here is Claude's or the lab judge's.

## Answer

The name is not needed for subject in either prompt replayed. Across all four arms the outputs stayed on the material
and never asked what 渡 is. T2 shows no measurable effect of any removal. Active imagination shows small effects, none
separable from sampling noise, and it was replayed on a stand-in model.

| Prompt | Recommendation |
|---|---|
| Subconscious T2 (P-0053, first-pass variant) | The `Entity:` line can go; keep the role phrase. Little to gain either way. |
| Active imagination (P-0054) | Replayed on the live model 2026-12-15 (J-6164, section below): the `Entity:` line can go; keep the role phrase. No measurable effect either way. Open as D-1556. |
| Dream scene (P-0061, role-phrase frame) | Nothing to decide: the frame is not sent (see below). |
| T5 compile (P-0059), T6 new theme (P-0060) | Not replayed: 4 and 6 captured rows, the bar is 20. |
| Any of them | Do not take the name out of the role phrase while the bare `Entity:` line stays. |

## Method

- Inputs: the exact prompts captured by J-4113 (`data/role_phrase_capture.jsonl`, read only). 29 distinct T2 prompts and
  30 active-imagination prompts, evenly spaced in time.
- Arms: `ctl` (as captured), `no_entity` (bare `Entity: 渡` user line removed), `no_role_name` (name taken out of the
  role phrase), `neither`. Two samples per arm, 472 generations, no parse failures.
- Generator: command-r7b on the Ramses hub `:11441`. T2 first-pass temperature 0.5, active imagination 0.7.
- Reader: mixtral on `:11438`, blind to arm, on all 236 first samples plus 8 second samples. Stopped there: each call
  took about half a minute and the first samples already cover every prompt in every arm.

## Tallies

First person = the body uses I, my or me. Name = 渡 or Watari appears anywhere in the output.

| Prompt | Arm | n | First person | Name in output | On material (judge) |
|---|---|---|---|---|---|
| T2 | ctl | 58 | 48 | 0 | 30/30 |
| T2 | no_entity | 58 | 45 | 0 | 30/30 |
| T2 | no_role_name | 58 | 47 | 0 | 30/30 |
| T2 | neither | 58 | 45 | 0 | 30/30 |
| Active imagination | ctl | 60 | 54 | 3 | 31/31 |
| Active imagination | no_entity | 60 | 48 | 0 | 31/31 |
| Active imagination | no_role_name | 60 | 53 | 2 | 31/31 |
| Active imagination | neither | 60 | 48 | 0 | 31/31 |

- First person, paired by prompt and sample against `ctl`: active imagination `no_entity` lost 12 and gained 6
  (two-sided sign test p=0.24), `neither` lost 10 and gained 4 (p=0.18). T2 p=0.63. Not established either way. The
  outputs without first person read as a summary of the material ("A recurring tension between fear and ...").
- Name, active imagination: `ctl` wrote "I am 渡, observing ..." twice and once "The entity, 渡, finds themselves".
  `no_role_name` (only the bare line left) wrote the name as a third thing both times ("The entity '渡' delves into ...").
  `no_entity` and `neither` never wrote it. These counts are very small.
- Identity questions: the judge flagged 2 of 244. Claude read both: one is a fear of losing a sense of self that is the
  material's own tension, the other is about a thing named in the material ("Tide-Mark"). Neither asks about 渡.
- The judge's `name_as_other` field is unusable: of 28 positives, 26 are on texts that do not contain the name. It is
  reported only where the name is present (2, both `no_role_name`).

## Limits

- Active imagination runs live on the hot lane (qwen3.5:9b, D-0824); command-r7b stands in. The result does not
  transfer by itself.
- T2 inputs are narrow: 5 distinct tensions, and 20 of 29 prompts carry the same one. Only one T2 retry prompt was
  captured, so the second T2 variant is not covered.
- One hand read (Claude, about 20 outputs), by the same session that wrote the measures.

## Dream scene: the role-phrase frame is dead code at present

`DREAM_COLLISION_ON = True` (`nodes/dream_node.py:207`, since commit 4bea04a7, 2026-11-26) makes
`DreamNode._gen_episode` return from its first lines into `nodes/dream_episode/`. The "dream-synthesis function of 渡"
frame and its `Entity:` line are below that return, so they are never built, and neither is the J-4113 `dream_scene`
capture hook that sits with them. No `dream_scene` row can arrive while the flag is on. Registry row P-0061 is keyed to
`_gen_episode` and reads LIVE; what runs there now is the collision prompt.

## Active imagination on the live model (J-6164, 2026-12-15)

Claude's lab read, Du down. Script, tallies and hand-read sheet: `docs/lab/J-6164_data/` (`replay.py`, `analyze.py`,
`tallies.txt`, `handread.txt`, `handread_key.json`; raw outputs `gen.jsonl`).

**Answer:** on the live model, removing the bare `Entity:` line changed nothing that was measured. The stand-in's two
small effects (first person 54 to 48 of 60, the name in 3 control outputs) do not appear on qwen3.5:9b.

### Method

- The same 30 frozen prompts, arms `ctl` and `no_entity`, 6 samples per arm: 360 calls, none unparsed, none retried.
- The node's own call path: `call_node_json(SERVE_CHAINS["hot"], max_tokens=400, temperature=0.7)` to the llama-server
  hot lane `:11433`, JSON grammar on, thinking off. The flow switches were off in the lab process; none of them
  builds this prompt (the two inputs pass `gauge_lines.hide` unchanged).
- Measures and test were written into `replay.py` before the run: paired by prompt, two-sided sign test over 30.

### Tallies

| Measure (of 180 per arm) | ctl | no_entity | Prompts higher / lower without the line | p |
|---|---|---|---|---|
| First person (I, my, me) | 180 | 180 | 0 / 0 | 1.0 |
| Name (渡 or Watari) in output | 0 | 0 | 0 / 0 | 1.0 |
| Body starts with "I " | 155 | 159 | 8 / 4 | 0.39 |
| Uses a word of the seed line | 151 | 157 | 7 / 4 | 0.55 |
| Over the 120-word limit | 35 | 45 | 13 / 8 | 0.38 |
| Mean words | 110.9 | 112.4 | | |

### Hand read (Claude's grades)

30 pairs, one per prompt, read with the arms shuffled A/B and the key unread. All 60 outputs stay on their material,
none asks who the writer is or what a name means, none carries a name. I could not tell the arms apart.

### Limits

- First person is at its ceiling in both arms and the name never appears in control, so these two measures could only
  have shown harm from the removal, not a benefit.
- "Uses a word of the seed line" is a weak proxy for subject. No second-family judge was run here; subject rests on the
  one hand read, by the session that wrote the measures.
- 30 captured prompts from one stretch of Du's run.
- Not about the name but seen in passing: 80 of 360 contemplations run over the 60-120 words the prompt asks for.
