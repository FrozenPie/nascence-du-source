"""Level 0 of docs/reviews/prompt_vs_history_design_J-5527.md (J-5744): what the stored node prompts are made of.

Read-only over data/training and data/identity; no model calls; writes only to --out. Every character of
system_prompt and user_prompt gets one tag:
  A authored for Du   a string from data/identity/*axiom*.json (name, commitments, temperament)
  W present input     raw_input, or output of another node in the same cycle (recall's output excepted)
  K kind text         a string literal (or f-string fixed part) in core/ or nodes/, any committed version
  H history           same-cycle recall output, or text under a heading listed in BLOCKS as store-filled
  U unattributed      none of the above; reported, never folded into another tag
Precedence is the order above. This is a share of TEXT, not of influence.

Limits: literals are the union over all git versions (rows older than the repo are matched against later code);
a history string that happens to repeat a code literal counts as K; the heading rules are hand-written.
"""
from __future__ import annotations

import argparse
import ast
import json
import random
import re
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

SITES = ("reflection", "executive", "voice", "critic", "perception", "recall")
CYCLE_ONLY = ("salience", "emotion", "memory_router", "curiosity")
TAGS = "KAHWU"
MID = 14          # shortest literal matched inside a line
ANY_LINE = 3      # shortest literal matched as a whole line or a label at line start

# (heading regex, tag) for text that no string match claimed. The governing heading is the nearest
# line at or above the span that matches one of these. Anything under no listed heading stays U.
BLOCKS: list[tuple[str, str]] = [(p, t) for t, pats in {
    "H": [
        r"WHAT YOU WERE JUST THINKING", r"passing stance", r"Lately, before this", r"Something surfaces",
        r"Prior positions in tension", r"Self-model:", r"The moment you are in", r"What does not fit",
        r"Underlying climate", r"Emotional state", r"How you are just now", r"RECENT", r"Recent ",
        r"[Rr]emember", r"[Mm]emor(y|ies)", r"I thought privately", r"What did not fit", r"EARLIER",
        r"[Ee]arlier", r"You (said|thought|noticed|were)", r"I (said|thought|asked|noticed|did|saw|heard|answered)",
        r"What (I|you) ", r"ATTENTION", r"(Du|You) know", r"KNOWN", r"Already", r"[Pp]lace", r"[Mm]ood",
        r"Body", r"body", r"Where you are", r"ONGOING THREAD", r"What of me is present",
        r"RETRIEVED MEMORIES", r"Current emotion", r"A standing insight", r"WHERE WE LEFT OFF", r"THIS SESSION", r"Around you", r"[Gg]oals?\b", r"[Cc]ommitments?",
    ],
    "W": [
        r"^\s*Current (question|input|message)", r"[Ss]timulus", r"^A question (has risen|rose)",
        r"^A thought that rose", r"private reflection draft", r"inner thought, already formed",
        r"Perception:", r"YOUR FOCUSED HALF", r"MY NARROW LOOK", r"literal ask", r"specifics:", r"(says|said) to you",
        r"^Input\b", r"[Dd]raft", r"[Cc]orrections?",
    ],
}.items() for p in pats]
_BLOCK_RE = [(re.compile(p), t) for p, t in BLOCKS]


def literal_pieces(src: str) -> set[str]:
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return set()
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            # fixed parts around placeholders, plus whole lines (a JSON schema line has braces of its own)
            for part in re.split(r"\{[^{}\n]*\}|%[sdr]|\n", node.value) + node.value.split("\n"):
                part = part.strip()
                if len(part) >= ANY_LINE and re.search(r"[A-Za-z]{2}", part):
                    out.add(part)
    return out


def code_literals(repo: Path, use_git: bool) -> set[str]:
    lits: set[str] = set()
    for d in ("core", "nodes"):
        for f in (repo / d).rglob("*.py"):
            lits |= literal_pieces(f.read_text(encoding="utf-8", errors="replace"))
    if not use_git:
        return lits
    raw = subprocess.run(["git", "-C", str(repo), "log", "--all", "--raw", "--no-abbrev", "--pretty=format:",
                          "--", "core", "nodes"], capture_output=True, text=True, check=True).stdout
    blobs = sorted({ln.split()[3] for ln in raw.splitlines()
                    if ln.startswith(":") and ln.endswith(".py") and set(ln.split()[3]) != {"0"}})
    data = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch"],
                          input=("\n".join(blobs) + "\n").encode(), capture_output=True, check=True).stdout
    pos = 0
    while pos < len(data):
        nl = data.index(b"\n", pos)
        head = data[pos:nl].split()
        pos = nl + 1
        if len(head) != 3:
            continue
        size = int(head[2])
        lits |= literal_pieces(data[pos:pos + size].decode("utf-8", "replace"))
        pos += size + 1
    return lits


