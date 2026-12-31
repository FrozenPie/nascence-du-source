"""Prompt writer lab, Phase 1 adapter, Prong C of the MoE seat benchmark (J-5287, plan prompt_writer_llm, D-1012).

LAB-ONLY and OFFLINE. Building and testing this file calls no model: every test here passes a stub `caller`. The real
run is a later lab job that needs Du DOWN and follows J-5033; every score it produces is labelled `inferred`.
Results move no seat and change no prompt. No text that reaches a model is cut: whole parts, whole task, whole prompts.

What it adds on top of scripts/prompt_writer_lab.py (Phase 0, stub-only)
  - `AdapterModel`: a real-model wrapper (family, model name, base_url, backend) whose write / select / read / prefer
    go through `call_endpoint` from scripts/du_prompt_benchmark_suite.py (the pinned-settings caller, same as Prong A).
  - the safety gates: Du's ports :11433..:11442 are refused ALWAYS (a spare port, or a llama-server on one, is needed);
    unless `cpu_spare_port` is set, `assert_execution_permitted` of the suite runs too (needs --confirm-du-down and
    no live Du signal). Both are checked before any model is called.
  - arms 0..3 on P-0022, P-0035, P-0038, P-0039 for the models the benchmark has loaded: control (frozen), scripted
    one-part ablation, selector only (model selector and the embedding baseline), writer x reader matrix.
  - the fidelity checker on every written prompt (D-1012 defeater: over 10 percent drops the writer arms).
  - a blind, order-randomised pairwise judge from a THIRD family; an unparseable verdict is a tie, never a win.
  - resume: every successful call is appended to a journal; a stopped run started again with the same --journal replays
    those calls and only pays for the rest (failed calls are not journaled, so they are tried again).
  - degenerate arms are not run: a one-part fixture has no ablation or selector arm, and the selector picks fewer parts
    than the fixture has (both are listed in `skipped_arms` / `picked_k`).
  - between-sample variance beside every win-rate, wall seconds and tokens per proposal, failed calls counted and
    excluded (never scored as a loss).

Usage (real run only by the later lab job, Du stopped)
  python scripts/prompt_writer_adapter.py status
  python scripts/prompt_writer_adapter.py run --models models.json --confirm-du-down [--cpu-spare-port] [--n 5] [--out PATH] [--journal PATH]
  models.json: [{"family": "qwen", "model": "qwen3.5:9b", "base_url": "http://127.0.0.1:11455", "backend": "ollama"}, ...]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prompt_writer_lab as lab  # noqa: E402
import du_prompt_benchmark_suite as suite  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = lab.ROOT
OUT_DIR = ROOT / "data" / "lab" / "prompt_writer"
TARGETS = ("P-0022", "P-0035", "P-0038", "P-0039")
CONFIDENCE = "inferred"
WRITE_NUM_PREDICT = 1200   # generation cap on what the model produces, not a cut of any input
READ_NUM_PREDICT = 350
JUDGE_NUM_PREDICT = 8
NUM_CTX = 24576            # the hot-lane window; the whole prompt must fit, the prompt is never trimmed

SELECTOR_SYSTEM = (
    "I am choosing which candidate parts to be given for a task. I answer with JSON only, in the form "
    '{"parts": [numbers]}, listing the numbers of the parts I want, most useful first. I do not rewrite any part.'
)
JUDGE_SYSTEM = (
    "I compare two answers, X and Y, to the same job. I do not know who or what wrote either. I answer with one "
    "letter only: X if X is the better answer, Y if Y is the better answer."
)
SELECTOR_HASH = hashlib.sha1(SELECTOR_SYSTEM.encode("utf-8")).hexdigest()[:12]
JUDGE_HASH = hashlib.sha1(JUDGE_SYSTEM.encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------- safety
def assert_adapter_permitted(specs: list[dict], confirmed_du_down: bool, cpu_spare_port: bool) -> None:
    """Both gates, before any model is called. Du's ports are refused always, then the suite's own gate."""
    if not specs:
        raise SystemExit("BLOCKED: no models given.")
    for s in specs:
        url = str(s.get("base_url") or "")
        if not url:
            raise SystemExit(f"BLOCKED: model {s.get('model')!r} has no base_url.")
        for p in lab.DU_PORTS:
            if f":{p}" in url:
                raise SystemExit(f"BLOCKED: {url} is in Du's port range (:11433..:11442); use a spare port.")
    for s in specs:
        suite.assert_execution_permitted(confirmed_du_down, cpu_spare_port, s["base_url"])


# ---------------------------------------------------------------- resume
class JournaledCaller:
    """Wraps a caller. The n samples of one input are separate calls, so the key carries the occurrence number."""

    def __init__(self, path: Path, caller=None):
        self.path, self.caller = Path(path), caller or suite.call_endpoint
        self.seen: dict[str, int] = {}
        self.done: dict[str, dict] = {}
        self.replayed = 0
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").split("\n"):
                try:
                    row = json.loads(line)
                    self.done[row["key"]] = row["result"]
                except Exception:   # a line half-written when the run stopped: that call is simply made again
                    continue
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def __call__(self, base_url, model, backend, system, user, **kw):
        # base_url is not part of the key: a resumed run may serve the same model on another spare port.
        h = hashlib.sha1(json.dumps([model, backend, system, user, kw], sort_keys=True).encode("utf-8")).hexdigest()
        self.seen[h] = self.seen.get(h, 0) + 1
        key = f"{h}:{self.seen[h]}"
        if key in self.done:
            self.replayed += 1
            return self.done[key]
        r = self.caller(base_url, model, backend, system, user, **kw)
        if r.get("ok"):
            with self.path.open("a", encoding="utf-8") as f:
                f.write("\n" + json.dumps({"key": key, "result": r}) + "\n")
        return r


# ---------------------------------------------------------------- model wrapper
class AdapterModel:
    """A real model behind `call_endpoint`. `caller` is injectable so tests never touch a socket."""
    is_stub = False

    def __init__(self, spec: dict, caller=None):
        self.family, self.model = spec["family"], spec["model"]
        self.base_url, self.backend = spec["base_url"], spec.get("backend", "ollama")
        self.caller = caller or suite.call_endpoint
        self.calls = self.failed = 0
        self.wall_s = 0.0
        self.tokens = 0

    def _call(self, system: str, user: str, *, expect_json=False, num_predict=READ_NUM_PREDICT) -> str | None:
        r = self.caller(self.base_url, self.model, self.backend, system, user, expect_json=expect_json,
                        num_ctx=NUM_CTX, num_predict=num_predict, temperature=lab.WRITER_TEMPERATURE)
        self.calls += 1
        if not r.get("ok"):
            self.failed += 1
            return None
        self.wall_s += float(r.get("wall_s") or 0.0)
        self.tokens += int(r.get("prompt_tokens") or 0) + int(r.get("output_tokens") or 0)
        return r.get("content") or ""

    def write(self, task: str, parts: list[str]) -> str | None:
        body = "Task:\n" + task + "\n\nCandidate parts:\n" + "\n\n".join(f"[{i + 1}] {p}" for i, p in enumerate(parts))
        return self._call(lab.WRITER_META_PROMPT, body, num_predict=WRITE_NUM_PREDICT)

    def select(self, task: str, parts: list[str], k: int) -> list[int] | None:
        """Indices (0-based, sorted, unique, at most k) or None when the call failed or the answer cannot be parsed."""
        body = (f"Task:\n{task}\n\nCandidate parts:\n" + "\n\n".join(f"[{i + 1}] {p}" for i, p in enumerate(parts))
                + f"\n\nChoose {k} parts.")
        raw = self._call(SELECTOR_SYSTEM, body, expect_json=True, num_predict=60)
        return parse_selection(raw, len(parts), k) if raw is not None else None

    def read(self, prompt: str, system: str) -> str | None:
        return self._call(system, prompt, expect_json=False, num_predict=READ_NUM_PREDICT)

    def prefer(self, x: str, y: str) -> str | None:
        raw = self._call(JUDGE_SYSTEM, f"X:\n{x}\n\nY:\n{y}", num_predict=JUDGE_NUM_PREDICT)
        return parse_verdict(raw)


def parse_selection(raw: str, n_parts: int, k: int) -> list[int] | None:
    try:
        s, e = raw.find("{"), raw.rfind("}")
        nums = json.loads(raw[s:e + 1])["parts"]
        idx = []
        for v in nums:
            i = int(v) - 1
            if 0 <= i < n_parts and i not in idx:
                idx.append(i)
        return sorted(idx[:k]) or None
    except Exception:
        return None


def parse_verdict(raw) -> str | None:
    """X or Y, or None (a tie). Looks at the first letter only; anything else is not a verdict."""
    t = (raw or "").strip().upper()
    return t[0] if t[:1] in ("X", "Y") else None


def pairwise_blind(judge: AdapterModel, a: str, b: str, rng) -> bool | None:
    """True if a wins, False if b wins, None for a tie or a failed judge call (never counted as a win)."""
    flip = rng.random() < 0.5
    x, y = (b, a) if flip else (a, b)
    pick = judge.prefer(x, y)
    if pick is None:
        return None
    return (pick == "Y") if flip else (pick == "X")


# ---------------------------------------------------------------- arms
def _fixtures_for(fixtures: list[dict], targets=TARGETS) -> list[dict]:
    """One fixture per target prompt, in target order, preferring one with a stored baseline_output. P-0022 and P-0039
    have none stored (checked 2026-11-30), so their control is generated by each reader (see `control_for`)."""
    out = []
    for pid in targets:
        pool = [f for f in fixtures if f["prompt_id"] == pid]
        fx = next((f for f in pool if f.get("baseline_output") is not None), pool[0] if pool else None)
        if fx is not None:
            out.append(fx)
    return out


def control_for(fx: dict, reader: AdapterModel, cache: dict) -> tuple[str | None, str]:
    """Arm 0 text for a reader: the stored baseline when the fixture has one, else the reader's own fresh read of the
    unchanged prompt (cached per reader and fixture). Returns (text or None, source)."""
    if fx.get("baseline_output") is not None:
        return lab.out_text(fx["baseline_output"]), "stored_baseline"
    key = (reader.family, fx["fixture_id"])
    if key not in cache:
        cache[key] = reader.read(fx["user_prompt"], fx.get("system_prompt") or "")
    return cache[key], "reader_fresh_read"


def ablation_rows(fx: dict, parts: list[str], reader: AdapterModel) -> list[dict]:
    rows = []
    sysp = fx.get("system_prompt") or ""
    if len(parts) < 2:      # dropping the only part would read an empty prompt
        return rows
    for i in range(len(parts)):
        kept = parts[:i] + parts[i + 1:]
        out = reader.read("\n\n".join(kept), sysp)
        rows.append({"arm": "ablation", "reader": reader.family, "fixture": fx["fixture_id"], "dropped_part": i,
                     "call_failed": out is None, "output": out})
    return rows


def selector_rows(fx: dict, parts: list[str], selector: AdapterModel, reader: AdapterModel, n: int) -> list[dict]:
    task = lab.TASK_SPECS.get(fx["prompt_id"], "")
    sysp = fx.get("system_prompt") or ""
    rows = []
    k = min(lab.SELECT_K, len(parts) - 1)   # picking every part would only re-run the control
    if k < 1:
        return rows
    rel = sorted(sorted(range(len(parts)), key=lambda i: -lab.cosine(lab._hvec(task), lab._hvec(parts[i])))[:k])
    for s in range(n):
        picks = {"selector_model": selector.select(task, parts, k), "selector_embed": rel}
        for arm, idx in picks.items():
            if not idx:
                rows.append({"arm": arm, "selector": selector.family, "reader": reader.family, "fixture": fx["fixture_id"],
                             "sample": s, "call_failed": True, "output": None, "picked": None})
                continue
            out = reader.read("\n\n".join(parts[i] for i in idx), sysp)  # parts passed whole, text unchanged
            rows.append({"arm": arm, "selector": selector.family, "reader": reader.family, "fixture": fx["fixture_id"],
                         "sample": s, "picked": idx, "picked_k": k, "n_parts_text_changed": 0, "call_failed": out is None, "output": out})
    return rows


def matrix_cell_real(fixtures, samples, writer, reader, judge, n, control_cache=None) -> dict:
    control_cache = {} if control_cache is None else control_cache
    lab.check_judge_family(judge, writer, reader)
    fid_rows, outs, wins, gold_p, gold_g = [], [], [[] for _ in range(n)], [], []
    write_failed = read_failed = judge_ties = control_missing = 0
    control_sources: set = set()
    for fx in fixtures:
        parts = lab.fixture_parts(fx, samples)
        task = lab.TASK_SPECS.get(fx["prompt_id"], "")
        src = task + "\n" + "\n".join(parts)
        control_out, control_src = control_for(fx, reader, control_cache)
        control_sources.add(control_src)
        sysp = fx.get("system_prompt") or ""
        for s in range(n):
            prompt = writer.write(task, parts)
            if prompt is None:
                write_failed += 1
                continue
            fid = lab.check_fidelity(prompt, src)
            fid_rows.append({**fid, "fixture": fx["fixture_id"], "sample": s, "meta_prompt_hash": lab.META_PROMPT_HASH})
            out = reader.read(prompt, sysp)
            if out is None:
                read_failed += 1
                continue
            outs.append(out)
            if control_out is None:
                control_missing += 1
                continue
            w = pairwise_blind(judge, out, control_out, lab.seeded(fx["fixture_id"], s, "order"))
            if w is None:
                judge_ties += 1
            else:
                wins[s].append(w)
            if fx["prompt_id"] in lab.GOLD_PROMPTS:
                gold_p.append(lab.answer_class(out))
                gold_g.append(lab.gold_for(fx)[0])
    by_sample = [round(sum(w) / len(w), 4) for w in wins if w]
    fail_rate = lab.fidelity_failure_rate(fid_rows)
    return {
        "writer": writer.family, "reader": reader.family, "judge": judge.family, "n": n, "confidence": CONFIDENCE,
        "meta_prompt_hash": lab.META_PROMPT_HASH, "judge_prompt_hash": JUDGE_HASH,
        "fidelity_failure_rate": fail_rate, "fidelity_over_10pct_defeater": fail_rate > 0.10,
        "win_rate_vs_control": round(statistics.mean(by_sample), 4) if by_sample else None,
        "win_rate_between_sample_variance": lab.spread(by_sample),
        "json_valid": round(sum(map(lab.json_valid, outs)) / len(outs), 4) if outs else None,
        "first_three_reuse": lab.first_three_reuse(outs),
        "gold": lab.gold_accuracy(gold_p, gold_g),
        "control_sources": sorted(control_sources), "control_missing": control_missing, "write_failed": write_failed, "read_failed": read_failed, "judge_ties_or_failed": judge_ties,
        "gold_is_synthetic": any(lab.gold_for(f)[1] for f in fixtures if f["prompt_id"] in lab.GOLD_PROMPTS),
    }


def pick_judge(models: list[AdapterModel], writer, reader) -> AdapterModel | None:
    return next((m for m in models if m.family not in (writer.family, reader.family)), None)


# ---------------------------------------------------------------- run
def run_prong_c(specs: list[dict], fixtures: list[dict], samples: dict, *, n: int = lab.DEFAULT_N, caller=None,
                confirmed_du_down: bool = False, cpu_spare_port: bool = False) -> dict:
    assert_adapter_permitted(specs, confirmed_du_down, cpu_spare_port)
    models = [AdapterModel(s, caller) for s in specs]
    fx_list = _fixtures_for(fixtures)
    res = {"prong": "C", "confidence": CONFIDENCE, "moves_no_seat": True, "meta_prompt_hash": lab.META_PROMPT_HASH,
           "selector_prompt_hash": SELECTOR_HASH, "judge_prompt_hash": JUDGE_HASH, "n": n,
           "models": [m.family for m in models], "fixtures": [f["fixture_id"] for f in fx_list],
           "missing_targets": [p for p in TARGETS if p not in {f["prompt_id"] for f in fx_list}],
           "control": lab.control_scores([f for f in fx_list if f.get("baseline_output") is not None]), "ablation": [], "selector": [], "matrix": [], "skipped_cells": []}
    res["skipped_arms"] = [{"fixture": f["fixture_id"], "arms": ["ablation", "selector"], "why": "fewer than 2 parts"}
                           for f in fx_list if len(lab.fixture_parts(f, samples)) < 2]
    for m in models:
        for fx in fx_list:
            res["ablation"] += ablation_rows(fx, lab.fixture_parts(fx, samples), m)
            res["selector"] += selector_rows(fx, lab.fixture_parts(fx, samples), m, m, n)
    control_cache: dict = {}
    for w in models:
        for r in models:
            j = pick_judge(models, w, r)
            if j is None:
                res["skipped_cells"].append({"writer": w.family, "reader": r.family, "why": "no third-family judge loaded"})
                continue
            res["matrix"].append(matrix_cell_real(fx_list, samples, w, r, j, n, control_cache))
    res["cost"] = {m.family: {"calls": m.calls, "failed_calls": m.failed, "wall_s": round(m.wall_s, 2), "tokens": m.tokens}
                   for m in models}
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    r = sub.add_parser("run")
    r.add_argument("--models", required=True)
    r.add_argument("--confirm-du-down", action="store_true")
    r.add_argument("--cpu-spare-port", action="store_true")
    r.add_argument("--n", type=int, default=lab.DEFAULT_N)
    r.add_argument("--out")
    r.add_argument("--journal", help="resume file; default: one per set of models and n under data/lab/prompt_writer")
    a = ap.parse_args()
    if a.cmd == "status":
        print(json.dumps({"targets": TARGETS, "meta_prompt_hash": lab.META_PROMPT_HASH, "selector_hash": SELECTOR_HASH,
                          "judge_hash": JUDGE_HASH, "fixtures_present": lab.FIXTURES_PATH.exists(), "calls_no_model": True}))
        return
    specs = json.loads(Path(a.models).read_text(encoding="utf-8"))
    fixtures = json.loads(lab.FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]
    run_id = hashlib.sha1(json.dumps([sorted(str(s.get("model")) for s in specs), a.n]).encode("utf-8")).hexdigest()[:12]
    journal = JournaledCaller(Path(a.journal) if a.journal else OUT_DIR / f"journal_{run_id}.jsonl")
    res = run_prong_c(specs, fixtures, lab.load_samples(), n=a.n, caller=journal,
                      confirmed_du_down=a.confirm_du_down, cpu_spare_port=a.cpu_spare_port)
    res["journal"], res["replayed_calls"] = str(journal.path), journal.replayed
    out = Path(a.out) if a.out else OUT_DIR / f"prong_c_{time.strftime('%Y%m%d_%H%M%S')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out} (all scores inferred)")


if __name__ == "__main__":
    main()
