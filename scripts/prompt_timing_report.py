"""J-5816: per-prompt model-call table (calls, time, queue wait, prompt size, item counts). Read-only.

    python scripts/prompt_timing_report.py [--days 7] [--out FILE.md] [--data DIR]

Time and tokens come from data/llm_latency.jsonl (never capped). `wait`, `chars` and `items` are on rows written
after J-5816; for older rows `chars` falls back to data/llm_calls.jsonl, which keeps only about the last 6,000 calls.
`s` includes the queue wait. A blank cell means not recorded, never zero. Rows are grouped by registry id."""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import seat_table  # noqa: E402

_CLS = re.compile(r"\((\w+)\)$")


def _rows(path: Path):
    if not path.exists():
        return
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict):
                yield r


def prompt_key(row: dict, table: dict) -> str:
    """Registry id(s) for a row, else its function or caller label (so nothing is dropped)."""
    by, fn = str(row.get("by", "")), str(row.get("fn", ""))
    module = by.split(":")[0]
    module = seat_table._LABEL_MODULE.get(module, module)
    m = _CLS.search(by)
    if m and module == "nodes.node_base":
        ids = [p for p, r in table.items() if any(q == m.group(1) for _, q in r["keys"])]
        label = m.group(1)
    else:
        ids = seat_table._candidates(table, module, fn)
        label = f"{module}:{fn}" if fn else by
    if len(ids) == 1:
        return f"{ids[0]} {label}"
    if ids:
        return f"({len(ids)} prompts, {ids[0]}..) {label}"
    return f"(unmapped) {label or '?'}"


def _pct(xs: list, q: float):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def build(data: Path, days: float, now: float | None = None) -> tuple:
    table = seat_table.build_table()
    since = (now or time.time()) - days * 86400
    old_size = collections.defaultdict(list)
    for r in _rows(data / "llm_calls.jsonl"):
        if r.get("ts", 0) >= since and r.get("pc") is not None:
            old_size[prompt_key(r, table)].append(r["pc"] + r.get("sc", 0))
    g = collections.defaultdict(lambda: {"s": [], "wq": [], "ch": [], "pe": [], "it": {}, "fail": 0})
    last = 0.0
    for r in _rows(data / "llm_latency.jsonl"):
        if r.get("ts", 0) < since or r.get("s") is None:
            continue
        last = max(last, r["ts"])
        d = g[prompt_key(r, table)]
        d["s"].append(r["s"])
        d["fail"] += 0 if r.get("ok", 1) else 1
        for k in ("wq", "pe"):
            if r.get(k) is not None:
                d[k].append(r[k])
        if r.get("pc") is not None:
            d["ch"].append(r["pc"] + r.get("sc", 0))
        for site, (shown, held) in (r.get("it") or {}).items():
            d["it"].setdefault(site, []).append((shown, held))
    out = []
    for key, d in g.items():
        items = "; ".join(f"{s} {_pct([a for a, _ in v], .5)}/{_pct([b for _, b in v], .5)} (max {max(a for a, _ in v)})"
                          for s, v in sorted(d["it"].items()))
        out.append({"prompt": key, "calls": len(d["s"]), "fail": d["fail"], "med_s": _pct(d["s"], .5),
                    "p95_s": _pct(d["s"], .95), "total_h": sum(d["s"]) / 3600, "med_wait_s": _pct(d["wq"], .5),
                    "med_chars": _pct(d["ch"] or old_size.get(key, []), .5),
                    "max_chars": max(d["ch"] or old_size.get(key, []), default=None),
                    "med_tokens": _pct(d["pe"], .5), "items": items})
    out.sort(key=lambda x: -x["total_h"])
    return out, last


def render(rows: list, days: float, last: float) -> str:
    def c(v):
        return "" if v is None else (f"{v:.1f}" if isinstance(v, float) else str(v))
    cols = ["prompt", "calls", "fail", "med_s", "p95_s", "total_h", "med_wait_s", "med_chars", "max_chars",
            "med_tokens", "items"]
    when = time.strftime("%Y-%m-%d %H:%M", time.localtime(last)) if last else "none"
    lines = [f"Window: {days:g} days to the report run; newest call {when}. Sorted by total time. "
             f"items = median shown/held per site.", "",
             "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(c(r[k]) for k in cols) + " |" for r in rows]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--out")
    a = ap.parse_args()
    rows, last = build(Path(a.data), a.days)
    text = render(rows, a.days, last)
    if a.out:
        head = ("# Per-prompt model-call timing, baseline before count_limits_off (J-5816)\n\n"
                "Regenerate with `python scripts/prompt_timing_report.py --days 7`. Queue wait, item counts and exact\n"
                "sizes are recorded from J-5816 on, so they are blank here. Du was stopped when this was run.\n\n")
        Path(a.out).write_text(head + text, encoding="utf-8")
        print(f"{len(rows)} prompt groups -> {a.out}")
    else:
        print(text)
