"""Docket sealed-ruling experiment (D-0859): DESIGN of the 60-row sample, ids only. READ-ONLY on data/, no LLM calls.
Frame: data/judge_panel_log.jsonl rows with ts in [FRAME_START, FRAME_END), a real panel ruling (how not 'unavailable').
Strata (10 rows each, equal allocation; inputs recoverable from another log, see docs/lab/docket_sample_ids_J-5249.md):
  evidence|bears, pursuit|advances, follow_line (cuts|supported|follows pooled), active_imagination_novelty|genuine,
  self_interrogation|genuine, goal_conflict|conflict.
Row id = "<ts as written in the log>|<key>". Fixed seed 5249. Usage: python scripts/docket_sample_ids.py [--write]"""
import json, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
FRAME_START, FRAME_END, SEED, PER = 1794787200.0, 1796083200.0, 5249, 10   # 2026-11-13 .. 2026-11-30 end (UTC)
STRATA = {"evidence|bears": {("evidence", "bears")}, "pursuit|advances": {("pursuit", "advances")},
          "follow_line": {("follow_line", k) for k in ("cuts", "supported", "follows")},
          "active_imagination_novelty|genuine": {("active_imagination_novelty", "genuine")},
          "self_interrogation|genuine": {("self_interrogation", "genuine")},
          "goal_conflict|conflict": {("goal_conflict", "conflict")}}
pools = {s: [] for s in STRATA}
for l in open(ROOT / "data/judge_panel_log.jsonl", encoding="utf-8"):
    try: r = json.loads(l)
    except Exception: continue
    t = r.get("ts")
    if not isinstance(t, (int, float)) or not (FRAME_START <= t < FRAME_END) or r.get("how") == "unavailable": continue
    ck = ((r.get("context") or "").split(":")[0], r.get("key"))
    for s, ks in STRATA.items():
        if ck in ks: pools[s].append(f"{t}|{r.get('key')}")
rng = random.Random(SEED); out = {}
for s in STRATA:
    p = sorted(set(pools[s])); out[s] = sorted(rng.sample(p, min(PER, len(p))))
    print(f"{s}: frame {len(p)} rows, sampled {len(out[s])}")
if "--write" in sys.argv:
    (ROOT / "docs/lab/docket_sample_ids_J-5249.json").write_text(json.dumps(
        {"seed": SEED, "frame": [FRAME_START, FRAME_END], "per_stratum": PER, "ids": out}, indent=1), encoding="utf-8")
