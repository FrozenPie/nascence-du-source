"""(2) Composition of the idle-thought prompt. Measured from
 - data/idle_prompt_samples.jsonl (518 full prompts 2026-11-16..11-24; every 21st assembly + 'watch' hits => NOT a random sample)
 - data/prompt_budget_shadow.jsonl (every assembly 2026-08-20..11-24: sizes + 48-char labels only)
Prints summaries; writes idle_composition.csv, idle_totals.csv."""
import sys, collections, datetime
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *
from idle_parts import classify

rows = list(jl(ROOT + "/data/idle_prompt_samples.jsonl"))
N = len(rows)
print("samples", N, datetime.datetime.fromtimestamp(rows[0]["ts"]).date(), "->", datetime.datetime.fromtimestamp(rows[-1]["ts"]).date())
typ_chars = collections.defaultdict(list)       # per prompt: chars of that type (only prompts where it fires)
total_all = 0
sysl, usrl, totl, wrap = [], [], [], []
per_prompt_type = []
for r in rows:
    user = r["user_prompt_chars"] or 0
    tot = r["chars_total"]
    system = tot - user
    sysl.append(system); usrl.append(user); totl.append(tot); wrap.append(r["wrapper_chars"])
    d = collections.Counter()
    for p in r["parts"]:
        k = classify(p)
        if k == "other":
            k = "other_short(<=160)" if len(p) <= 160 else "other_long(>160)"
        d[k] += len(p) + 1                       # +1 for the "\n" joining parts
    per_prompt_type.append(d)
    total_all += tot
    for k, v in d.items():
        typ_chars[k].append(v)
rowsout = []
tot_sum = sum(totl)
def add(name, vals, n_fire):
    s = sum(vals)
    rowsout.append([name, n_fire, round(100 * n_fire / N, 1), q(vals, .5) if vals else 0, q(vals, .95) if vals else 0, max(vals) if vals else 0,
                    s, round(100 * s / tot_sum, 1)])
add("SYSTEM prompt", sysl, N)
add("wrapper (head+tail, fixed)", wrap, N)
for k, vals in typ_chars.items():
    add(k, vals, len(vals))
rowsout.sort(key=lambda x: -x[6])
hdr = ["part_type", "n_prompts_fired", "pct_prompts_fired", "chars_when_fired_med", "chars_when_fired_p95", "chars_when_fired_max", "total_chars", "share_of_all_prompt_chars_pct"]
write_csv(OUT + "/idle_composition.csv", hdr, rowsout)
print("part_type                    fired%   med  p95  max   total   share%   (share is of system+user chars in the 518 samples)")
for r in rowsout:
    print(f"  {r[0]:26s} {r[2]:6.1f} {r[3]:5d} {r[4]:5d} {r[5]:5d} {r[6]:8d} {r[7]:6.1f}")
print("total prompt (system+user) chars: med", q(totl, .5), "p95", q(totl, .95), "max", max(totl), "| user med", q(usrl, .5), "p95", q(usrl, .95), "| system med", q(sysl, .5), "p95", q(sysl, .95), "max", max(sysl))
print("distinct system prompt sha1 in samples:", len(set(r["system_prompt_sha1"] for r in rows)))
print("by trigger:", collections.Counter(tuple(r["trigger"]) for r in rows).most_common(6))
print("mid_thread share of samples", round(100 * sum(1 for r in rows if r["mid_thread"]) / N, 1))
# top individual parts
allp = sorted(((len(p), classify(p), p[:60].replace("\n", " ")) for r in rows for p in r["parts"]), reverse=True)[:8]
print("largest single parts:", [(a, b) for a, b, _ in allp])

# --- the full shadow log: assembly sizes, last 7 days and last 24 h
sh = [r for r in jl(ROOT + "/data/prompt_budget_shadow.jsonl") if r.get("source") == "inner_monologue.idle_thought"]
last = sh[-1]["ts"]
out2 = []
for name, span in (("all(2026-08-20..)", 1e12), ("last 7d", 7 * 86400), ("last 24h", 86400), ("last 2d (11-22..24)", 2 * 86400)):
    sel = [r for r in sh if r["ts"] >= last - span]
    t = [r["chars_total"] for r in sel]; s = [r["chars_system"] for r in sel]; u = [r["chars_parts"] for r in sel]
    nparts = [r["parts"] for r in sel]
    out2.append([name, len(sel), q(t, .5), q(t, .95), q(t, .99), max(t), q(s, .5), q(u, .5), q(nparts, .5)])
    print(f"shadow {name:20s} n={len(sel):6d} total med={q(t,.5)} p95={q(t,.95)} p99={q(t,.99)} max={max(t)} | system med={q(s,.5)} | parts-joined med={q(u,.5)} | n_parts med={q(nparts,.5)}")
write_csv(OUT + "/idle_totals.csv", ["window", "n", "total_med", "total_p95", "total_p99", "total_max", "system_med", "parts_med", "n_parts_med"], out2)
# fire rate of part types in the shadow (labels only), last 7 days
sel = [r for r in sh if r["ts"] >= last - 7 * 86400]
cnt = collections.Counter(); 
for r in sel:
    seen = set()
    for lab in r["labels"]:
        seen.add(classify(lab) if classify(lab) != "other" else "other")
    cnt.update(seen)
print("fire rate (shadow last 7d, n=%d):" % len(sel), {k: round(100 * v / len(sel), 1) for k, v in cnt.most_common(14)})
