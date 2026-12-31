"""J-5699 follow-on, prompt_seat_routing P2 (plan sections 4.3 and 4.4): shadow runner plus its reader (the scorer).

core/seat_shadow.py (J-5853) imports ShadowRunner for `shadow` rows. Nothing here makes a model call by itself:
the candidate call is injected by the caller (a lab script, or that hook). A shadow row never
changes the answer that was served; the incumbent answers, the candidate runs off to the side and both are logged.

Writer:  ShadowRunner.run(...) appends one row per call to a shadow log (default data/prompt_seat_shadow.jsonl).
Reader:  score(rows, bank) per prompt: candidate vs incumbent against the prompt's own gold bank, the majority-class
         baseline beside accuracy, constant-policy collapse (always-true / always-false), parse (schema) rate.
Every verdict is labelled `inferred` while the bank has fewer than BANK_MIN cases (plan 4.4).

Run:  python scripts/prompt_seat_shadow.py score --rows PATH --bank PATH      (read-only)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
from collections import defaultdict

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHADOW_LOG = os.path.join(_ROOT, "data", "prompt_seat_shadow.jsonl")
BANK_MIN = 30          # below this a promotion read stays `inferred` (plan 4.4: banks today are 9-14)
COLLAPSE_AT = 0.95     # one answer given on >= 95% of parsed rows counts as a constant policy


def fixture_hash(prompt_text: str) -> str:
    return hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()[:16]


def parse_bool_field(text: str, field: str):
    """Pull a JSON object out of a model reply and read one boolean field. None = did not parse (schema broken)."""
    try:
        data = json.loads(text[text.find("{"): text.rfind("}") + 1])
    except (ValueError, TypeError):
        return None
    val = data.get(field) if isinstance(data, dict) else None
    if isinstance(val, str):
        val = {"true": True, "false": False}.get(val.strip().lower())
    return val if isinstance(val, bool) else None


class ShadowRunner:
    """candidate_call(prompt_text, seat) -> reply text. Rate-capped; never raises into the caller; never serves."""

    def __init__(self, candidate_call, log_path: str | None = None, max_per_minute: int = 6, parse=None,
                 clock=time.time):
        self.call, self.path, self.cap, self.parse, self.clock = candidate_call, log_path or SHADOW_LOG, max_per_minute, parse, clock
        self._stamps: list = []
        self._lock = threading.Lock()

    def _allowed(self) -> bool:
        now = self.clock()
        with self._lock:
            self._stamps = [t for t in self._stamps if now - t < 60.0]
            if len(self._stamps) >= self.cap:
                return False
            self._stamps.append(now)
            return True

    def run(self, prompt_id: str, prompt_text: str, incumbent: dict, candidate_seat: str, mode: str = "shadow"):
        """incumbent = {seat, model, output, wall_s}. Returns the row written, or None if skipped (mode, rate cap)."""
        if mode != "shadow" or not self._allowed():
            return None
        t0 = self.clock()
        out, err = "", ""
        try:
            out = self.call(prompt_text, candidate_seat) or ""
        except Exception as exc:  # a shadow failure is a data row, never an error for the served call
            err = f"{type(exc).__name__}: {exc}"
        row = {"ts": t0, "prompt_id": prompt_id, "fixture_hash": fixture_hash(prompt_text), "incumbent": incumbent,
               "candidate": {"seat": candidate_seat, "output": out, "wall_s": round(self.clock() - t0, 3), "error": err},
               "parse": (self.parse(out) if (self.parse and out) else None)}
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def run_background(self, *a, **k) -> threading.Thread:
        t = threading.Thread(target=self.run, args=a, kwargs=k, daemon=True)
        t.start()
        return t


def _said(output: str, field: str):
    return parse_bool_field(output or "", field)


def score(rows: list, bank: dict) -> dict:
    """bank = {prompt_id: {"field": "veto", "gold": {fixture_hash: bool}}}. Returns per prompt+candidate seat."""
    cells: dict = defaultdict(lambda: {"n": 0, "cand_ok": 0, "inc_ok": 0, "cand_unparsed": 0, "inc_unparsed": 0,
                                       "cand_true": 0, "cand_parsed": 0, "gold_true": 0, "cand_wall": 0.0, "inc_wall": 0.0})
    for r in rows:
        spec = bank.get(r.get("prompt_id"))
        gold = (spec or {}).get("gold", {}).get(r.get("fixture_hash"))
        if spec is None or gold is None:
            continue
        c = cells[(r["prompt_id"], r["candidate"]["seat"])]
        field = spec["field"]
        c["n"] += 1
        c["gold_true"] += int(bool(gold))
        c["cand_wall"] += r["candidate"].get("wall_s") or 0.0
        c["inc_wall"] += (r.get("incumbent") or {}).get("wall_s") or 0.0
        cs, ins = _said(r["candidate"].get("output"), field), _said((r.get("incumbent") or {}).get("output"), field)
        if cs is None:
            c["cand_unparsed"] += 1
        else:
            c["cand_parsed"] += 1
            c["cand_true"] += int(cs)
            c["cand_ok"] += int(cs == bool(gold))
        if ins is None:
            c["inc_unparsed"] += 1
        else:
            c["inc_ok"] += int(ins == bool(gold))
    out = {}
    for (pid, seat), c in sorted(cells.items()):
        n = c["n"]
        majority = max(c["gold_true"], n - c["gold_true"]) / n
        frac_true = c["cand_true"] / c["cand_parsed"] if c["cand_parsed"] else 0.0
        collapse = c["cand_parsed"] > 0 and max(frac_true, 1 - frac_true) >= COLLAPSE_AT
        cand_acc, inc_acc = c["cand_ok"] / n, c["inc_ok"] / n
        schema_ok = c["cand_unparsed"] == 0
        out[f"{pid} | {seat}"] = {
            "n": n, "candidate_acc": round(cand_acc, 3), "incumbent_acc": round(inc_acc, 3),
            "majority_baseline": round(majority, 3), "constant_policy_collapse": collapse,
            "schema_holds": schema_ok, "cand_unparsed": c["cand_unparsed"],
            "mean_wall_s": {"candidate": round(c["cand_wall"] / n, 2), "incumbent": round(c["inc_wall"] / n, 2)},
            "gate_no_worse_no_collapse_schema": bool(cand_acc >= inc_acc and not collapse and schema_ok),
            "beats_majority": cand_acc > majority,
            "label": "verified-bank" if n >= BANK_MIN else "inferred"}
    return out


def read_rows(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["score"])
    ap.add_argument("--rows", default=SHADOW_LOG)
    ap.add_argument("--bank", required=True)
    a = ap.parse_args(argv)
    with open(a.bank, encoding="utf-8") as fh:
        bank = json.load(fh)
    res = score(read_rows(a.rows), bank)
    print(f"{len(res)} prompt/seat cells")
    for k, v in res.items():
        print(k, json.dumps(v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
