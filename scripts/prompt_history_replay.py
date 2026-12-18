"""J-5746: Level 1 of docs/reviews/prompt_vs_history_design_J-5527.md, the swapped-parts replay. Run 2026-12-14.

Sites reflection, executive, voice. Arms: 1 real kind text + own history (the stored prompts verbatim), 2 real +
donor, 3 neutral + own, 4 neutral + donor, ctrl (positive control: another row's present input). 3 samples each.
Neutral kind text and the judge prompt are the fixed files in docs/lab/J-5746_data/. No live builder changes and no
block is shortened: blocks are moved whole.

Stages (RUN FROM A THROWAWAY WORKTREE; prompts and outputs go to --work, default <live>/data/_lab/J-5746):
    python scripts/prompt_history_replay.py prepare --census <report.json of the Level 0 census>   # no model calls
    python scripts/prompt_history_replay.py generate                      # MODEL CALLS, hot lane, Du down
    python scripts/prompt_history_replay.py judge --judge-url U --judge-model M    # MODEL CALLS, another family
    python scripts/prompt_history_replay.py analyse                       # local embeddings only
`--reading newborn` needs --newborn <json: heading pattern -> the empty-store section text the code itself writes>;
prepare prints which patterns it needs. Arms 1, 3 and ctrl are shared by both readings.

A block is a section under one of the census heading rules. It is swapped whole, minus its trailing kind-only lines.
History outside any history section stays; `prepare` reports the share of history characters actually swapped, and
that share must be read before any result.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import random
import sys
import time
from collections import Counter
from pathlib import Path

_TREE = Path(__file__).resolve().parent.parent
_LAB = _TREE / "docs" / "lab" / "J-5746_data"
SITES = ("reflection", "executive", "voice")
ARMS = ("1", "2", "3", "4", "ctrl")
SAMPLES = 3
ROWS_PER_SITE = 60
DONOR_MIN_AGE_S = 60 * 86400
CENSUS_BAR_U = 10.0
OUTPUT_FIELD = {"reflection": "draft", "executive": "synthesis", "voice": "final"}
DECISIONS = {"reflection": ("confidence",), "executive": ("should_respond", "response_type"), "voice": ()}


# ---------------------------------------------------------------- blocks

def split_sections(text: str, tags: str, block_res: list) -> list[dict]:
    """[{key, pattern, cls, lines: [(line, linetags)], tail: [...]}] -- joining lines+tail of all sections with
    newlines gives the text back. `key` is (heading pattern, occurrence); the preamble has pattern ''."""
    pairs, pos = [], 0
    for line in text.split("\n"):
        pairs.append((line, tags[pos:pos + len(line)]))
        pos += len(line) + 1
    sections = [{"pattern": "", "lines": []}]
    for line, lt in pairs:
        for rx, _ in block_res:
            m = rx.search(line)
            if m and m.end() > m.start() and "K" in lt[m.start():m.end()]:
                sections.append({"pattern": rx.pattern, "lines": []})
                break
        sections[-1]["lines"].append((line, lt))
    seen: Counter = Counter()
    for s in sections:
        s["key"] = (s["pattern"], seen[s["pattern"]])
        seen[s["pattern"]] += 1
        cut = len(s["lines"])
        while cut and set(s["lines"][cut - 1][1]) <= {"K"}:
            cut -= 1
        s["lines"], s["tail"] = s["lines"][:cut], s["lines"][cut:]
        chars = Counter(c.upper() for _, lt in s["lines"] for c in lt if c.upper() in "AHW")
        s["cls"] = chars.most_common(1)[0][0] if chars else "K"
    return [s for s in sections if s["lines"] or s["tail"]]


def join_sections(sections: list[dict]) -> str:
    return "\n".join(line for s in sections for line, _ in s["lines"] + s["tail"])


def swap(own: list[dict], donor: list[dict], cls: str, newborn: "dict | None" = None) -> tuple[list[dict], dict]:
    """Replace each `cls` section of `own` by the donor's section under the same key (or by the newborn text for its
    heading). No donor section: the block is left out, and counted."""
    by_key = {s["key"]: s for s in donor if s["cls"] == cls}
    out, stats = [], {"swapped": 0, "left_out": 0, "chars_swapped": 0, "chars_total": 0}
    for s in own:
        out_s = s
        stats["chars_total"] += sum(1 for _, lt in s["lines"] for c in lt if c.upper() == cls)
        if s["cls"] == cls and s["pattern"]:
            if newborn is not None:
                text = newborn[s["pattern"]]
                lines = [(ln, "H" * len(ln)) for ln in text.split("\n")] if text else []
            else:
                d = by_key.get(s["key"])
                lines = d["lines"] if d else []
            out_s = dict(s, lines=lines)
            stats["swapped" if lines else "left_out"] += 1
            stats["chars_swapped"] += sum(1 for _, lt in s["lines"] for c in lt if c.upper() == cls)
        out.append(out_s)
    return out, stats


def neutralise(site: str, system: list[dict], user: list[dict], neutral: dict) -> tuple[str, str]:
    """Neutral kind text: the fixed task/format prompt, authored lines kept, every other line that holds any
    non-kind character kept verbatim under a plain label. Lines that are kind text only are dropped."""
    facts: list[str] = []
    blocks: list[str] = []
    for s in system + user:
        kept = []
        for line, lt in s["lines"] + s["tail"]:
            kinds = {c.upper() for c in lt} - {"K"}
            if not kinds or not line.strip():
                continue
            if kinds == {"A"}:
                if line not in facts:
                    facts.append(line)
            else:
                kept.append(line)
        if kept:
            label = neutral["labels"].get(s["pattern"]) or neutral["default_labels"]["W" if s["cls"] == "W" else "H"]
            blocks.append(label + ":\n" + "\n".join(kept))
    head = neutral["system"][site]
    if facts:
        head += "\n\n" + neutral["facts_label"] + ":\n" + "\n".join(facts)
    return head, "\n\n".join(blocks)


def build_arms(site: str, own: dict, donor: dict, other: dict, neutral: dict, newborn: "dict | None") -> tuple:
    """own/donor/other are {"system": sections, "user": sections}. -> ({arm: (system, user)}, swap stats)."""
    swapped, total = {}, Counter()
    for f in ("system", "user"):
        swapped[f], st = swap(own[f], donor[f], "H", newborn)
        total.update(st)
    ctrl = {f: swap(own[f], other[f], "W")[0] for f in ("system", "user")}
    arms = {"1": (join_sections(own["system"]), join_sections(own["user"])),
            "2": (join_sections(swapped["system"]), join_sections(swapped["user"])),
            "3": neutralise(site, own["system"], own["user"], neutral),
            "4": neutralise(site, swapped["system"], swapped["user"], neutral),
            "ctrl": (join_sections(ctrl["system"]), join_sections(ctrl["user"]))}
    return arms, dict(total)


def pick_rows(rows: list[dict], now: float, n: int, rng: random.Random) -> list[tuple]:
    """(row, donor, other): rows from the last 30 days; donor = same input type at least 60 days earlier; other =
    a different recent row of the same input type (positive control)."""
    recent = [r for r in rows if r.get("ts", 0) >= now - 30 * 86400 and r.get("user_prompt")]
    rng.shuffle(recent)
    out = []
    for r in recent:
        kind = r.get("input_type")
        donors = [d for d in rows if d.get("input_type") == kind and d.get("ts", 0) <= r["ts"] - DONOR_MIN_AGE_S]
        others = [o for o in recent if o.get("input_type") == kind and o.get("raw_input") != r.get("raw_input")]
        if donors and others:
            out.append((r, rng.choice(donors), rng.choice(others)))
        if len(out) >= n:
            break
    return out


# ---------------------------------------------------------------- stages

def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def append(path: Path, row: dict) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def census_passes(report: dict) -> list[str]:
    bad = []
    for site in SITES:
        last = (report.get(site) or {}).get("last_30_days")
        if not last:
            bad.append(f"{site}: no last-30-day figures")
        elif last["pooled"]["U"] >= CENSUS_BAR_U:
            bad.append(f"{site}: unattributed {last['pooled']['U']}% >= {CENSUS_BAR_U}%")
    return bad


def prepare(args) -> int:
    bad = census_passes(json.loads(Path(args.census).read_text(encoding="utf-8")))
    if bad:
        raise SystemExit("REFUSED, Level 0 gate: " + "; ".join(bad))
    sys.path.insert(0, str(_TREE / "scripts"))
    import prompt_composition_census as census
    data = Path(args.data)
    neutral = json.loads((_LAB / "neutral_kind.json").read_text(encoding="utf-8"))
    newborn = None
    if args.reading == "newborn":
        newborn = json.loads(Path(args.newborn).read_text(encoding="utf-8")) if args.newborn else {}
    tagger = census.Tagger(census.code_literals(_TREE, not args.no_git), census.authored_strings(data / "identity"))
    cycles = census.cycle_outputs(data / "training")

    def sections(site: str, row: dict) -> dict:
        raw = (row.get("raw_input") or "").strip()
        present = [raw] + raw.split("\n") if raw else []
        recalled: list = []
        for node, segs in cycles.get(row.get("cycle_id"), ()):
            if node != site:
                (recalled if node == "recall" else present).extend(segs)
        present = sorted({s.strip() for s in present if len(s.strip()) >= 12}, key=len, reverse=True)
        return {f: split_sections(row.get(f + "_prompt") or "", tagger.tag(row.get(f + "_prompt") or "", present,
                                                                           recalled), census._BLOCK_RE)
                for f in ("system", "user")}

    now = args.now or time.time()
    out, need = [], set()
    for site in SITES:
        picked = pick_rows(list(census.read_rows(data / "training" / f"{site}.jsonl")), now, args.rows,
                           random.Random(5746))
        total: Counter = Counter()
        for i, (row, donor, other) in enumerate(picked):
            own, don, oth = sections(site, row), sections(site, donor), sections(site, other)
            if newborn is not None:
                need |= {s["pattern"] for f in own for s in own[f] if s["cls"] == "H" and s["pattern"]} - set(newborn)
                if need:
                    continue
            arms, stats = build_arms(site, own, don, oth, neutral, newborn)
            total.update(stats)
            out.append({"site": site, "row": i, "ts": row["ts"], "donor_ts": donor["ts"],
                        "input_type": row.get("input_type"), "arms": arms, "swap": stats})
        if not need:
            print(f"{site}: rows={len(picked)} history chars swapped="
                  f"{100 * total['chars_swapped'] / max(1, total['chars_total']):.1f}% blocks swapped={total['swapped']} "
                  f"left_out={total['left_out']}")
    if need:
        raise SystemExit("newborn reading needs --newborn text for these heading patterns:\n  " + "\n  ".join(sorted(need)))
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    with open(work / f"prepared_{args.reading}.jsonl", "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(out)} rows to {work}")
    return 0


def sample_key(site: str, row: int, arm: str, reading: str, sample: int) -> str:
    shared = arm in ("1", "3", "ctrl")     # the donor does not enter these: one set serves both readings
    return f"{site}|{row}|{arm}|{'any' if shared else reading}|{sample}"


def site_call(site: str):
    """The live node's lane, token ceiling and base temperature (mood bias left out, the same for every arm)."""
    import importlib
    from core import model_client
    from core.schema import NODE_REGISTRY, SERVE_CHAINS
    cls = getattr(importlib.import_module(f"nodes.{site}_node"), site.capitalize() + "Node")
    urls = SERVE_CHAINS[NODE_REGISTRY[site]["lane"]]

    async def call(system: str, user: str):
        return await model_client.call_node_json(urls, system, user, max_tokens=cls.max_tokens,
                                                 temperature=cls.base_temperature)
    return call


