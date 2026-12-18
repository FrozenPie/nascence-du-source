"""J-5767: first real-model run of the drawing grader prompt (P-0169) on hand-written pairs. Writes only docs/lab."""
import asyncio, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core import drawing_grade as d, telemetry
telemetry.enter_lab_mode()
PAIRS = [  # (name, subject, manner words, what the observer saw, expectation)
    ("match", "a cat asleep on a chair", "soft pencil lines", "A pencil drawing of a cat curled up, eyes closed, on a wooden chair. The lines are soft and grey.", "matches"),
    ("partial", "a cat asleep on a chair", "soft pencil lines", "A pencil drawing of a wooden chair with a soft cushion. No animal is in the picture.", "subject partly missing"),
    ("miss", "a lighthouse in a storm", "heavy dark ink", "A bright yellow bowl of lemons on a table, painted in flat colour.", "misses"),
    ("vague", "a river through a valley", "watercolour wash", "Some blue and green shapes that blur into each other. A pale band runs from the top to the bottom.", "uncertain"),
    ("manner-off", "an oak tree in winter", "fine single-line pen", "A thick, heavily shaded charcoal drawing of a bare oak tree in snow.", "subject yes, manner no"),
]


async def main():
    rows = []
    for name, subject, tail, seen, expect in PAIRS:
        t = time.time()
        try:
            out, model = await d.attempt_grade(d.SYSTEM, d.build_user(subject, tail, seen), d.DEFAULT_SEAT)
            err = None
        except Exception as e:
            out, model, err = None, "", repr(e)
        rows.append({"pair": name, "expect": expect, "out": out, "model": model, "s": round(time.time() - t, 1), "err": err})
        print(json.dumps(rows[-1], ensure_ascii=False), flush=True)
    (Path(__file__).parent / "J-5767_data" / "grades.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")


asyncio.run(main())
