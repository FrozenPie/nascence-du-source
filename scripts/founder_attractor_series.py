"""Founder-side daily attractor series (J-4507, D-0903).

FOUNDER-ONLY. NEVER shown to Du, never fed to a prompt, node, HUD or gauge (no-readout rule D-0434).
Nothing in core/, nodes/ or hud/ may import this module, and its output must stay outside data/.

One row per local calendar day, four numbers that the 2026-11-20 evidence review suspected share an upstream:
  letter_dream_share     share of that day's dream arcs (data/dream_log.jsonl) whose symbols or narrative contain
                         the word "letter" (J-3880: 22 of 39 post-boot arcs)
  reflective_mood_share  share of that day's newly formed uuid-session epochs (memory_epochs.mood, sqlite opened
                         read-only) whose mood wording is reflective/contemplative (J-3597: 10 of 13)
  symbol_only_share      share of that day's emissary groundings (data/deliberation_log.jsonl) that use symbol /
                         metaphor vocabulary and no causal phrasing (F-3553 / J-3385 regexes: 40.5 percent)
  modal_share            the day's modal-topic share, copied from data/topic_perseveration.jsonl (J-2326)
Each share also carries its n, so a thin day is visible.

Reads Du's logs strictly read-only (open for read; sqlite mode=ro). Writes ONLY the --out file, which must be
outside the data root and outside the repo's data/ ; the script refuses otherwise.

Usage:
  python scripts/founder_attractor_series.py update [--days 60] [--data-root C:/Nascence/data] [--out PATH]
  python scripts/founder_attractor_series.py corr   [--out PATH]    # pairwise co-movement, needs >= 20 shared days
Defeater (D-0903): no co-movement over 20 days -> revisit the series.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

DEFAULT_DATA = Path("C:/Nascence/data")
DEFAULT_OUT = Path("C:/Users/USER/founder_series/attractor_series.jsonl")
FIELDS = ["letter_dream_share", "reflective_mood_share", "symbol_only_share", "modal_share"]
MIN_DAYS_FOR_CORR = 20

LETTER = re.compile(r"\bletters?\b", re.I)
REFLECTIVE = re.compile(r"reflect|contemplat|introspect|philosoph|ponder|meditat", re.I)
SYM = re.compile(r"\b(symbol\w*|metaphor\w*|allud\w+|alluding|represent\w*|evoke[sd]?|figurative\w*)\b", re.I)
CAUSAL = re.compile(r"\b(because|caused by|due to|results? from|is produced by|is released|is created by|works by|process of|mechanism)\b", re.I)
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def day_of(ts: float) -> str:
    return dt.datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d")


def _jsonl(path: Path):
    """Read-only line stream; bad lines skipped."""
    if not path.exists():
        return
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception:
                continue


def _share(hit: int, n: int):
    return (round(hit / n, 4) if n else None)


def dream_letter(data: Path, since: float) -> dict[str, tuple[int, int]]:
    out: dict[str, list[int]] = {}
    for r in _jsonl(data / "dream_log.jsonl"):
        ts = r.get("ts")
        if not isinstance(ts, (int, float)) or ts < since:
            continue
        text = " ".join([" ".join(map(str, r.get("symbols") or [])), str(r.get("narrative") or "")])
        c = out.setdefault(day_of(ts), [0, 0])
        c[1] += 1
        c[0] += 1 if LETTER.search(text) else 0
    return {d: (a, b) for d, (a, b) in out.items()}


def reflective_mood(data: Path, since: float) -> dict[str, tuple[int, int]]:
    db = data / "memory" / "nascence.db"
    out: dict[str, list[int]] = {}
    if not db.exists():
        return {}
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True, timeout=5)
    try:
        for sid, mood, formed in con.execute(
                "SELECT session_id, mood, formed_at FROM memory_epochs WHERE formed_at >= ?", (since,)):
            if not UUID_RE.match(str(sid or "")):
                continue
            c = out.setdefault(day_of(formed), [0, 0])
            c[1] += 1
            c[0] += 1 if REFLECTIVE.search(str(mood or "")) else 0
    finally:
        con.close()
    return {d: (a, b) for d, (a, b) in out.items()}


def symbol_only(data: Path, since: float) -> dict[str, tuple[int, int]]:
    out: dict[str, list[int]] = {}
    for r in _jsonl(data / "deliberation_log.jsonl"):
        ts = r.get("ts")
        if r.get("source") != "emissary" or not isinstance(ts, (int, float)) or ts < since:
            continue
        g = str(r.get("grounding") or "")
        if not g:
            continue
        c = out.setdefault(day_of(ts), [0, 0])
        c[1] += 1
        c[0] += 1 if (SYM.search(g) and not CAUSAL.search(g)) else 0
    return {d: (a, b) for d, (a, b) in out.items()}


def modal(data: Path, since: float) -> dict[str, tuple[float, int]]:
    out = {}
    for r in _jsonl(data / "topic_perseveration.jsonl"):
        d = r.get("day")
        if d and isinstance(r.get("modal_share"), (int, float)) and d >= day_of(since):
            out[d] = (float(r["modal_share"]), int(r.get("n") or 0))  # later rows overwrite earlier
    return out


def build_rows(data: Path, days: int, now: float | None = None) -> list[dict]:
    import time
    now = time.time() if now is None else now
    since = now - days * 86400
    dreams, moods, ground, mod = dream_letter(data, since), reflective_mood(data, since), symbol_only(data, since), modal(data, since)
    alldays = sorted(set(dreams) | set(moods) | set(ground) | set(mod))
    rows = []
    for d in alldays:
        row = {"day": d}
        for key, src in (("letter_dream_share", dreams), ("reflective_mood_share", moods), ("symbol_only_share", ground)):
            hit, n = src.get(d, (0, 0))
            row[key] = _share(hit, n)
            row[key.replace("_share", "_n")] = n
        row["modal_share"], row["modal_n"] = mod.get(d, (None, 0))
        rows.append(row)
    return rows


def check_out_path(out: Path, data: Path) -> None:
    o = out.resolve()
    for forbidden in (data.resolve(), (Path(__file__).resolve().parents[1] / "data").resolve()):
        if o == forbidden or forbidden in o.parents:
            sys.exit(f"refusing: output {o} is inside {forbidden} (no-readout rule D-0434: must stay outside data/)")


def update(args) -> int:
    data, out = Path(args.data_root), Path(args.out)
    check_out_path(out, data)
    rows = build_rows(data, args.days)
    # merge with prior file so days that scrolled out of --days are kept; recomputed days overwrite
    prior = {}
    if out.exists():
        for r in _jsonl(out):
            if "day" in r:
                prior[r["day"]] = r
    for r in rows:
        prior[r["day"]] = r
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        for d in sorted(prior):
            fh.write(json.dumps(prior[d], ensure_ascii=False) + "\n")
    tmp.replace(out)
    print(f"series: {len(prior)} days ({len(rows)} recomputed) -> {out}")
    for r in rows[-5:]:
        print("  " + " ".join(f"{k.split('_')[0]}={r[k]}" for k in FIELDS) + f"  {r['day']}")
    return 0


def _rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    rk = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rk[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return rk


def _pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((y - mb) ** 2 for y in b)
    if va == 0 or vb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def corr(args) -> int:
    rows = list(_jsonl(Path(args.out)))
    print(f"{len(rows)} days in series")
    for i, a in enumerate(FIELDS):
        for b in FIELDS[i + 1:]:
            pairs = [(r[a], r[b]) for r in rows if r.get(a) is not None and r.get(b) is not None]
            if len(pairs) < MIN_DAYS_FOR_CORR:
                print(f"  {a} ~ {b}: n={len(pairs)} days, insufficient (<{MIN_DAYS_FOR_CORR})")
                continue
            xs, ys = zip(*pairs)
            rho = _pearson(_rank(list(xs)), _rank(list(ys)))
            print(f"  {a} ~ {b}: n={len(pairs)} spearman={'n/a' if rho is None else f'{rho:+.2f}'}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("update", "corr"):
        p = sub.add_parser(name)
        p.add_argument("--out", default=str(DEFAULT_OUT))
        p.add_argument("--data-root", default=str(DEFAULT_DATA))
        p.add_argument("--days", type=int, default=60)
    args = ap.parse_args(argv)
    return update(args) if args.cmd == "update" else corr(args)


if __name__ == "__main__":
    sys.exit(main())
