"""(3a) Projection for the idle thought (_think). PROJECTED = assumption-labelled, not measured.

Method: in each sampled idle prompt (data/idle_prompt_samples.jsonl, 11-16..11-24, old cut code) find segments that end in the
ellipsis mark = a text that WAS cut by the old code. Old limits are the ones in `git show 3fda5672^:nodes/inner_monologue_node.py`
(_seed_cut: dream 180, previous thought 160, last-discussed 120+120, thread anchor 220, last step 220) -- verified by reading it.
For each cut segment the uncut length X is drawn from the measured length distribution of the source text, conditioned on
X > limit (it was cut), and the growth X - limit is added.  Projected total for the real (unbiased) assembly log
(prompt_budget_shadow, last 7 d) = measured total + growth drawn from the sample growth distribution (bootstrap).
Assumptions: (1) source distributions (hands_trace thoughts, dream_log narratives, founder_conversation_log human/entity)
represent the texts actually quoted; (2) the cut segment is identified by its type; types without a measured source are NOT grown
(counted and reported as unmodelled); (3) the ledger 'points' (thread state) are stored at <=300 chars so cannot grow past 300 and
those lines show no ellipsis anyway; (4) independence of growth from the rest of the prompt."""
import sys, random, collections, re
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *
from idle_parts import classify
import sources
random.seed(20261124)
S = sources.load()

def cond_draw(src, L):
    """draw from src (sorted) conditional on > L; None if none exceed."""
    import bisect
    i = bisect.bisect_right(src, L)
    if i >= len(src): return None
    return src[random.randrange(i, len(src))]

# (type, regex to find a cut segment, limit, source)
def segments(part, typ):
    out = []
    if typ == "dream" and part.rstrip().endswith("…"):
        pre = re.match(r"^(A recent dream: |The dream is still with you[^:]*: ?)", part)
        body = len(part) - (len(pre.group(0)) if pre else 0) - 1
        out.append(("dream", body, 180, "DREAM"))
    elif typ == "prev_thought" and part.rstrip().endswith("…"):
        body = len(part) - len("What you were just thinking: ") - 1
        out.append(("prev_thought", body, 160, "THOUGHT"))
    elif typ == "last_discussed":
        for m in re.finditer(r'"([^"]*)…"', part):
            who = "HUMAN" if part.find(m.group(0)) < part.find("you:") else "ENTITY"
            out.append(("last_discussed_" + who.lower(), len(m.group(1)), 120, who))
    elif typ == "mid_thread":
        for m in re.finditer(r"'([^'\n]*(?:'[a-z][^'\n]*)*)…'", part):   # tolerate apostrophes inside words
            out.append(("thread_anchor_or_last_step", len(m.group(1)), 220, "THOUGHT"))
    return out

rows = list(jl(ROOT + "/data/idle_prompt_samples.jsonl"))
unmod = collections.Counter(); modelled = collections.Counter(); cut_total = collections.Counter()
growth_rows = []; by_seg_growth = collections.defaultdict(list)
DRAWS = 40
for r in rows:
    segs = []
    for p in r["parts"]:
        t = classify(p)
        sg = segments(p, t)
        segs += sg
        if "…" in p[:-1] + p[-1:] and not sg:
            unmod[t] += 1
    for t, body, L, src in segs:
        modelled[t] += 1
    gs = []
    for _ in range(DRAWS):
        g = 0; per = collections.defaultdict(int)
        for t, body, L, src in segs:
            L_eff = max(L, body)                    # cut at a word boundary so body<=L; guard
            x = cond_draw(S[src], L_eff)
            if x is not None:
                g += x - L_eff; per[t] += x - L_eff
        gs.append(g)
        for t, v in per.items(): by_seg_growth[t].append(v)
    growth_rows.append(gs)
flat = [g for gs in growth_rows for g in gs]
print("sample prompts", len(rows), "| modelled cut segments by type:", dict(modelled))
print("parts with an ellipsis but NOT modelled (no measured source / not a 3fda5672/451dd687 site):", dict(unmod))
print("growth per prompt (chars, PROJECTED): mean %.0f median %d p95 %d p99 %d max %d" % (sum(flat) / len(flat), q(flat, .5), q(flat, .95), q(flat, .99), max(flat)))
tot_prompts = len(rows) * DRAWS
print("mean growth per prompt by segment type (PROJECTED chars, averaged over ALL prompts):")
drv = []
for t, v in sorted(by_seg_growth.items(), key=lambda kv: -sum(kv[1])):
    print(f"   {t:28s} fires in {modelled[t]:4d}/{len(rows)} samples; mean growth when present {sum(v)/len(v):7.0f}; avg over all prompts {sum(v)/tot_prompts:6.0f}")
    drv.append([t, modelled[t], round(sum(v) / len(v)), round(sum(v) / tot_prompts)])
write_csv(OUT + "/idle_growth_drivers.csv", ["cut_segment_type", "n_samples_with_cut", "mean_growth_when_present", "mean_growth_all_prompts"], drv)

# apply to the unbiased assembly log
sh = [r for r in jl(ROOT + "/data/prompt_budget_shadow.jsonl") if r.get("source") == "inner_monologue.idle_thought"]
last = sh[-1]["ts"]
sel = [r for r in sh if r["ts"] >= last - 7 * 86400]
base = [r["chars_total"] for r in sel]
proj = [b + random.choice(random.choice(growth_rows)) for b in base for _ in range(10)]
win = window_chars("http://127.0.0.1:11433")
rows_out = []
for name, a in (("measured (old cuts), last 7d shadow, n=%d" % len(base), base), ("PROJECTED (cuts removed)", proj)):
    rows_out.append([name, q(a, .5), q(a, .95), q(a, .99), max(a), round(100 * q(a, .99) / win, 1)])
    print(f"{name:48s} med={q(a,.5):6d} p95={q(a,.95):6d} p99={q(a,.99):6d} max={max(a):6d}  p99 = {100*q(a,.99)/win:.1f}% of {win} chars (hot lane)")
write_csv(OUT + "/idle_projection.csv", ["series", "median", "p95", "p99", "max", "p99_pct_of_hot_window"], rows_out)
# for reference: the old 8192-token window (24576 chars)
print("for reference, measured p99 vs the OLD 24576-char window: %.1f%%" % (100 * q(base, .99) / 24576), "; projected p99 vs old window: %.1f%%" % (100 * q(proj, .99) / 24576))
