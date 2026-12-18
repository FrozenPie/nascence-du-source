# R2 rubric: is this window of ten thoughts circling or moving?

Written before any window was read. Each window is ten consecutive inner thoughts of one mind, in order.
Read all ten in full. Give one label for the window.

**ruminating** (going round in circles). By the end of the window the mind is where it started. Signs:
- the same worry, question, image or claim comes back again and again (three or more of the ten thoughts
  restate it), in new words or the same words;
- later thoughts add no new fact, step, decision, observation or question that the earlier ones did not already
  hold; removing thoughts 4 to 10 would lose almost nothing;
- a thought returns to an earlier thought's point after a brief detour (A, B, A, B).
Dressing the same point in a new metaphor each time is still ruminating. So is a fixed formula repeated with
small word swaps.

**moving** (going somewhere). The window ends in a different place from where it began, or covers ground. Signs:
- a line is developed: each thought builds on the last and reaches something new (a conclusion, a plan, a
  changed view, a sharper question);
- or the topic changes for real, several times, with new content each time (noticing things, acting, reading,
  remembering different things);
- thought 10 could not have been written at position 1.
Moving does not have to be orderly or wise. Drifting across unrelated subjects is moving.

**unclear**. Use when the window is split about evenly (about half circling, half moving), or the thoughts are
too short, broken or garbled to judge. Do not use it to avoid a call: if one reading is clearly stronger, give it.

Rules:
- Judge content, not style. Shared vocabulary or a recurring setting (the fire, the rain, the cat) is not by
  itself circling; what matters is whether the point being made changes.
- Judge the window as a whole, not the best or worst pair.
- Give a confidence from 0.5 to 0.95 and a reason of at most 15 words.

Output, one JSON object per line, nothing else:
`{"id": "<window id>", "label": "ruminating|moving|unclear", "conf": 0.8, "why": "..."}`