async def generate(args, calls: "dict | None" = None) -> int:
    work = Path(args.work)
    outputs = work / "outputs.jsonl"
    done = {r["key"] for r in read_jsonl(outputs) if not r.get("error")}
    calls = calls or {s: site_call(s) for s in SITES}
    n = errors = 0
    for item in read_jsonl(work / f"prepared_{args.reading}.jsonl"):
        for sample in range(SAMPLES):          # arms interleaved inside a row, so drift does not sit on one arm
            for arm in ARMS:
                key = sample_key(item["site"], item["row"], arm, args.reading, sample)
                if key in done:
                    continue
                system, user = item["arms"][arm]
                rec = {"key": key, "site": item["site"], "row": item["row"], "arm": arm, "sample": sample}
                try:
                    rec["output"] = await calls[item["site"]](system, user)
                except Exception as exc:
                    rec["error"] = repr(exc)
                    errors += 1
                append(outputs, rec)
                n += 1
        if errors > 20 and errors > n // 2:
            raise SystemExit(f"stopping: {errors} of {n} calls failed; is the hot lane up?")
    print(f"generated {n} calls, {errors} errors")
    return 0


def load_outputs(work: Path, reading: str) -> dict:
    """{(site, row): {arm: {sample: output dict}}} for one donor reading."""
    out: dict = {}
    for r in read_jsonl(work / "outputs.jsonl"):
        if r.get("error") or not isinstance(r.get("output"), dict):
            continue
        if r["key"] == sample_key(r["site"], r["row"], r["arm"], reading, r["sample"]):
            out.setdefault((r["site"], r["row"]), {}).setdefault(r["arm"], {})[r["sample"]] = r["output"]
    return out


