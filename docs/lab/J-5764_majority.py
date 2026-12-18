"""J-5764: cases correct by majority of the 4 repeats, per model and bank. A 2-2 tie counts as not correct."""
import collections, json, sys
sys.path.insert(0, "C:/Nascence/scripts")
import du_prompt_benchmark_suite as s
res = json.loads((s.OUT_DIR / "results_gold.json").read_text(encoding="utf-8"))
fx = json.loads(s.GOLD_FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]
rows = res if isinstance(res, list) else res["results"]
by = collections.defaultdict(list)
for r in rows:
    by[(r["model"], r["fixture_id"])].append(r)
tot = collections.Counter(); ok = collections.Counter()
for (m, f), rr in by.items():
    for key, c in s.score_gold(rr, fx).items():
        tot[key] += 1; ok[key] += c["correct"] * 2 > c["total"]
for k in sorted(tot):
    print(f"{k}: {ok[k]}/{tot[k]} cases by majority")
