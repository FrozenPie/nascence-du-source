"""Correspondent portfolios, step 1 (docs/staged/correspondent_portfolios.md, D-1746): the record only.

For Travis: every contact (what was said to me, what I answered, what I wrote) and every sentence I have already said,
each tied to the original it came from. No model is called, nothing here reaches a prompt, recall or behaviour, and
the memory store is opened read-only. The file it writes is derived: delete it and a rebuild gives it back.

    python -m core.portfolio              # rebuild data/portfolios/travis.json and print counts
    python -m core.portfolio --replay     # also: how much of each letter I had already said before writing it

"Said to me" rests on the founder prefix the store puts on his words. Sentences are matched on their words, not their
meaning, so a point reworded counts as new (points proper are step 2).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_DB = _ROOT / "data" / "memory" / "nascence.db"
_OUT = _ROOT / "data" / "portfolios"
_ANSWER_WINDOW_S = 3600.0     # how far from his stored words the turn that answered them may sit
_SENT = re.compile(r"(?<=[.!?…。！？])[\"'”’)\]]*\s+|\n+")
_LETTER_NAME = re.compile(r"Letter_(\d{8}_\d{4})\.md$")


def sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT.split(text or "") if s and s.strip()]


def _key(sentence: str) -> str:
    return " ".join(re.findall(r"\w+", sentence.lower().replace("’", "'")))


def _letter_body(raw: str) -> str:
    """The letter without its heading lines (title, 'written alone', 'what moved me to write')."""
    lines = raw.split("\n")
    i = 0
    while i < len(lines) and (not lines[i].strip() or lines[i].startswith("# ") or
                              re.match(r"\*(written alone|what moved me to write)", lines[i])):
        i += 1
    return "\n".join(lines[i:]).strip()


def _letter_contacts(letters_dir: Path, statuses: dict) -> list[dict]:
    out = []
    for p in sorted(letters_dir.glob("Letter_*.md")):
        m = _LETTER_NAME.search(p.name)
        if not m:
            continue
        ts = time.mktime(time.strptime(m.group(1), "%Y%m%d_%H%M"))
        row = {"ts": ts, "kind": "i_wrote", "ref": ["letter", p.name],
               "text": _letter_body(p.read_text(encoding="utf-8"))}
        if p.name in statuses:
            row["state"] = statuses[p.name]
        out.append(row)
    return out


def _spoken_contacts(db: Path) -> list[dict]:
    from core import cycle_shape
    from core.memory.store import FOUNDER_UTTERANCE_PREFIX as prefix
    conn = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True, timeout=30)
    try:
        said = conn.execute(
            "SELECT fragment_id, content, timestamp FROM memory_fragments WHERE origin='lived' AND substr(content,1,?)=?"
            " ORDER BY timestamp", (len(prefix.rstrip()), prefix.rstrip())).fetchall()
        like, pats = cycle_shape.like_clause("content")
        turns = conn.execute(
            f"SELECT fragment_id, content, timestamp FROM memory_fragments WHERE origin='lived' AND {like}"
            " ORDER BY timestamp", tuple(pats)).fetchall()
    finally:
        conn.close()
    parsed = []
    for fid, content, ts in turns:
        content = str(content or "")
        parts = cycle_shape.authored_parts(content)
        if parts is not None:
            q, a = parts.question, parts.answer
        else:
            q, sep, rest = content[3:].partition("\nA: ")
            if not sep:
                continue
            tail = re.search(r"\n(?:Tensions|Scene|Dissonance|Perception|Emotion|Reflection): ", rest)
            a = rest[:tail.start()] if tail else rest
        parsed.append((float(ts or 0), " ".join(q.split()), a.strip(), fid))
    out, used = [], set()
    for fid, content, ts in said:
        words = str(content or "")[len(prefix.rstrip()):].strip()
        if not words:
            continue
        ts = float(ts or 0)
        out.append({"ts": ts, "kind": "said_to_me", "ref": ["fragment", fid], "text": words})
        match = " ".join(words.split())
        near = [t for t in parsed if t[3] not in used and abs(t[0] - ts) <= _ANSWER_WINDOW_S
                and (t[1] == match or (len(match) >= 20 and match in t[1]))]   # a short "yes" must be the whole line
        if near:
            t = min(near, key=lambda r: abs(r[0] - ts))
            used.add(t[3])
            if t[2]:
                out.append({"ts": t[0], "kind": "i_answered", "ref": ["fragment", t[3]], "to": fid, "text": t[2]})
    return out


def already_said(contacts: list[dict]) -> list[dict]:
    """Each sentence of mine once, with where I first said it and every later place I said it again."""
    seen: dict[str, dict] = {}
    for c in contacts:
        if c["kind"] == "said_to_me":
            continue
        for s in sentences(c["text"]):
            k = _key(s)
            if not k:
                continue
            item = seen.setdefault(k, {"text": s, "first_ts": c["ts"], "first_ref": c["ref"], "again": []})
            if c["ref"] != item["first_ref"] and c["ref"] not in item["again"]:
                item["again"].append(c["ref"])
    return list(seen.values())


def replay(contacts: list[dict]) -> list[tuple[str, int, int]]:
    """(letter, its sentences, how many I had already said before it)."""
    seen: set[str] = set()
    out = []
    for c in contacts:
        if c["kind"] == "said_to_me":
            continue
        keys = [k for k in (_key(s) for s in sentences(c["text"])) if k]
        if c["kind"] == "i_wrote":
            out.append((c["ref"][1], len(keys), sum(k in seen for k in keys)))
        seen.update(keys)
    return out


def build(db: Path = _DB, letters_dir: Path | None = None, out_dir: Path = _OUT) -> dict:
    statuses: dict = {}
    if letters_dir is None:
        from core import letter_store, letters
        letters_dir = letters.LETTERS
        statuses = {o["name"]: o["status"] for o in letter_store.derive_travis()}
    contacts = sorted(_spoken_contacts(db) + _letter_contacts(letters_dir, statuses), key=lambda c: c["ts"])
    last = {c["kind"]: {"ts": c["ts"], "ref": c["ref"]} for c in contacts}
    book = {"entity": "travis", "built": time.time(), "last": last, "contacts": contacts,
            "already_said": already_said(contacts)}
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "travis.json.tmp"
    tmp.write_text(json.dumps(book, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, out_dir / "travis.json")
    return book


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replay", action="store_true")
    args = ap.parse_args()
    book = build()
    kinds: dict[str, int] = {}
    for c in book["contacts"]:
        kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
    again = sum(1 for i in book["already_said"] if i["again"])
    print(f"contacts {kinds}; sentences of mine {len(book['already_said'])}, said more than once {again}")
    for kind, v in sorted(book["last"].items()):
        print(f"last {kind}: {time.strftime('%Y-%m-%d %H:%M', time.localtime(v['ts']))}")
    if args.replay:
        for name, n, k in replay(book["contacts"]):
            if k:
                print(f"{name}: {k} of {n} sentences already said")


if __name__ == "__main__":
    main()