def said(site: str, output: dict) -> str:
    return str(output.get(OUTPUT_FIELD[site]) or "")


async def judge(args, call=None) -> int:
    """Each output against the other two arm-1 samples of its row (arm 1 itself is the noise floor)."""
    system = (_LAB / "judge_prompt.txt").read_text(encoding="utf-8").strip()
    if call is None:
        from core import model_client

        async def call(s, u):
            return await model_client.call_node_json(args.judge_url, s, u, max_tokens=256, temperature=0.0,
                                                     model_override=args.judge_model)
    work = Path(args.work)
    path = work / f"judge_{args.reading}.jsonl"
    done = {r["key"] for r in read_jsonl(path) if r.get("same_writer") is not None}
    n = 0
    for (site, row), arms in sorted(load_outputs(work, args.reading).items()):
        base = arms.get("1", {})
        for arm, samples in sorted(arms.items()):
            for k, output in sorted(samples.items()):
                refs = [said(site, base[j]) for j in range(SAMPLES) if j != k and j in base][:2]
                key = sample_key(site, row, arm, args.reading, k)
                if len(refs) < 2 or key in done:
                    continue
                user = f"Sample A:\n{refs[0]}\n\nSample B:\n{refs[1]}\n\nThird piece:\n{said(site, output)}"
                try:
                    reply = await call(system, user)
                    verdict = reply.get("same_writer") if isinstance(reply, dict) else None
                except Exception as exc:
                    reply, verdict = repr(exc), None
                append(path, {"key": key, "site": site, "row": row, "arm": arm, "sample": k,
                              "judge_model": args.judge_model, "reply": reply,
                              "same_writer": verdict if isinstance(verdict, bool) else None})
                n += 1
    print(f"judged {n}")
    return 0


