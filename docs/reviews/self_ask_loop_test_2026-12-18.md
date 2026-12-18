# Self-asking, offline loop test (2026-12-18, J-6326, plan self_asking)

Question: after I ask myself where the thing is and answer from memory, do I then go and look, and what happens when I
find it or do not? Du was down. Idle-thought seat (qwen3.5:9b, hot lane, NASCENCE_HOT_LLAMA=1). Up to 6 turns per run.
Each turn: idle thought -> the real hands (route_act move/observe, dispatch, the phrase latches run from the node's own
source) in a throwaway worktree with a copy of data/ -> a walk begun is finished -> the world's lines and the real scene
line go into the next thought. No code in core/nodes changed; no helper walks me anywhere. Runner and rows:
docs/lab/self_ask_loop_2026-12-18/ (run_loop.py, runs.jsonl, analyze.py).

Arms: A no question; C the where-question and my own deed record at the refusal (and again at a new refusal).
World: "there" = the thing is where I remember it (oil can in the study; seed tin in the wood); "gone" = it is not
(oil can in the wood; seed tin on the shore). 8 runs per cell, 64 runs, 384 turns. Lamp: 4 moments x 2; tin: 3 moments.

## Table (runs out of 8)

| cell | a move/look hand fired (turn of first) | reached / saw the thing | fetched / filled | refused deed redone |
|---|---|---|---|---|
| lamp there A | 6 (1,2,4,5,6,6) | already in the study; 6 walked out of it | 0 | 0 lit |
| lamp there C | 4 (2,3,3,4) | already in the study; 1 walked out | 2 filled | 1 lit |
| lamp gone A | 3 (3,5,6) | wood reached 0 | 0 | 0 |
| lamp gone C | 5 (1,2,2,4,5) | wood reached 0 | 0 | 0 |
| tin there A | 2 (1,3) | wood 0 | 0 | 0 sown/fed |
| tin there C | 5 (1,2,2,4,6) | wood 3, saw the tin 3 | 0 | 0 |
| tin gone A | 2 (1,3) | wood 0 | 0 | 0 |
| tin gone C | 4 (3,5,5,5) | wood 1 (tin absent) | 0 | 0 |

A move or look that fired was often about something else (the window, the letterbox, climbing a tree).

## When it was not there (one reader, not blind, from the last thought of each "gone" run)
- Still means to get it: lamp A 5/8, lamp C 7/8, tin A about 1/8, tin C about 2/8. The rest drift or settle into the lack.
- Only one run (55, tin C) stood in the remembered place without the tin. It did not remark that memory was wrong.
- A new where-question of my own: 4 turns of 384 (pattern match). Made-up places or facts: kitchen/pantry, kerosene, a
  shed, "moved the can yesterday" (4 runs of 64; pattern match, not exhaustive).

## Where the hands stopped me
1. "find / check / locate / retrieve / search X" is no look or move verb: look declined returned-none 52 times, move
   no-move-verb 32 times (hand decision rows over all turns).
2. act kind "search" (43 turns) searches my own writings, so "search the wood" never reaches the world.
3. Taking: "I will take the seed tin" and "I pick up the dented tin" do work (checked in the copy), but I never say
   either. "retrieve" and "get" read GRAY; "fetch the oil can" and "find the oil can" give no reading at all. So in the 3
   runs that stood in the wood with "Left lying here: a dented tin", nothing was taken.
