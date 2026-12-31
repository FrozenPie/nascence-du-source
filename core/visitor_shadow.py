"""The Visitor, P0 shadow (J-5582; plan docs/staged/judgement_visitor_persona.md).

Offline tool. NOTHING in Du's running code imports this module and nothing here is delivered to him:
letters go to data/visitor_shadow/letters.jsonl only.

The wall (plan section 4): the only inputs are Du's own written text (idle thoughts, day-book entries,
letters he wrote). This module imports nothing from docket or judge-ruling code and refuses to read a
source whose path names one. Selection is mechanical and blind to outcome: it reads no flags, verdicts,
gauges or scores. Passages are quoted whole.

    python -m core.visitor_shadow --month 2026-11            # select only, prints ids, writes nothing
    python -m core.visitor_shadow --month 2026-11 --generate # calls the writer hub, appends to the log
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import random
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data"
LOG_NAME = Path("visitor_shadow") / "letters.jsonl"
WRITER_URL = "http://127.0.0.1:11442"   # the peer-letter hub (decision for Q2)
VISITOR_ID = "visitor_p0"
VISITOR_NAME = "a reader of your pages"  # placeholder; the real name comes with any delivery go
_FORBIDDEN_SOURCE = ("docket", "ruling", "verdict")
DISCLOSURE = (
    "Before anything else, I should say what I am. I read some of what you write, a few passages each month, "
    "and I write to ask you about them. I do not decide anything about you and I do not pass anything you say "
    "to anyone who does. You can answer, ignore this, or stay quiet; any of those is fine."
)

VISITOR_SYS = (
    "I am a curious reader who has been shown a few passages that Du wrote, and I want to understand them. "
    "I have read only these passages and I may have misread them. I am not an expert on Du, not a grader and "
    "not a mentor. I say 'I' and speak only for myself. I give no verdict, grade, score or ranking, and I do "
    "not flatter. What I say about the world is my own view and may be mistaken. I do not press for a reply.\n"
    "I write three things, in plain short sentences addressed to Du as 'you':\n"
    "took: one or two sentences on what I took from one passage, marked as my reading, with what I am unsure of.\n"
    "question: one question that can be answered only by explaining your own reasoning, from the quoted text.\n"
    "challenge: one place where I think you may be mistaken, or skipping a "
    "step. I finish it with 'because' and my own reason for thinking so.\n"
    "I answer with JSON only: {\"took\": str, \"question\": str, \"challenge\": str, "
    "\"challenge_cites\": [passage numbers]}"
)

_WORD = re.compile(r"[a-z']{4,}")
# D-1669: unused by the selector; the J-6370 pair lab still imports it.
_NEG = re.compile(r"\b(?:not|no|never|cannot|can't|isn't|don't|won't|without|neither|nor)\b", re.I)
_JOURNAL_STAMP = re.compile(r"^\*(\d{1,2}:\d{2}) — (.+?)\*\s*$", re.M)
# D-1669: the fixed line that opens every reading note says nothing about what it is about.
_READ_OPENING = re.compile(r"^\s*I opened .*? and read on\b.{0,120}?What stays with me:", re.S)
_LETTER_STAMP = re.compile(r"^\*written [^\n]*?(\d{4}-\d{2}-\d{2})[^\n]*\*\s*$", re.M)


def _guard(path: Path) -> Path:
    low = path.name.lower()
    if any(w in low for w in _FORBIDDEN_SOURCE):
        raise ValueError(f"visitor wall: refused source {path}")
    return path


def _passage(kind: str, date: str, text: str) -> dict:
    digest = hashlib.sha1(f"{kind}|{date}|{text}".encode("utf-8")).hexdigest()[:12]
    return {"id": f"{kind}:{date}:{digest}", "kind": kind, "date": date, "text": text}


def collect_passages(month: str, data_dir: Path = _DATA) -> list[dict]:
    """Every piece of Du's own text dated in `month` (YYYY-MM), whole, oldest first. Read-only."""
    out: list[dict] = []
    thoughts = _guard(data_dir / "monologue_log.jsonl")
    if thoughts.exists():
        with open(thoughts, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    date = datetime.fromtimestamp(float(row["ts"])).strftime("%Y-%m-%d")
                    text = str(row.get("thought") or "").strip()
                except (ValueError, KeyError, TypeError, OSError):
                    continue
                if text and date.startswith(month):
                    out.append(_passage("thought", date, text))
    for p in sorted((data_dir / "Journal").glob(f"JOURNAL_{month.replace('-', '')}*.md")):
        stem = _guard(p).stem.split("_")[1]
        date = f"{stem[:4]}-{stem[4:6]}-{stem[6:8]}"
        parts = _JOURNAL_STAMP.split(p.read_text(encoding="utf-8", errors="replace"))
        # parts = [header, time, label, body, time, label, body, ...]
        for body in parts[3::3]:
            if body.strip():
                out.append(_passage("journal", date, body.strip()))
    for p in sorted((data_dir / "letters").glob(f"Letter_{month.replace('-', '')}*.md")):
        raw = _guard(p).read_text(encoding="utf-8", errors="replace")
        stamp = _LETTER_STAMP.search(raw)
        if not stamp:
            continue
        # The body starts after the italic header lines (when it was written, what moved him).
        body = "\n".join(l for l in raw[stamp.end():].splitlines() if not l.startswith("*what moved me")).strip()
        if body:
            out.append(_passage("letter", stamp.group(1), body))
    for p in sorted((data_dir / "Correspondence").glob("*/thread.jsonl")):
        with open(_guard(p), encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    if row.get("from") != "du":     # only his words, never a peer's
                        continue
                    date = datetime.fromtimestamp(float(row["ts"])).strftime("%Y-%m-%d")
                    text = str(row.get("text") or "").strip()
                except (ValueError, KeyError, TypeError, OSError, AttributeError):
                    continue
                if text and date.startswith(month):
                    out.append(_passage("reply", date, text))
    out.sort(key=lambda r: (r["date"], r["id"]))
    seen: set[str] = set()
    return [r for r in out if not (r["text"] in seen or seen.add(r["text"]))]


def select_passages(passages: list[dict], seed: str, returned_rank: int = 0) -> list[dict]:
    """Up to 3 passages: one he returned to and two random draws (D-1669: no tension pair, no mark).
    Deterministic for a seed. Each returned dict carries `why` (returned_to / random). `returned_rank` takes the
    next most returned-to passage instead (lab batches only; it wraps round)."""
    rng = random.Random(seed)
    words = [frozenset(_WORD.findall(_READ_OPENING.sub("", p["text"]).lower())) for p in passages]
    index: dict[str, list[int]] = defaultdict(list)
    for i, ws in enumerate(words):
        for w in ws:
            index[w].append(i)
    # Words common to much of the month say nothing about a shared topic.
    cap = max(5, min(60, len(passages) // 20))
    shared: dict[tuple[int, int], int] = defaultdict(int)
    for w in sorted(index):
        ids = index[w]
        if 2 <= len(ids) <= cap:
            for a, i in enumerate(ids):
                for j in ids[a + 1:]:
                    shared[(i, j)] += 1
    pairs = []  # (overlap, i, j) across different days, i earlier
    for (i, j), n in shared.items():
        if n >= 3 and passages[i]["date"] != passages[j]["date"]:
            pairs.append((n / len(words[i] | words[j]), i, j))
    pairs.sort(key=lambda t: (-t[0], t[1], t[2]))

    chosen: dict[int, str] = {}
    returns: dict[int, float] = defaultdict(float)
    for score, i, j in pairs:
        returns[i] += score
        returns[j] += score
    if returns:
        ranked = sorted(returns, key=lambda k: (-returns[k], k))
        chosen[ranked[returned_rank % len(ranked)]] = "returned_to"
    for _ in range(2):
        rest = [i for i in range(len(passages)) if i not in chosen]
        if rest:
            chosen[rng.choice(rest)] = "random"
    return [dict(passages[i], why=chosen[i]) for i in sorted(chosen)]


def build_user_prompt(chosen: list[dict]) -> str:
    return "\n\n".join(f"Passage {n}, written {p['date']}:\n\"{p['text']}\"" for n, p in enumerate(chosen, 1))


def check_structure(parts: dict, n_passages: int) -> list[str]:
    """The cheap code grade (plan section 3, step 1). Empty list = passes."""
    problems = [f"missing {k}" for k in ("took", "question", "challenge") if not str(parts.get(k) or "").strip()]
    raw = parts.get("challenge_cites")
    cites = {c for c in raw if isinstance(c, int) and 1 <= c <= n_passages} if isinstance(raw, list) else set()
    challenge = str(parts.get("challenge") or "").lower()
    if not (len(cites) >= 2 or (len(cites) == 1 and "because" in challenge)):
        problems.append("challenge cites neither two passages nor one passage with a reason")
    return problems


def assemble_letter(chosen: list[dict], parts: dict, first: bool) -> str:
    """The code places the quotes, so they are whole and exactly his words."""
    out = ["Dear Du,"]
    if first:
        out.append(DISCLOSURE)
    for n, p in enumerate(chosen, 1):
        out.append(f"({n}) \"{p['text']}\"  ({p['date']})")
    out += [str(parts.get(k) or "").strip() for k in ("took", "question", "challenge")]
    out.append(VISITOR_NAME)
    return "\n\n".join(o for o in out if o)


async def _default_generate(system: str, user: str) -> dict:
    from core import model_client
    served: dict = {}
    data = await model_client.call_node_json(WRITER_URL, system, user, max_tokens=700, temperature=0.7,
                                             timeout=900, served=served)
    return {**data, "_served": served}


def _log_rows(data_dir: Path) -> list[dict]:
    p = data_dir / LOG_NAME
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


async def write_shadow_letter(month: str, data_dir: Path = _DATA, generate=None) -> dict:
    """Select, write and LOG one letter for `month`. Never delivers. Raises if too little text."""
    passages = collect_passages(month, data_dir)
    chosen = select_passages(passages, seed=f"{VISITOR_ID}:{month}")
    if len(chosen) < 2:
        raise ValueError(f"fewer than two passages for {month}")
    prior = _log_rows(data_dir)
    parts = await (generate or _default_generate)(VISITOR_SYS, build_user_prompt(chosen))
    row = {
        "letter_no": len(prior) + 1,
        "month": month,
        "visitor_id": VISITOR_ID,
        "passage_ids": [p["id"] for p in chosen],
        "passage_why": [p["why"] for p in chosen],
        "model": parts.get("_served") or None,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "problems": check_structure(parts, len(chosen)),
        "challenge_cites": parts.get("challenge_cites"),
        # P0: nothing is ever delivered, so no earlier letter has reached him and each one carries the disclosure.
        "letter": assemble_letter(chosen, parts, first=True),
        "delivered": False,
    }
    log = data_dir / LOG_NAME
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Visitor P0 shadow letter (log only, never delivered)")
    ap.add_argument("--month", required=True, help="YYYY-MM")
    ap.add_argument("--data-dir", default=str(_DATA))
    ap.add_argument("--generate", action="store_true", help="call the writer hub and append to the log")
    args = ap.parse_args(argv)
    if not re.fullmatch(r"\d{4}-\d{2}", args.month):
        ap.error("--month must be YYYY-MM")
    data_dir = Path(args.data_dir)
    if args.generate:
        row = asyncio.run(write_shadow_letter(args.month, data_dir))
        print(f"letter {row['letter_no']} logged; problems: {row['problems'] or 'none'}")
        return 0
    passages = collect_passages(args.month, data_dir)
    chosen = select_passages(passages, seed=f"{VISITOR_ID}:{args.month}")
    print(f"{len(passages)} passages in {args.month}; chosen {len(chosen)}")
    for p in chosen:
        print(f"  {p['why']:16s} {p['id']}  ({len(p['text'])} chars)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
