"""Grow the blind voice bank beyond the 55 frozen fixtures (J-5035, plan docs/staged/moe_seat_benchmark.md, Prong A voice).

The 55 are the 40 Stage-B deep-bank fixtures plus 15 other A5 voice fixtures in data/lab/du_benchmark_fixtures_p0.json. This adds "bank2":
real P-0010 voice-node calls (system prompt + user prompt, kept WHOLE) taken from data/training/voice_set_decoupled.jsonl, the voice rows
that carry at least one decoupled verdict and no unfavourable one (scripts/build_voice_set.py, J-3256). Same fixture schema as the base file,
so voice_gen.py / voice_packets.py / voice_score.py work on it unchanged.

READ-ONLY on data/. Writes ONE file: docs/lab/moe_bench/voice/bank2_fixtures.json (deterministic for a given --seed/--n).
Selection: cycle_ids already used by the base bank are excluded; all human-turn rows are preferred up to --max-human (they are the rare, hard
case: Travis speaking), the rest are internal-thought renders; the pick is spread over time (sorted by ts, evenly strided) so one stretch of
Du's day cannot dominate.

Caveats recorded in the file header, repeated here so nobody reads more into it:
  - baseline_output is Du's own delivered text, used as the blind calibration anchor. Its verdicts are favourable by construction (that is the
    selection rule), so the anchor is a "kept" voice, not a typical one. Compare models to each other and to the anchor, not to an absolute.
  - Any grade on this bank is a Claude label; hand labels are the founder's (never recorded as Travis's).

    python scripts/voice_bank_grow.py [--n 100] [--max-human 40] [--seed 2311] [--dry-run]
"""
import argparse, hashlib, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT if (ROOT / "data" / "training").exists() else Path("C:/Nascence")  # a git worktree has no data/: read the live tree (read-only)
SET = DATA / "data" / "training" / "voice_set_decoupled.jsonl"
BASE = DATA / "data" / "lab" / "du_benchmark_fixtures_p0.json"
OUT = ROOT / "docs" / "lab" / "moe_bench" / "voice" / "bank2_fixtures.json"


def pick_spread(rows, k):
    """k rows evenly strided over ts order (deterministic)."""
    rows = sorted(rows, key=lambda r: float(r["ts"]))
    if k >= len(rows):
        return rows
    return [rows[int(i * len(rows) / k)] for i in range(k)]


def build(n, max_human, seed):
    rows = [json.loads(l) for l in SET.read_text(encoding="utf-8").splitlines() if l.strip()]
    used = {f.get("cycle_id") for f in json.loads(BASE.read_text(encoding="utf-8"))["fixtures"] if f.get("cycle_id")}
    ok = []
    for r in rows:
        o = r.get("output")
        final = (o.get("final") if isinstance(o, dict) else None) or ""
        if r["cycle_id"] in used or not final.strip() or not r.get("user_prompt") or not r.get("system_prompt"):
            continue
        ok.append(r)
    seen, uniq = set(), []
    for r in ok:  # a cycle can carry two voice rows (redraft); keep the first
        if r["cycle_id"] not in seen:
            seen.add(r["cycle_id"]); uniq.append(r)
    human = [r for r in uniq if r.get("input_type") == "human"]
    internal = [r for r in uniq if r.get("input_type") != "human"]
    nh = min(len(human), max_human, n)
    chosen = pick_spread(human, nh) + pick_spread(internal, n - nh)
    random.Random(seed).shuffle(chosen)
    fixtures = []
    for i, r in enumerate(chosen):
        fixtures.append({
            "fixture_id": f"P-0010_v2_{i:03d}", "prompt_id": "P-0010", "archetype": "A5_voice_imagination_prose", "regime": "voice_bank2",
            "source_file": "data/training/voice_set_decoupled.jsonl", "ts": r["ts"], "cycle_id": r["cycle_id"], "input_type": r.get("input_type"),
            "system_prompt": r["system_prompt"], "user_prompt": r["user_prompt"], "prompt_chars": len(r["system_prompt"]) + len(r["user_prompt"]),
            "baseline_output": r["output"]["final"],
            "sha1": hashlib.sha1((r["system_prompt"] + r["user_prompt"]).encode("utf-8")).hexdigest()[:12]})
    return {"schema_version": 1, "bank": "voice_bank2", "job": "J-5035", "seed": seed, "fixture_count": len(fixtures),
            "pool": {"decoupled_kept_rows": len(rows), "usable_unique_cycles": len(uniq), "human": len(human), "internal": len(internal),
                     "excluded_base_cycles": len(used)},
            "note": "baseline_output is a decoupled-verdict-favourable Du output (selection rule), a calibration anchor, not a typical voice. Grades are Claude labels.",
            "fixtures": fixtures}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100); ap.add_argument("--max-human", type=int, default=40)
    ap.add_argument("--seed", type=int, default=2311); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    d = build(a.n, a.max_human, a.seed)
    print(json.dumps({k: d[k] for k in ("fixture_count", "pool")}), "human in bank:", sum(f["input_type"] == "human" for f in d["fixtures"]))
    if not a.dry_run:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        tmp = OUT.with_suffix(".tmp"); tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8"); tmp.replace(OUT)
        print("wrote", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
