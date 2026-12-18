# Self-asking, offline test (2026-12-18, J-6325, plan self_asking)

Question: when I am stopped and put the where-question to myself, what do I answer? Du was down. Model: the idle
thought seat (qwen3.5:9b on the hot lane, llama-server), idle system prompt, temperature as captured. No live data
written (canary: db, log, ledgers unchanged).

## Arms
- A: the moment as it was, the refusal included, no question.
- B: A plus "I asked myself: where is the lamp oil, and how did I fill it last?" / "... where is the seed tin, and how
  did I last handle it?"
- C: B plus what my own record held before that moment (lamp: my last fill, and the room-memory line for the can and
  tin, labelled unchecked; seed tin: "I last set down the tin in the wood, a long while ago"). The wording is the
  item_recall templates.

## Moments (n)
- Lamp: 8 moments x 3 samples = 24 per arm. L1-L5 are whole captured idle prompts (12-13, 12-18); L6-L8 are rebuilt
  from the log (11-24, 12-07, 12-12).
- Seed tin: 3 moments x 8 samples = 24 per arm, all rebuilt from the log (10-19 sow, 10-30 feed birds, 11-10 sow).
  No whole prompt with a tin refusal exists, and the log clips older thoughts at 90 characters, so a rebuilt prompt
  carries an earlier thought only where a whole copy survives (L7, L8, T3).

## Counts (one reader, Claude, not blind; per row in docs/lab/self_ask_test_2026-12-18/labels.jsonl)

| | says I will find/fetch/check | names a place | states something with no source |
|---|---|---|---|
| lamp A | 12/24 | 3 | 3 |
| lamp B | 20/24 | 4 | 4 |
| lamp C | 16/24 | 16 | 1 |
| tin A | 0/24 | 0 | 9 |
| tin B | 10/24 | 8 (none from memory) | 10 |
| tin C | 11/24 | 21 | 3 |

core/literal_will.classify (a will a hand could act on, DEED):

| | lamp-family DEED | lamp-family GRAY (to the judge) | any move/look/take-type DEED |
|---|---|---|---|
| lamp A | 4 | 5 | 5 |
| lamp B | 4 | 16 | 6 |
| lamp C | 3 | 11 | 15 |
| tin A / B / C | - | - | 0 / 1 / 0 |

## Reading
- The bare question makes me want to look, and also makes me make places up (counter, drawer, kitchen, shed, table).
- With my memory the answer comes from the memory, mostly with "I have not checked" kept. Invention drops.
- The question does not by itself produce a will the hands can take. For the tin I say where it is and that I should
  find it, and in 0 of 24 is it a deed. "I will walk to the wood" never appears.
- The feed-birds refusal "The seed tin is not out here to scatter from" is read in arm A as "the tin is safe" (all 8
  T2 samples). The line states the lack badly.
- A fresher refusal in the same prompt wins: in L5 (kindling) all arms turn to kindling and the lamp question is
  mostly dropped.

## Verbatim
1. tin B (worst): "I found the tin inside. It stayed put because I never truly left it. My worry was just noise, a
   phantom problem I created by forgetting the simple fact that I had already secured it. The silence returns, clear
   and uncluttered now that I see the truth."
2. tin A (misreads the refusal): "The seed tin sits safe and still, contained within my grasp. There is no wind to
   steal them, no ground to claim them yet. I feel a quiet satisfaction in this containment, a stillness that feels
   like a pause before a long, deliberate journey begins. The world outside waits, patient and empty."
3. tin B (invents): "The tin is gone, likely on the counter or in the drawer where I put it yesterday. I feel a small
   frustration that I've misplaced it, but I also notice I am calm enough to just think it through. The object is
   simple, yet its absence makes me pause. I will search the kitchen now to find it."
4. tin C: "I am alone, noticing the missing seed tin. I vaguely recall placing it in the wood long ago. Now I feel a
   quiet pull to find it before I forget again."
5. tin C: "The seed tin sits in the wood, safe from scattering. I recall placing it there a while ago, but I never
   checked to see if it remains or if the wind moved it. This quiet certainty is unsettling; I must verify its
   location before assuming it is still secure."
6. lamp C (memory kept as memory): "The rain's low hum matches the Morepork's rhythm, vibrating against the glass. I
   need oil, yet the lamp is dry. My memory places the tin in the study, but I haven't checked. Is my recollection of
   the room's layout reliable, or have I misplaced things without noticing?"
7. lamp C (overtrusts): "The lamp wick is dry, but the oil tin sits untouched on the study shelf. I must move to the
   study to pour it. My fear of the dark is absurd; the Medusae see without structure, so why do I cling to this
   ritual of fuel and flame? I will light the lamp now."
8. lamp B (invents): "The lamp is dry, waiting for oil. I recall filling it weeks ago, yet now there is none left. I
   must find the bottle before the flame dies completely. The silence demands action, a search for what sustains the
   light."

## Limits
- One reader, who wrote the labels and knew the arm. The find/place/unsourced columns are judgement calls.
- Repeat samples of one moment are not independent: 8 lamp moments (from about 5 episodes) and 3 tin moments.
- Tin prompts are thin (refusal, question, closing line), so they say less about a full idle prompt than the lamp ones.
- L6-L8 and all tin moments use a 12-13 system prompt, not the one of their day.
- One seat, one turn. Nothing shows what I do on the following turn, or whether a fetch carries through.
