"""Prompt writer lab, Phase 0 (J-4904, plan prompt_writer_llm, D-1012): harness + fidelity checker on STUB models only.

LAB-ONLY. This file never calls a real model. There is no HTTP code in it, and any model object that carries a base
URL or port in Du's range (:11433..:11442) is refused (`assert_stub`). Phase 1 (real models, Du stopped, inside the MoE
seat benchmark as Prong C) is a separate later job and must add its own adapter behind the du_prompt_benchmark_suite
safety gates. Results move no seat and change no prompt.

What is here
  - the WRITER meta-prompt (fixed text, hash logged next to every result row; registered in docs/prompt_registry.jsonl)
  - arms: control, scripted one-part-at-a-time ablation, selector only (model selector + embedding-relevance baseline),
    writer x reader matrix
  - the fidelity checker (entities, numbers, places in a rewrite must appear in the input parts)
  - scoring: gold-bank accuracy vs majority baseline with constant-answer collapse check, JSON validity,
    first-three-word reuse, similarity to the last 5 thoughts, between-sample variance beside every win-rate
  - a blind, order-randomised pairwise judge slot that must be a third family
  - `propose-growth`: a COPY of the fixture bank grown from data/idle_prompt_samples.jsonl (live fixture never edited)

Usage
  python scripts/prompt_writer_lab.py dry-run [--n 5] [--out PATH]
  python scripts/prompt_writer_lab.py propose-growth [--out PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
FIXTURES_PATH = ROOT / "data" / "lab" / "du_benchmark_fixtures_p0.json"
SAMPLES_PATH = ROOT / "data" / "idle_prompt_samples.jsonl"
GROWN_PATH = ROOT / "data" / "lab" / "du_benchmark_fixtures_p0_grown_J-4904.json"
DU_PORTS = {str(p) for p in range(11433, 11445)}

WRITER_TEMPERATURE = 0.3
DEFAULT_N = 5
SELECT_K = 4

# The writer meta-prompt. Fixed text; any edit changes the hash and must be re-registered (prompt_registry.py set).
WRITER_META_PROMPT = (
    "I am writing the prompt that I will be given later. Below are the task I will be doing and the candidate parts I "
    "may be given. Write the prompt as one piece of text addressed to me in the first person. Use only what the parts "
    "say. Do not add any name, number, place or fact that is not in the parts. Keep every named thing, number and "
    "place exactly as the parts give it. Leave out whatever does not help the task. Output the prompt text only."
)
META_PROMPT_HASH = hashlib.sha1(WRITER_META_PROMPT.encode("utf-8")).hexdigest()[:12]

TASK_SPECS = {
    "P-0022": "An idle thought: one short first-person thought that follows from where I am and what I am holding.",
    "P-0035": "Deliberation pass 3: weigh the options I have laid out and say which I choose and why.",
    "P-0038": "Commitment scan: list any commitment I have made in the text and say whether it is kept.",
    "P-0039": "Condensed commitment scan: the same job as the commitment scan, in fewer words.",
}
GOLD_PROMPTS = ("P-0035", "P-0038", "P-0039")  # structured prompts with Stage-B gold banks (labels live elsewhere)
DRY_RUN_FIXTURES = ("P-0022", "P-0035", "P-0038")


# ---------------------------------------------------------------- safety
def assert_stub(model) -> None:
    """Refuse anything that is not a stub, or that points at Du's ports."""
    if not getattr(model, "is_stub", False):
        raise SystemExit("BLOCKED: Phase 0 runs stub models only (J-4904). Real models are Phase 1.")
    url = str(getattr(model, "base_url", "") or "")
    for p in DU_PORTS:
        if f":{p}" in url:
            raise SystemExit(f"BLOCKED: model points at Du port :{p}.")


# ---------------------------------------------------------------- text helpers
_TOK = re.compile(r"[A-Za-z][A-Za-z'’-]*|\d+(?:[.,:]\d+)*")


def tokens(text: str) -> list[str]:
    return _TOK.findall(text or "")


def _hvec(text: str, dim: int = 256) -> list[float]:
    """Hashed bag-of-words vector: the cheap embedding-relevance baseline (no model)."""
    v = [0.0] * dim
    for t in tokens(text):
        t = t.lower()
        if len(t) < 3:
            continue
        v[int(hashlib.md5(t.encode()).hexdigest(), 16) % dim] += 1.0
    return v