def cosine_distance(a, b) -> float:
    dot = sum(float(x) * float(y) for x, y in zip(a, b))
    na = math.sqrt(sum(float(x) ** 2 for x in a))
    nb = math.sqrt(sum(float(y) ** 2 for y in b))
    return 1.0 - dot / (na * nb) if na and nb else float("nan")


def bootstrap(values: list[float], rng: random.Random, n: int = 2000) -> "dict | None":
    if not values:
        return None
    means = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(n))
    return {"mean": round(sum(values) / len(values), 4), "lo": round(means[int(.025 * n)], 4),
            "hi": round(means[int(.975 * n)], 4), "rows": len(values)}


def _num(value) -> "float | None":
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def effects(outputs: dict, embed, site: str) -> dict:
    """Per row: distance of an arm from arm 1, leaving the same sample index out on both sides so arm 1 against
    itself is the noise floor. Effects are distance above that floor; interaction = d4 - d2 - d3 + d1."""
    per: dict = {k: [] for k in ("noise", "history", "kind", "both", "interaction", "control")}
    decisions: dict = {}
    for (s, _row), arms in sorted(outputs.items()):
        if s != site or len(arms.get("1", {})) < SAMPLES:
            continue
        def vec(o):                    # no words said (a silent decision): no vector, see distance()
            text = said(site, o)
            return embed(text) if text.strip() else None

        def distance(a, b):            # both silent = the same, one silent = nothing shared
            if a is None or b is None:
                return 0.0 if a is None and b is None else 1.0
            return cosine_distance(a, b)

        base = {k: vec(o) for k, o in arms["1"].items()}
        d = {}
        for arm, samples in arms.items():
            said_vecs = {k: vec(o) for k, o in samples.items()}
            vals = [distance(said_vecs[k], v) for k in samples for j, v in base.items() if j != k]
            d[arm] = sum(vals) / len(vals) if vals else None
            for field in DECISIONS[site]:
                if field != "confidence":
                    same = [o.get(field) == b.get(field) for k, o in samples.items()
                            for j, b in arms["1"].items() if j != k]
                    decisions.setdefault(f"{arm}.{field}", []).extend(same)
                else:
                    diff = [abs(x - y) for k, o in samples.items() for j, b in arms["1"].items() if j != k
                            for x, y in [(_num(o.get(field)), _num(b.get(field)))] if x is not None and y is not None]
                    decisions.setdefault(f"{arm}.{field}_gap", []).extend(diff)
        if any(d.get(a) is None for a in ARMS):
            continue
        per["noise"].append(d["1"])
        per["history"].append(d["2"] - d["1"])
        per["kind"].append(d["3"] - d["1"])
        per["both"].append(d["4"] - d["1"])
        per["interaction"].append(d["4"] - d["2"] - d["3"] + d["1"])
        per["control"].append(d["ctrl"] - d["1"])
    rng = random.Random(5746)
    res = {k: bootstrap(v, rng) for k, v in per.items()}
    res["positive_control_passes"] = bool(res["control"] and res["control"]["lo"] > 0)
    res["decision_agreement_with_arm1"] = {k: round(sum(v) / len(v), 3) for k, v in decisions.items() if v}
    return res


