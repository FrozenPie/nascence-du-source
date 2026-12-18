"""J-4900 (F-5580): the idle thought's WHAT YOU ALREADY KNOW block is cut at a sentence, not at a fixed 500 chars.

  [1] clip_at_sentence on a Scholar-shaped answer longer than 500 chars ends on a full sentence + one ellipsis and
      never exceeds the cap (the frame text is outside the cap, so the block can only get shorter or stay the same).
  [2] An answer already within 500 chars is returned unchanged.
  [3] Source anchor: the site uses the sentence clip with the SAME cap; the raw [:500] slice is gone from it.
Pure, no LLM, no live data. Run from the repo root:  python scripts/_test_J-4900_innate_clip.py
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.letters import clip_at_sentence  # noqa: E402

fails = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global fails
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail and not ok else ""))
    if not ok:
        fails += 1


# [1] a long, four-sentence answer in the shape the Scholar returns (2 to 4 sentences, up to 220 tokens)
long_answer = (
    "The term safety truck generally refers to a leading bogie fitted to early locomotives to guide them round "
    "curves and keep the engine on the rails. It was developed in the nineteenth century and is associated with the "
    "names of Jervis and Bissell. The idea spread to most American locomotives because it let heavy engines take "
    "tight curves on lightly laid track without derailing, which mattered on the new railroads of the time. "
    "Later designs replaced it with the pony truck and the trailing truck, which carried more weight and ran "
    "more smoothly at speed, though the principle stayed much the same for decades."
)
assert len(long_answer) > 500, len(long_answer)
out = clip_at_sentence(long_answer, 500)
check("[1] long answer is within the cap", len(out) <= 500, str(len(out)))
check("[1] ends on a sentence plus one ellipsis", out.endswith(".…") or out.endswith("…") and out[-2] in ".!?", repr(out[-30:]))
check("[1] no mid-word end", out[-1] == "…" and out[:-1].rstrip()[-1] in ".!?", repr(out[-30:]))
check("[1] it is a prefix of the original", long_answer.startswith(out[:-1].rstrip()))

# the old behaviour for contrast: a raw slice ends mid-word
raw = long_answer[:500]
check("[1] (contrast) the old raw slice ends mid-sentence", raw[-1] not in ".!?", repr(raw[-20:]))

# [2] short answer unchanged
short = "Grackles are blackbirds with long keel-shaped tails and a glossy sheen. They forage in flocks."
check("[2] short answer unchanged", clip_at_sentence(short, 500) == short)

# [3] source anchors
src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
check("[3] sentence clip used with cap 500", "_dm_clip(_dm[1], 500)" in src)
check("[3] raw slice gone from the innate block", "{_dm[1][:500]}" not in src)

print("FAILS:", fails)
sys.exit(1 if fails else 0)