def strings_in(obj) -> list[str]:
    if isinstance(obj, str):
        s = obj.strip()
        if s[:1] in "{[":
            try:
                return strings_in(json.loads(s))
            except ValueError:
                pass
        return [s]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in strings_in(v)]
    if isinstance(obj, list):
        return [s for v in obj for s in strings_in(v)]
    return []


def authored_strings(identity: Path) -> set[str]:
    out: set[str] = set()
    for f in identity.glob("*axiom*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        # revision records of his own self-concept are history, not authored text
        d = {k: v for k, v in d.items() if not re.search(r"emergent|becoming|arc|history|self_concept|L4|L5|told_to_you|^_", k)}
        for s in strings_in(d):
            out |= {ln.strip() for ln in s.split("\n") if len(ln.strip()) >= 12}
    return out


class Tagger:
    def __init__(self, literals: set[str], authored: set[str]):
        self.whole = literals
        self.index: dict[str, list[str]] = defaultdict(list)
        for s in literals:
            if len(s) >= MID:
                self.index[s[:MID]].append(s)
        for v in self.index.values():
            v.sort(key=len, reverse=True)
        self.authored = sorted(authored, key=len, reverse=True)
        self.kind_spans = lru_cache(maxsize=400_000)(self._kind_spans)
        self.authored_spans = lru_cache(maxsize=100_000)(self._authored_spans)

    def _kind_spans(self, line: str) -> tuple:
        bare = line.strip()
        if not bare:
            return ((0, len(line)),)
        if bare in self.whole or bare.lstrip("-•* ") in self.whole:
            return ((0, len(line)),)
        spans = []
        lead = len(line) - len(line.lstrip(" -•*\"("))
        for m in re.finditer(r"[:—]\s?", line[lead:lead + 200]):        # short labels at line start
            end = lead + m.end()
            if line[lead:end].strip() in self.whole:
                spans.append((0, end))
        for i in range(0, len(line) - MID + 1):
            for cand in self.index.get(line[i:i + MID], ()):
                if line.startswith(cand, i):
                    spans.append((i, i + len(cand)))
                    break
        return tuple(spans)

    def _authored_spans(self, line: str) -> tuple:
        spans = []
        for s in self.authored:
            i = line.find(s)
            while i >= 0:
                spans.append((i, i + len(s)))
                i = line.find(s, i + len(s))
        return tuple(spans)

    def tag(self, text: str, present: list[str], recalled: list[str]) -> str:
        """One tag character per character of text. h / w are H / W given by a heading rule alone."""
        tags = ["U"] * len(text)

        def claim(a: int, b: int, t: str) -> None:
            for i in range(a, b):
                if tags[i] == "U":
                    tags[i] = t

        lines, pos = [], 0
        for ln in text.split("\n"):
            lines.append((pos, ln))
            pos += len(ln) + 1
        for off, ln in lines:
            for a, b in self.authored_spans(ln):
                claim(off + a, off + b, "A")
        for pool, t in ((present, "W"), (recalled, "H")):
            for s in pool:
                i = text.find(s)
                while i >= 0:
                    claim(i, i + len(s), t)
                    i = text.find(s, i + len(s))
        for off, ln in lines:
            for a, b in self.kind_spans(ln):
                claim(off + a, off + b, "K")
        governing = None
        for off, ln in lines:
            for rx, t in _BLOCK_RE:
                m = rx.search(ln)
                # only the template's own words can open a block, never words inside a filled-in value
                if m and m.end() > m.start() and "K" in tags[off + m.start():off + m.end()]:
                    governing = t
                    break
            end = off + len(ln)
            if governing:
                claim(off, end, governing.lower())     # lower case = by heading rule, not by match
        # whitespace and punctuation left between claimed spans belong to the template
        for i, ch in enumerate(text):
            if tags[i] == "U" and not ch.isalnum():
                tags[i] = "K"
        return "".join(tags)


def read_rows(path: Path):
    if not path.exists():
        return
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def cycle_outputs(training: Path) -> dict:
    out: dict = defaultdict(list)
    for node in SITES + CYCLE_ONLY:
        for r in read_rows(training / f"{node}.jsonl"):
            segs = {ln.strip() for s in strings_in(r.get("output")) for ln in s.split("\n") if len(ln.strip()) >= 12}
            if segs and r.get("cycle_id"):
                out[r["cycle_id"]].append((node, sorted(segs, key=len, reverse=True)))
    return out


def summarise(shares: list[dict]) -> dict:
    n = len(shares)
    total = sum(s["len"] for s in shares)
    return {"rows": n, "median_chars": int(statistics.median(s["len"] for s in shares)),
            "median": {t: round(100 * statistics.median(s[t] / s["len"] for s in shares), 1) for t in TAGS},
            "pooled": {t: round(100 * sum(s[t] for s in shares) / total, 1) for t in TAGS},
            "pooled_by_heading_rule": round(100 * sum(s["by_heading"] for s in shares) / total, 1)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--data", required=True, help="Du's data directory (read only)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument("--now", type=float, default=None)
    ap.add_argument("--hand-rows", type=int, default=20)
    args = ap.parse_args(argv)
    data, out = Path(args.data), Path(args.out)
    if out.resolve().is_relative_to(data.resolve()):
        ap.error("--out must not be inside --data")
    out.mkdir(parents=True, exist_ok=True)
    now = args.now or time.time()
    tagger = Tagger(code_literals(Path(args.repo), not args.no_git), authored_strings(data / "identity"))
    cycles = cycle_outputs(data / "training")
    rng = random.Random(5744)
    report: dict = {}
    unmatched: dict = {}
    samples: dict = defaultdict(list)
    for site in SITES:
        recent, monthly, leftovers = [], defaultdict(list), Counter()
        for r in read_rows(data / "training" / f"{site}.jsonl"):
            raw = (r.get("raw_input") or "").strip()
            present = [raw] + [ln.strip() for ln in raw.split("\n")] if raw else []
            recalled = []
            for node, segs in cycles.get(r.get("cycle_id"), ()):
                if node != site:
                    (recalled if node == "recall" else present).extend(segs)
            present = sorted({s for s in present if len(s) >= 12}, key=len, reverse=True)
            counts: Counter = Counter()
            parts = []
            for field in ("system_prompt", "user_prompt"):
                text = r.get(field) or ""
                tags = tagger.tag(text, present, recalled)
                counts.update(tags.upper())
                counts["by_heading"] += tags.count("h") + tags.count("w")
                parts.append((field, text, tags))
                for m in re.finditer("U(?:K{0,3}U)*", tags):
                    for ln in text[m.start():m.end()].split("\n"):
                        if ln.strip():
                            leftovers[ln.strip()] += len(ln)
            total = sum(counts.values())
            if not total:
                continue
            total -= counts["by_heading"]
            share = {"len": total, "by_heading": counts["by_heading"], **{t: counts[t] for t in TAGS}}
            monthly[time.strftime("%Y-%m", time.localtime(r["ts"]))].append(share)
            if r["ts"] >= now - 30 * 86400:
                recent.append(share)
                samples[site].append(parts)
        if not monthly:
            continue
        report[site] = {"last_30_days": summarise(recent) if recent else None,
                        "by_month": {m: summarise(v) for m, v in sorted(monthly.items())}}
        unmatched[site] = leftovers.most_common(40)
        print(site, json.dumps(report[site]["last_30_days"]), flush=True)

    # hand-read sample: the same number of last-30-day rows from each site, tags shown inline
    per = max(1, args.hand_rows // max(1, len(samples)))
    extra = args.hand_rows - per * len(samples)
    hand = []
    for i, (site, rows) in enumerate(samples.items()):
        for n, parts in enumerate(rng.sample(rows, min(len(rows), per + (1 if i < extra else 0)))):
            hand.append(f"===== {site} row {n + 1}")
            for field, text, tags in parts:
                hand.append(f"--- {field}")
                for m in re.finditer(r"(.)\1*", tags, re.S):
                    hand.append(f"[{m.group(1)}] {text[m.start():m.end()]!r}")
    (out / "hand_rows.txt").write_text("\n".join(hand), encoding="utf-8")
    (out / "unmatched.json").write_text(json.dumps(unmatched, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
