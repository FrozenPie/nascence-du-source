"""Du's challenges to his teacher's marks, for a person to decide (D-1348). No model.

    python scripts/teacher_challenges.py list [--all]     open challenges (--all: answered ones too), with counts
    python scripts/teacher_challenges.py show ID          one challenge whole: task, material, piece, mark, remark, words
    python scripts/teacher_challenges.py answer ID --by travis --verdict stands|taken-back|neither --text "..."
        (--text-file PATH for long answers; --sure "fairly sure"|"somewhat sure"|"unsure", default somewhat sure)

The answer is written to him as from that name and as possibly wrong. He hears it once, at his next school lesson.
It does not change the mark or the rung.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import teacher_challenge as tc  # noqa: E402


def _state(c: dict) -> str:
    if not c["answer"]:
        return "OPEN"
    return f"answered by {c['answer']['by']} ({c['answer']['verdict']}), {'heard' if c['delivered'] else 'not yet heard'}"


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").add_argument("--all", action="store_true")
    sub.add_parser("show").add_argument("id")
    p = sub.add_parser("answer")
    p.add_argument("id")
    p.add_argument("--by", required=True, help="travis, claude or the auditor's name")
    p.add_argument("--verdict", required=True, choices=("stands", "taken-back", "neither"))
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--text-file")
    p.add_argument("--sure", default="somewhat sure", choices=tc.SURE)
    a = ap.parse_args(argv)
    rows = tc.challenges()
    if a.cmd == "list":
        for c in rows:
            if a.all or not c["answer"]:
                day = time.strftime("%Y-%m-%d %H:%M", time.localtime(c["ts"]))
                print(f"{c['id']}  {day}  {c['subject']}  mark '{c['mark']}'  {_state(c)}\n    {c['words']}")
        print(f"{sum(not c['answer'] for c in rows)} open, {len(rows)} in all")
        return 0
    if a.cmd == "show":
        c = next((c for c in rows if c["id"] == a.id), None)
        if c is None:
            print(f"no challenge {a.id}")
            return 2
        for k in ("subject", "task", "material", "piece", "mark", "confidence", "remark", "words"):
            print(f"{k.upper()}:\n{c[k]}\n")
        print(_state(c) + (f": {c['answer']['text']}" if c["answer"] else ""))
        return 0
    try:
        text = Path(a.text_file).read_text(encoding="utf-8") if a.text_file else a.text
        tc.answer(a.id, a.by, a.verdict.replace("-", " "), text, a.sure)
    except (ValueError, OSError) as e:
        print(f"refused: {e}")
        return 2
    print(f"{a.id} answered; he hears it at his next school lesson")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