def cosine(a: list[float], b: list[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return 0.0 if not na or not nb else sum(x * y for x, y in zip(a, b)) / (na * nb)


def seeded(*bits) -> random.Random:
    return random.Random(int(hashlib.sha1("|".join(map(str, bits)).encode()).hexdigest()[:12], 16))


# ---------------------------------------------------------------- fidelity checker
_COMMON = set(
    """a an the and or but if so then than that this these those there here it its is are was were be been am i me my mine
    we our you your yours he she him her his hers they them their what which who whom whose where when why how not no yes
    do does did done to of in on at by for with from as into over under up down out off about after before while because
    write use keep leave output below above each every any some all one only just now right still even also very more
    most much many such own same too can could should would may might will shall must let say said tell think thought
    something nothing someone no one something""".split()
)
_NUMWORDS = set("one two three four five six seven eight nine ten eleven twelve hundred thousand million".split())
PLACE_LEXICON = set(
    """garden study kitchen house room cellar attic library hall yard field forest wood woods river lake sea shore beach
    hill mountain valley road street village town city bridge shed barn cupboard cat hole porch roof window door
    courtyard pond meadow cave harbour harbor market church school office hallway bedroom""".split()
)


def _norm(w: str) -> str:
    w = w.lower().strip("'’-")
    if w.endswith("'s") or w.endswith("’s"):
        w = w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w


def extract_facts(text: str) -> dict:
    """Named entities (capitalised, not a common word), numbers (digits and number words), places (lexicon)."""
    toks = tokens(text)
    ents, nums, places = set(), set(), set()
    for t in toks:
        if t[0].isdigit():
            nums.add(t)
            continue
        n = _norm(t)
        if n in _NUMWORDS:
            nums.add(n)
        if n in PLACE_LEXICON:
            places.add(n)
        if t[0].isupper() and t.lower() not in _COMMON and n not in PLACE_LEXICON:
            ents.add(n)
    for q in re.findall(r"['\"‘“]([A-Z][^'\"’”]{2,60})['\"’”]", text or ""):
        for t in tokens(q):
            if t[0].isupper() and t.lower() not in _COMMON:
                ents.add(_norm(t))
    return {"entities": ents, "numbers": nums, "places": places}


def check_fidelity(rewrite: str, input_text: str) -> dict:
    """Every entity, number and place in `rewrite` must appear in `input_text` (task spec + candidate parts)."""
    out, src = extract_facts(rewrite), extract_facts(input_text)
    src_words = {_norm(t) for t in tokens(input_text)}
    invented = {}
    for kind in ("entities", "numbers", "places"):
        miss = sorted(x for x in out[kind] if x not in src[kind] and x not in src_words)
        if miss:
            invented[kind] = miss
    return {"ok": not invented, "invented": invented}


def fidelity_failure_rate(rows: list[dict]) -> float:
    return round(sum(1 for r in rows if not r["ok"]) / len(rows), 4) if rows else 0.0


# ---------------------------------------------------------------- scoring
def out_text(x) -> str:
    """Stored baseline outputs may be dicts or None; the lab scores text."""
    return x if isinstance(x, str) else ("" if x is None else json.dumps(x, sort_keys=True))


def answer_class(output: str) -> str:
    try:
        o = json.loads(output)
        if isinstance(o, dict):
            for k in ("label", "verdict", "answer", "decision", "class"):
                if k in o:
                    return str(o[k]).strip().lower()
    except Exception:
        pass
    w = tokens(output)
    return w[0].lower() if w else ""


def json_valid(output: str) -> bool:
    try:
        json.loads(output)
        return True
    except Exception:
        return False


def gold_accuracy(preds: list[str], gold: list[str]) -> dict:
    n = len(gold)
    if not n:
        return {"n": 0}
    acc = sum(p == g for p, g in zip(preds, gold)) / n
    maj_class, maj_n = Counter(gold).most_common(1)[0]
    base = maj_n / n
    distinct = len(set(preds))
    collapsed = distinct <= 1 and len(set(gold)) > 1
    return {"n": n, "accuracy": round(acc, 4), "majority_class": maj_class, "majority_baseline": round(base, 4),
            "beats_majority": acc > base and not collapsed, "constant_answer_collapse": collapsed,
            "distinct_answers": distinct}


def first3(text: str) -> str:
    return " ".join(w.lower() for w in tokens(text)[:3])


def first_three_reuse(outputs: list[str]) -> float:
    keys = [first3(o) for o in outputs]
    c = Counter(keys)
    return round(sum(1 for k in keys if c[k] > 1) / len(keys), 4) if keys else 0.0


def sim_to_recent(output: str, recents: list[str], k: int = 5) -> float:
    v = _hvec(output)
    sims = [cosine(v, _hvec(r)) for r in recents[-k:]]
    return round(max(sims), 4) if sims else 0.0


def spread(xs: list[float]) -> float:
    return round(statistics.pvariance(xs), 6) if len(xs) > 1 else 0.0


def check_judge_family(judge, writer, reader) -> None:
    fams = {getattr(writer, "family", None), getattr(reader, "family", None)}
    if getattr(judge, "family", None) in fams:
        raise ValueError(f"judge family {judge.family!r} must be a third family, not writer/reader {sorted(fams)}")


def pairwise(judge, a: str, b: str, rng: random.Random) -> dict:
    """Blind and order-randomised: the judge sees X/Y only; the mapping back is kept here."""
    flip = rng.random() < 0.5
    x, y = (b, a) if flip else (a, b)
    pick = judge.prefer(x, y)  # "X" or "Y"
    a_wins = (pick == "Y") if flip else (pick == "X")
    return {"a_wins": a_wins, "order": "BA" if flip else "AB"}


# ---------------------------------------------------------------- stub models
class StubModel:
    """Deterministic stand-in. `family` is the model family; `quirk` bends behaviour for the checks."""
    is_stub = True
    base_url = "stub://none"

    def __init__(self, family: str, quirk: str = ""):
        self.family, self.quirk = family, quirk

    def write(self, meta: str, task: str, parts: list[str], sample: int) -> str:
        r = seeded(self.family, task, sample, "w")
        kept = [p for p in parts if r.random() > 0.15] or parts[:1]
        body = " ".join(kept)
        text = f"I am doing this: {task} I have these in front of me. {body}"
        if self.quirk == "inventing":
            text += " I recall that Zanzibar had 47 lanterns near the harbour."
        return text

    def select(self, task: str, parts: list[str], k: int, sample: int) -> list[int]:
        r = seeded(self.family, task, sample, "s")
        return sorted(r.sample(range(len(parts)), min(k, len(parts))))

    def read(self, prompt: str, sample: int, prompt_id: str) -> str:
        if self.quirk == "constant":
            return json.dumps({"label": "yes"})
        r = seeded(self.family, prompt, sample, "r")
        if prompt_id in GOLD_PROMPTS:
            return json.dumps({"label": r.choice(["yes", "no"])})
        words = [t for t in tokens(prompt) if len(t) > 3]
        return " ".join(r.sample(words, min(len(words), 12))) if words else "quiet"

    def prefer(self, x: str, y: str) -> str:
        return "X" if len(set(tokens(x))) >= len(set(tokens(y))) else "Y"


# ---------------------------------------------------------------- fixtures
def load_samples(path: Path = SAMPLES_PATH) -> dict[str, dict]:
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except Exception:
                continue
            out[r.get("cycle", "")] = r
    return out


def fixture_parts(fx: dict, samples: dict[str, dict]) -> list[str]:
    s = samples.get(fx.get("cycle_id", ""))
    if fx["prompt_id"] == "P-0022" and s and s.get("parts"):
        return list(s["parts"])
    return [p for p in re.split(r"\n\s*\n", fx["user_prompt"]) if p.strip()]


def gold_for(fx: dict) -> tuple[str, bool]:
    """(label, synthetic). Phase 0 has no Stage-B bank wired; a synthetic label keeps the scoring path exercised."""
    if fx.get("gold_label") is not None:
        return str(fx["gold_label"]).lower(), False
    return ("yes" if int(hashlib.sha1(fx["fixture_id"].encode()).hexdigest()[:4], 16) % 2 else "no"), True


def pick_fixtures(path: Path = FIXTURES_PATH) -> list[dict]:
    fx = json.loads(path.read_text(encoding="utf-8"))["fixtures"]
    return [next(f for f in fx if f["prompt_id"] == pid) for pid in DRY_RUN_FIXTURES]


def recents_for(fixtures: list[dict], fx: dict) -> list[str]:
    return [out_text(f.get("baseline_output")) for f in fixtures if f is not fx and f["prompt_id"] == fx["prompt_id"]][-5:]


# ---------------------------------------------------------------- arms
def control_scores(fixtures: list[dict]) -> dict:
    """Frozen: control output is the stored baseline_output, so the score is a pure function of the fixtures."""
    outs = [out_text(f.get("baseline_output")) for f in fixtures]
    gold_rows = [(answer_class(o), gold_for(f)[0]) for f, o in zip(fixtures, outs) if f["prompt_id"] in GOLD_PROMPTS]
    return {
        "arm": "control", "meta_prompt_hash": None, "n_fixtures": len(fixtures),
        "json_valid": round(sum(map(json_valid, outs)) / len(outs), 4) if outs else 0.0,
        "first_three_reuse": first_three_reuse(outs),
        "sim_recent_mean": round(statistics.mean(sim_to_recent(o, recents_for(fixtures, f)) for f, o in zip(fixtures, outs)), 4),
        "gold": gold_accuracy([p for p, _ in gold_rows], [g for _, g in gold_rows]),
    }


def ablation_arm(fx: dict, parts: list[str], reader: StubModel) -> list[dict]:
    rows = []
    for i in range(len(parts)):
        kept = parts[:i] + parts[i + 1:]
        rows.append({"arm": "ablation", "fixture": fx["fixture_id"], "dropped_part": i,
                     "output": reader.read("\n\n".join(kept), 0, fx["prompt_id"])})
    return rows


def selector_arms(fx: dict, parts: list[str], selector: StubModel, reader: StubModel, sample: int) -> list[dict]:
    task = TASK_SPECS.get(fx["prompt_id"], "")
    rel = sorted(range(len(parts)), key=lambda i: -cosine(_hvec(task), _hvec(parts[i])))[:SELECT_K]
    arms = {"selector_model": selector.select(task, parts, SELECT_K, sample), "selector_embed": sorted(rel)}
    return [{"arm": a, "fixture": fx["fixture_id"], "picked": idx, "n_parts_text_changed": 0,
             "output": reader.read("\n\n".join(parts[i] for i in idx), sample, fx["prompt_id"])}
            for a, idx in arms.items()]


def matrix_cell(fixtures, samples, writer, reader, judge, n) -> dict:
    check_judge_family(judge, writer, reader)
    for m in (writer, reader, judge):
        assert_stub(m)
    fid_rows, outs, wins_per_sample, gold_p, gold_g = [], [], [[] for _ in range(n)], [], []
    for fx in fixtures:
        parts = fixture_parts(fx, samples)
        task = TASK_SPECS.get(fx["prompt_id"], "")
        src = task + "\n" + "\n".join(parts)
        control_out = out_text(fx.get("baseline_output"))
        for s in range(n):
            prompt = writer.write(WRITER_META_PROMPT, task, parts, s)
            fid = check_fidelity(prompt, src)
            fid_rows.append({**fid, "fixture": fx["fixture_id"], "sample": s, "meta_prompt_hash": META_PROMPT_HASH})
            out = reader.read(prompt, s, fx["prompt_id"])
            outs.append(out)
            wins_per_sample[s].append(pairwise(judge, out, control_out, seeded(fx["fixture_id"], s, "order"))["a_wins"])
            if fx["prompt_id"] in GOLD_PROMPTS:
                gold_p.append(answer_class(out))
                gold_g.append(gold_for(fx)[0])
    win_by_sample = [round(sum(w) / len(w), 4) for w in wins_per_sample]
    return {
        "writer": writer.family, "reader": reader.family, "judge": judge.family, "n": n,
        "meta_prompt_hash": META_PROMPT_HASH,
        "fidelity_failure_rate": fidelity_failure_rate(fid_rows),
        "fidelity_over_10pct_defeater": fidelity_failure_rate(fid_rows) > 0.10,
        "win_rate_vs_control": round(statistics.mean(win_by_sample), 4),
        "win_rate_between_sample_variance": spread(win_by_sample),
        "json_valid": round(sum(map(json_valid, outs)) / len(outs), 4),
        "first_three_reuse": first_three_reuse(outs),
        "gold": gold_accuracy(gold_p, gold_g),
    }


# ---------------------------------------------------------------- dry run
def run_dry(n: int = DEFAULT_N) -> dict:
    fixtures = pick_fixtures()
    samples = load_samples()
    qwen, gemma, mistral = StubModel("qwen"), StubModel("gemma"), StubModel("mistral")
    inventor = StubModel("qwen", quirk="inventing")
    res = {"phase": 0, "stub_only": True, "meta_prompt_hash": META_PROMPT_HASH, "fixtures": [f["fixture_id"] for f in fixtures],
           "synthetic_gold": True, "control": control_scores(fixtures)}
    res["ablation_rows"] = sum(len(ablation_arm(f, fixture_parts(f, samples), qwen)) for f in fixtures)
    res["selector_rows"] = sum(len(selector_arms(f, fixture_parts(f, samples), qwen, qwen, 0)) for f in fixtures)
    res["matrix"] = [matrix_cell(fixtures, samples, w, r, mistral if {w.family, r.family} != {"mistral"} else gemma, n)
                     for w, r in ((qwen, qwen), (qwen, gemma), (gemma, qwen), (gemma, gemma))
                     if mistral.family not in (w.family, r.family)]
    res["planted_inventing_writer"] = matrix_cell(fixtures, samples, inventor, qwen, mistral, n)
    return res


def propose_growth(out: Path = GROWN_PATH, samples_path: Path = SAMPLES_PATH, fixtures_path: Path = FIXTURES_PATH) -> dict:
    """Write a COPY of the fixture bank with idle-sample rows not already in it added as P-0022 fixtures."""
    bank = json.loads(fixtures_path.read_text(encoding="utf-8"))
    have = {f.get("cycle_id") for f in bank["fixtures"]}
    added = 0
    for cyc, s in load_samples(samples_path).items():
        if cyc in have or not s.get("parts"):
            continue
        body = "\n\n".join(s["parts"])
        bank["fixtures"].append({
            "fixture_id": f"P-0022_grow_{cyc[:8]}", "prompt_id": "P-0022", "archetype": "A5_voice_imagination_prose",
            "regime": "grown_from_samples", "source_file": "data/idle_prompt_samples.jsonl", "ts": s.get("ts"),
            "cycle_id": cyc, "labels": s.get("labels", []), "trigger": s.get("trigger", []),
            "user_prompt": body, "prompt_chars": len(body), "baseline_output": None,
            "sha1": hashlib.sha1(body.encode("utf-8")).hexdigest()[:12]})
        added += 1
    bank["fixture_count"] = len(bank["fixtures"])
    bank["grown_by"] = "J-4904 propose-growth (copy; live fixture file untouched)"
    out.write_text(json.dumps(bank, ensure_ascii=False), encoding="utf-8")
    return {"out": str(out), "added": added, "total": bank["fixture_count"], "note": "grown rows have no baseline_output; "
            "control outputs for them need a Phase 1 run"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dry-run")
    d.add_argument("--n", type=int, default=DEFAULT_N)
    d.add_argument("--out")
    g = sub.add_parser("propose-growth")
    g.add_argument("--out", default=str(GROWN_PATH))
    a = ap.parse_args()
    if a.cmd == "dry-run":
        r = run_dry(a.n)
        if a.out:
            Path(a.out).write_text(json.dumps(r, indent=1), encoding="utf-8")
        for c in r["matrix"] + [r["planted_inventing_writer"]]:
            print(f"{c['writer']}x{c['reader']} judge={c['judge']} fid_fail={c['fidelity_failure_rate']} "
                  f"win={c['win_rate_vs_control']} var={c['win_rate_between_sample_variance']}")
    else:
        print(json.dumps(propose_growth(Path(a.out))))


if __name__ == "__main__":
    main()