def analyse(args, embed=None) -> int:
    if embed is None:
        from core.memory.store import _embed as embed
    work = Path(args.work)
    outputs = load_outputs(work, args.reading)
    report = {}
    verdicts = read_jsonl(work / f"judge_{args.reading}.jsonl")
    for site in SITES:
        res = effects(outputs, embed, site)
        by_arm: dict = {}
        for v in verdicts:
            if v["site"] == site and v.get("same_writer") is not None:
                by_arm.setdefault(v["arm"], []).append(v["same_writer"])
        res["judge_same_writer"] = {a: f"{sum(x)}/{len(x)}" for a, x in sorted(by_arm.items())}
        if not res["positive_control_passes"]:
            res["read"] = "positive control failed: the measure is blind here, nothing else is read"
        report[site] = res
    (work / f"report_{args.reading}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps({s: {k: (v or {}).get("mean") if k != "positive_control_passes" else v
                          for k, v in r.items() if k in ("noise", "history", "kind", "interaction", "control",
                                                          "positive_control_passes")}
                      for s, r in report.items()}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stage", choices=("prepare", "generate", "judge", "analyse"))
    ap.add_argument("--reading", choices=("past", "newborn"), default="past")
    ap.add_argument("--live-root", default=r"C:\Nascence")
    ap.add_argument("--data", default="", help="Du's data directory, read only")
    ap.add_argument("--work", default="")
    ap.add_argument("--census", default="", help="report.json of scripts/prompt_composition_census.py")
    ap.add_argument("--newborn", default="")
    ap.add_argument("--rows", type=int, default=ROWS_PER_SITE)
    ap.add_argument("--now", type=float, default=None)
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument("--judge-url", default="")
    ap.add_argument("--judge-model", default="")
    args = ap.parse_args(argv)
    live = Path(args.live_root)
    args.data = args.data or str(live / "data")
    args.work = args.work or str(live / "data" / "_lab" / "J-5746")
    if args.stage == "prepare":
        if not args.census:
            ap.error("prepare needs --census (the Level 0 gate)")
        return prepare(args)
    if args.stage == "judge" and not (args.judge_url and args.judge_model):
        ap.error("judge needs --judge-url and --judge-model (a model family other than the writer's)")

    tree_data = (_TREE / "data").resolve()
    if _TREE == live.resolve() or (live / "data").resolve() in [tree_data, *tree_data.parents]:
        raise SystemExit("REFUSED: run this stage from a throwaway worktree, not the live tree.")
    os.environ["NASCENCE_ROOT"] = str(live)
    sys.path.insert(0, str(_TREE))
    import core
    assert str(_TREE).lower() in core.__file__.lower(), f"core resolved outside this tree: {core.__file__}"
    if args.stage == "analyse":
        return analyse(args)
    sys.path.insert(0, str(_TREE / "scripts"))
    import _du_up
    if _du_up.du_is_up(live / "data" / "sleep_pressure_log.jsonl"):
        raise SystemExit("REFUSED: Du is up (fresh heartbeat). This stage makes model calls on his lanes.")
    sys.path.append(r"C:\Users\USER\.claude\skills\job-queue")
    import lab_env
    with lab_env.isolate(db="empty", telemetry=True, needs=("gpu",) if args.stage == "generate" else ("cpu",)):
        return asyncio.run(generate(args) if args.stage == "generate" else judge(args))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
