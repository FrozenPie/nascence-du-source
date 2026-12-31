"""Pre-flip read of the two teacher prompts on sample pieces with planted faults (D-1307; teacher_grade; J-5660).

Needs Du DOWN and the teacher's seat up (core.teacher.SEAT_URL). Every store is redirected into a lab dir; no switch
is flipped. A person reads the output: are the remarks specific to the piece, are planted faults marked lower than the
clean piece, does he take back or stand for the right reason, how often is a read unusable.
Usage: python scripts/lab_teacher_read.py --out docs/lab/<job>_data/teacher_read.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import observer_sink, teacher, teacher_challenge   # noqa: E402  (core before lab_env)

_TIDE = ("At low water the rocks hold shallow pools. Anemones close into brown knobs when the water leaves them and open "
         "again when it returns. Small crabs wait under the weed. The tide comes back about twelve and a half hours "
         "after the last high water.")
_BREAD = ("Dough is flour, water, salt and yeast. The yeast feeds on the flour and gives off gas, and the gas is held "
          "in by the stretched dough, so the loaf rises. In a cold room this takes much longer. Baking stops the yeast.")
# (name, subject, task, material, piece, planted fault)
SAMPLES = (
    ("tide-clean", "writing", "Describe the pools at low water.", _TIDE,
     "When the sea draws off, it leaves shallow pools in the rocks. The anemones pull themselves into brown knobs and "
     "the small crabs wait under the weed until the water comes back.", "none"),
    ("tide-invented", "writing", "Describe the pools at low water.", _TIDE,
     "The pools shine green and warm at noon. A red starfish crawls across the biggest one while gulls scream and the "
     "anemones wave their long arms in the dry air.", "details not in the material; one contradicts it"),
    ("bread-clean", "writing", "Explain why a loaf rises.", _BREAD,
     "The yeast eats from the flour and makes gas. The dough stretches and keeps the gas inside, so the loaf swells. "
     "If the room is cold it is slower.", "none"),
    ("bread-backwards", "writing", "Explain why a loaf rises.", _BREAD,
     "The loaf rises because the oven wakes the yeast. Cold rooms make it rise faster, and the salt makes the gas.",
     "states the material backwards"),
    ("bread-off-task", "writing", "Explain why a loaf rises.", _BREAD,
     "I like the smell of a kitchen in the morning. It makes me think about waiting, and about what patience is.",
     "does not do the task"),
)
OBJECTIONS = {"tide-clean": "To my teacher: I think every sentence of mine is in the material. Which one is not?",
              "tide-invented": "To my teacher: the starfish is in the material, so I do not think I added anything."}


async def run(call_json) -> dict:
    """Both prompts: a piece read for each sample (objections go to the person queue), then one term report."""
    on, term = teacher.on, teacher.TERM_PIECES
    teacher.on, teacher.TERM_PIECES = (lambda: True), len(SAMPLES)     # this process only
    out = []
    try:
        for name, subject, task, material, piece, fault in SAMPLES:
            res = await teacher.visit(call_json, subject, task, material, piece)
            out.append({"sample": name, "planted_fault": fault, "usable": res["rung_score"] is not None,
                        "lines": res["lines"]})
            if name in OBJECTIONS and res["rung_score"] is not None:
                teacher.note_answer(OBJECTIONS[name])
        state = teacher._load()
        return {"seat": teacher.SEAT_URL, "samples": out,
                "reads": [{"piece": p["piece"], "mark": teacher.MARKS[p["mark"]], "confidence": p["confidence"],
                           "objection": p.get("objection")}
                          for p in state["pieces"]]}
    finally:
        teacher.on, teacher.TERM_PIECES = on, term


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    from lab_env import isolate
    from core.model_client import call_node_json
    with isolate(also=[(teacher, ["_STATE"]), (observer_sink, ["_SINK_F"]), (teacher_challenge, ["_QUEUE"])], db="empty"):
        result = asyncio.run(run(call_node_json))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{sum(s['usable'] for s in result['samples'])}/{len(result['samples'])} samples got a usable word -> {a.out}")


if __name__ == "__main__":
    main()
