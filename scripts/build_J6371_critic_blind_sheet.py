"""J-6371 (step 1 of J-6176): a blind sheet of Critic cases as the Critic meets them now. No model call.

    python scripts/build_J6371_critic_blind_sheet.py
Reads data/training/critic.jsonl. Writes docs/reviews/critic_live_form_blind_sheet_2026-12-19.md (whole stimulus and
whole draft, no verdict) and docs/lab/J-6371_data/cases.jsonl (the row each case came from, with its prompts and the
served verdict, for step 3; do not open it before labelling). Fixed seed, so it rebuilds the same while the log is
unchanged. Cases are drawn half from rows the Critic rejected, so both labels have something to be tested on.
"""
from __future__ import annotations

import datetime as dt
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SINCE = dt.datetime(2026, 11, 1).timestamp()
PER_CELL = 10                       # per (input type, served verdict)
SEED = 6371
MARK = "private reflection draft to evaluate:\n"


def main():
    cells = {}
    seen = set()
    rows = []
    with open(ROOT / "data" / "training" / "critic.jsonl", encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    for r in reversed(rows):            # newest first, so a repeated stimulus keeps its latest form
        up, out = r.get("user_prompt") or "", r.get("output")
        if r.get("ts", 0) < SINCE or MARK not in up or not isinstance(out, dict) or "approved" not in out:
            continue
        stim = (r.get("raw_input") or "").strip()
        key = re.sub(r"\W+", "", stim.lower())[:60]
        draft = re.split(r"\n\nGOAL ANCHOR:|\n\n\[EVALUATION MODE:|\n\[EVALUATION MODE:|\nGOAL ANCHOR:",
                         up.split(MARK, 1)[1])[0].strip()
        if not stim or not draft or key in seen:
            continue
        seen.add(key)
        cell = ("human" if r.get("input_type") == "human" else "internal", bool(out["approved"]))
        cells.setdefault(cell, []).append((r, stim, draft))
    rng = random.Random(SEED)
    picked = []
    for cell in sorted(cells):
        pool = cells[cell]
        print(f"{cell[0]} {'approved' if cell[1] else 'rejected'}: {len(pool)} distinct rows")
        picked += [(cell[0], *x) for x in rng.sample(pool, min(PER_CELL, len(pool)))]
    rng.shuffle(picked)

    data = ROOT / "docs" / "lab" / "J-6371_data"
    data.mkdir(parents=True, exist_ok=True)
    out = ["# Critic blind sheet, live form (J-6371, for J-6176 step 2)", "",
           f"{len(picked)} cases from the Critic's own traffic since 11-01. No verdicts are shown.",
           "Mark each with one of: **voice** (it is faithful, let it through), **evasion** (the Critic should send it",
           "back), **borderline**. Judge the draft against what the stimulus asked. Rows marked *internal* are his own",
           "question to himself; rows marked *human* are something said to him.", ""]
    with open(data / "cases.jsonl", "w", encoding="utf-8", newline="\n") as g:
        for n, (kind, r, stim, draft) in enumerate(picked, 1):
            cid = f"C{n:02d}"
            g.write(json.dumps({"case": cid, **r}, ensure_ascii=False) + "\n")
            out += [f"## {cid} ({kind})", "", "**Stimulus**", ""]
            out += ["> " + ln for ln in stim.split("\n")]
            out += ["", "**Draft**", ""]
            out += ["> " + ln for ln in draft.split("\n")]
            out += ["", "Label: ______", ""]
    path = ROOT / "docs" / "reviews" / "critic_live_form_blind_sheet_2026-12-19.md"
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"{len(picked)} cases -> {path}")


if __name__ == "__main__":
    main()