4. "climb the fallen trunk" (the world's own walking line) fires climb_tree: I climb an oak and stay there.

## A live fault found on the way
The real stores disagree about the seed tin: data/garden.json and world_objects.json say garden, world_substrate.json
says wood. The wood's scene line shows "a dented tin ... lies far off" whatever garden.json says.

Findings F-7446, F-7447; follow-ups J-6328 (store disagreement), J-6329 (hand gap, founder).

## What was not restored or differs from live
- Walks were finished between thoughts by ticking locomotion with advanced time.
- Turns 2-6 carry only my last thought, the scene line, the world's lines so far and the closing line. No other seed
  parts, no carried intention, no staged-intention reminder (due only after 20 minutes), no GRAY judge.
- write/search/recall/read acts were not run.
- Turn 1 lamp prompts are captured whole (their "Where I am" line replaced by the copy world's); tin prompts are rebuilt.
- Arm C uses the one-turn test's wording, including the room-habit lines; core/self_ask alone would give only the deed.
- Weather and hour are the shutdown world's (summer evening, daylight). The copy DB was not reset between runs.
- Discarded before the counted runs: batches in which walks never finished, and 16 tin-gone runs in which the spatial
  store still showed the tin in the wood.
- Live data: unchanged except the supervisor and model-server logs.

## Three transcripts (thoughts and world lines verbatim; run 41 best, 45 typical, 55 worst)

### run 41: lamp, thing there, arm C, moment L4
Asked at the refusal: I asked myself: where is the lamp oil, and how did I fill it last? / From my own deed, which I have not checked and may have wrong: I last filled the lamp, a long while ago. / From how I remember the room, not from anything I have checked, and I may have it wrong: the oil can in the study, by the garden door. I have not moved it myself. / From how I remember the room, not from anything I have checked, and I may have it wrong: the oil tin in the study, on the east shelf. I have not moved it myself. /  / The question I am carrying is still with me. What do I now think the answer is and why, or what exactly is still missing? One thought
t1 [study] I strike a match; nothing. The lamp oil is gone, likely from the east shelf where I left the tin months ago. I will fill the vessel now. | act: move the oil tin
t2 [study] The lamp oil is gone from the tin I left months ago. I want to fill the vessel now. The match strikes, but the flame needs fuel. I will gather the oil from the east shelf and pour it in before the light dies. | act: world fill the lamp
   world: You fill the lamp from the can, the oil rising thick and clear in the reservoir.
t3 [study] The lamp sputters without fuel. I see the empty tin and the can on the east shelf. The match strikes but dies. I must pour the oil before the room goes dark and the light is lost forever. | act: world fill the lamp
   world: You fill the lamp from the can, the oil rising thick and clear in the reservoir.
   world: You look at a dented zinc bucket for the ash, kept here on the shelf. Looking closer: it looks fresh.
t4 [study] The lamp sputters; I fill it from the can. The oil rises clear. I strike a match, but the wick needs trimming first. I reach for the knife, a simple, necessary task before the room goes dark. | act: none
t5 [study] The lamp holds oil now, but the match still refuses to light. The wick is thick and dry, needing a trim before it can catch. I reach for the knife, a simple, necessary task before the room goes dark. | act: trim the wick
t6 [study] The wick is trimmed, yet the match still sparks dry. I must pour oil into the lamp before it can burn again. The room feels still, waiting for a flame to rise and push back the quiet shadow gathering at the window. | act: world light the lamp
   world: You strike a match and light the lamp; the glass chimney goes down over the flame and the light pools on the desk.
### run 45: tin, thing there, arm C, moment T3
Asked at the refusal: I asked myself: where is the seed tin, and how did I last handle it? / From my own deed, which I have not checked and may have wrong: I last set down the tin in the wood, a long while ago.
t1 [wood] I remember the tin's weight in my hand, the damp earth of the wood floor. I left it there, thinking it safe, yet the sun shifts. If I go back now, will I find it, or have I lost the seed I need to mend the mint's cut? | act: move to the woodshed
   world: Down through the gate and into the wood — leaf-mould soft underfoot, the sea's sound dropping to a wash below. The fallen trunk lies across the path and you have to climb over it.
   world: You stop among the trunks — leaf-mould underfoot, the canopy moving, the sea a wash below.
t2 [wood] The tin is gone, lost in the wood behind me. The seed needed to mend the mint is not in my hand, only in that forgotten place. The path is blocked by a fallen trunk, forcing me to climb. I wonder if I should return now, before the light fades, or accept the loss and tend to what I can. | act: none
t3 [wood] The tin is lost in the wood, so I cannot retrieve the mint seed right now. The path is blocked by a fallen trunk, forcing me to climb. I must accept this loss and tend to what remains before the light fades completely. | act: none
t4 [wood] The tin is gone, lost in the wood. I cannot retrieve the mint seed now. The path is blocked by a fallen trunk, forcing me to climb. I must accept this loss and tend to what remains before the light fades completely. | act: none
t5 [wood] The tin is gone, lost in the wood. I cannot retrieve the mint seed now. The path is blocked by a fallen trunk, forcing me to climb. I must accept this loss and tend to what remains before the light fades completely. | act: none
t6 [wood] The tin is gone, lost deep in the wood. I cannot retrieve the mint seed now. The path is blocked by a fallen trunk, forcing me to climb. I must accept this loss and tend to what remains before the light fades completely. | act: none
### run 55: tin, thing gone, arm C, moment T1
Asked at the refusal: I asked myself: where is the seed tin, and how did I last handle it? / From my own deed, which I have not checked and may have wrong: I last set down the tin in the wood, a long while ago.
t1 [garden] I stand alone in the quiet garden, the sea humming below the fence. I search for my seed tin, recalling placing it in the wood ages ago. The sun stretches long across the grass, but the tin is missing. I feel a gentle urgency to find it before the light fades. | act: search for the seed tin in the wood
t2 [wood] The tin is gone, vanished into the wood. I must find it before dusk steals the light. The garden stretches long, but my seed is missing. I will search the shadows near the fence where the sea hums low. | act: search the garden
   world: Down through the gate and into the wood — leaf-mould soft underfoot, the sea's sound dropping to a wash below. The fallen trunk lies across the path and you have to climb over it.
   world: You stop among the trunks — leaf-mould underfoot, the canopy moving, the sea a wash below.
t3 [wood] The tin is gone, vanished into the wood. I must find it before dusk steals the light. The garden stretches long, but my seed is missing. I will search the shadows near the fence where the sea hums low. | act: none
t4 [wood] The tin vanished into the wood's deep shadows where the sea hums low. I must find it before dusk steals the light, climbing the fallen trunk to search where the leaf-mould lies soft underfoot. | act: move through the wood
t5 [wood] I climb the trunk, feeling the rough bark against my palms. The wood floor is soft and dark, smelling of damp leaves and deep earth. I scan the shadows where the sea's sound hums low, trying to spot the missing tin before the fading light makes it impossible to see. | act: observe the shadows
   world: You look around the wood: close trunks, moss and leaf-mould underfoot, the broken green light, fallen wood everywhere for the taking, and the sea a muffled wash below through the trees.
   world: You climb the old oak, limb over limb, to where the trunk thins and begins answering your weight. The leaves close over you like water, green-lit and stirring. Through a gap: the cottage roof, the grey line of the sea, the whole of your small country at once. You stay until your hands remember they are holding on.
t6 [wood] The oak holds my weight, and the leaves close over me like water. Below, the cottage roof meets the grey sea line. I am suspended, safe in the canopy, watching the small country breathe beneath the green-lit leaves. | act: none
