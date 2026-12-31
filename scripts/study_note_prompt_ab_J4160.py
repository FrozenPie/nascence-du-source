"""
J-4160 (P-0072, F-4981) -- same-input A/B of the study-note system prompt: opener-frame family and "not merely".

A = core.study_note._NOTE_SYS as it stood at the start of this job (docs/lab/J-4160_data/prompt_A.txt).
B / C = candidate wordings (docs/lab/J-4160_data/prompt_B.txt, prompt_C.txt; C is the shipped candidate).
Passages: the J-2923 passage file is gone, so 5000-char passages are drawn fresh and READ-ONLY from data/books
(seed 4160, at most 1 per book, offset > 3000, Gutenberg boilerplate skipped), written to <worktree>/data/lab/J-4160.
The user message is built exactly as compose_note does; production budget (max_tokens 1500, temperature 0.5),
hot lane :11433 through core.model_client.call_node_json, one call at a time. No judge (grounding is unchanged by a
wording-only opener change; the J-2923 judge phase is not repeated), reports opener / empty / "not merely" numbers.

  python scripts/study_note_prompt_ab_J4160.py build|gen|report [--limit N] [--arms A,B,C]
"""
from __future__ import annotations

import asyncio
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import core  # noqa: F401,E402  (core before anything lab-ish, house rule)
from core import study_note as sn  # noqa: E402
from core import model_client as mc  # noqa: E402

LAB = ROOT / "data" / "lab" / "J-4160"
DATA = ROOT / "docs" / "lab" / "J-4160_data"
BOOKS = Path("C:/Nascence/data/books")   # read-only source text (untracked in the worktree)
GEN_URL = ["http://127.0.0.1:11433"]


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def _append(path: Path, row: dict) -> None:
    LAB.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def build(n: int = 40) -> None:
    rng = random.Random(4160)
    files = sorted(BOOKS.glob("*.txt"))
    rng.shuffle(files)
    out = []
    for fp in files:
        if len(out) >= n:
            break
        try:
            txt = fp.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if len(txt) < 12000:
            continue
        off = rng.randint(3000, max(3001, len(txt) - 12000))
        sl = txt[off:off + 5000]
        low = sl.lower()
        if any(k in low for k in ("project gutenberg", "transcriber", "chapter i.", "contents", "illustration")):
            continue
        if sum(c.isalpha() for c in sl) < 3500:
            continue
        out.append({"fid": f"P{len(out):02d}", "book": fp.stem, "offset": off, "passage": sl})
    LAB.mkdir(parents=True, exist_ok=True)
    (LAB / "passages.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in out), encoding="utf-8")
    print("passages", len(out))


def _arms() -> dict[str, str]:
    arms = {"A": (DATA / "prompt_A.txt").read_text(encoding="utf-8")}
    for k in ("B", "C", "D"):
        p = DATA / f"prompt_{k}.txt"
        if p.exists():
            arms[k] = p.read_text(encoding="utf-8")
    return arms


async def gen(limit: int | None, which: tuple) -> None:
    passages = _read(LAB / "passages.jsonl")[: limit or None]
    done = {(r["fid"], r["arm"]) for r in _read(LAB / "gen.jsonl")}
    arms = _arms()
    for i, p in enumerate(passages):
        for arm in which:
            if (p["fid"], arm) in done:
                continue
            user = f"The passage(s), from '{p['book'].replace('_', ' ')}':\n{p['passage']}"
            row = {"fid": p["fid"], "arm": arm, "book": p["book"]}
            try:
                d = await mc.call_node_json(GEN_URL, arms[arm], user, max_tokens=1500, temperature=0.5, timeout=300)
                row["note"] = sn._norm(d) if d and str(d.get("understanding") or "").strip() else None
            except Exception as exc:
                row["note"] = None
                row["error"] = repr(exc)[:200]
            _append(LAB / "gen.jsonl", row)
            print(f"gen {i + 1}/{len(passages)} {arm} ok={row['note'] is not None}", flush=True)


def _fw(s: str, n: int) -> str:
    return " ".join(re.findall(r"[A-Za-z']+", s or "")[:n]).lower()


_I_UNDERSTAND = re.compile(r"\s*I\s+(now\s+|have\s+come\s+to\s+|can\s+now\s+)?(understand|see|recognize|recognise|realize|realise|grasp|learn|learned|have\s+learned|have\s+come)\b", re.I)
_THOUGHT_FRAME = re.compile(r"\s*(it\s+is\s+(fascinating|striking|remarkable|interesting)|(what|it)\s+strikes\s+me|i\s+find\s+it)", re.I)


def report() -> dict:
    gens = _read(LAB / "gen.jsonl")
    summary: dict = {"n_passages": len({g["fid"] for g in gens}), "arms": {}}
    for arm in sorted({g["arm"] for g in gens}):
        notes = [g["note"] for g in gens if g["arm"] == arm and g.get("note")]
        calls = sum(1 for g in gens if g["arm"] == arm)
        n = max(1, len(notes))
        u4 = Counter(_fw(x["understanding"], 3) for x in notes)
        t3 = Counter(_fw(x["thoughts"], 3) for x in notes if x["thoughts"])
        summary["arms"][arm] = {
            "calls": calls, "json_ok": len(notes),
            "opens_I_verb_family": sum(1 for x in notes if _I_UNDERSTAND.match(x["understanding"])),
            "opens_I_anything": sum(1 for x in notes if re.match(r"\s*I\b", x["understanding"])),
            "top_first3": u4.most_common(4),
            "thoughts_frame_family": sum(1 for x in notes if _THOUGHT_FRAME.match(x["thoughts"])),
            "thoughts_empty": sum(1 for x in notes if not x["thoughts"]),
            "top_thoughts_first3": t3.most_common(4),
            "not_merely": sum(1 for x in notes if re.search(r"not merely", json.dumps(x), re.I)),
            "the_passage_or_text_opener": sum(1 for x in notes if re.match(r"\s*the (passage|text)\b", x["understanding"], re.I)),
            "mentions_passage_or_text": sum(1 for x in notes if re.search(r"\b(the passage|the text|the author)\b", x["understanding"], re.I)),
            "first_person_anywhere": sum(1 for x in notes if re.search(r"\b(I|my|me)\b", x["understanding"])),
            "connects_empty": sum(1 for x in notes if not x["connects_to"]),
            "question_empty": sum(1 for x in notes if not x["question"]),
            "mean_understanding_chars": round(sum(len(x["understanding"]) for x in notes) / n),
            "mean_key_facts": round(sum(len(x["key_facts"]) for x in notes) / n, 2),
        }
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    which = tuple(sys.argv[sys.argv.index("--arms") + 1].split(",")) if "--arms" in sys.argv else ("A", "B", "C")
    if cmd == "build":
        build(lim or 40)
    if cmd == "gen":
        asyncio.run(gen(lim, which))
    if cmd == "report":
        report()
