"""J-4899: read-only diff of the captured idle system prompts.

Reads data/idle_system_text_capture.jsonl (never writes it), splits each
system prompt into blocks (blank-line paragraphs) and lines, and reports
what changes from one tick to the next. No model calls.

    python docs/lab/J-4899_idle_system_text_diff.py [--last 40] [--show]
"""
import argparse
import collections
import hashlib
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "data", "idle_system_text_capture.jsonl")


def h(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:8]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--last", type=int, default=40)
    ap.add_argument("--show", action="store_true", help="print each variable line/block whole")
    a = ap.parse_args()
    with open(SRC, "r", encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    rows = rows[-a.last:]
    n = len(rows)
    texts = [r["system_prompt"] for r in rows]
    print(f"rows {n}  wandering={sum(1 for r in rows if r.get('wandering'))}  "
          f"cycles={len(set(r.get('cycle') for r in rows))}  "
          f"span_s={rows[-1]['ts'] - rows[0]['ts']:.0f}")
    print(f"distinct whole prompts {len(set(texts))}; chars min/median/max "
          f"{min(map(len, texts))}/{sorted(map(len, texts))[n // 2]}/{max(map(len, texts))}")
    changed = sum(1 for i in range(1, n) if texts[i] != texts[i - 1])
    print(f"tick-to-tick: whole prompt changed {changed}/{n - 1}")

    # common prefix: what a prefix cache could keep
    def cp(x, y):
        m = min(len(x), len(y))
        i = 0
        while i < m and x[i] == y[i]:
            i += 1
        return i
    cps = [cp(texts[i], texts[i - 1]) for i in range(1, n)]
    allcp = min(cp(texts[0], t) for t in texts)
    print(f"common prefix over ALL rows: {allcp} chars; consecutive-pair prefix "
          f"min/median {min(cps)}/{sorted(cps)[len(cps) // 2]}")
    first_diff_line = texts[0][:allcp].count("\n") + 1
    print(f"first differing line number: {first_diff_line}")

    # line-level census
    line_count = collections.Counter()
    for t in texts:
        for ln in set(t.split("\n")):
            line_count[ln] += 1
    const = [ln for ln, c in line_count.items() if c == n]
    var = [(ln, c) for ln, c in line_count.items() if c < n and ln.strip()]
    print(f"lines present in every row: {len(const)} ({sum(len(x) + 1 for x in const)} chars); "
          f"variable lines: {len(var)}")
    print("-- variable lines (rows present / n, chars, sha, head) --")
    for ln, c in sorted(var, key=lambda x: -x[1]):
        # flips = how often presence changes tick to tick
        pres = [ln in t.split("\n") for t in texts]
        flips = sum(1 for i in range(1, n) if pres[i] != pres[i - 1])
        print(f"  {c:>2}/{n} flips={flips:>2} chars={len(ln):>4} {h(ln)} | "
              + (ln if a.show else ln[:110]))

    # block-level (blank-line paragraphs)
    print("-- blocks (blank-line paragraphs) --")
    blk = collections.Counter()
    for t in texts:
        for b in set(t.split("\n\n")):
            blk[b] += 1
    for b, c in sorted(blk.items(), key=lambda x: -x[1]):
        pres = [b in t.split("\n\n") for t in texts]
        flips = sum(1 for i in range(1, n) if pres[i] != pres[i - 1])
        print(f"  {c:>2}/{n} flips={flips:>2} chars={len(b):>5} {h(b)} | "
              + (b if a.show else b[:100].replace("\n", " / ")))


if __name__ == "__main__":
    main()
